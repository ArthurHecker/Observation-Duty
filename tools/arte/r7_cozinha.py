#!/usr/bin/env python3
"""Texturas da cozinha (rodada 7), todas feitas aqui: a palha das peneiras, o vapor da panela, a farinha com o rastro e o saco. Saída: build/tex/r7_cozinha_*.png
    python3 tools/arte/r7_cozinha.py [nomes]"""
import math, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
SAI = Path(__file__).resolve().parents[2] / "build/tex"


def salva(a, nome):
    arq = SAI / f"r7_cozinha_{nome}.png"
    if arq.is_symlink(): raise SystemExit(f"{arq} é atalho de outra pasta: não se escreve por cima")
    im = a if isinstance(a, Image.Image) else Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)); im.save(arq, optimize=True); print(arq.name, im.size)


def nuvem(w, h, celas, semente, oitavas=4, ganho=0.5):
    """Ruído suave que emenda nas quatro bordas (0 a 1). celas = quantas manchas cabem na largura."""
    r = np.random.default_rng(semente); s = np.zeros((h, w), np.float32); f, tot = 1.0, 0.0
    for k in range(oitavas):
        n = max(2, int(celas * 2 ** k)); m = max(2, round(n * h / w)); g = r.random((m, n)).astype(np.float32); y, x = np.arange(h) * m / h, np.arange(w) * n / w; j, i = y.astype(int), x.astype(int); ty, tx = y - j, x - i; ty, tx = (ty * ty * (3 - 2 * ty))[:, None], tx * tx * (3 - 2 * tx)
        a = g[j % m][:, i % n] * (1 - tx) + g[j % m][:, (i + 1) % n] * tx; b = g[(j + 1) % m][:, i % n] * (1 - tx) + g[(j + 1) % m][:, (i + 1) % n] * tx; s += f * (a * (1 - ty) + b * ty); tot += f; f *= ganho
    s /= tot; return (s - s.min()) / (s.max() - s.min())


