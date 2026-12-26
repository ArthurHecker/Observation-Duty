#!/usr/bin/env python3
"""Texturas do banheiro (rodada 7), todas feitas aqui: azulejo, faixa, ladrilho hidráulico, toalhas, tapete, cortina e a balança. Saída: build/tex/r7_banheiro_*.png
    python3 tools/arte/r7_banheiro.py [nomes]"""
import math, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
SAI = Path(__file__).resolve().parents[2] / "build/tex"


def salva(a, nome):
    arq = SAI / f"r7_banheiro_{nome}.png"
    if arq.is_symlink(): raise SystemExit(f"{arq} é atalho de outra pasta: não se escreve por cima")
    im = a if isinstance(a, Image.Image) else Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)); im.save(arq, optimize=True); print(arq.name, im.size, "média %.2f" % (np.asarray(im.convert("L"), np.float32).mean() / 255))


def nuvem(w, h, celas, semente, oitavas=4, ganho=0.5):
    """Ruído suave que emenda nas quatro bordas (0 a 1). celas = quantas manchas cabem na largura."""
    r = np.random.default_rng(semente); s = np.zeros((h, w), np.float32); f, tot = 1.0, 0.0
    for k in range(oitavas):
        n = max(2, int(celas * 2 ** k)); m = max(2, round(n * h / w)); g = r.random((m, n)).astype(np.float32); y, x = np.arange(h) * m / h, np.arange(w) * n / w; j, i = y.astype(int), x.astype(int); ty, tx = y - j, x - i; ty, tx = (ty * ty * (3 - 2 * ty))[:, None], tx * tx * (3 - 2 * tx)
        a = g[j % m][:, i % n] * (1 - tx) + g[j % m][:, (i + 1) % n] * tx; b = g[(j + 1) % m][:, i % n] * (1 - tx) + g[(j + 1) % m][:, (i + 1) % n] * tx; s += f * (a * (1 - ty) + b * ty); tot += f; f *= ganho
    s /= tot; return (s - s.min()) / (s.max() - s.min())


