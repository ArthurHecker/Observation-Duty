#!/usr/bin/env python3
"""Imagens do Quarto do Davi (rodada 7): a régua de altura, a marca da avó, a máscara de papel e o desfile de sombras de bichos. Saída: build/tex/r7_davi_*.png
    python3 tools/arte/r7_davi.py [nomes]"""
import math, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
RAIZ = Path(__file__).resolve().parents[2]; SAI = RAIZ / "build/tex"; FONTE = RAIZ / "tools/arte/fontes/PatrickHand-Regular.ttf"


def salva(im, nome):
    arq = SAI / f"r7_davi_{nome}.png"
    if arq.is_symlink(): raise SystemExit(f"{arq} é atalho de outra pasta: não se escreve por cima")
    im.save(arq, optimize=True); print(arq.name, im.size)


def ruido(w, h, cel, sem):
    r = np.random.default_rng(sem); s = np.zeros((h, w), np.float32); f = 1.0
    for k in range(4):
        n = max(2, int(cel * 2 ** k)); m = max(2, round(n * h / w)); s += f * np.asarray(Image.fromarray((r.random((m, n)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255; f *= 0.5
    return (s - s.min()) / (s.max() - s.min())


def papel(w, h, cor, sem, suja=0.22):
    n = ruido(w, h, 5, sem); g = np.random.default_rng(sem).normal(0, 0.012, (h, w)); a = np.array(cor)[None, None] * (1 - suja * n[..., None]) + g[..., None]; b = np.clip(np.minimum(np.arange(w), w - 1 - np.arange(w)) / 9.0, 0, 1); a *= (0.80 + 0.20 * b)[None, :, None]
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def giz(d, p0, p1, cor, larg, r):
    """Risco de lápis de cera, passado três vezes."""
    for _ in range(3): d.line([(p0[0] + r.uniform(-3, 3), p0[1] + r.uniform(-5, 5)), ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + r.uniform(-4, 4)), (p1[0] + r.uniform(-3, 3), p1[1] + r.uniform(-5, 5))], fill=cor, width=larg)


def letra(im, txt, cx, base, alto, cor, gordo=6, torto=0.0):
    f = ImageFont.truetype(str(FONTE), int(alto * 1.30)); b = f.getbbox(txt); t = Image.new("L", (b[2] - b[0] + 60, b[3] - b[1] + 60), 0); ImageDraw.Draw(t).text((30 - b[0], 30 - b[1]), txt, font=f, fill=255, stroke_width=gordo, stroke_fill=255); t = t.rotate(torto, Image.BICUBIC, expand=True); im.paste(Image.new("RGB", t.size, cor), (int(cx - t.width / 2), int(base - t.height + 30)), t)


PX = 2000                                                                              # pontos por metro
def _tira(z0, z1, sem):
    """A fita da régua: 22 cm de largura, blocos de 10 cm claros e escuros na esquerda, risco a cada 5 cm."""
    w, h = int(0.22 * PX), int(round((z1 - z0) * PX)); im = papel(w, h, (0.86, 0.82, 0.70), sem); d = ImageDraw.Draw(im); y = lambda z: (z1 - z) * PX
    k0 = int(round(z0 * 10)); k1 = int(round(z1 * 10))
    for k in range(k0, k1):
        if k % 2: d.rectangle([0, y((k + 1) / 10), 84, y(k / 10)], fill=(26, 24, 30))
        d.line([(84, y(k / 10)), (150, y(k / 10))], fill=(60, 52, 48), width=9); d.line([(84, y(k / 10 + 0.05)), (118, y(k / 10 + 0.05))], fill=(60, 52, 48), width=6)
    d.line([(84, 0), (84, h)], fill=(26, 24, 30), width=6); return im, d, y


def regua():
    im, d, y = _tira(0.60, 1.50, 3); r = random.Random(4)
    for z, n in ((0.93, "3"), (1.10, "5"), (1.27, "8")): giz(d, (96, y(z)), (436, y(z) + r.uniform(-6, 6)), (120, 22, 16), 34, r); letra(im, n, 290, y(z) - 22, 222, (30, 34, 74), 9, r.uniform(-6, 6))
    salva(im, "regua")


def regua_vo():
    im, d, y = _tira(1.50, 2.60, 5); r = random.Random(9); z = 2.02
    for dz in (0.0, 0.012): giz(d, (90, y(z + dz)), (438, y(z + dz) - 8), (120, 22, 16), 40, r)
    letra(im, "VÓ", 264, y(z) - 34, 236, (30, 34, 74), 12, 3); salva(im, "regua_vo")


# ── a máscara: o rosto de uma velha, pintado e recortado ───────────
def mascara():
    """O rosto de uma velha a guache, com o coque, as olheiras fundas e a boca murcha; os olhos são furos. 0,25 × 0,32 m."""
    W, H = 500, 640; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); x, y = (xx - W / 2) / 200, (yy - 345) / 262
    rosto = (np.abs(x) / (0.98 - 0.20 * np.clip(y, 0, 1) ** 1.6)) ** 2.3 + np.abs(y * np.where(y < 0, 1.02, 0.985)) ** 2.3 < 1; pap = ruido(W, H, 7, 2)
    g = lambda cx, cy, rx, ry, k=1.0: np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) ** k)
    s = np.ones((H, W), np.float32); esc = np.zeros((H, W), np.float32)
    for l in (-1, 1):
        cx = 250 + l * 92; esc = np.maximum(esc, 0.86 * g(cx, 318, 78, 58, 1.4)); esc = np.maximum(esc, 0.50 * g(250 + l * 128, 452, 44, 82)); esc = np.maximum(esc, 0.34 * g(250 + l * 34, 412, 15, 62)); esc = np.maximum(esc, 0.40 * g(250 + l * 172, 352, 34, 150))
    esc = np.maximum(esc, 0.55 * g(250, 566, 120, 30)); luz = 0.26 * g(250, 372, 17, 74) + 0.20 * g(250, 236, 120, 40) + 0.17 * g(158, 404, 34, 24) + 0.17 * g(342, 404, 34, 24) + 0.16 * g(250, 556, 44, 20)
    t = np.clip((0.80 - 0.10 * pap) * (1 - esc) + luz * (1 - esc), 0, 1); a = np.stack([t, t * 0.935, t * 0.80], 2); im = Image.fromarray((a * 255).astype(np.uint8)); d = ImageDraw.Draw(im); r = random.Random(5); esc_ = (52, 40, 34)
    def ruga(pts, larg=5, cor=esc_):
        q = [(px + r.uniform(-1.5, 1.5), py + r.uniform(-1.5, 1.5)) for px, py in pts]; m = []
        for i in range(len(q) - 1):
            for k in range(8): u = k / 8; m.append((q[i][0] * (1 - u) + q[i + 1][0] * u, q[i][1] * (1 - u) + q[i + 1][1] * u))
        d.line(m + [q[-1]], fill=cor, width=larg, joint="curve")
    for k, yb in enumerate((176, 200, 226, 250)): ruga([(250 + dx, yb + 9 * math.cos(dx / 46) - abs(dx) * 0.03) for dx in range(-112 + 8 * k, 113 - 8 * k, 28)], 6)
    for l in (-1, 1):
        ruga([(250 + l * 12, 262), (250 + l * 15, 292)], 6); ruga([(250 + l * 40, 420), (250 + l * 70, 452), (250 + l * 86, 500), (250 + l * 82, 540)], 9); ruga([(250 + l * 44, 366), (250 + l * 90, 384), (250 + l * 136, 366)], 6); ruga([(250 + l * 52, 384), (250 + l * 92, 402), (250 + l * 128, 388)], 4)
        for k in range(4): ruga([(250 + l * 164, 312 + 10 * k), (250 + l * 188, 300 + 18 * k)], 4)
        for k in range(3): ruga([(250 + l * (112 + 14 * k), 420 + 10 * k), (250 + l * (122 + 12 * k), 470), (250 + l * (112 + 10 * k), 520)], 4)
        d.arc([250 + l * 22 - 15, 408, 250 + l * 22 + 15, 436], 20 if l > 0 else 0, 180 if l > 0 else 160, fill=esc_, width=8); ruga([(250 + l * 46, 258), (250 + l * 92, 240), (250 + l * 140, 258)], 12, (120, 114, 104))
    ruga([(172, 512), (205, 497), (250, 503), (295, 497), (328, 512)], 15, (40, 16, 14))
    for k in range(9): ruga([(186 + 16 * k, 474 + r.uniform(-4, 4)), (188 + 16 * k + r.uniform(-3, 3), 494)], 4); ruga([(190 + 15 * k, 516), (190 + 15 * k + r.uniform(-3, 3), 534)], 4)
    m = Image.fromarray((rosto * 255).astype(np.uint8)); cab = Image.new("RGB", (W, H), (0, 0, 0)); dc = ImageDraw.Draw(cab); mc = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(mc)          # cabelo grisalho puxado para o coque
    dm.ellipse([176, 8, 324, 122], fill=255); dm.ellipse([36, 66, 464, 470], fill=255); corte = Image.new("L", (W, H), 0); ImageDraw.Draw(corte).ellipse([74, 168, 426, 640], fill=255); mc = ImageChops.subtract(mc, corte)
    dc.rectangle([0, 0, W, H], fill=(150, 146, 138))
    for k in range(150): b = r.uniform(-1, 1); c0 = r.randint(84, 214); dc.line([(250 + b * 214, 330 + r.uniform(-60, 60)), (250 + b * 168, 190 + r.uniform(-16, 16)), (250 + b * 60, 104 + abs(b) * 20)], fill=(c0, int(c0 * 0.97), int(c0 * 0.92)), width=r.randint(3, 7))
    for k in range(26): b = r.uniform(-1, 1); c0 = r.randint(84, 214); dc.arc([184 + 30 * b, 16, 316 + 30 * b, 116], 150, 390, fill=(c0, int(c0 * 0.97), int(c0 * 0.92)), width=5)
    dc.arc([176, 8, 324, 122], 0, 360, fill=(70, 66, 62), width=6); im.paste(cab, (0, 0), mc); tudo = ImageChops.lighter(m, mc)
    for l in (-1, 1): d.ellipse([250 + l * 92 - 40, 292, 250 + l * 92 + 40, 346], fill=(4, 4, 4), outline=(28, 22, 20), width=7)              # os olhos recortados
    orla = tudo.filter(ImageFilter.MaxFilter(15)); f = Image.new("RGB", (W, H), (214, 206, 186)); f.paste(im, (0, 0), tudo); f = f.filter(ImageFilter.GaussianBlur(0.8)); f.putalpha(orla.filter(ImageFilter.GaussianBlur(1.0))); salva(f, "mascara")


