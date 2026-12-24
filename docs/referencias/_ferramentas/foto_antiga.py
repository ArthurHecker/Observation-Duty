#!/usr/bin/env python3
"""A foto de 1979 (prólogo): o Quarto da Vó como era, com Dona Albertina na cadeira.
Gera: frente (sprite com fundo transparente), verso (recado da Célia), a versão da Noite 3 (ela saiu da foto),
a versão do final verdadeiro (cadeira vazia) e a cena da mesa da guarita.
Uso: python3 foto_antiga.py <04_quarto_vo.png> <10_rosto_final.png> <pasta_saida>
"""
import sys, math, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

SRC, FACE, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)
HAND = "/usr/share/fonts/opentype/urw-base35/Z003-MediumItalic.otf"
TYPE = "/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Regular.otf"
TYPEB = "/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Bold.otf"
SERIF = "/usr/share/fonts/opentype/urw-base35/C059-Roman.otf"
SERIFB = "/usr/share/fonts/opentype/urw-base35/C059-Bold.otf"
S = 2                     # escala da foto (640x448 → 1280x896)
BORDER = 46
rng = np.random.default_rng(1979); random.seed(1979)

# silhueta dela na foto original (coordenadas 640x448), para a versão em que ela "sai" da foto
ELA = [(262, 98), (296, 92), (318, 106), (322, 140), (316, 168), (338, 178), (346, 214), (342, 252), (356, 296),
       (384, 326), (404, 358), (402, 398), (360, 414), (300, 412), (258, 398), (240, 352), (230, 300), (224, 240),
       (226, 196), (244, 172), (262, 160), (254, 132)]


def inpaint(im, poly, iters=260):
    """Apaga uma região puxando as cores das bordas (difusão em várias escalas). Fica um borrão de fantasma."""
    a = np.asarray(im).astype(np.float32)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(poly, fill=255)
    m = np.asarray(m.filter(ImageFilter.MaxFilter(9))) > 0
    out = a.copy()
    for scale in (8, 4, 2, 1):
        h, w = a.shape[0] // scale, a.shape[1] // scale
        cur = np.asarray(Image.fromarray(out.astype(np.uint8)).resize((w, h), Image.BILINEAR)).astype(np.float32)
        mm = np.asarray(Image.fromarray(m.astype(np.uint8) * 255).resize((w, h), Image.NEAREST)) > 0
        if scale == 8: cur[mm] = cur[~mm].mean(axis=0)
        for _ in range(iters // scale + 20):
            p = np.pad(cur, ((1, 1), (1, 1), (0, 0)), mode="edge")
            avg = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4
            cur[mm] = avg[mm]
        up = np.asarray(Image.fromarray(cur.astype(np.uint8)).resize(im.size, Image.BICUBIC)).astype(np.float32)
        out[m] = up[m]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), Image.fromarray((m * 255).astype(np.uint8))


def fade_out(src, gone, k, smear=0):
    """Ela vai sumindo da foto: k = quanto já sumiu (0..1). smear = rastro para cima, como exposição longa."""
    o = np.asarray(src).astype(np.float32); g = np.asarray(gone).astype(np.float32)
    if smear:
        acc = np.zeros_like(o)
        for dy in range(0, smear, 2): acc += np.roll(o, -dy, axis=0)
        o = acc / len(range(0, smear, 2))
    return Image.fromarray(np.clip(g * k + o * (1 - k), 0, 255).astype(np.uint8))