def borra(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255


def azulejo():
    """Azulejo branco de 15 cm, 16 × 16 peças (2,4 m). A linha de baixo da imagem é o chão: sujo embaixo, limpo no alto. Três ou quatro peças trocadas, uma lascada."""
    N, n = 2048, 16; p = N // n; r = np.random.default_rng(13); Y, X = np.mgrid[0:N, 0:N]; i, j = X // p, Y // p; u, v = X % p, Y % p; z = (N - 0.5 - Y) / N * 2.4
    tom = 0.735 + r.normal(0, 0.016, (n, n)); [tom.__setitem__(q, t) for q, t in (((12, 3), 0.665), ((9, 10), 0.79), ((13, 12), 0.675), ((7, 6), 0.80))]; a = tom[j, i].astype(np.float32)
    a += 0.030 * (nuvem(N, N, 40, 1, 3) - 0.5) + 0.020 * (0.5 - v / p)                                   # o esmalte não é liso, e a peça é um nada abaulada
    d = np.minimum(np.minimum(u, p - 1 - u), np.minimum(v, p - 1 - v)); a = np.where((d < 6) & (d >= 3), a + np.where((u < 8) | (v < 8), 0.05, -0.07), a)                                                # a quina: luz em cima, sombra embaixo
    suj = nuvem(N, N, 9, 5, 4); esc = nuvem(N, N, 60, 6, 2); pe = np.exp(-z / 0.26); a *= 1 - (0.30 * pe * (0.35 + 0.9 * suj)) - 0.09 * np.clip((suj - 0.55) * 4, 0, 1)
    rej = 0.40 - 0.13 * pe + 0.10 * (esc - 0.5) - 0.10 * suj; a = np.where(d < 3, rej, a)
    for tx, ty, cx, cy, q in ((4, 9, 1, 1, 20), (11, 11, 0, 0, 15)):                                    # a lasca no canto da peça: o barro aparece
        x0, y0 = tx * p + (p - 4 if cx else 3), ty * p + (p - 4 if cy else 3); D = np.abs(X - x0) * 0.9 + np.abs(Y - y0) + 7 * (esc - 0.5); a = np.where((D < q) & (d >= 3), 0.44, a)
    for x0, y0, x1, y1 in ((5 * p + 30, 11 * p + 4, 5 * p + 96, 12 * p - 4), (14 * p + 5, 13 * p + 84, 15 * p - 4, 13 * p + 40)):     # duas peças rachadas de fora a fora
        im = Image.new("L", (N, N)); rr = random.Random(x0); pts = [(x0 + (x1 - x0) * k / 6 + rr.uniform(-5, 5) * (0 < k < 6), y0 + (y1 - y0) * k / 6) for k in range(7)]; ImageDraw.Draw(im).line(pts, fill=255, width=2); a = a * (1 - 0.45 * np.asarray(im, np.float32) / 255)
    salva(a, "azulejo")


def faixa():
    """A faixa escura que fecha o azulejo em cima (7,5 cm; a metade de baixo da imagem), com losangos claros a cada 15 cm."""
    N = 512; im = Image.new("L", (N * 2, N * 2), 58); d = ImageDraw.Draw(im); m = N * 1.5; d.rectangle((0, N, N * 2, N * 1.045), fill=150); d.rectangle((0, N * 1.955, N * 2, N * 2), fill=150)
    for cx, a, b, c in ((N, 0.46, 0.33, 176), (N, 0.27, 0.19, 58), (0, 0.13, 0.13, 176), (2 * N, 0.13, 0.13, 176)): d.polygon([(cx - a * N, m), (cx, m - b * N), (cx + a * N, m), (cx, m + b * N)], fill=c)
    [d.line((x, N, x, 2 * N), fill=34, width=10) for x in (0, 2 * N - 1)]; a = np.asarray(im.resize((N, N), Image.LANCZOS), np.float32) / 255; salva(a + 0.05 * (nuvem(N, N, 6, 3) - 0.5), "faixa")


def piso():
    """Ladrilho hidráulico de 20 cm, dois tons; quatro peças formam a estrela de oito pontas (40 cm). A imagem cobre 1,6 m."""
    q = 1024; M = Image.new("L", (q, q), 152); d = ImageDraw.Draw(M); c = q / 2; pol = lambda cx, cy, r, g, n: [(cx + r * math.cos(math.radians(g + 360 * k / n)), cy + r * math.sin(math.radians(g + 360 * k / n))) for k in range(n)]
    estr = lambda cx, cy, R, r, n, g: [(cx + (R if k % 2 == 0 else r) * math.cos(math.radians(g + 180 * k / n)), cy + (R if k % 2 == 0 else r) * math.sin(math.radians(g + 180 * k / n))) for k in range(2 * n)]
    d.polygon(estr(c, c, 0.470 * q, 0.262 * q, 8, 0), fill=78); d.polygon(estr(c, c, 0.330 * q, 0.184 * q, 8, 0), fill=158); d.polygon(estr(c, c, 0.205 * q, 0.115 * q, 8, 0), fill=78); d.ellipse((c - 0.045 * q, c - 0.045 * q, c + 0.045 * q, c + 0.045 * q), fill=158)
    for x in (0, q):
        for y in (0, q): d.polygon(pol(x, y, 0.215 * q, 0, 4), fill=78); d.polygon(pol(x, y, 0.120 * q, 0, 4), fill=158); d.polygon(pol(x, y, 0.055 * q, 0, 4), fill=78)
    M = np.asarray(M.resize((512, 512), Image.LANCZOS), np.float32) / 255; a = np.tile(M, (4, 4)); N = 2048; p = 256; r = np.random.default_rng(7); Y, X = np.mgrid[0:N, 0:N]; i, j = X // p, Y // p; u, v = X % p, Y % p
    a *= (1 + r.normal(0, 0.035, (8, 8)))[j, i]; g = nuvem(N, N, 5, 2, 5); f = nuvem(N, N, 70, 4, 3); gasto = np.clip((g - 0.45) * 2.6, 0, 1); a = a * (1 - 0.30 * gasto) + 0.45 * 0.30 * gasto; a *= 0.90 + 0.20 * f                # onde mais se pisa, os dois tons se aproximam
    d_ = np.minimum(np.minimum(u, p - 1 - u), np.minimum(v, p - 1 - v)); a = np.where(d_ < 2, 0.20, np.where(d_ < 4, a * 0.88, a)); salva(a, "piso")


def _pano(w, h, tom, sem, fio=0.10):
    y, x = np.mgrid[0:h, 0:w]; return tom * (1 - fio * 0.5 + fio * nuvem(w, h, w // 6, sem, 1)) * (1 + 0.03 * np.sin(x * math.pi / 2) + 0.03 * np.sin(y * math.pi / 2))


def toalhas():
    """Três toalhas que não se confundem: branca de duas barras, escura lisa de barra clara, xadrez. O alto da imagem é a barra de baixo do pano."""
    W, H = 384, 768; a = _pano(W, H, 0.86, 1); [a.__setitem__(slice(y0, y1), a[y0:y1] * 0.30) for y0, y1 in ((70, 118), (140, 158), (H - 96, H - 60))]; salva(a, "toalha_a")
    b = _pano(W, H, 0.30, 2); [b.__setitem__(slice(y0, y1), b[y0:y1] * 2.5) for y0, y1 in ((60, 84), (100, 108))]; salva(b, "toalha_b")
    y, x = np.mgrid[0:H, 0:W]; c = _pano(W, H, 1.0, 3); q = ((x // 48) % 2).astype(int) + ((y // 48) % 2).astype(int); c *= np.array([0.80, 0.52, 0.28])[q]; salva(c, "toalha_c")


def tapete():
    """Tapetinho de algodão: miolo escuro, barra clara, listras nas pontas."""
    W, H = 900, 560; a = _pano(W, H, 0.34, 5, 0.22); y, x = np.mgrid[0:H, 0:W]; b = np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y)); a = np.where(b < 54, _pano(W, H, 0.74, 6, 0.2), a); a = np.where((b >= 54) & (b < 66), 0.20, a); a = np.where((b >= 96) & (b < 108), 0.66, a)
    im = Image.new("L", (W, H)); d = ImageDraw.Draw(im); cx, cy = W / 2, H / 2; [d.polygon([(cx - k * 1.7, cy), (cx, cy - k), (cx + k * 1.7, cy), (cx, cy + k)], fill=f) for k, f in ((150, 255), (118, 0), (82, 255), (40, 0))]; m = np.asarray(im, np.float32) / 255; a = a * (1 - m) + _pano(W, H, 0.70, 7, 0.2) * m
    g = nuvem(W, H, 6, 8); salva(a * (0.84 + 0.26 * g), "tapete")


def cortina():
    """Cortina do banheiro: pano claro, liso no meio (é onde se vê a sombra de quem está atrás), com três barras escuras embaixo e uma no alto."""
    W, H = 1024, 1024; a = _pano(W, H, 0.80, 9, 0.06); z = (H - 1 - np.arange(H)) / H                    # z = 0 na barra de baixo
    for z0, z1, k in ((0.045, 0.100, 0.26), (0.120, 0.138, 0.30), (0.158, 0.176, 0.30), (0.930, 0.950, 0.35)): q = (z >= z0) & (z < z1); a[q] *= k
    a *= 1 - 0.16 * np.exp(-z / 0.10)[:, None] * nuvem(W, H, 14, 10) ; salva(a, "cortina")


def balanca():
    """A balança vista de cima: borracha preta estriada, mostrador em meia-lua com o ponteiro no zero. O alto da imagem é a frente."""
    s = 2; W, H = 540 * s, 600 * s; im = Image.new("L", (W, H), 44); d = ImageDraw.Draw(im); [d.line((x, 0, x, H), fill=78, width=7 * s) for x in range(18 * s, W, 26 * s)]
    d.rectangle((0, 0, W, 232 * s), fill=196); d.line((0, 232 * s, W, 232 * s), fill=30, width=8 * s); cx, cy, R = W / 2, 212 * s, 178 * s; d.pieslice((cx - R - 14 * s, cy - R - 14 * s, cx + R + 14 * s, cy + R + 14 * s), 180, 360, fill=26); d.pieslice((cx - R, cy - R, cx + R, cy + R), 180, 360, fill=236)
    for k in range(25): t = math.radians(180 + 7.5 * k); g = k % 4 == 0; d.line((cx + math.cos(t) * R * (0.66 if g else 0.80), cy + math.sin(t) * R * (0.66 if g else 0.80), cx + math.cos(t) * R * 0.95, cy + math.sin(t) * R * 0.95), fill=20, width=(9 if g else 4) * s)
    d.line((cx, cy, cx, cy - R * 0.86), fill=40, width=9 * s); d.pieslice((cx - 40 * s, cy - 40 * s, cx + 40 * s, cy + 40 * s), 180, 360, fill=40); a = np.asarray(im.resize((540, 600), Image.LANCZOS), np.float32) / 255; salva(a * (0.90 + 0.14 * nuvem(540, 600, 7, 11)), "balanca")


def cobra():
    """Couro de jararaca aberto: u ao longo do corpo (0,52 m), v em volta (0 e 1 = barriga, 0,5 = espinha). Malhas em V invertido, de beira clara, nos dois lados."""
    w, h = 1536, 512; x = (np.arange(w) + 0.5)[None, :] / w * 6; y = np.abs((np.arange(h) + 0.5)[:, None] / h - 0.5) * 2; n = nuvem(w, h, 14, 5); f = (x + np.where((np.arange(h)[:, None] < h // 2), 0.0, 0.5)) % 1.0 - 0.5
    larg = 0.12 + 0.33 * np.clip((y - 0.06) / 0.62, 0, 1) ** 0.9; d = larg - np.abs(f) + 0.05 * (n - 0.5); den = np.clip(d / 0.03 + 0.5, 0, 1) * np.clip((0.70 - y) / 0.03 + 0.5, 0, 1); beira = np.clip((d + 0.055) / 0.03 + 0.5, 0, 1) * np.clip((0.76 - y) / 0.03 + 0.5, 0, 1)
    c = 0.36 + 0.16 * (n - 0.5); c = c * (1 - beira) + 0.62 * beira; c = c * (1 - den) + (0.055 + 0.10 * np.clip(0.20 - np.abs(d - 0.20), 0, 1)) * den; ba = np.clip((y - 0.80) / 0.06, 0, 1); c = c * (1 - ba) + (0.58 - 0.16 * (nuvem(w, h, 60, 9, 2) > 0.62)) * ba
    u, v = x * 9.0, (np.arange(h)[:, None] / h) * 30; a, b = (u + v) % 1.0, (u - v) % 1.0; e = np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b)); c = c * (0.62 + 0.38 * np.clip(e / 0.16, 0, 1)); salva(c, "cobra")


TUDO = dict(azulejo=azulejo, faixa=faixa, piso=piso, toalhas=toalhas, tapete=tapete, cortina=cortina, balanca=balanca, cobra=cobra)
if __name__ == "__main__":
    for k in sys.argv[1:] or TUDO: TUDO[k]()