# ── o desfile de sombras ───────────────────────────────────────────
def _suaviza(P, n=10):
    out = []; m = len(P)
    for i in range(m):
        a, b, c, e = (np.array(P[(i + k) % m], float) for k in (-1, 0, 1, 2))
        for k in range(n): t = k / n; out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3)))
    return out


LOBO = [(0.345, 0.300), (0.290, 0.342), (0.258, 0.352), (0.246, 0.425), (0.212, 0.358), (0.150, 0.345), (0.020, 0.318), (-0.150, 0.312), (-0.205, 0.285), (-0.290, 0.225), (-0.345, 0.140), (-0.268, 0.178), (-0.208, 0.215), (-0.130, 0.195), (0.000, 0.182), (0.120, 0.150), (0.185, 0.205), (0.245, 0.245), (0.290, 0.262), (0.338, 0.272)]
VEADO = [(0.375, 0.545), (0.320, 0.600), (0.275, 0.622), (0.205, 0.655), (0.222, 0.598), (0.165, 0.505), (0.060, 0.462), (-0.120, 0.466), (-0.215, 0.445), (-0.262, 0.390), (-0.232, 0.365), (-0.205, 0.300), (-0.080, 0.322), (0.070, 0.305), (0.150, 0.322), (0.225, 0.440), (0.268, 0.525), (0.325, 0.520), (0.368, 0.520)]


