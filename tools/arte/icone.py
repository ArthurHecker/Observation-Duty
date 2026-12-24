#!/usr/bin/env python3
"""Ícone do jogo, ícones do Android e da página, e o material da loja, a partir do Lavador renderizado (build/icone/lavador.npz).
    python3 tools/arte/icone.py            tudo
    python3 tools/arte/icone.py prova      só a folha de conferência em build/icone/prova.png
Saídas: project/icon.png (o Godot faz dele o ícone da página) · project/assets/ui/icones/*.png · build/loja/*"""
import csv, glob, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); J = lambda *a: os.path.join(R, *a)
FO = J("project", "assets", "fontes"); BUILD, LOJA = J("build", "icone"), J("build", "loja")
VERM, SANGUE, FUNDO = np.array([200, 32, 43]) / 255, np.array([86, 8, 17]) / 255, np.array([9, 6, 8]) / 255
lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= 0.0031308, l * 12.92, 1.055 * np.maximum(l, 1e-9) ** (1 / 2.4) - 0.055)


# Pontas da capa que sobravam nos ombros e pareciam um calombo: saem da silhueta (coordenadas do render de 1024).
SOBRAS = ([(741, 594), (747, 601), (752, 612), (757, 622), (760, 632), (763.5, 645), (769, 651), (780, 657.5), (790, 661), (800, 662), (809, 666), (834, 670), (834, 560), (760, 560)],
          [(293, 605), (286, 616), (279, 627), (270, 639), (262, 645), (249, 658), (219, 661), (219, 560), (293, 560)])


def _sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def _bor(a, s): return np.asarray(Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s)), np.float32) / 255


def figura(lado):
    """Camadas do render: cor (luz fria de frente, contorno vermelho atrás) e máscara da figura. O pano fica no breu; quem aparece é a máscara."""
    d = {k: v.astype(np.float32) for k, v in np.load(os.path.join(BUILD, "lavador.npz")).items()}; z = d["z"]; h, w = z.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); m = (z < np.quantile(z[z < 1000], 0.02) + 1.6).astype(np.float32); alb = d["alb"] if d["alb"].ndim == 2 else d["alb"].mean(-1)
    k = d["lamp"] + 0.35 * d["amb"]; r = d["out"]; px = w / 1024; cx, cy = 515 * px, 385 * px; u = np.hypot((xx - cx) / (118 * px), (yy - cy) / (186 * px)); rosto = _bor(((alb > 0.36) & (u < 1.12)).astype(np.float32), 1.2 * px)       # a máscara, sem os degraus da abertura
    k = 1 - np.exp(-k * 1.0 / max(1e-4, np.quantile(k[rosto > 0.9], 0.80))); r = 1 - np.exp(-r * 1.5 / max(1e-4, np.quantile(r[m > 0.5], 0.97))); rng = np.random.default_rng(5); sj = sum(_bor(rng.random((h, w)).astype(np.float32), s * px) * p for s, p in ((3, 1.0), (14, 3.5), (46, 11.0))); sj = (sj - sj.mean()) / sj.std()
    pele = k * (1 + 0.055 * sj) * (1 - 0.55 * _sm(0.62, 1.06, u)) * (1 - 0.30 * np.exp(-(((np.abs(xx - cx) - 43 * px) / (27 * px)) ** 2 + ((yy - cy + 30 * px) / (21 * px)) ** 2)))        # órbitas: só uma sombra no pano
    pele *= 0.03 + 0.97 * _sm(214 * px, 318 * px, yy + 26 * px * ((xx - cx) / (118 * px)) ** 2 * -1.0)                                                            # a sombra da borda do capuz na testa
    baixo = _sm(cy + 90 * px, cy + 180 * px, yy); fundura = np.clip((u - 1.0 - 0.32 * baixo) / (0.52 + 0.30 * baixo), 0, 1); fundura = fundura * fundura * (3 - 2 * fundura); capa = k * 0.44 * (0.05 + 0.95 * fundura) * (1 - 0.72 * _sm(0.52 * h, 0.98 * h, yy)) * (1 + 0.05 * sj); a = pele * rosto + capa * (1 - rosto)
    r = r * (1 - rosto) * (0.10 + 0.90 * _sm(1.18, 1.55, u)) * (1 - 0.35 * _sm(0.62 * h, h, yy)); cor = a[..., None] * np.array([0.95, 0.95, 0.93]) * 0.94 + r[..., None] * lin(VERM) * 1.9; cor = np.clip(srgb(np.clip(cor, 0, 1)), 0, 1)
    corte = Image.new("L", (w * 2, h * 2), 0); q = ImageDraw.Draw(corte)
    for pts in SOBRAS: q.polygon([(x * 2 * px, y * 2 * px) for x, y in pts], fill=255)
    m = m * (1 - np.asarray(corte.resize((w, h), Image.LANCZOS), np.float32) / 255)
    im = lambda a, modo: Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), modo).resize((lado, lado), Image.LANCZOS)
    return np.asarray(im(cor, "RGB"), np.float32) / 255, np.asarray(im(m, "L").filter(ImageFilter.GaussianBlur(lado / 900)), np.float32) / 255