def borra(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
def degrau(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def palha():
    """Trançado da peneira: fitas de 2,5 cm, uma por cima e outra por baixo (a imagem tem 40 cm de lado)."""
    n, p = 512, 32; y, x = np.mgrid[0:n, 0:n]; i, j = x // p, y // p; u, v = (x % p) / p - 0.5, (y % p) / p - 0.5; deitada = (i + j) % 2 == 0
    l = np.where(deitada, 1 - 1.5 * v ** 2 - 1.3 * u ** 4 * 4, 1 - 1.5 * u ** 2 - 1.3 * v ** 4 * 4) * np.where(deitada, 1.0, 0.66); borda = np.where(deitada, np.abs(v), np.abs(u)) > 0.44; l = np.where(borda, 0.32, l) * (0.80 + 0.35 * nuvem(n, n, 40, 2, 2))
    salva(np.clip(l[..., None] * np.array([0.74, 0.63, 0.45]), 0, 1), "palha")


def vapor():
    """Seis quadros do vapor, que sobem uma volta inteira e emendam."""
    w, h = 256, 512; y, x = np.mgrid[0:h, 0:w]; v = 1 - (y + 0.5) / h; u = (x + 0.5) / w - 0.5; a, b = nuvem(w, h, 4, 11, 4, 0.55), nuvem(w, h, 3, 12, 3); meia = 0.10 + 0.30 * v ** 0.75; eixo = 0.05 * np.sin(5.2 * v + 0.6) * v
    for k in range(6):
        s = round(h * k / 6); n = 0.62 * np.roll(a, -s, 0) + 0.38 * np.roll(b, -s, 0); lado = np.abs(u - eixo - 0.10 * (np.roll(b, -s, 0) - 0.5) * v) / meia
        al = degrau(0.30, 0.66, n + 0.16 * (1 - lado)) * (1 - degrau(0.45, 1.0, lado)) * degrau(0.0, 0.07, v) * (1 - degrau(0.42, 0.98, v)) * 0.78; cor = 0.80 + 0.12 * n; salva(np.dstack([cor, cor, cor, al]), "vapor_%d" % k)


def mao(tam, lado):
    """Palma aberta vista de cima, dedos para cima (máscara 0 a 1). tam = altura em pontos; lado 1 = direita."""
    s = tam / 100 * 4; im = Image.new("L", (int(96 * s), int(108 * s)), 0); d = ImageDraw.Draw(im); cx = 48 * s
    def dedo(x0, y0, x1, y1, g): d.line([(cx + lado * x0 * s, y0 * s), (cx + lado * x1 * s, y1 * s)], fill=255, width=int(g * s)); [d.ellipse([cx + lado * a * s - g * s / 2, b * s - g * s / 2, cx + lado * a * s + g * s / 2, b * s + g * s / 2], fill=255) for a, b in ((x0, y0), (x1, y1))]
    d.ellipse([cx - 21 * s, 52 * s, cx + 21 * s, 101 * s], fill=255); d.ellipse([cx - 22 * s, 46 * s, cx + 22 * s, 72 * s], fill=255); dedo(-15, 52, -21, 21, 10.5); dedo(-5, 48, -7, 8, 11); dedo(6, 48, 8, 11, 11); dedo(16, 54, 24, 27, 9.5); dedo(-18, 82, -39, 58, 11.5)
    return im.resize((im.width // 4, im.height // 4), Image.LANCZOS)


FAR = (0.15, 2.97, 0.06, 1.46)                                                             # o retângulo do chão que a imagem cobre: x0, x1, y0, y1 (novas_cozinha.py usa o mesmo)
CAMINHO = [(3.05, 0.40), (2.55, 0.46), (2.05, 0.54), (1.60, 0.62), (1.20, 0.76), (0.80, 0.98), (0.42, 1.22), (0.10, 1.36)]


def farinha():
    """Farinha derramada, com o rastro de quem passou engatinhando até a porta: os joelhos arrastados e as palmas, uma de cada lado."""
    E = 730; x0, x1, y0, y1 = FAR; w, h = round((x1 - x0) * E), round((y1 - y0) * E); Y, X = np.mgrid[0:h, 0:w]; X = x0 + (X + 0.5) / E; Y = y1 - (Y + 0.5) / E; n, fino = nuvem(w, h, 7, 21, 5, 0.55), nuvem(w, h, 160, 22, 2)
    F = np.clip((0.86 - ((X - 1.92) / 0.86) ** 2 - ((Y - 0.52) / 0.40) ** 2 + (n - 0.5) * 1.35) * 4.2, 0, 1); rnd = random.Random(5); pin = Image.new("L", (w, h), 0); d = ImageDraw.Draw(pin)
    for _ in range(420): a, r = rnd.uniform(0, 6.283), 0.75 + abs(rnd.gauss(0, 0.32)); q = rnd.uniform(1.2, 5.5) * (1.3 - 0.45 * r); px, py = (1.92 + 0.86 * r * math.cos(a) - x0) * E, (y1 - 0.52 - 0.42 * r * math.sin(a)) * E; d.ellipse([px - q, py - q, px + q, py + q], fill=rnd.randint(110, 220))
    F = np.maximum(F, np.asarray(pin, np.float32) / 255 * 0.8)
    P = np.array(CAMINHO); t = np.linspace(0, len(P) - 1, 700); S = np.stack([np.convolve(np.pad(np.interp(t, range(len(P)), P[:, k]), 60, "edge"), np.ones(121) / 121, "valid") for k in (0, 1)], 1); T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; L = np.stack([-T[:, 1], T[:, 0]], 1); arco = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]); pt = lambda q: ((q[0] - x0) * E, (y1 - q[1]) * E)
    j = Image.new("L", (w, h), 0); d = ImageDraw.Draw(j)
    for s in (-1, 1):                                                                       # joelhos: faixa contínua, com os trancos de cada passo
        for i in range(0, 700, 2): passo = 0.5 + 0.5 * math.cos(2 * math.pi * (arco[i] / 0.46 + (s > 0) * 0.5)); r = (0.036 + 0.014 * passo) * E; q = pt(S[i] + L[i] * s * (0.105 + 0.008 * passo)); d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=int(150 + 105 * passo))
    J = borra(np.asarray(j, np.float32) / 255, 3); m = Image.new("L", (w, h), 0); k = 0; a = 0.10
    while a < arco[-1] - 0.05:                                                              # palmas: uma a cada 23 cm, trocando de lado
        i = int(np.searchsorted(arco, a)); s = -1 if k % 2 else 1; c = pt(S[i] + L[i] * s * 0.225); g = math.degrees(math.atan2(T[i][1], T[i][0])) - 90 + s * 9; z = mao(0.225 * E, -s).rotate(g, expand=True, resample=Image.BICUBIC); m.paste(255, (int(c[0] - z.width / 2), int(c[1] - z.height / 2)), z); a += 0.23; k += 1
    M_ = borra(np.asarray(m, np.float32) / 255, 1.2); R = np.maximum(J * 0.92, M_); beira = np.clip(borra(R, 9) * 1.7 - R * 1.6, 0, 1); longe = np.clip((1.45 - X) / 1.35, 0, 1); al = F * (1 - 0.90 * R) * (0.80 + 0.20 * fino); al = np.maximum(al, (1 - F) * np.maximum(M_ * (0.92 - 0.42 * longe), J * (0.62 - 0.42 * longe)) * (0.62 + 0.45 * fino) * (X < 1.62)); al = np.clip(al + beira * F * 0.35, 0, 1)
    cor = np.clip(0.80 + 0.10 * (n - 0.5) + 0.12 * beira * F, 0, 1); borda = np.clip(np.minimum.reduce([X - x0, x1 - X, Y - y0, y1 - Y]) / 0.03, 0, 1); salva(np.dstack([cor, cor * 0.985, cor * 0.95, al * borda]), "farinha")


def saco():
    """Pano do saco de farinha: algodão cru, uma faixa e a palavra carimbada."""
    w, h = 768, 512; n = nuvem(w, h, 8, 31, 5); l = 0.66 + 0.12 * (n - 0.5) + 0.03 * np.sin(np.arange(w) * 2.1)[None]; im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im); f = next((q for q in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf") if Path(q).is_file()), None); fo = ImageFont.truetype(f, 128) if f else ImageFont.load_default(); d.text((w / 2, h / 2), "FARINHA", font=fo, fill=255, anchor="mm"); [d.rectangle([40, q, w - 40, q + 16], fill=255) for q in (142, 354)]
    t = np.asarray(im, np.float32) / 255 * degrau(0.22, 0.42, nuvem(w, h, 30, 32, 3)); l = l * (1 - 0.74 * t); salva(np.dstack([l, l * 0.96, l * 0.88]), "saco")


if __name__ == "__main__":
    for nome in sys.argv[1:] or ("palha", "vapor", "farinha", "saco"): globals()[nome]()
