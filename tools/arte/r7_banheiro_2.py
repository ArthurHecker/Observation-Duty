#!/usr/bin/env python3
"""Texturas das aparições do banheiro (rodada 7, etapa 2): a balança marcando peso, as pegadas de talco e o espelho embaçado. Saída: build/tex/r7_banheiro_*.png
    python3 tools/arte/r7_banheiro_2.py [nomes]"""
import math, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).resolve().parent))
from r7_banheiro import nuvem, borra, salva


def balanca_52():
    """O mesmo mostrador, com o ponteiro grosso deitado para a direita."""
    s = 2; W, H = 540 * s, 600 * s; im = Image.new("L", (W, H), 44); d = ImageDraw.Draw(im); [d.line((x, 0, x, H), fill=78, width=7 * s) for x in range(18 * s, W, 26 * s)]
    d.rectangle((0, 0, W, 232 * s), fill=196); d.line((0, 232 * s, W, 232 * s), fill=30, width=8 * s); cx, cy, R = W / 2, 212 * s, 178 * s; d.pieslice((cx - R - 14 * s, cy - R - 14 * s, cx + R + 14 * s, cy + R + 14 * s), 180, 360, fill=26); d.pieslice((cx - R, cy - R, cx + R, cy + R), 180, 360, fill=236)
    for k in range(25): t = math.radians(180 + 7.5 * k); g = k % 4 == 0; d.line((cx + math.cos(t) * R * (0.66 if g else 0.80), cy + math.sin(t) * R * (0.66 if g else 0.80), cx + math.cos(t) * R * 0.95, cy + math.sin(t) * R * 0.95), fill=20, width=(9 if g else 4) * s)
    t = math.radians(-38); d.line((cx, cy, cx + math.cos(t) * R * 0.92, cy + math.sin(t) * R * 0.92), fill=12, width=20 * s); d.pieslice((cx - 46 * s, cy - 46 * s, cx + 46 * s, cy + 46 * s), 180, 360, fill=12); a = np.asarray(im.resize((540, 600), Image.LANCZOS), np.float32) / 255; salva(a * (0.90 + 0.14 * nuvem(540, 600, 7, 11)), "balanca_52")


def pes():
    """Pé direito descalço marcado em talco, três vezes, cada vez mais gasto. Os dedos para o alto da imagem."""
    for n, cheio in enumerate((1.0, 0.82, 0.62)):
        W, H = 420, 900; im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); e = lambda x, y, a, b: d.ellipse((x - a, y - b, x + a, y + b), fill=255); e(205, 745, 92, 110); d.polygon([(150, 700), (262, 700), (300, 470), (318, 330), (110, 330), (128, 470), (188, 560)], fill=255); e(212, 330, 128, 96); d.polygon([(100, 330), (150, 560), (60, 540), (40, 400)], fill=0)
        for x, y, a, b in ((112, 170, 46, 60), (190, 130, 30, 44), (250, 146, 27, 40), (302, 178, 25, 36), (344, 222, 22, 32)): e(x, y, a, b)
        m = np.asarray(im.filter(ImageFilter.GaussianBlur(7)), np.float32) / 255; m = np.clip((m - 0.35) / 0.35, 0, 1); r = np.random.default_rng(n); t = nuvem(W, H, 9, 20 + n)[:H, :W]; g = r.random((H, W)); al = m * np.clip(cheio * 1.15 - 0.55 * t - 0.25 * g * (1 + n), 0, 1); hal = np.asarray(im.filter(ImageFilter.GaussianBlur(26)), np.float32) / 255; al = np.maximum(al, hal * (g > 0.80) * 0.45 * cheio); L = np.full((H, W), 0.93, np.float32); im = Image.fromarray((np.dstack([L, L, L * 0.985, al]) * 255).astype(np.uint8), "RGBA"); salva(im, "pe_%d" % n)


