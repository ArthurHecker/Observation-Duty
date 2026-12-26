#!/usr/bin/env python3
"""Imagens da frente da casa (CAM 1, rodada 7): o peixe de perfil, a folha de jornal (só linhas e fotos, nada legível) e a lua cheia.
Saída: build/tex/r7_frente_*.png.
    python3 tools/arte/r7_frente.py [peixe jornal lua]"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SAI = os.path.join(RAIZ, "build", "tex")


def salva(im, nome):
    p = os.path.join(SAI, "r7_frente_%s.png" % nome)
    if os.path.islink(p): raise SystemExit("é atalho para o projeto: " + p)
    im.save(p, optimize=False, compress_level=6); print(p, im.size, im.mode)


def passo(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def ruido(h, w, celula, sem=1, oit=5):
    """Ruído macio de 0 a 1, em oitavas."""
    rng = np.random.default_rng(sem); r = np.zeros((h, w), np.float32); s = 0
    for k in range(oit):
        c = max(2, celula / 2 ** k); g = rng.random((int(h / c) + 3, int(w / c) + 3), np.float32); im = Image.fromarray((g * 255).astype(np.uint8)).resize((int(g.shape[1] * c), int(g.shape[0] * c)), Image.BICUBIC); a = np.asarray(im, np.float32)[:h, :w] / 255; p = 0.55 ** k; r += a * p; s += p
    r /= s; return (r - r.min()) / (r.max() - r.min())


# ── o peixe: o comprimento é a largura da imagem; o contorno do corpo é o mesmo de _alt_peixe em novas_frente.py ──
def alt_peixe(u): s = min(1.0, max(0.0, u / 0.84)); return 0.386 * s ** 0.55 * (1 - s) ** 0.62 + 0.026 * s


def peixe():
    W, H, E = 1024, 640, 2; w, h = W * E, H * E; cy = h / 2; X = lambda u: u * w; Y = lambda y: cy - y * w
    corpo = [(X(k / 200 * 0.84), Y(alt_peixe(k / 200 * 0.84))) for k in range(201)] + [(X(k / 200 * 0.84), Y(-alt_peixe(k / 200 * 0.84))) for k in range(200, -1, -1)]
    dorsal = [(0.27, 0.13), (0.33, 0.235), (0.40, 0.225), (0.52, 0.190), (0.64, 0.135), (0.665, 0.085), (0.62, 0.07), (0.30, 0.10)]; anal = [(0.56, -0.10), (0.60, -0.185), (0.655, -0.150), (0.72, -0.085), (0.72, -0.055)]; pelv = [(0.33, -0.13), (0.37, -0.225), (0.425, -0.205), (0.44, -0.13)]; cauda = [(0.815, 0.030), (0.90, 0.090), (1.0, 0.175), (0.965, 0.06), (0.945, 0.0), (0.965, -0.06), (1.0, -0.175), (0.90, -0.090), (0.815, -0.030)]
    ma = Image.new("L", (w, h), 0); d = ImageDraw.Draw(ma); fi = Image.new("L", (w, h), 0); df = ImageDraw.Draw(fi)
    for f in (dorsal, anal, pelv, cauda): q = [(X(a), Y(b)) for a, b in f]; d.polygon(q, fill=255); df.polygon(q, fill=255)
    mc = Image.new("L", (w, h), 0); ImageDraw.Draw(mc).polygon(corpo, fill=255); d.polygon(corpo, fill=255)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u = xx / w; v = (cy - yy) / w; al = np.array([alt_peixe(k / w) for k in range(w)], np.float32); r = v / np.maximum(al, 0.01)[None, :]
    c = 0.80 - 0.50 * passo(0.10, 0.95, r) + 0.12 * passo(-0.2, -0.9, r); c *= 0.90 + 0.20 * ruido(h, w, 160, 3)
    # as escamas: arcos em fileiras desencontradas
    p = 0.030; li = np.floor(v / (p * 0.55)); du = (u / p + 0.5 * (li % 2)) % 1.0 - 0.5; dv = (v / (p * 0.55)) % 1.0; arco = np.abs(np.hypot((du + 0.25) * 1.0, (dv - 0.5) * 1.05) - 0.62); esc = 1 - 0.42 * (1 - passo(0.03, 0.13, arco)); c = np.where((u > 0.245) & (u < 0.80), c * esc, c)
    lat = np.exp(-((v - 0.015 - 0.03 * np.sin(u * 3)) / 0.004) ** 2) * ((u > 0.25) & (u < 0.82)); c *= 1 - 0.45 * lat                                  # a linha do meio
    ray = 0.5 + 0.5 * np.sin((np.arctan2(v, u - 0.70) * 60) if False else np.arctan2(v, np.maximum(u - 0.72, 0.01)) * 46); fin = 0.24 + 0.22 * ray; fd = 0.24 + 0.22 * (0.5 + 0.5 * np.sin((u + 0.35 * np.abs(v)) * 330)); fin = np.where(u > 0.80, fin, fd)
    F = np.asarray(fi, np.float32) / 255; B = np.asarray(mc, np.float32) / 255; t = np.where(B > 0.5, c, np.where(F > 0.5, fin, 0.45))
    # cabeça: a tampa da guelra, a boca, o olho, a nadadeira do lado
    g = np.hypot((u - 0.125) / 0.105, v / 0.150); t *= 1 - 0.62 * np.exp(-((g - 1.0) / 0.045) ** 2) * (u > 0.13) * B; t *= 1 + 0.25 * np.exp(-((g - 0.86) / 0.07) ** 2) * (u > 0.13) * B
    bo = np.exp(-((v + 0.012 + 0.25 * np.maximum(u, 0)) / 0.0055) ** 2) * (u < 0.062); t *= 1 - 0.80 * bo; e = np.hypot(u - 0.102, v - 0.040); t = np.where(e < 0.036, 0.16, t); t = np.where(e < 0.030, 0.96, t); t = np.where(e < 0.016, 0.02, t); t = np.where(np.hypot(u - 0.097, v - 0.047) < 0.005, 1.0, t)
    pa = ((u - 0.315) / 0.085) ** 2 + ((v + 0.028 + 0.35 * (u - 0.24)) / 0.030) ** 2; t = np.where((pa < 1) & (B > 0.5), 0.34 + 0.24 * (0.5 + 0.5 * np.sin(np.arctan2(v + 0.02, u - 0.20) * 70)), t); t *= 1 - 0.5 * np.exp(-((pa - 1.0) / 0.16) ** 2) * B
    L = np.clip(t, 0.02, 1); im = np.dstack([L * 255, L * 253, L * 248, np.asarray(ma, np.float32)]).clip(0, 255).astype(np.uint8); salva(Image.fromarray(im, "RGBA").resize((W, H), Image.LANCZOS), "peixe")


def jornal():
    """Três páginas lado a lado: colunas de traços miúdos, títulos em traços grossos, fotos cinzentas. Nenhuma letra."""
    W, H = 1536, 640; rnd = random.Random(12); im = Image.new("L", (W, H), 196); d = ImageDraw.Draw(im)

    def linha(x0, x1, y, alt, tom, pal):
        x = x0
        while x < x1 - pal * 0.4: c = min(x1 - x, rnd.uniform(0.5, 1.6) * pal); d.rectangle([x, y, x + c, y + alt], fill=tom + rnd.randrange(-12, 13)); x += c + pal * 0.28
    for pg in range(3):
        X0 = pg * 512 + 16; X1 = X0 + 480; linha(X0, X1, 22, 30, 46, 74); d.rectangle([X0, 66, X1, 68], fill=70); linha(X0, X0 + 330, 80, 20, 52, 52); linha(X0, X0 + 300, 108, 20, 52, 52); n = 4; cw = 480 / n; fx, fy = ((1, 150), (2, 330), (0, 210))[pg]
        for c in range(n):
            a = X0 + c * cw + 5; b = X0 + (c + 1) * cw - 5; y = 146
            while y < H - 22:
                if fx <= c <= fx + 1 and fy - 8 < y < fy + 172: y = fy + 176; continue
                if rnd.random() < 0.045: y += 10; linha(a, b, y, 9, 60, 26); y += 20
                linha(a, b if rnd.random() > 0.14 else a + (b - a) * 0.55, y, 4, 104, 13); y += 9
            if c: d.line([(a - 5, 146), (a - 5, H - 20)], fill=150)
        a = X0 + fx * cw + 5; r = ruido(164, int(2 * cw - 10), 60, 20 + pg); f = Image.fromarray((40 + 120 * r).astype(np.uint8)); im.paste(f, (int(a), fy)); d.ellipse([a + 60, fy + 26, a + 126, fy + 104], fill=150); d.rectangle([a + 30, fy + 108, a + 156, fy + 163], fill=62)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(0.6)), np.float32) * (0.90 + 0.14 * ruido(H, W, 220, 5)); a = np.clip(a, 0, 255); salva(Image.fromarray(np.dstack([a, a * 0.975, a * 0.90]).astype(np.uint8), "RGB"), "jornal")


def lua():
    n = 1024; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); x = (xx - n / 2 + 0.5) / (n * 0.485); y = -(yy - n / 2 + 0.5) / (n * 0.485); r = np.hypot(x, y); a1, a2, a3 = ruido(n, n, 220, 1), ruido(n, n, 90, 2), ruido(n, n, 26, 3); X, Y = x + 0.16 * (a1 - 0.5) + 0.07 * (a2 - 0.5), y + 0.16 * (a2 - 0.5) + 0.07 * (a1 - 0.5); mar = np.zeros_like(x)
    for cx, cy, rx, ry, k in ((-0.30, 0.48, 0.31, 0.27, 1.0), (0.21, 0.42, 0.18, 0.17, 1.0), (0.37, 0.13, 0.24, 0.18, 1.0), (0.72, 0.29, 0.10, 0.12, 1.0), (0.63, -0.08, 0.13, 0.19, 0.9), (0.44, -0.26, 0.10, 0.10, 0.8), (-0.64, 0.14, 0.23, 0.44, 0.9), (-0.55, -0.40, 0.12, 0.12, 0.9), (-0.20, -0.32, 0.24, 0.17, 0.8), (-0.02, 0.80, 0.52, 0.055, 0.7), (-0.38, 0.02, 0.24, 0.16, 0.7)): mar = np.maximum(mar, k * (1 - passo(0.72, 1.12, np.hypot((X - cx) / rx, (Y - cy) / ry))))
    c = 0.90 - 0.47 * mar * (0.85 + 0.3 * a2) + 0.16 * (a3 - 0.5) + 0.10 * (a2 - 0.5); rnd = random.Random(7)
    for k in range(240):
        q = rnd.uniform(0, 6.2832); s = math.sqrt(rnd.random()) * 0.96; cx, cy = s * math.cos(q), s * math.sin(q); R = rnd.choice((0.006, 0.009, 0.013, 0.020, 0.030)) * (1.0 if cy < 0.1 else 0.7); e = np.hypot(x - cx, y - cy) / R; c += 0.13 * np.exp(-((e - 1) / 0.28) ** 2) - 0.10 * (e < 0.85)
    for cx, cy, f, L in ((-0.12, -0.70, 1.0, 0.85), (-0.34, 0.16, 0.7, 0.26), (-0.62, 0.15, 0.6, 0.18)):                               # as crateras de raios claros
        e = np.hypot(x - cx, y - cy); an = np.arctan2(y - cy, x - cx); ra = (0.5 + 0.5 * np.sin(an * 11 + 3 * np.sin(an * 3 + cx * 9))) ** 3; c += f * 0.26 * np.exp(-e / (L * 0.42)) * ra + f * 0.22 * np.exp(-(e / 0.045) ** 2)
    c *= 1 - 0.20 * np.clip(r, 0, 1) ** 5; al = np.clip((1.0 - r) * n * 0.485 + 0.5, 0, 1); c = np.clip(c, 0.05, 1); salva(Image.fromarray(np.dstack([c * 255, c * 250, c * 236, al * 255]).astype(np.uint8), "RGBA"), "lua")


if __name__ == "__main__":
    for q in sys.argv[1:] or ["peixe", "jornal", "lua"]: globals()[q]()