def _perna(d, T, q0, fase, l1, l2, passo, sobe, sent, larg):
    """Uma pata no passo: metade do ciclo no chão, indo para trás; na outra metade ela levanta e vai para a frente. sent = para que lado a junta dobra."""
    f = fase % 1.0; px, py = (passo * (0.5 - 2 * f), 0.0) if f < 0.5 else (passo * (-0.5 + 2 * (f - 0.5)), sobe * math.sin(math.pi * (f - 0.5) * 2)); pe = np.array([q0[0] + px, 0.012 + py]); q = np.array(q0, float); v = pe - q; D = min(np.linalg.norm(v), (l1 + l2) * 0.999); u = v / np.linalg.norm(v); a = (l1 * l1 - l2 * l2 + D * D) / (2 * D); h = math.sqrt(max(0, l1 * l1 - a * a)); j = q + u * a + np.array([-u[1], u[0]]) * h * sent
    for p, r_, w0, w1 in ((q, j, larg, larg * 0.68), (j, pe, larg * 0.66, larg * 0.50)):
        for k in range(15): t = k / 14; c = p + (r_ - p) * t; w = (w0 + (w1 - w0) * t) / 2; x, y = T(c); s = T.e * w; d.ellipse([x - s, y - s, x + s, y + s], fill=255)
    x, y = T(pe + np.array([0.014, 0.004])); d.ellipse([x - T.e * larg * 0.52, y - T.e * larg * 0.26, x + T.e * larg * 0.52, y + T.e * larg * 0.26], fill=255)


class _Em:
    def __init__(s, x0, e, alto, k=1.0): s.x0, s.e, s.alto, s.k = x0, e * k, alto, k; s.e0 = e
    def __call__(s, p): return (s.x0 * s.e0 + p[0] * s.e, s.alto - p[1] * s.e)