def embacado(k=7):
    """Vapor no espelho: a cara feita com o dedo (dois olhos e a boca aberta para baixo) escorreu. k = 0 a 7: a névoa fecha (0 a 2), os olhos (3 e 4), a boca (5), os dentes (6), o que escorre (7)."""
    W, H = 620, 850; im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); rnd = random.Random(3)

    def traco(p, w): d.line(p, fill=255, width=w, joint="curve"); [d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=255) for x, y in p]
    for cx, cy in ((205, 300), (425, 288))[:max(0, k - 2)]:
        for v in range(7): r = 12 + v * 9; traco([(cx + r * math.cos(t / 10 * 2 * math.pi) * 0.95, cy + r * 1.18 * math.sin(t / 10 * 2 * math.pi)) for t in range(11)], 24)
    if k >= 5: traco([(150 + 330 * k / 24, 640 - 92 * math.sin(math.pi * k / 24) + 5 * math.sin(k * 1.9)) for k in range(25)], 34); traco([(150 + 330 * k / 24, 640 + 74 * math.sin(math.pi * k / 24) ** 0.8 + 4 * math.sin(k * 2.3)) for k in range(25)], 34)
    if k >= 6: [traco([(200 + 57 * k, 590 - 20 * math.sin(math.pi * (k + 1) / 5)), (203 + 57 * k, 690 + 14 * math.sin(math.pi * (k + 1) / 5))], 15) for k in range(5)]
    for x, y, c in () if k < 7 else ((178, 372, 190), (238, 376, 330), (404, 356, 150), (452, 364, 400), (182, 668, 120), (300, 716, 110), (430, 690, 130)): traco([(x + 2.5 * math.sin(k * 0.9 + x), y + c * k / 12) for k in range(13)], 9); d.ellipse((x - 8, y + c - 6, x + 8, y + c + 14), fill=255)
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(2.6)), np.float32) / 255; n = nuvem(W, H, 5, 8)[:H, :W]; f = nuvem(W, H, 70, 9, 2)[:H, :W]; yy, xx = np.mgrid[0:H, 0:W]; be = np.clip(np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)) / 60, 0, 1); al = (0.86 + 0.14 * be) * (0.93 + 0.07 * n) * (1 - 0.95 * m) * (0.34, 0.68, 1.0)[min(k, 2)]; L = 0.60 + 0.10 * n + 0.05 * (f - 0.5) - 0.10 * m; salva(Image.fromarray((np.clip(np.dstack([L, L, L, al]), 0, 1) * 255).astype(np.uint8), "RGBA"), "emb_%d" % k)


