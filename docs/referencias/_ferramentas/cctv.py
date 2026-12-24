#!/usr/bin/env python3
"""Aplica o "filtro de câmera de segurança" nas referências brutas do SD-Turbo.
Uso: python3 cctv.py <pasta_bruto> <pasta_saida>
Gera <id>.jpg (1280x720) e 00_painel.jpg (folha com todas).
"""
import sys, io, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
W, H = 1280, 720

# id -> (modo, rótulo, horário)
CENAS = {
    "01_sala":             ("cor", "CAM 02  SALA",            "01:47:12"),
    "02_corredor_equipe":  ("ir",  "CAM 04  CORREDOR",        "02:31:55"),
    "03_cozinha_geladeira":("cor", "CAM 03  COZINHA",         "03:21:09"),
    "03b_cozinha_geladeira":("cor", "CAM 03  COZINHA",        "03:14:27"),
    "03c_cozinha_geladeira":("cor", "CAM 03  COZINHA",        "03:21:09"),
    "04_quarto_vo":        ("ir",  "CAM 06  QUARTO D. ALBERTINA", "03:33:03"),
    "05_interfone":        ("interfone", "INTERFONE  PORTÃO", "03:02:40"),
    "06_retrato_dona":     ("foto", "", ""),
    "07_guarita":          ("cine", "", ""),
    "08_frente_portao":    ("cor", "CAM 01  FRENTE / PORTÃO", "00:04:31"),
    "09_invasores":        ("ir",  "CAM 02  SALA",            "02:48:19"),
    "10_rosto_final":      ("foto", "", ""),
    "05b_interfone":       ("interfone", "INTERFONE  PORTÃO", "03:02:40"),
    "06b_retrato_dona":    ("foto", "", ""),
    "07b_guarita":         ("cine", "", ""),
    "08b_frente_portao":   ("cor", "CAM 01  FRENTE / PORTÃO", "00:04:31"),
    "10b_rosto_final":     ("foto", "", ""),
}


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.BICUBIC)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def barrel(a, k):
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx, ny = (xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)
    r2 = nx * nx + ny * ny
    f = 1 + k * r2
    sx = np.clip((nx / f * 0.97 + 1) * w / 2, 0, w - 1).astype(np.int32)
    sy = np.clip((ny / f * 0.97 + 1) * h / 2, 0, h - 1).astype(np.int32)
    return a[sy, sx]


def vignette(h, w, strength):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx, ny = (xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)
    return np.clip(1 - strength * (nx * nx + ny * ny) ** 1.2, 0, 1)[..., None]


def jpeg(im, q):
    b = io.BytesIO(); im.save(b, "JPEG", quality=q); b.seek(0)
    return Image.open(b).convert("RGB")


def processa(src, modo, rotulo, hora, seed):
    rng = np.random.default_rng(seed)
    im = Image.open(src).convert("RGB")
    if modo in ("foto", "cine"):
        im = cover(im, 900 if modo == "foto" else W, 900 if modo == "foto" else H)
        a = np.asarray(im).astype(np.float32) / 255
        a = a * vignette(*a.shape[:2], 0.55 if modo == "foto" else 0.4)
        a += rng.normal(0, 0.035, a.shape[:2])[..., None]
        return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

    # 1) resolução de câmera barata: reduz e volta (perde detalhe como CCTV)
    lo = cover(im, 480, 270) if modo != "interfone" else cover(im, 360, 270)
    lo = jpeg(lo, 22)
    up = lo.resize((W, H) if modo != "interfone" else (960, 720), Image.BILINEAR)
    a = np.asarray(up).astype(np.float32) / 255

    # 2) cor da câmera
    lum = (a @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
    if modo == "cor":
        a = lum + (a - lum) * 0.35                       # quase sem cor
        a = a * np.array([1.0, 1.02, 0.96], np.float32)  # puxa p/ verde-sódio
        a = np.clip(a, 0, 1) ** 1.35 * 0.85              # noite: sombras fundas
    elif modo == "ir":
        a = np.repeat(lum, 3, axis=2) * np.array([0.92, 1.0, 0.94], np.float32)
        a = np.clip((a - 0.04) * 1.25, 0, 1)             # IR estoura os claros
    else:  # interfone: P&B duro
        a = np.repeat(np.clip((lum - 0.06) * 1.4, 0, 1), 3, axis=2)

    # 3) brilho estourado nos claros (bloom simples)
    hi = Image.fromarray((np.clip(a - 0.6, 0, 1) * 255 / 0.4).astype(np.uint8))
    hi = np.asarray(hi.filter(ImageFilter.GaussianBlur(14))).astype(np.float32) / 255
    a = np.clip(a + hi * 0.35, 0, 1)

    # 4) lente, aberração e vinheta
    a = barrel(a, 0.10 if modo != "interfone" else 0.32)
    a[..., 0] = np.roll(a[..., 0], 2, axis=1)
    a[..., 2] = np.roll(a[..., 2], -2, axis=1)
    a *= vignette(*a.shape[:2], 0.45 if modo != "interfone" else 0.9)

    # 5) ruído do sensor, linhas e tremida de linha
    h, w = a.shape[:2]
    a += rng.normal(0, 0.055, (h, w))[..., None]
    a *= (1 - 0.06 * (np.arange(h) % 3 == 0))[:, None, None]
    for _ in range(3):
        y = rng.integers(0, h - 6); a[y:y + 4] = np.roll(a[y:y + 4], rng.integers(-12, 12), axis=1)
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

    # 6) letreiro do gravador
    d = ImageDraw.Draw(out)
    f = ImageFont.truetype(FONT, 30 if modo != "interfone" else 26)
    def txt(xy, s, anchor="la"):
        d.text((xy[0] + 2, xy[1] + 2), s, font=f, fill=(0, 0, 0), anchor=anchor)
        d.text(xy, s, font=f, fill=(235, 235, 225), anchor=anchor)
    txt((34, 28), rotulo)
    if modo != "interfone":
        d.ellipse((w - 150, 34, w - 128, 56), fill=(220, 20, 20))
        txt((w - 116, 28), "REC")
        txt((34, h - 36), "21-12-1998", "ls")
    txt((w - 34, h - 36), hora, "rs")
    return out


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    feitos = []
    for i, (cid, (modo, rot, hora)) in enumerate(CENAS.items()):
        p = src / f"{cid}.png"
        if not p.exists():
            continue
        im = processa(p, modo, rot, hora, seed=i + 1)
        im.save(dst / f"{cid}.jpg", quality=88)
        feitos.append((cid, im))
    # folha de comparação
    tw, th, cols = 480, 270, 3
    rows = (len(feitos) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * 8, rows * th + (rows + 1) * 8), (8, 8, 8))
    for k, (cid, im) in enumerate(feitos):
        t = cover(im, tw, th)
        sheet.paste(t, (8 + (k % cols) * (tw + 8), 8 + (k // cols) * (th + 8)))
    sheet.save(dst / "00_painel.jpg", quality=86)
    print("ok:", ", ".join(c for c, _ in feitos))


if __name__ == "__main__":
    main()