def _lobo(d, T, f):
    b = 0.006 * math.sin(4 * math.pi * f); d.polygon([T((x, y + b)) for x, y in _suaviza(LOBO)], fill=255)
    for q, ph, sn in (((0.110, 0.215), 0.00, -1), ((0.145, 0.215), 0.50, -1), ((-0.150, 0.235), 0.25, 1), ((-0.115, 0.235), 0.75, 1)): _perna(d, T, (q[0], q[1] + b), f + ph, 0.115, 0.118, 0.15, 0.045, sn, 0.052)


def _veado(d, T, f):
    b = 0.006 * math.sin(4 * math.pi * f); d.polygon([T((x, y + b)) for x, y in _suaviza(VEADO)], fill=255); L_ = lambda P, w: d.line([T((x, y + b)) for x, y in P], fill=255, width=max(2, int(w * T.e)), joint="curve")
    for dx in (0.0, 0.050): L_([(0.262 + dx, 0.61), (0.225 + dx, 0.672), (0.232 + dx, 0.735), (0.268 + dx, 0.785)], 0.017); L_([(0.228 + dx, 0.675), (0.285 + dx, 0.715)], 0.013); L_([(0.228 + dx, 0.715), (0.178 + dx, 0.765)], 0.013); L_([(0.250 + dx, 0.76), (0.300 + dx, 0.768)], 0.011)
    for q, ph, sn in (((0.095, 0.350), 0.00, -1), ((0.135, 0.350), 0.50, -1), ((-0.180, 0.360), 0.25, 1), ((-0.140, 0.360), 0.75, 1)): _perna(d, T, (q[0], q[1] + b), f + ph, 0.180, 0.182, 0.18, 0.060, sn, 0.050)


def _coelho(d, T, f):
    h = f * 2 % 1.0; ar = max(0.0, math.sin(math.pi * h)); b = 0.105 * ar; g = 0.30 * math.cos(math.pi * h) * (ar > 0.02); ca, sa = math.cos(g), math.sin(g)
    def R(p): x, y = p[0], p[1] - 0.13; return T((x * ca - y * sa, x * sa + y * ca + 0.13 + b))
    el = lambda cx, cy, rx, ry, t=0.0: d.polygon([R((cx + rx * math.cos(a) * math.cos(t) - ry * math.sin(a) * math.sin(t), cy + rx * math.cos(a) * math.sin(t) + ry * math.sin(a) * math.cos(t))) for a in [2 * math.pi * k / 40 for k in range(40)]], fill=255)
    el(0.0, 0.165, 0.165, 0.098, 0.18); el(-0.085, 0.140, 0.108, 0.108); el(0.175, 0.262, 0.078, 0.056, -0.15); el(0.240, 0.246, 0.030, 0.026); el(0.095, 0.385, 0.026, 0.115, 0.30); el(0.140, 0.398, 0.026, 0.118, 0.06); el(-0.192, 0.165, 0.036, 0.036)
    e = 0.10 * ar; el(-0.075 - e, 0.024, 0.090, 0.022, -0.5 * ar); el(0.120 + e * 0.7, 0.075, 0.024, 0.080, 0.25 + 0.7 * ar); el(0.085 + e, 0.070, 0.022, 0.078, 0.1 + 0.8 * ar)


def bichos():
    """Oito quadros de 2,0 × 0,80 m: um lobo, um coelho e um veado passam para a esquerda; no fim do ciclo a fila andou exatamente um período."""
    e, W, H, per = 800, 1600, 640, 1.60
    for q in range(8):
        f = q / 8; im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); x0 = f * per
        for n in range(-2, 3):
            for c, fn, k in ((0.10, _lobo, 0.94), (0.63, _coelho, 0.86), (1.12, _veado, 0.90)):
                x = c + x0 + n * per
                if -0.5 < x < 2.5: fn(d, _Em(x, e, H - 10, k), f)
        a = np.asarray(im.transpose(Image.FLIP_LEFT_RIGHT).filter(ImageFilter.GaussianBlur(6.0)).resize((1000, 400), Image.LANCZOS), np.float32) / 255; b = np.clip(np.minimum(np.arange(1000), 999 - np.arange(1000)) / 90.0, 0, 1); b = b * b * (3 - 2 * b); a = a * b[None] * 0.82; o = np.zeros((400, 1000, 4), np.uint8); o[..., :3] = 3; o[..., 3] = (a * 255).astype(np.uint8); salva(Image.fromarray(o, "RGBA"), f"bichos_{q}")


TUDO = dict(regua=regua, regua_vo=regua_vo, mascara=mascara, bichos=bichos)
if __name__ == "__main__": [TUDO[n]() for n in (sys.argv[1:] or TUDO)]