def bruxa():
    """Asa direita de uma mariposa-bruxa (a de cima e a de baixo), com as faixas em zigue-zague e os olhos falsos. A raiz da asa fica em (40, 560); a unidade tem 860 px."""
    W, H = 900, 1180; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = (xx - 40) / 860, (560 - yy) / 860; r = np.hypot(X, Y) + 1e-6; th = np.degrees(np.arctan2(Y, X)); n = nuvem(W, H, 7, 3)[:H, :W]; fi = nuvem(W, H, 120, 5, 2)[:H, :W]; out = np.zeros((H, W, 4), np.float32)

    def asa(pontos, faixas, olhos, base_, onda):
        a, b = np.array(pontos, float).T; R = np.interp(th, a, b, left=0, right=0) * (1 + 0.016 * np.sin(np.radians(th) * onda)); t = r / (R + 1e-6); den = np.clip((1 - t) * R * 860 / 2.5, 0, 1); L = base_ * (0.70 + 0.45 * n + 0.35 * (fi - 0.5)) * (0.80 + 0.35 * np.clip(t, 0, 1)); zz = 0.014 * np.sin(np.radians(th) * onda * 1.7) + 0.010 * np.sin(np.radians(th) * onda * 0.6 + 1)
        for c, w, k in faixas: L = L + k * np.exp(-((t + zz - c) / w) ** 2)
        L = L * (1 - 0.35 * np.clip(np.cos(np.radians(th) * 26) - 0.88, 0, 1) / 0.12)
        for ang, t0, raio in olhos:
            i = np.interp(ang, a, b) * t0; cx, cy = i * math.cos(math.radians(ang)), i * math.sin(math.radians(ang)); d = np.hypot((X - cx) / 1.25, Y - cy) / raio
            for lim, v in ((1.0, 0.030), (0.80, 0.52), (0.62, 0.020), (0.22, 0.60)): L = np.where(d < lim, v, L)
        out[..., :3] = out[..., :3] * (1 - den[..., None]) + (np.clip(L, 0.018, 0.75) * den)[..., None]; out[..., 3] = np.maximum(out[..., 3], den)
    asa([(-92, 0.0), (-88, 0.34), (-74, 0.58), (-60, 0.68), (-44, 0.71), (-28, 0.67), (-12, 0.60), (4, 0.52), (14, 0.0)], [(0.36, 0.035, 0.10), (0.56, 0.022, -0.07), (0.62, 0.020, 0.22), (0.86, 0.018, 0.16)], [(-52, 0.76, 0.062), (-34, 0.77, 0.052)], 0.115, 46)
    asa([(-16, 0.0), (-13, 0.56), (0, 0.71), (12, 0.80), (24, 0.91), (33, 1.0), (38, 0.985), (43, 0.80), (50, 0.60), (58, 0.44), (66, 0.30), (72, 0.0)], [(0.24, 0.030, 0.09), (0.44, 0.020, -0.07), (0.50, 0.018, 0.17), (0.74, 0.016, -0.06), (0.79, 0.020, 0.27), (0.93, 0.015, 0.14)], [(27, 0.52, 0.070)], 0.105, 52)
    salva(Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGBA"), "bruxa")


def vultos():
    """Sombras de gente em pé atrás da cortina (1 px = 1 mm; 1,50 x 1,74 m): uma, três e cinco. As da frente têm a mão aberta no pano."""
    W, H = 1500, 1740

    def pessoa(cx, topo, e=1.0, cai=0.0, cabelo=False, braco=0):
        im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); X = lambda x, y: (cx + (x + cai * (1 - y / 1500)) * e, topo + y * e); po = lambda P: d.polygon([X(*p) for p in P], fill=255); el = lambda x, y, a, b: d.ellipse((*X(x - a, y - b), *X(x + a, y + b)), fill=255)
        el(cai * 0.35, 118, 74, 112); po([(-46, 190), (46, 190), (52, 290), (-52, 290)]); el(0, 330, 200, 72); po([(-196, 320), (196, 320), (158, 620), (170, 900), (205, 1300), (215, 1900), (-215, 1900), (-205, 1300), (-170, 900), (-158, 620)])
        if cabelo: el(cai * 0.35, 150, 100, 160); po([(-98, 160), (98, 160), (112, 470), (-112, 470)])
        for s in (-1, 1):
            if braco and s == (1 if braco > 0 else -1): continue
            po([(s * 150, 300), (s * 205, 330), (s * 236, 640), (s * 232, 930), (s * 196, 930), (s * 178, 640)]); el(s * 214, 965, 30, 58)
        return im

    def mao(cx, cy, e, s):
        im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); d.ellipse((cx - 44 * e, cy - 46 * e, cx + 44 * e, cy + 54 * e), fill=255)
        for a, L_ in ((-74 * s, 78), (-24 * s, 112), (-7 * s, 124), (9 * s, 116), (26 * s, 94)): t = math.radians(a); x0, y0 = cx + 30 * e * math.sin(t), cy - 26 * e * math.cos(t); d.line([(x0, y0), (cx + L_ * e * math.sin(t), cy - L_ * e * math.cos(t))], fill=255, width=int(21 * e)); d.ellipse((cx + L_ * e * math.sin(t) - 10 * e, cy - L_ * e * math.cos(t) - 10 * e, cx + L_ * e * math.sin(t) + 10 * e, cy - L_ * e * math.cos(t) + 10 * e), fill=255)
        return im
    G = [(760, 190, 1.0, 26, False, 0, 20, 0.80), (330, 120, 1.06, -30, False, 0, 26, 0.70), (1170, 300, 0.93, 18, True, 0, 24, 0.74), (560, 260, 0.96, 34, True, 0, 34, 0.52), (985, 70, 1.10, -22, False, 0, 36, 0.50)]; MA = [[], [(520, 640, 1.0, 1)], [(520, 640, 1.0, 1), (965, 700, 1.05, -1), (1370, 760, 0.92, 1)]]
    for i, n in enumerate((1, 3, 5)):
        A = np.zeros((H, W), np.float32)
        for cx, topo, e, cai, cab, br, bl, f in G[:n]: A = 1 - (1 - A) * (1 - f * np.asarray(pessoa(cx, topo, e, cai, cab, br).filter(ImageFilter.GaussianBlur(bl)), np.float32) / 255)
        for cx, cy, e, s in MA[i]: A = 1 - (1 - A) * (1 - 0.80 * np.asarray(mao(cx, cy, e, s).filter(ImageFilter.GaussianBlur(5)), np.float32) / 255)
        L = np.full((H, W), 0.045, np.float32); salva(Image.fromarray((np.clip(np.dstack([L, L, L, A]), 0, 1) * 255).astype(np.uint8), "RGBA"), "vultos_%d" % i)


TUDO = dict(vultos=vultos, bruxa=bruxa, balanca_52=balanca_52, pes=pes, embacado=lambda: [embacado(k) for k in range(8)])
if __name__ == "__main__":
    for k in sys.argv[1:] or TUDO: TUDO[k]()