def fundo(w, h, cx=0.5, cy=0.42, r=0.62):
    """Preto com um clarão de sangue atrás da figura, linhas de vídeo e cantos fechados."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u = np.hypot((xx / w - cx) * w / h, yy / h - cy) / r; g = np.exp(-(u * 1.35) ** 2)[..., None]; a = FUNDO * (1 - g) + (SANGUE * 1.25) * g
    rng = np.random.default_rng(13); a = a + (rng.normal(0, 0.012, (h, w)))[..., None]; return np.clip(a, 0, 1)


def camera(a, forca=1.0):
    """Assinatura de câmera: linhas finas, vinheta."""
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); p = max(3.0, h / 128); a = a * (1 - 0.10 * forca * (0.5 - 0.5 * np.cos(yy / p * 2 * np.pi)))[..., None]
    v = np.hypot((xx / w - 0.5) * 2, (yy / h - 0.5) * 2); return a * (1 - 0.42 * np.clip(v - 0.72, 0, 1) ** 1.4)[..., None]


def rec(im, x, y, r):
    """O ponto vermelho de REC, com um pouco de brilho em volta."""
    b = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(b).ellipse((x - r * 1.9, y - r * 1.9, x + r * 1.9, y + r * 1.9), fill=(255, 40, 48, 120)); b = b.filter(ImageFilter.GaussianBlur(r * 0.8)); im = im.convert("RGBA"); im.alpha_composite(b)
    q = Image.new("RGBA", (int(r * 8), int(r * 8)), (0, 0, 0, 0)); ImageDraw.Draw(q).ellipse((r * 0, r * 0, r * 8 - 1, r * 8 - 1), fill=(236, 44, 52, 255)); q = q.resize((int(r * 2), int(r * 2)), Image.LANCZOS); im.alpha_composite(q, (int(x - r), int(y - r))); return im.convert("RGB")


def junta(w, h, fig, x, y, lado, **k):
    """Põe a figura (quadrada, de lado `lado`) com o canto em (x, y) sobre o fundo."""
    a = fundo(w, h, **k); c, m = figura(lado); x0, y0, x1, y1 = max(0, x), max(0, y), min(w, x + lado), min(h, y + lado); q = m[y0 - y:y1 - y, x0 - x:x1 - x, None]
    a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - q) + c[y0 - y:y1 - y, x0 - x:x1 - x] * q; return a


def para(a): return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))


def grava(im, *cam): p = J(*cam); os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p, optimize=True); print(os.path.relpath(p, R), im.size)


def icone(n=1024): return rec(para(camera(junta(n, n, None, int(-0.165 * n), int(-0.075 * n), int(n * 1.32)))), int(n * 0.855), int(n * 0.145), n * 0.052)


def android():
    n = 432; c, m = figura(int(n * 0.86)); f = np.zeros((n, n, 4), np.float32); o = (n - c.shape[0]) // 2; s = slice(o, o + c.shape[0]); f[s, s, :3] = c; yy, xx = np.mgrid[0:n, 0:n]; borda = np.clip((216 - np.hypot(xx - 215.5, yy - 215.5)) / 6, 0, 1); f[s, s, 3] = m; f[..., 3] *= borda
    fg = Image.fromarray((np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA"); r = Image.new("RGBA", fg.size, (0, 0, 0, 0)); ImageDraw.Draw(r).ellipse((294, 110, 322, 138), fill=(236, 44, 52, 255)); fg.alpha_composite(r)
    grava(fg, "project", "assets", "ui", "icones", "adaptive_fg_432.png"); grava(para(camera(fundo(n, n), 0.6)), "project", "assets", "ui", "icones", "adaptive_bg_432.png")
    l = c @ np.array([0.3, 0.59, 0.11], np.float32); mono = np.zeros((n, n, 4), np.float32); mono[..., :3] = 1; mono[s, s, 3] = m * np.clip((l - 0.16) * 1.9, 0, 1); mono[..., 3] *= borda; grava(Image.fromarray((mono * 255 + 0.5).astype(np.uint8), "RGBA"), "project", "assets", "ui", "icones", "adaptive_mono_432.png")


def letra(nome, t):
    p = next(os.path.join(FO, f) for f in os.listdir(FO) if f.lower().startswith(nome.lower()) and f.endswith(".ttf")); return ImageFont.truetype(p, t)


def destaque(titulo, frase, nome):
    """Imagem de destaque da loja, 1024 × 500: o Lavador à direita, o nome à esquerda."""
    w, h = 2048, 1000; im = para(camera(junta(w, h, None, 1010, -10, 1100, cx=0.76, cy=0.45, r=0.75), 0.8)); im = rec(im, 118, 128, 20); q = ImageDraw.Draw(im); q.text((158, 101), "REC", font=letra("DejaVuSansMono", 52), fill=(236, 236, 232))
    q.text((112, 330), titulo, font=letra("SpecialElite", 236 if len(titulo) < 10 else 168), fill=(240, 238, 232)); q.text((120, 640), frase, font=letra("CourierPrime-Bold", 58), fill=(200, 196, 190)); im.resize((1024, 500), Image.LANCZOS).save(os.path.join(LOJA, nome)); print("build/loja/" + nome)


if __name__ == "__main__":
    if not os.path.isfile(os.path.join(BUILD, "lavador.npz")): sys.exit("falta build/icone/lavador.npz: ponha a linha \"icone\" na fila de render")
    i = icone()
    if sys.argv[1:] == ["prova"]:
        f = Image.new("RGB", (1500, 1024), (40, 40, 42)); f.paste(i, (0, 0)); y = 20
        for n in (432, 192, 96, 64, 48): f.paste(i.resize((n, n), Image.LANCZOS), (1046, y)); y += n + 24
        f.save(os.path.join(BUILD, "prova.png")); sys.exit(0)
    os.makedirs(LOJA, exist_ok=True); grava(i.resize((512, 512), Image.LANCZOS), "project", "icon.png"); grava(i.resize((192, 192), Image.LANCZOS), "project", "assets", "ui", "icones", "icon_192.png"); android()
    i.resize((512, 512), Image.LANCZOS).save(os.path.join(LOJA, "icone_512.png"))
    lema = next(l for l in csv.reader(open(J("project", "localization", "translations.csv"), encoding="utf-8")) if l[0] == "LEMA")              # a mesma frase do menu
    destaque("VIGIA 13", lema[1], "destaque_pt.png"); destaque("WATCHMAN 13", lema[2], "destaque_en.png")
    for p in sorted(glob.glob(J("docs", "prints", "loja", "*.png"))): Image.open(p).convert("RGB").resize((1920, 1080), Image.LANCZOS).save(os.path.join(LOJA, os.path.basename(p))); print("build/loja/" + os.path.basename(p))