def face_in_window(im, strength=0.85):
    """Detalhe escondido: um rosto pálido olhando pela janela, atrás da renda (só se vê com zoom)."""
    f = Image.open(FACE).convert("L").crop((96, 40, 416, 470)).resize((58, 78), Image.LANCZOS)
    f = f.filter(ImageFilter.GaussianBlur(1.2))
    fa = np.asarray(f).astype(np.float32) / 255
    fa = np.clip((fa - fa.mean()) * 2.4 + 0.55, 0, 1)
    a = np.asarray(im).astype(np.float32) / 255
    x, y = 26, 118
    h, w = fa.shape
    reg = a[y:y + h, x:x + w]
    yy, xx = np.mgrid[0:h, 0:w]
    soft = np.clip(1 - (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2), 0, 1) ** 0.7
    k = (strength * soft)[..., None]
    reg[:] = reg * (1 - k) + (reg * (0.15 + 0.95 * fa[..., None])) * k
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def aged(im, seed=1):
    """Cópia de 1979: cor desbotada (puxada para o amarelo/magenta), contraste baixo, grão, poeira, risco, vinco."""
    r = np.random.default_rng(seed)
    im = im.resize((im.width * S, im.height * S), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
    a = np.asarray(im).astype(np.float32) / 255
    lum = a.mean(axis=2, keepdims=True)
    a = lum + (a - lum) * 0.62                                           # cor gasta
    a = a * np.array([0.98, 0.86, 0.66]) + np.array([0.07, 0.05, 0.05])  # amarelado, azul morto
    a = 0.07 + 0.86 * a                                                   # pretos de papel
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rad = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    a *= np.clip(1 - 0.22 * rad ** 2.5, 0, 1)[..., None]
    a += r.normal(0, 0.035, (h, w, 1)) + r.normal(0, 0.012, (h, w, 3))  # grão
    # mancha de umidade num canto (aureola mais escura)
    cx, cy, R = w * 0.92, h * 0.08, w * 0.22
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / R
    ring = np.exp(-((d - 1.0) / 0.06) ** 2) * 0.18 + np.clip(1 - d, 0, 1) * 0.06
    a = a * (1 - ring[..., None] * np.array([0.2, 0.45, 0.8]))
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    dr = ImageDraw.Draw(out)
    for _ in range(260):                                                  # poeira
        x, y = r.integers(0, w), r.integers(0, h); s = r.integers(1, 3)
        c = (235, 228, 210) if r.random() < 0.7 else (25, 20, 16)
        dr.ellipse((x, y, x + s, y + s), fill=c)
    ov = Image.new("RGBA", out.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
    for _ in range(2):                                                    # riscos finos, curtos
        x = int(r.integers(w // 5, w)); y0 = int(r.integers(0, h // 2))
        pts = [(x + math.sin(t / 60) * 4, t) for t in range(y0, min(h, y0 + int(r.integers(120, 380))), 10)]
        do.line(pts, fill=(235, 228, 210, 90), width=1)
    x0 = int(w * 0.63)                                                    # vinco: a foto foi dobrada um dia
    do.line([(x0, 0), (x0 + 40, h)], fill=(236, 228, 210, 70), width=3)
    do.line([(x0 + 3, 0), (x0 + 43, h)], fill=(30, 24, 18, 60), width=2)
    out = out.convert("RGBA"); out.alpha_composite(ov)
    return out.convert("RGB")


def print_border(photo, paper=(236, 229, 210), radius=22):
    w, h = photo.width + 2 * BORDER, photo.height + 2 * BORDER
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    base = Image.new("RGB", (w, h), paper)
    a = np.asarray(base).astype(np.float32)
    a += rng.normal(0, 3.0, a.shape[:2])[..., None]                      # papel
    yy, xx = np.mgrid[0:h, 0:w]
    edge = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype(np.float32)
    a *= (1 - 0.18 * np.exp(-edge / 10))[..., None]                       # borda gasta
    base = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    base.paste(photo, (BORDER, BORDER))
    mask = Image.new("L", (w, h), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=255)
    nick = ImageDraw.Draw(mask)                                           # cantinho rasgado
    nick.polygon([(w - 1, h - 70), (w - 1, h - 1), (w - 60, h - 1), (w - 30, h - 30)], fill=0)
    card.paste(base, (0, 0), mask)
    return card


def verso(w, h):
    paper = Image.new("RGB", (w, h), (230, 224, 206))
    a = np.asarray(paper).astype(np.float32) + rng.normal(0, 3.5, (h, w))[..., None]
    paper = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    # marca d'água do laboratório (inventado), em diagonal
    wm = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0)); dw = ImageDraw.Draw(wm)
    f = ImageFont.truetype(SERIF, 26)
    for yy in range(0, h * 2, 110):
        for xx in range(-200 + (yy // 110 % 2) * 180, w * 2, 520):
            dw.text((xx, yy), "PAPEL FOTOGRÁFICO  ·  ÍRIS", font=f, fill=(150, 140, 120, 26))
    wm = wm.rotate(18, resample=Image.BICUBIC).crop((w // 2, h // 2, w // 2 + w, h // 2 + h))
    paper.alpha_composite(wm)
    d = ImageDraw.Draw(paper)
    # carimbo roxo do laboratório
    st = Image.new("RGBA", (520, 190), (0, 0, 0, 0)); ds = ImageDraw.Draw(st)
    ds.rounded_rectangle((6, 6, 514, 184), 16, outline=(92, 60, 130, 190), width=5)
    ds.text((260, 64), "FOTO ÍRIS · REVELAÇÃO", font=ImageFont.truetype(TYPEB, 34), fill=(92, 60, 130, 200), anchor="mm")
    ds.text((260, 124), "DEZ 1979  ·  Nº 0217", font=ImageFont.truetype(TYPEB, 34), fill=(92, 60, 130, 200), anchor="mm")
    st = st.rotate(-7, expand=True, resample=Image.BICUBIC)
    paper.alpha_composite(st, (w - st.width - 70, 60))
    # recado da Célia (caneta azul)
    blue = (28, 44, 120, 235)
    fh = ImageFont.truetype(HAND, 66)
    lines = ["Mãe na cadeira dela.", "Natal de 79.", "Não quis sair do quarto", "nem pra ceia.", "                — Célia"]
    for i, t in enumerate(lines):
        d.text((110 + (i % 2) * 6, 250 + i * 92), t, font=fh, fill=blue)
    # a lápis, outra letra, tremida: a Vó
    pen = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dp = ImageDraw.Draw(pen)
    dp.text((150, 760), "não pode parar de olhar pra ele", font=ImageFont.truetype(HAND, 50), fill=(70, 66, 60, 200))
    pen = pen.rotate(4, resample=Image.BICUBIC, center=(400, 780))
    paper.alpha_composite(pen)
    # fita adesiva velha
    tape = Image.new("RGBA", (260, 70), (214, 196, 140, 120))
    paper.alpha_composite(tape.rotate(-28, expand=True), (w - 250, h - 170))
    mask = Image.new("L", (w, h), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), 22, fill=255)
    ImageDraw.Draw(mask).polygon([(0, h - 70), (0, h - 1), (60, h - 1), (30, h - 30)], fill=0)   # o mesmo canto, espelhado
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); out.paste(paper, (0, 0), mask)
    return out


def shadow(card, off=(18, 24), blur=22, alpha=150):
    sh = Image.new("RGBA", (card.width + 120, card.height + 120), (0, 0, 0, 0))
    m = card.split()[3].point(lambda v: alpha if v > 0 else 0)
    blk = Image.new("RGBA", card.size, (0, 0, 0, 255)); blk.putalpha(m)
    sh.alpha_composite(blk, (60 + off[0], 60 + off[1]))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    sh.alpha_composite(card, (60, 60))
    return sh


def mesa(front, w=2340, h=1080):
    """Prólogo: a mesa da guarita (cor apagada, luz quente do abajur), a pasta da Véu e a foto."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    grain = np.sin(yy / 7 + np.sin(xx / 140) * 3) * 0.5 + 0.5
    n = np.asarray(Image.fromarray((rng.random((h // 8, w // 8)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)) / 255
    wood = np.stack([0.24 + 0.08 * grain + 0.06 * n, 0.14 + 0.05 * grain + 0.04 * n, 0.08 + 0.03 * grain], -1)
    light = np.exp(-(((xx - w * 0.62) / (w * 0.5)) ** 2 + ((yy - h * 0.38) / (h * 0.75)) ** 2))
    wood = wood * (0.25 + 1.1 * light[..., None]) * np.array([1.0, 0.92, 0.78])
    bg = Image.fromarray((np.clip(wood, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    # pasta parda da Véu
    folder = Image.new("RGBA", (1100, 820), (0, 0, 0, 0)); df = ImageDraw.Draw(folder)
    df.rounded_rectangle((0, 40, 1100, 820), 14, fill=(170, 138, 88, 255))
    df.rounded_rectangle((0, 0, 380, 80), 14, fill=(170, 138, 88, 255))
    df.text((60, 160), "VÉU – SANEAMENTO ESPIRITUAL", font=ImageFont.truetype(TYPEB, 46), fill=(40, 30, 20, 230))
    df.text((60, 230), "ORDEM DE SERVIÇO  0413/98", font=ImageFont.truetype(TYPE, 40), fill=(40, 30, 20, 220))
    df.text((60, 290), "RUA DOS CIPRESTES, 14  ·  3 DIAS", font=ImageFont.truetype(TYPE, 40), fill=(40, 30, 20, 220))
    df.text((60, 350), "VIGIA: 13", font=ImageFont.truetype(TYPE, 40), fill=(40, 30, 20, 220))
    st = Image.new("RGBA", (420, 150), (0, 0, 0, 0)); ds = ImageDraw.Draw(st)
    ds.rounded_rectangle((4, 4, 416, 146), 10, outline=(150, 20, 28, 210), width=6)
    ds.text((210, 75), "CONFIDENCIAL", font=ImageFont.truetype(TYPEB, 50), fill=(150, 20, 28, 210), anchor="mm")
    folder.alpha_composite(st.rotate(12, expand=True), (600, 520))
    bg.alpha_composite(shadow(folder.rotate(-4, expand=True, resample=Image.BICUBIC)), (180, 70))
    # a foto por cima, torta, com um clipe
    ph = front.resize((int(front.width * 0.8), int(front.height * 0.8)), Image.LANCZOS).rotate(7, expand=True, resample=Image.BICUBIC)
    bg.alpha_composite(shadow(ph, (14, 20), 18, 170), (930, 120))
    clip = Image.new("RGBA", (60, 170), (0, 0, 0, 0)); dc = ImageDraw.Draw(clip)
    dc.rounded_rectangle((8, 4, 52, 166), 22, outline=(175, 175, 170, 255), width=6)
    dc.rounded_rectangle((18, 30, 42, 140), 12, outline=(150, 150, 146, 255), width=5)
    bg.alpha_composite(clip.rotate(7, expand=True), (1080, 120))
    # vinheta e grão (a guarita: cor apagada)
    a = np.asarray(bg.convert("RGB")).astype(np.float32) / 255
    lum = a.mean(axis=2, keepdims=True); a = lum + (a - lum) * 0.75
    rad = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    a *= np.clip(1 - 0.5 * rad ** 2, 0, 1)[..., None]
    a += rng.normal(0, 0.02, (h, w, 1))
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def main():
    src = Image.open(SRC).convert("RGB")
    base = face_in_window(src)
    front = print_border(aged(base, 1))
    front.save(OUT / "foto_1979_frente.webp", quality=92, method=6)
    vazia, _ = inpaint(src, ELA)
    print_border(aged(face_in_window(fade_out(src, vazia, 0.5, 10), 0.75), 1)).save(OUT / "foto_1979_noite2_sumindo.webp", quality=92, method=6)
    print_border(aged(face_in_window(fade_out(src, vazia, 0.8, 70), 1.0), 1)).save(OUT / "foto_1979_noite3_ela_saiu.webp", quality=92, method=6)
    vr = verso(front.width, front.height); vr.save(OUT / "foto_1979_verso.webp", quality=92, method=6)
    mesa(front).save(OUT / "prologo_mesa.jpg", quality=90)
    # folha de apresentação: frente, verso e a Noite 3 lado a lado
    sheet = Image.new("RGB", (front.width * 4 + 250, front.height + 220), (22, 20, 19))
    d = ImageDraw.Draw(sheet); f = ImageFont.truetype(SERIFB, 40)
    for i, (im, t) in enumerate([(front, "NOITE 1 · a foto que a Célia entregou"), (vr, "VERSO"),
                                 (Image.open(OUT / "foto_1979_noite2_sumindo.webp"), "NOITE 2 · ela está sumindo"),
                                 (Image.open(OUT / "foto_1979_noite3_ela_saiu.webp"), "NOITE 3 · ela saiu da foto")]):
        sheet.paste(im, (50 + i * (front.width + 50), 50), im)
        d.text((50 + i * (front.width + 50) + front.width / 2, front.height + 130), t, font=f, fill=(225, 220, 210), anchor="mm")
    sheet.save(OUT / "00_foto_1979_folha.jpg", quality=86)
    print("ok", front.size)


if __name__ == "__main__":
    main()
