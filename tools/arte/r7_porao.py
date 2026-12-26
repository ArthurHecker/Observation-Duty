"""Imagens do porão na rodada 7: os desenhos do Davi, as fotos de costas, o céu dentro do poço, a imagem do monitor e o pano do saco de sal.
    python3 tools/arte/r7_porao.py"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); T = os.path.join(R, "build", "tex")


def salva(im, nome):
    p = os.path.join(T, nome)
    t = p[:-4] + ".novo.png"; im.save(t); os.replace(t, p); print(nome, im.size)


def nuvem(w, h, esc, oit=5, semente=1, per=0.55):
    """Ruído suave de 0 a 1 (várias grades de números ao acaso, ampliadas e somadas)."""
    g = np.random.default_rng(semente); s = np.zeros((h, w)); a, tot = 1.0, 0.0
    for o in range(oit):
        n = max(2, int(esc * 2 ** o)); m = Image.fromarray((g.random((max(2, round(n * h / w)) + 1, n + 1)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC); s += np.asarray(m, float) / 255 * a; tot += a; a *= per
    s /= tot; return (s - s.min()) / (s.max() - s.min())


# ── desenhos do Davi: giz de cera grosso, para se ler de longe ─────
W, H = 900, 660
PRETO, AZUL, VERM, MARR, VERDE, CINZA = (28, 26, 30), (40, 62, 140), (150, 34, 30), (104, 66, 36), (52, 104, 50), (92, 92, 98)


class Folha:
    def __init__(s, semente):
        s.r = random.Random(semente); b = np.array([226, 219, 200], float) + (nuvem(W, H, 5, 4, semente)[..., None] - 0.5) * 26; yy, xx = np.mgrid[0:H, 0:W]; e = np.minimum.reduce([xx, W - xx, yy, H - yy]) / 60.0; b *= (0.86 + 0.14 * np.clip(e, 0, 1))[..., None]; s.a = b; g = np.random.default_rng(semente); s.grao = np.asarray(Image.fromarray((g.random((H, W)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), float); s.grao = (s.grao - s.grao.min()) / (s.grao.max() - s.grao.min())

    def risco(s, pts, cor, larg=17, voltas=2, treme=5.0):
        m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
        for _ in range(voltas):
            q = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 26)); q += [(x0 + (x1 - x0) * k / n + s.r.uniform(-treme, treme), y0 + (y1 - y0) * k / n + s.r.uniform(-treme, treme)) for k in range(n + (1 if (x1, y1) == tuple(pts[-1]) else 0))]
            d.line(q, fill=255, width=int(larg * s.r.uniform(0.75, 1.0)), joint="curve"); [d.ellipse((x - larg * 0.38, y - larg * 0.38, x + larg * 0.38, y + larg * 0.38), fill=255) for x, y in q]
        k = np.asarray(m.filter(ImageFilter.GaussianBlur(1.1)), float) / 255 * np.clip(1.32 - 0.75 * s.grao, 0.35, 1); s.a = s.a * (1 - k[..., None]) + np.array(cor, float) * k[..., None]

    def bolinha(s, x, y, r, cor, larg=15, ry=None, voltas=2): ry = ry or r; s.risco([(x + r * math.cos(a), y + ry * math.sin(a)) for a in np.linspace(0, 6.4, 22)], cor, larg, voltas, 3.0)

    def borra(s, x, y, rx, ry, cor, larg=20, passo=13):
        """Rabisco de vai e vem que enche uma oval."""
        q = []; k = 0
        for yy in np.arange(-ry + 6, ry - 4, passo): w = rx * math.sqrt(max(0.0, 1 - (yy / ry) ** 2)) * 0.97; q += [(x - w, y + yy), (x + w, y + yy + 5)] if k % 2 == 0 else [(x + w, y + yy), (x - w, y + yy + 5)]; k += 1
        s.risco(q, cor, larg, 2, 4.0)

    def disco(s, x, y, r, cor):
        yy, xx = np.mgrid[0:H, 0:W]; k = np.clip((r - np.hypot(xx - x, yy - y)) / 2.0, 0, 1)[..., None]; s.a = s.a * (1 - k) + np.array(cor, float) * k

    def boneco(s, x, chao, alt, cor, cab=0.13, larg=14, bracos=None):
        r = alt * cab; y = chao - alt; s.bolinha(x, y + r, r, cor, larg); q = y + 2 * r + (alt - 2 * r) * 0.55; s.risco([(x, y + 2 * r), (x, q)], cor, larg); s.risco([(x - alt * 0.13, chao), (x, q), (x + alt * 0.13, chao)], cor, larg)
        for b in bracos or ([(x, y + 2 * r + alt * 0.08), (x - alt * 0.17, q)], [(x, y + 2 * r + alt * 0.08), (x + alt * 0.17, q)]): s.risco(b, cor, larg)
        return y + r

    def poco(s, x, y, rx, ry, fundo, larg=18):
        """Um poço de pedra: a boca preta, o tijolo riscado."""
        s.risco([(x - rx, y), (x - rx * 0.94, fundo), (x, fundo + ry * 0.6), (x + rx * 0.94, fundo), (x + rx, y)], CINZA, larg)
        n = 3
        for k in range(1, n): yy = y + (fundo - y) * k / n + ry * 0.55; s.risco([(x - rx * 0.96, yy - ry * 0.5), (x, yy + ry * 0.10), (x + rx * 0.96, yy - ry * 0.5)], CINZA, larg * 0.6, 1)
        for k in range(-2, 3): s.risco([(x + rx * k * 0.38, y + ry * 1.05), (x + rx * k * 0.36, fundo + ry * 0.25)], CINZA, larg * 0.55, 1)
        s.borra(x, y, rx, ry, PRETO, 22); s.bolinha(x, y, rx, PRETO, larg, ry)

    def pronto(s, nome): salva(Image.fromarray(np.clip(s.a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)), nome)


f = Folha(11); f.poco(450, 265, 300, 118, 585, 22)                                      # dois olhos no escuro do poço
for x in (355, 545): f.disco(x, 262, 50, (236, 232, 220)); f.disco(x + 4, 268, 21, PRETO)
f.pronto("r7_porao_desenho_0.png")
f = Folha(12); f.risco([(300, 40 + 150), (300, 262), (600, 262), (600, 190)], PRETO, 18); f.risco([(270, 196), (450, 50), (630, 196), (270, 196)], VERM, 20); f.risco([(415, 262), (415, 205), (480, 205), (480, 262)], MARR, 14); f.risco([(30, 272), (870, 272)], VERDE, 24, 3)      # a casa em cima, e alguém no fundo do poço
f.risco([(345, 280), (345, 625)], CINZA, 20); f.risco([(555, 280), (555, 625)], CINZA, 20); f.borra(450, 598, 100, 34, AZUL, 22); f.boneco(450, 600, 230, PRETO, 0.15, 16, ([(450, 440), (378, 300)], [(450, 440), (522, 300)])); f.pronto("r7_porao_desenho_1.png")
f = Folha(13); f.poco(660, 330, 185, 70, 590, 19)                                       # os braços que saem do poço até o menino
for dy, k in ((0, 0), (72, 1)):
    f.risco([(610 + 60 * k, 318), (560, 170 + dy), (430, 120 + dy * 1.3), (300, 230 + dy)], PRETO, 24, 3); [f.risco([(300, 230 + dy), (300 - 62 * math.cos(a), 230 + dy + 62 * math.sin(a))], PRETO, 12) for a in (-0.7, -0.15, 0.45, 1.0)]
y = f.boneco(140, 610, 250, AZUL, 0.16, 17); [f.disco(140 + d, y - 4, 7, AZUL) for d in (-15, 15)]; f.pronto("r7_porao_desenho_2.png")
f = Folha(14); f.poco(210, 430, 160, 60, 610, 18); y = f.boneco(620, 632, 590, PRETO, 0.085, 22, ([(620, 160), (560, 330), (500, 520)], [(620, 160), (690, 340), (735, 560)]))      # a vó comprida, o menino e o poço
for d in (-58, -44, -30, 30, 44, 58): f.risco([(620 + d * 0.7, y - 42), (620 + d, y + 40), (620 + d * 1.1, y + 170)], PRETO, 9, 1)
f.boneco(440, 632, 190, AZUL, 0.17, 15, ([(440, 530), (400, 570)], [(440, 530), (500, 520)])); f.pronto("r7_porao_desenho_3.png")


# ── fotos de costas: cada uma com o seu corte, a sua luz e a sua idade ──
def foto(k, arq, vira, corte, luz, contraste, semente, borra=0.0):
    a = Image.open(os.path.join(T, arq)).convert("L"); w, h = a.size; v = arq.startswith("vigia"); a = a.crop((int(w * 0.075), int(h * 0.055), int(w * 0.925), int(h * (0.83 if v else 0.81)))); w, h = a.size; x0, y0, z = corte; lw, lh = w / z, h / z; x, y = (w - lw) * x0, (h - lh) * y0; a = a.crop((int(x), int(y), int(x + lw), int(y + lh))).resize((338, 418), Image.LANCZOS)
    if vira: a = ImageOps.mirror(a)
    g = np.random.default_rng(semente); b = np.asarray(a, float) / 255; b = (b - b.mean()) * contraste + b.mean(); b = np.clip(b, 0, 1) ** luz; yy, xx = np.mgrid[0:418, 0:338]; b *= 1 - 0.45 * np.clip(np.hypot((xx - 169) / 200, (yy - 209) / 250) - 0.55, 0, 1); b = b * (0.90 + 0.16 * nuvem(338, 418, 3, 4, semente)) + g.normal(0, 0.022, b.shape); a = Image.fromarray((np.clip(b, 0, 1) * 255).astype(np.uint8))
    if borra: a = a.filter(ImageFilter.GaussianBlur(borra))
    t = random.Random(semente); q = np.full((527, 398), t.uniform(196, 222)) + (nuvem(398, 527, 4, 4, semente + 50) - 0.5) * 22; q = Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)); q.paste(a, (30, 28)); d = ImageDraw.Draw(q)
    if k % 3: x = t.uniform(90, 140); p = [(x + 9 * i, 487 + 7 * math.sin(i * 1.9 + k) * (0.6 + 0.4 * math.sin(i * 0.7))) for i in range(t.randint(12, 20))]; d.line(p, fill=60, width=4)      # uma linha de letra miúda, que não se lê
    salva(q, "r7_porao_foto_%d.png" % k)


for k, c in enumerate((("vigia_1.png", 1, (0.5, 0.1, 1.35), 1.0, 1.0), ("vigia_2.png", 1, (0.5, 0.1, 1.2), 0.85, 1.1), ("vigia_0.png", 1, (0.6, 0.0, 1.3), 0.62, 1.2), ("vigia_3.png", 1, (0.75, 0.6, 1.7), 0.9, 1.1), ("r7_guarita_foto_1.png", 0, (0.35, 0.2, 1.5), 1.25, 1.1),
                       ("vigia_2.png", 0, (0.5, 0.0, 1.9), 1.1, 1.0), ("vigia_1.png", 0, (0.5, 0.0, 1.8), 1.35, 1.1), ("r7_guarita_foto_3.png", 1, (0.5, 0.3, 1.1), 1.5, 1.2), ("vigia_0.png", 0, (0.6, 0.1, 1.7), 0.7, 1.3), ("vigia_3.png", 0, (0.72, 0.5, 1.35), 0.75, 1.0), ("vigia_2.png", 1, (0.4, 0.5, 1.05), 1.3, 1.1), ("vigia_1.png", 1, (0.4, 0.4, 1.05), 0.8, 1.2))): foto(k, *c, semente=70 + k, borra=(0, 0, 0.8, 0, 1.2, 0)[k % 6])

# ── o céu de dia que o poço reflete ────────────────────────────────
N = 768; yy, xx = np.mgrid[0:N, 0:N].astype(float); r = np.hypot(xx - N / 2, yy - N / 2) / (N / 2); a = np.arctan2(yy - N / 2, xx - N / 2); on = 5.0 * np.sin(r * 46 + 0.6 * np.sin(a * 3)) * np.clip(r * 1.4 - 0.3, 0, 1); sx = np.clip(xx + on * np.cos(a), 0, N - 1).astype(int); sy = np.clip(yy + on * np.sin(a), 0, N - 1).astype(int)
n = 0.62 * nuvem(N, N, 2.6, 7, 21, 0.56) + 0.38 * nuvem(N, N, 5, 6, 22, 0.55); s = lambda v, p, q: (lambda t: t * t * (3 - 2 * t))(np.clip((v - p) / (q - p), 0, 1)); c = s(n, 0.43, 0.57); som = s(np.roll(np.roll(n, 16, 0), 10, 1) - n, -0.05, 0.09); ceu = np.stack([0.20 + 0.10 * yy / N, 0.36 + 0.10 * yy / N, 0.62 + 0.06 * yy / N], -1); br = np.stack([1.0 - 0.30 * som, 1.0 - 0.27 * som, 1.0 - 0.22 * som], -1); im = ceu * (1 - c[..., None]) + br * c[..., None]
sol = np.exp(-(np.hypot(xx - 250, yy - 250) / 34) ** 4) + 0.55 * np.exp(-(np.hypot(xx - 250, yy - 250) / 95) ** 1.4); im = np.clip(im + sol[..., None], 0, 1)[sy, sx]; p = Image.fromarray((im * 255).astype(np.uint8)); d = ImageDraw.Draw(p)
for x, y, e in ((505, 275, 54), (600, 355, 42), (430, 405, 36)): d.line([(x - e, y - e * 0.45), (x - e * 0.45, y - e * 0.55), (x, y), (x + e * 0.45, y - e * 0.55), (x + e, y - e * 0.45)], fill=(26, 30, 40), width=11, joint="curve")      # três pássaros
im = (np.asarray(p, float) / 255) ** 1.9; im = im * (1 - 0.88 * s(r, 0.88, 0.99))[..., None]; salva(Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)), "r7_porao_ceu.png")

# ── o monitor da guarita: a câmera deste porão, com chuvisco ───────
q = os.path.join(R, "build", "placas", "porao", "n3.npz")
z = np.load(q); b = np.nan_to_num(z["alb"].astype(float) * (z["amb"].astype(float) + z["lamp"] + z["out"] + 0.6 * z["ir"].astype(float))); b = np.clip(b / np.percentile(b, 99.0), 0, 1) ** (1 / 2.2); b = np.asarray(Image.fromarray((b[205:565, 520:1000] * 255).astype(np.uint8)).resize((640, 480), Image.LANCZOS), float) / 255; g = np.random.default_rng(3)
b = np.clip(b * 1.25 + 0.05, 0, 1); b = b * 0.80 + g.random((480, 640)) * 0.20; faixa = np.exp(-((np.arange(480) - 330) / 26.0) ** 2)[:, None]; b = b * (1 - 0.55 * faixa) + g.random((480, 640)) * 0.75 * faixa; b[312:350] = np.roll(b[312:350], 22, 1); b *= (0.80 + 0.20 * np.sin(np.arange(480) * math.pi / 2))[:, None]; b *= 1 - 0.35 * np.clip(np.hypot((np.arange(640)[None] - 320) / 400, (np.arange(480)[:, None] - 240) / 300) - 0.6, 0, 1); salva(Image.fromarray((np.clip(b, 0, 1) * 255).astype(np.uint8)).convert("RGB"), "r7_porao_monitor.png")

# ── o saco de sal da equipe, deitado ───────────────────────────────
w, h = 960, 680; g = np.random.default_rng(9); yy, xx = np.mgrid[0:h, 0:w]; t = 0.80 + 0.055 * np.sin(xx * 1.05) + 0.055 * np.sin(yy * 1.05) + g.normal(0, 0.03, (h, w)); t *= 0.86 + 0.20 * nuvem(w, h, 5, 5, 9); m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
for txt, y, k in (("SAL", 95, 300), ("GROSSO", 395, 150)): fo = ImageFont.truetype(F, k); x0, y0, x1, y1 = d.textbbox((0, 0), txt, font=fo); d.text(((w - x1 - x0) / 2, y - y0), txt, font=fo, fill=255)
d.rectangle((90, 58, w - 90, h - 82), outline=255, width=13); k = np.asarray(m.filter(ImageFilter.GaussianBlur(1.6)), float) / 255 * np.clip(1.25 - 0.8 * nuvem(w, h, 60, 3, 12), 0.25, 1); base = np.stack([t * 0.93, t * 0.87, t * 0.72], -1); im = base * (1 - 0.9 * k[..., None]) + np.array([0.10, 0.10, 0.16]) * 0.9 * k[..., None]; salva(Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)), "r7_porao_saco.png")
