"""Imagens do Quarto da Vó (CAM 6), rodada 7: os três santinhos da parede, os olhos do papel, as páginas da Bíblia e o ponto do cachecol.
    python3 tools/arte/r7_vo.py   → build/tex/r7_vo_*.png"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(os.path.dirname(os.path.dirname(AQUI)), "build", "tex")
salva = lambda im, n: (im.save(os.path.join(TEX, "r7_vo_%s.png" % n)), print("r7_vo_%s.png" % n, im.size))


def nuvem(w, h, n0, semente, oitavas=5):
    """Ruído macio 0–1."""
    rng = np.random.default_rng(semente); s = np.zeros((h, w)); a = 1.0; t = 0.0
    for k in range(oitavas): n = n0 * 2 ** k; g = Image.fromarray((rng.random((max(2, n * h // w), n)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC); s += a * np.asarray(g, float) / 255; t += a; a *= 0.55
    s /= t; return (s - s.min()) / (s.max() - s.min())


# ── santinhos ───────────────────────────────────────────────────────
def santo(i):
    """Estampa antiga de santo, 480 × 620: figura grande e clara no meio, auréola, fundo escurecido na beira."""
    W, H = 480, 620; k = 2; y, x = np.mgrid[0:H * k, 0:W * k]; r = np.hypot((x / k - 240) / 250, (y / k - 250) / 330); fundo = np.array([(150, 140, 112), (112, 100, 82), (140, 134, 112)][i], float)[None, None] * np.clip(1.25 - 0.85 * r, 0.16, 1.2)[..., None]
    im = Image.fromarray(np.clip(fundo, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); p = lambda pts, c: d.polygon([(a * k, b * k) for a, b in pts], fill=c); e = lambda cx, cy, a, b, c: d.ellipse([(cx - a) * k, (cy - b) * k, (cx + a) * k, (cy + b) * k], fill=c); l = lambda pts, c, w: d.line([(a * k, b * k) for a, b in pts], fill=c, width=int(w * k), joint="curve")
    pele, claro, ouro = (226, 188, 156), (236, 228, 206), (238, 214, 140)
    for a in range(0, 360, 12): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); cy = (165, 190, 170)[i]; p([(240 + 70 * c, cy + 70 * s), (240 + 200 * math.cos(math.radians(a + 2)), cy + 200 * math.sin(math.radians(a + 2))), (240 + 200 * math.cos(math.radians(a - 2)), cy + 200 * math.sin(math.radians(a - 2)))], (176, 162, 122))
    if i == 0:                                                                         # Nossa Senhora: manto escuro, túnica clara, mãos postas, coroa
        e(240, 165, 84, 84, ouro); e(240, 165, 72, 72, (206, 186, 126)); p([(240, 92), (296, 140), (322, 250), (372, 420), (398, 590), (82, 590), (108, 420), (158, 250), (184, 140)], (40, 48, 84)); p([(210, 214), (270, 214), (292, 400), (318, 590), (162, 590), (188, 400)], claro)
        [l([(210 + j * 15, 330), (190 + j * 25, 588)], (196, 186, 164), 3) for j in range(5)]; e(240, 172, 40, 50, pele); p([(196, 150), (284, 150), (240, 104)], claro); [e(240 + s * 14, 170, 5, 3.4, (60, 40, 30)) for s in (-1, 1)]; l([(230, 194), (250, 194)], (150, 80, 70), 4); p([(222, 330), (258, 330), (240, 250)], pele); [p([(240 + j * 22 - 11, 96), (240 + j * 22 + 11, 96), (240 + j * 25, 62)], ouro) for j in (-1, 0, 1)]; [p([(158, 250), (108, 420), (82, 590), (118, 590), (150, 420), (196, 250)], (62, 72, 116))]; e(240, 596, 170, 26, (208, 204, 196))
    if i == 1:                                                                         # Sagrado Coração: busto, cabelo comprido, o coração que brilha
        e(240, 190, 100, 100, ouro); e(240, 190, 86, 86, (204, 182, 120)); p([(170, 300), (310, 300), (400, 372), (440, 620), (40, 620), (80, 372)], (112, 30, 28)); p([(200, 296), (280, 296), (300, 620), (180, 620)], claro); e(240, 212, 76, 108, (52, 34, 24)); p([(172, 230), (190, 330), (226, 330), (222, 230)], (52, 34, 24)); p([(308, 230), (290, 330), (254, 330), (258, 230)], (52, 34, 24)); e(240, 205, 45, 62, pele); e(240, 246, 34, 32, (70, 46, 32)); e(240, 232, 14, 6, (170, 96, 84)); l([(240, 196), (240, 220)], (190, 150, 120), 6); [e(240 + s * 18, 192, 7, 4.2, (44, 30, 24)) for s in (-1, 1)]
        for a in range(0, 360, 20): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); l([(240 + 40 * c, 432 + 40 * s), (240 + (92 if a % 40 else 70) * c, 432 + (92 if a % 40 else 70) * s)], (250, 236, 180), 5)
        e(224, 420, 24, 24, (170, 30, 30)); e(256, 420, 24, 24, (170, 30, 30)); p([(203, 430), (277, 430), (240, 480)], (170, 30, 30)); p([(300, 470), (330, 440), (278, 408), (262, 420)], pele)
    if i == 2:                                                                         # Santo Antônio: hábito escuro, cordão, o Menino no braço, o lírio
        e(240, 170, 86, 86, ouro); e(240, 170, 74, 74, (206, 186, 126)); p([(196, 236), (284, 236), (350, 320), (372, 610), (108, 610), (130, 320)], (74, 50, 34)); l([(240, 400), (232, 600)], claro, 9); l([(158, 398), (322, 398)], claro, 9); e(240, 166, 52, 58, (48, 34, 26)); e(240, 176, 41, 52, pele); e(240, 118, 26, 14, pele); [e(240 + s * 15, 172, 5.5, 3.6, (50, 34, 26)) for s in (-1, 1)]; l([(230, 202), (250, 202)], (150, 84, 74), 4); e(172, 246, 40, 40, ouro); p([(140, 290), (206, 290), (218, 400), (126, 400)], claro); e(172, 250, 25, 29, pele); l([(332, 420), (346, 170)], (70, 96, 50), 7); [e(346 + a, 170 + b, 19, 15, (244, 242, 232)) for a, b in ((-18, 0), (16, -14), (4, 26), (-8, -32))]; p([(300, 398), (346, 398), (340, 430), (306, 430)], pele)
    im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2)); a = np.asarray(im, float) * (0.86 + 0.20 * nuvem(W, H, 5, 30 + i))[..., None]; salva(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), "santo_%d" % i)


# ── os olhos do papel ───────────────────────────────────────────────
def olho(k, dx):
    """Um olho impresso no papel: pálpebras feitas de folha, cílios em voluta. dx = para onde olha, de −1 a 1."""
    s = 2; W, H = 720, 470; im = Image.new("RGBA", (W * s, H * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy = W / 2, H / 2 + 14; tinta, tinta2 = (44, 35, 24, 255), (92, 76, 52, 255); A, C1, C2 = 300, 132, 112
    cima = lambda t, e=0.0: (cx + (A + e) * (2 * t - 1), cy - (C1 + e) * math.sin(math.pi * t) ** 0.85); baixo = lambda t, e=0.0: (cx + (A + e) * (2 * t - 1), cy + (C2 + e) * math.sin(math.pi * t) ** 0.95); T = [i / 60 for i in range(61)]; pol = lambda e: [(a * s, b * s) for a, b in [cima(t, e) for t in T] + [baixo(t, e) for t in T[::-1]]]
    for lado, f, n in ((-1, cima, 11), (1, baixo, 9)):                                  # cílios: gomos de folha para fora
        for i in range(n):
            t = 0.10 + 0.80 * i / (n - 1); x0, y0 = f(t, 6); ang = math.atan2(y0 - cy, (x0 - cx) * 0.55); c = (70 if lado < 0 else 48) * (0.72 + 0.28 * math.sin(math.pi * t)); u, v = math.cos(ang), math.sin(ang); q = [(x0 - v * 13, y0 + u * 13), (x0 + u * c * 0.6 - v * 9, y0 + v * c * 0.6 + u * 9), (x0 + u * c, y0 + v * c), (x0 + u * c * 0.6 + v * 9, y0 + v * c * 0.6 - u * 9), (x0 + v * 13, y0 - u * 13)]; d.polygon([(a * s, b * s) for a, b in q], fill=tinta)
    d.polygon(pol(24), fill=tinta2); d.polygon(pol(13), fill=tinta); d.polygon(pol(0), fill=(240, 234, 216, 255))
    m = Image.new("L", im.size); ImageDraw.Draw(m).polygon(pol(0), fill=255); g = Image.new("RGBA", im.size, (0, 0, 0, 0)); e = ImageDraw.Draw(g); ix, iy = cx + dx * 128, cy - 8; el = lambda r, c, ox=0, oy=0: e.ellipse([(ix + ox - r) * s, (iy + oy - r) * s, (ix + ox + r) * s, (iy + oy + r) * s], fill=c)
    el(109, (26, 20, 15, 255)); el(99, (104, 82, 54, 255))
    for a in range(0, 360, 9): c, v = math.cos(math.radians(a)), math.sin(math.radians(a)); e.line([((ix + 50 * c) * s, (iy + 50 * v) * s), ((ix + 95 * c) * s, (iy + 95 * v) * s)], fill=(56, 42, 28, 255), width=5 * s)
    el(56, (8, 6, 5, 255)); el(17, (252, 250, 244, 255), -30, -36)
    so = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(so).line([(a * s, (b + 12) * s) for a, b in [cima(t) for t in T]], fill=(30, 22, 14, 150), width=40 * s); g.alpha_composite(so.filter(ImageFilter.GaussianBlur(9 * s))); im.paste(Image.alpha_composite(im, g), (0, 0), m); d = ImageDraw.Draw(im); d.line([(a * s, b * s) for a, b in [cima(t) for t in T]], fill=tinta, width=15 * s, joint="curve")
    for v in (-1, 1): d.ellipse([(cx + v * (A + 26) - 15) * s, (cy - 15) * s, (cx + v * (A + 26) + 15) * s, (cy + 15) * s], fill=tinta)      # as pontas em voluta
    salva(im.resize((W, H), Image.LANCZOS), "olho_%d" % k)


# ── Bíblia ──────────────────────────────────────────────────────────
def pagina(d, x0, W, H, rnd, capitular=False):
    """Uma página de Bíblia em duas colunas: título, fio, linhas de versículo."""
    t = (58, 48, 38); mx, my = 58, 66; cw = (W - 2 * mx - 34) / 2; d.rectangle([x0 + W * 0.36, my - 30, x0 + W * 0.64, my - 18], fill=t); d.line([x0 + mx, my, x0 + W - mx, my], fill=t, width=3); d.line([x0 + W / 2, my + 14, x0 + W / 2, H - my], fill=t, width=2)
    for c in range(2):
        cx = x0 + mx + c * (cw + 34); y = my + 24
        if capitular and c == 0: d.rectangle([cx, y, cx + 78, y + 84], fill=(96, 34, 28)); d.rectangle([cx + 16, y + 14, cx + 62, y + 70], fill=(222, 212, 186)); d.rectangle([cx + 32, y + 14, cx + 46, y + 70], fill=(96, 34, 28))
        while y < H - my - 12:
            if rnd.random() < 0.05 and y > my + 130: y += 14; d.rectangle([cx + cw * 0.28, y, cx + cw * 0.72, y + 11], fill=t); y += 32; continue
            x = cx + (94 if capitular and c == 0 and y < my + 112 else 0) + (18 if rnd.random() < 0.22 else 0); fim = cx + cw * (1 if rnd.random() < 0.86 else rnd.uniform(0.35, 0.8))
            while x < fim - 10: w = min(rnd.uniform(14, 58), fim - x); d.rectangle([x, y, x + w, y + 7], fill=t); x += w + 9
            y += 18


def biblia():
    W, H = 700, 950; rnd = random.Random(3); f = nuvem(2 * W, H, 6, 7); x = np.abs(np.linspace(-1, 1, 2 * W))[None]; k = (0.90 + 0.12 * f) * (0.55 + 0.45 * np.clip(x / 0.16, 0, 1)) * (1 - 0.16 * np.clip((x - 0.86) / 0.14, 0, 1)); im = Image.fromarray(np.clip(np.array((236, 226, 200))[None, None] * k[..., None], 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); pagina(d, 0, W, H, rnd, True); pagina(d, W, W, H, rnd); salva(im, "biblia")
    im = Image.new("RGB", (W, H), (232, 222, 197)); pagina(ImageDraw.Draw(im), 0, W, H, rnd); salva(im, "folha")


# ── tricô ───────────────────────────────────────────────────────────
def trico():
    """Ponto meia em faixas claras e escuras: 8 pontos de largura, 24 carreiras por volta do desenho."""
    n, c = 8, 48; W, H = n * c, 24 * c; y, x = np.mgrid[0:H, 0:W].astype(float); u = (x % c) / c * 2 - 1; v = ((y + np.abs(u) * -c * 0.55) % c) / c; fio = np.clip(1 - np.abs(np.abs(u) - 0.48) / 0.46, 0, 1) ** 0.6 * np.sin(np.pi * v) ** 0.5; torc = 0.86 + 0.14 * np.sin((y * 0.55 + np.abs(u) * 30)); car = np.floor((y - np.abs(u) * c * 0.55) / c) % 24
    clara = (car < 10) | ((car >= 12) & (car < 14)) | (car >= 22); cor = np.where(clara[..., None], np.array((226, 218, 196))[None, None], np.array((58, 40, 38))[None, None]); a = cor * (0.28 + 0.72 * fio * torc)[..., None]; salva(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), "trico")


if __name__ == "__main__":
    [santo(i) for i in range(3)]; [olho(k, dx) for k, dx in enumerate((-1.0, -0.5, 0.0, 0.5, 1.0))]; biblia(); trico()
