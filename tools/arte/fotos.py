#!/usr/bin/env python3
"""Fotos que aparecem dentro do jogo: escolhe os rostos gerados, envelhece e grava em build/tex e project/assets.
    python3 tools/arte/fotos.py [vigias|gente|lente|final|arquivo] (sem nada = tudo o que já tiver origem)"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); J = lambda *a: os.path.join(R, *a)
TEX, FOTOS, ROSTOS, GENTE, FOTO = J("build", "tex"), J("build", "fotos"), J("build", "rostos"), J("project", "assets", "gente"), J("project", "assets", "foto")
MAO = J("project", "assets", "fontes", "HomemadeApple-Regular.ttf")


def ruido(h, w, esc, sem):
    """Nuvem suave 0–1."""
    r = np.random.default_rng(sem); a = np.zeros((h, w)); p = 1.0; t = 0.0
    for k in range(4):
        g = max(2, int(max(h, w) / esc * 2 ** k)); m = Image.fromarray((r.random((g, g)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC); a += np.asarray(m, float) / 255 * p; t += p; p *= 0.55
    return a / t


def envelhece(im, sem=1, contraste=0.80, preto=0.10, riscos=5, nevoa=0.25, grao=0.035, foco=0.7):
    """Foto de papel velha: preto lavado, cantos escuros, manchas, riscos e grão."""
    a = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(foco)), float) / 255; h, w = a.shape; r = np.random.default_rng(sem); yy, xx = np.mgrid[0:h, 0:w]; d = np.hypot((xx / w - 0.5) * 1.15, (yy / h - 0.5) * 1.15) * 2
    a = preto + (0.94 - preto) * (0.5 + (a - 0.5) * contraste); a *= 1 - 0.42 * np.clip(d - 0.55, 0, 1) ** 1.6; n = ruido(h, w, 220, sem); a = a * (0.90 + 0.20 * n) + nevoa * np.clip(n - 0.60, 0, 1) * 0.8
    m = Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")); q = ImageDraw.Draw(m)
    for _ in range(riscos): x = r.uniform(0, w); y = r.uniform(0, h); c = r.uniform(0.04, 0.35) * h; q.line([(x, y), (x + r.normal(0, w * 0.02), y + c)], fill=int(r.uniform(150, 215)), width=1)
    a = np.asarray(m, float) / 255 + r.normal(0, grao, (h, w)); return Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8"))


def moldura(im, texto, sem=1, borda=0.055, pe=0.13, cor=212):
    """Borda de papel com a anotação à caneta embaixo."""
    w, h = im.size; b = int(w * borda); p = int(h * pe); o = Image.new("L", (w + 2 * b, h + b + p), cor); n = ruido(o.size[1], o.size[0], 200, sem + 9); o = Image.fromarray((np.asarray(o, float) * (0.80 + 0.26 * n)).clip(0, 255).astype("uint8")); o.paste(im, (b, b))
    if texto: q = ImageDraw.Draw(o); f = ImageFont.truetype(MAO, int(p * 0.42)); t = q.textbbox((0, 0), texto, font=f); q.text(((o.size[0] - t[2]) / 2, h + b + (p - t[3]) / 2 - p * 0.02), texto, font=f, fill=52)
    return o


def vigias():
    leg = ("Rosa, 1951", "Albertina, 1979", "Olavo, 1975", "Jair, 12-98", "13 - agora")
    ia = {0: ("rosa_b", (0, 0, 512, 640)), 1: ("alb_a", (30, 10, 494, 590)), 2: ("olavo_b", (0, 0, 512, 640))}                       # os antigos: gente de verdade, de costas; Jair e você ficam no render, na guarita que o jogador conhece
    for i in range(5):
        a = os.path.join(FOTOS, f"vigia_{i}.png"); g = os.path.join(ROSTOS, ia[i][0] + ".png") if i in ia else ""
        im = Image.open(g).convert("L").crop(ia[i][1]).resize((360, 450), Image.LANCZOS) if g and os.path.isfile(g) else Image.open(a) if os.path.isfile(a) else None
        if im: moldura(envelhece(im, 11 + i, (0.70, 0.74, 0.74, 0.86, 0.98)[i], (0.16, 0.13, 0.12, 0.09, 0.05)[i], (9, 6, 6, 3, 1)[i], foco=(1.2, 0.9, 0.9, 0.6, 0.4)[i]), leg[i], i).save(os.path.join(TEX, f"vigia_{i}.png")); print("vigia", i, "ia" if g and os.path.isfile(g) else "render")


# ── deformações: pequenas, na borda do que o olho percebe ──
def _amostra(a, x, y):
    h, w = a.shape; x = np.clip(x, 0, w - 1.001); y = np.clip(y, 0, h - 1.001); i, j = x.astype(int), y.astype(int); u, v = x - i, y - j
    return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v


def repuxa(a, pts):
    """pts: (x, y, dx, dy, raio): o que está em (x, y) vai para (x+dx, y+dy)."""
    h, w = a.shape; yy, xx = np.mgrid[0:h, 0:w].astype(float); X, Y = xx.copy(), yy.copy()
    for x, y, dx, dy, r in pts: g = np.exp(-((xx - x - dx) ** 2 + (yy - y - dy) ** 2) / (2 * r * r)); X -= dx * g; Y -= dy * g
    return _amostra(a, X, Y)


def lupa(a, x, y, kx, ky, r):
    """Aumenta (k > 1) em volta de um ponto."""
    h, w = a.shape; yy, xx = np.mgrid[0:h, 0:w].astype(float); g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r)); return _amostra(a, x + (xx - x) * (1 - (1 - 1 / kx) * g), y + (yy - y) * (1 - (1 - 1 / ky) * g))


def poco(a, x, y, r, f=0.05, borda=0.55):
    """Apaga um olho: um buraco escuro de borda macia."""
    h, w = a.shape; yy, xx = np.mgrid[0:h, 0:w].astype(float); d = np.hypot(xx - x, yy - y) / r; m = np.clip((1 - d) / borda, 0, 1); m = m * m * (3 - 2 * m); return a * (1 - m * (1 - f))


def boca_aberta(a, labio, cx, meia, queda=190, topo=296, queixo=500, lados=250, sem=5):
    """O queixo desce além do possível e sobra um buraco preto entre os lábios. Coordenadas da imagem de entrada; a saída é `queda` pixels mais alta."""
    h, w = a.shape; H = h + queda; x = np.arange(w, dtype=float); r = np.random.default_rng(sem); n = np.convolve(r.normal(0, 1, w + 40), np.hanning(21) / np.hanning(21).sum(), "same")[20:20 + w] * 2.4
    u = np.clip(np.abs(x - cx - 3) / meia, 0, 1); S = queda * np.clip(np.cos(np.clip(np.abs(x - cx) / lados, 0, 1) * np.pi / 2), 0, 1) ** 0.7; furo = np.clip(np.minimum(S, queda * 0.97) * (1 - u ** 2.3) ** 0.62 + n * (1 - u) * 1.6, 0, None); sobe = (S - furo) * 0.42; ly = labio + 9 * u ** 2
    yy = np.arange(H, dtype=float)[:, None]; k1, k2, k3 = ly + sobe, ly + sobe + furo, queixo + S; pula = 3 * np.clip(furo / 12, 0, 1)
    s = np.where(yy < topo, yy, np.where(yy < k1, topo + (yy - topo) * (ly - topo) / np.maximum(k1 - topo, 1), np.where(yy < k2, ly, np.where(yy < k3, ly + pula + (yy - k2) * (queixo - ly - pula) / np.maximum(k3 - k2, 1), queixo + (yy - k3)))))
    o = _amostra(a, np.broadcast_to(x, (H, w)), s); d1 = yy - k1; d2 = k2 - yy; m = np.clip(np.minimum(d1, d2) / 9.0, 0, 1) * np.clip(furo / 10, 0, 1); m = m * m * (3 - 2 * m)
    fundo = 0.010 + 0.075 * np.exp(-np.clip(d2, 0, None) / 15.0) * np.clip(1 - u * 1.3, 0, 1) + 0.035 * np.exp(-np.clip(d1, 0, None) / 8.0); o = o * (1 - m) + fundo * m
    volta = np.clip(1 - np.abs(yy - (k1 + k2) / 2) / (furo / 2 + 52), 0, 1) * np.clip(1.35 - np.abs(x - cx) / (meia * 1.4), 0, 1); o *= 1 - 0.42 * volta * (1 - m); fim = np.clip((h + S - 14 - yy) / 26, 0, 1); return np.clip(o * fim, 0, 1)


def cinza(p, corta=None, lado=None):
    im = Image.open(p).convert("L")
    if corta: im = im.crop(corta)
    if lado: im = im.resize(lado, Image.LANCZOS)
    return np.asarray(im, float) / 255


def cera(a, f=0.6, r=5):
    """Pele lisa demais: tira os poros e deixa as formas."""
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")); b = np.asarray(im.filter(ImageFilter.MedianFilter(r)).filter(ImageFilter.GaussianBlur(1.2)), float) / 255; return a * (1 - f) + b * f


def tom(a, preto=0.03, branco=0.94, gama=1.0, lo=0.01, hi=0.995): p, q = np.quantile(a, (lo, hi)); return preto + (branco - preto) * np.clip((a - p) / max(q - p, 1e-3), 0, 1) ** gama
def noite(a, cx=0.5, cy=0.45, r=0.62, f=0.9): h, w = a.shape; yy, xx = np.mgrid[0:h, 0:w]; d = np.hypot((xx / w - cx) * w / h, yy / h - cy) / r; m = np.clip((d - 0.55) / 0.75, 0, 1); return a * (1 - f * m * m * (3 - 2 * m))
def grava(a, pasta, nome, lado=None, q=84):
    os.makedirs(pasta, exist_ok=True); im = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype("uint8")); im = im.resize(lado, Image.LANCZOS) if lado else im; im.convert("RGB").save(os.path.join(pasta, nome + ".webp"), quality=q, method=6); print(nome, im.size)


def fios(a, cx=0.505, topo=0.640, rx=0.185, base=0.905, sem=8):
    """Cabelo molhado: mechas finas que descem do redemoinho, sobre a forma lisa do render, e a franja grudada na testa."""
    h, w = a.shape; yy, xx = np.mgrid[0:h, 0:w].astype(float); x, y = xx / w, yy / h; r = np.random.default_rng(sem); oy = topo - 0.10; ang = np.arctan2(x - cx, y - oy); d = np.hypot(x - cx, y - oy); t = (ang + 1.8) / 3.6
    def faixa(n, k, s, fase): v = r.random(n); u = np.clip(t + k * np.sin(d * s + fase + 5.0 * ang), 0, 0.9999) * (n - 1); i = u.astype(int); f = u - i; f = f * f * (3 - 2 * f); return v[i] * (1 - f) + v[np.minimum(i + 1, n - 1)] * f
    m = 0.40 * faixa(420, 0.0022, 60, 0.4) + 0.34 * faixa(190, 0.0040, 38, 2.1) + 0.26 * faixa(60, 0.0085, 22, 4.0); m *= 0.75 + 0.5 * ruido(h, w, 26, sem); m = (m - m.mean()) / m.std(); e = ((x - cx) / rx) ** 2 + ((y - (topo + base) / 2 - 0.02) / ((base - topo) / 2 + 0.035)) ** 2; dentro = np.clip((1.06 - e) / 0.16, 0, 1) * (a < 0.56)
    dentro = np.asarray(Image.fromarray((dentro * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(w / 500)), float) / 255; a = a * (1 - 0.34 * dentro) * (1 + 0.20 * dentro * np.clip(m, -2.0, 2.0)) + 0.05 * dentro * np.clip(m - 1.3, 0, 1.2)
    fr = Image.new("L", (w * 2, h * 2), 0); q = ImageDraw.Draw(fr)
    for _ in range(90):
        u = r.uniform(-1, 1); px = cx + u * rx * 0.90; py = base - 0.012 + 0.010 * u * u; l = r.uniform(0.012, 0.060) * (1.15 - 0.5 * abs(u)); g = u * 0.35 + r.normal(0, 0.10); n = 6; larg = r.uniform(1.2, 3.4) * w / 640
        for k in range(n): f0, f1 = k / n, (k + 1) / n; q.line([((px + g * l * f0 ** 1.4) * w * 2, (py + l * f0) * h * 2), ((px + g * l * f1 ** 1.4) * w * 2, (py + l * f1) * h * 2)], fill=int(235 * (1 - 0.35 * f0)), width=max(1, int(larg * 2 * (1 - 0.75 * f0))))
    f = np.asarray(fr.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(w / 900)), float) / 255; return np.clip(a * (1 - 0.80 * f), 0, 1)


def foto79():
    """A foto de 1979 nas três noites e o verso: os recortes da referência, com a transparência dos cantos (e só dos cantos: a caneta tem alfa menor que 255 e é tinta sobre papel)."""
    for o, d in (("frente", "frente"), ("noite2_sumindo", "noite2"), ("noite3_ela_saiu", "noite3"), ("verso", "verso")):
        im = Image.open(J("docs", "referencias", "historia", f"foto_1979_{o}.webp")).convert("RGBA"); a = np.asarray(im, float).copy(); dentro = a[..., 3] > 110; papel = a[..., :3][dentro].reshape(-1, 3); papel = papel[papel.min(1) > 150].mean(0)
        a[..., :3] = np.where(dentro[..., None], a[..., :3] * (a[..., 3:] / 255) + papel * (1 - a[..., 3:] / 255), papel * 0.88); m = np.asarray(Image.fromarray((dentro * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2)), float); a[..., 3] = np.clip((m - 128) * 1.9 + 112, 0, 255)
        Image.fromarray(np.clip(a, 0, 255).astype("uint8"), "RGBA").save(os.path.join(FOTO, d + ".webp"), quality=88, method=6, exact=True); print(d, im.size)


def tem(*ids):
    """O primeiro rosto que já existe."""
    for i in ids:
        p = os.path.join(ROSTOS, i + ".png")
        if os.path.isfile(p): return p


def tapa(a, x0, y0, x1, y1, sem=2):
    """Some com um remendo: o que está em volta escorre para dentro do retângulo."""
    m = np.zeros(a.shape, bool); m[y0:y1, x0:x1] = True; b = a.copy(); b[m] = np.median(a[y0 - 6:y1 + 6, x0 - 6:x1 + 6][~m[y0 - 6:y1 + 6, x0 - 6:x1 + 6]])
    for _ in range(500): c = (np.roll(b, 1, 0) + np.roll(b, -1, 0) + np.roll(b, 1, 1) + np.roll(b, -1, 1)) / 4; b[m] = c[m]
    b[m] += np.random.default_rng(sem).normal(0, 0.012, int(m.sum())); return b


def na_lente(p, rosto, cartao="cracha_azul.png"):
    """O crachá encostado na lente do interfone: a foto 3x4 é de alguém de costas. Atrás, fora de foco, o rosto de quem segura."""
    im = Image.open(J("build", "tex", cartao)).convert("L").resize((640, 920), Image.LANCZOS); f = Image.open(p).convert("L"); w, h = f.size; l = int(min(w, h * 0.8)); y = int((h - l * 1.25) * 0.25); f = f.crop(((w - l) // 2, y, (w + l) // 2, y + int(l * 1.25))).resize((320, 400), Image.LANCZOS)
    im.paste(envelhece(f, 4, 0.92, 0.06, 0, 0.05, 0.02, 0.6), (160, 220)); g = Image.new("L", (760, 1060), 40); g.paste(im, (60, 100)); d = ImageDraw.Draw(g); d.rounded_rectangle((300, 26, 460, 74), 22, fill=8); d.rounded_rectangle((6, 6, 753, 1053), 44, outline=128, width=7)
    m = Image.new("L", g.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 759, 1059), 48, fill=255); k = 0.62; g, m = (q.resize((int(760 * k), int(1060 * k)), Image.LANCZOS).rotate(6.5, Image.BICUBIC, expand=True) for q in (g, m))
    b = Image.fromarray((np.clip(rosto, 0, 1) * 255 * 0.42).astype("uint8")).resize((640, 640), Image.BICUBIC).filter(ImageFilter.GaussianBlur(15)); s = Image.new("L", b.size, 0); o = ((640 - g.size[0]) // 2 + 6, 4); s.paste(m, (o[0] + 14, o[1] + 18)); b = Image.composite(Image.new("L", b.size, 8), b, s.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.8))); b.paste(g, o, m)
    n = np.asarray(b, float) / 255; e = np.asarray(b.filter(ImageFilter.GaussianBlur(5)), float) / 255; yy, xx = np.mgrid[0:640, 0:640] / 640.0; r = np.clip((np.hypot(xx - 0.5, yy - 0.46) - 0.30) / 0.34, 0, 1); n = n * (1 - r) + e * r                             # perto demais: a borda perde o foco
    q = (xx * 0.80 + yy * 0.60); n += 0.20 * np.exp(-((q - 0.86) / 0.045) ** 2) * (0.5 + 0.5 * yy) + 0.07 * np.exp(-((q - 0.98) / 0.02) ** 2); return np.clip(n * (1.06 - 0.30 * yy), 0, 0.96)                                                                          # o reflexo do poste no plástico


def gente():
    """Quem aparece no interfone e no Arquivo."""
    a = cinza(tem("nelson_c")); grava(noite(tom(a, 0.02, 0.86, 1.15), 0.5, 0.46, 0.66, 0.92), GENTE, "nelson", (640, 640))
    # o homem do crachá: educado, liso, com os olhos um pouco longe demais e um sorriso que não acaba
    a = cera(cinza(tem("cracha_b")), 0.72); a = repuxa(a, [(193, 187, -9, 1, 34), (325, 187, 9, 1, 34), (216, 316, -20, -9, 26), (320, 312, 20, -9, 26), (268, 330, 0, 5, 24), (193, 158, -4, -8, 30), (325, 158, 4, -8, 30)]); a = lupa(a, 268, 324, 1.05, 1.22, 34)
    for x in (184, 334): a = poco(lupa(a, x, 187, 1.10, 1.30, 20), x, 188, 13, 0.03)
    grava(noite(tom(a, 0.02, 0.90, 1.1), 0.5, 0.42, 0.62, 0.95), GENTE, "cracha", (640, 640))
    p = tem("costas_a")
    if p: grava(na_lente(p, a), GENTE, "cracha_na_lente", None, 86)
    p = tem("nelson_medo", "nelson_medo2")
    if p: grava(noite(tom(cinza(p, (24, 0, 490, 466)), 0.02, 0.88, 1.1), 0.5, 0.46, 0.66, 0.92), GENTE, "nelson_medo", (640, 640))                   # sem o pé: a IA inventou uma marca d'água ali
    # os quatro que o sorteio traz: o padeiro e a Onze são gente; a moça e a "Célia" não
    p = tem("padeiro_a")
    if p: grava(noite(tom(tapa(cinza(p), 232, 42, 296, 94), 0.02, 0.86, 1.15), 0.5, 0.42, 0.66, 0.92), GENTE, "padeiro", (640, 640))
    p = tem("moca_c")
    if p:                                                                              # os olhos abertos demais, sem brilho; a boca começa um sorriso que não é dela
        a = cera(cinza(p), 0.45); a = repuxa(a, [(230, 291, -9, -6, 15), (306, 291, 9, -6, 15)])
        for x, y in ((222, 197), (314, 196)): a = poco(lupa(a, x, y, 1.16, 1.55, 19), x, y, 13, 0.05, 0.95)
        grava(noite(tom(a[8:428, 58:478], 0.02, 0.90, 1.1), 0.5, 0.44, 0.60, 0.95), GENTE, "moca", (640, 640))
    p = tem("celiap_a")
    if p:                                                                              # quase a Célia: cera, olhos longe um do outro e um sorriso que passa do rosto
        a = cera(cinza(p), 0.72); a = repuxa(a, [(195, 196, -7, 0, 28), (281, 196, 7, 0, 28), (197, 270, -20, -13, 20), (275, 270, 20, -13, 20), (235, 292, 0, 6, 20)])
        for x in (188, 288): a = poco(lupa(a, x, 196, 1.10, 1.40, 18), x, 197, 13, 0.06, 1.0)
        grava(noite(tom(a[6:386, 46:426], 0.02, 0.90, 1.1), 0.505, 0.47, 0.50, 1.0), GENTE, "celia_porta", (640, 640))
    p = tem("onze_d")                                                                  # capuz seco: na primeira versão o rosto saía coberto de pingos brancos
    if p:
        a = cinza(p, (64, 0, 512, 448)); grava(noite(tom(a, 0.02, 0.88, 1.1), 0.5, 0.46, 0.66, 0.92), GENTE, "onze", (640, 640)); q = tem("costas_onze", "alb_b")
        if q: grava(na_lente(q, a, "cracha11.png"), GENTE, "onze_na_lente", None, 86)
    p = tem("davi_pronto", "davi")                                                     # com a passada de IA (retoque.py), o cabelo já vem pronto
    if p: grava(noite(cinza(p) if "pronto" in p else fios(cinza(p)), 0.5, 0.62, 0.86, 0.75), GENTE, "davi", (640, 640))
    for nome, ids in (("celia", ("celia_c", "celia_b")), ("zefa", ("zefa_a", "zefa_b"))):
        p = tem(*ids)
        if p: grava(np.asarray(envelhece(Image.open(p), 7, 0.92, 0.05, 2, 0.12, 0.025, 0.4), float) / 255, GENTE, nome, (560, 560))
    f = J("docs", "referencias", "historia", "foto_1979.jpg")
    for nome, arq, corta in (("albertina", os.path.join(FOTO, "frente.webp"), None),):
        if os.path.isfile(arq): im = Image.open(arq).convert("L"); w, h = im.size; q = im.crop((int(w * 0.30), int(h * 0.22), int(w * 0.30) + int(h * 0.62), int(h * 0.84))); q.resize((560, 560), Image.LANCZOS).convert("RGB").save(os.path.join(GENTE, nome + ".webp"), quality=86); print(nome)


def pinta(a, pts, f, claro=None, beira=1.6):
    """Muda o tom de uma roupa dentro de um polígono: multiplica por f, ou troca por claro = (base, quanto do original fica)."""
    m = Image.new("L", (a.shape[1], a.shape[0]), 0); ImageDraw.Draw(m).polygon([tuple(q) for q in pts], fill=255); m = np.asarray(m.filter(ImageFilter.GaussianBlur(beira)), float) / 255; n = a * f if claro is None else claro[0] + claro[1] * a; return a * (1 - m) + n * m


def de_noite(a, cabeca, corpo, fundo=0.14, beira=9):
    """A IA fotografa de dia. Aqui só a pessoa pega a luz do interfone: a rua atrás dela fica escura. cabeca = uma ou mais elipses (cx, cy, rx, ry), corpo = polígono dos ombros para baixo."""
    m = Image.new("L", (a.shape[1], a.shape[0]), 0); d = ImageDraw.Draw(m); [d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=255) for cx, cy, rx, ry in (cabeca if isinstance(cabeca, list) else [cabeca])]; d.polygon([tuple(q) for q in corpo], fill=255); m = np.asarray(m.filter(ImageFilter.GaussianBlur(beira)), float) / 255
    return a * (fundo + (1 - fundo) * m)


def sem_rosto(a, cx, cy, rx, ry, sem=3):
    """Onde havia um rosto fica pele lisa: sobra só a luz que batia nele."""
    h, w = a.shape; yy, xx = np.mgrid[0:h, 0:w].astype(float); d = np.hypot((xx - cx) / rx, (yy - cy) / ry); m = np.clip((1.0 - d) / 0.42, 0, 1); m = m * m * (3 - 2 * m); dentro = (d < 0.98).astype(float); b = lambda q, r: np.asarray(Image.fromarray((q * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r)), float) / 255
    liso = b(np.clip(a, 0, 1) * dentro, 24) / np.maximum(b(dentro, 24), 0.05); n = ruido(h, w, 3, sem); liso = (liso * 0.80 + 0.14 * np.median(a[d < 0.8])) * (1.04 - 0.16 * np.clip(d, 0, 1) ** 2) * (1 - 0.10 * (yy - cy) / ry) + 0.014 * (n - n.mean()) / max(n.std(), 1e-6); return a * (1 - m) + np.clip(liso, 0, 1) * m


def gente8():
    """Quem passou a vir ao portão na rodada 8. O retrato combina com o que a CAM 0 mostra em quem é gente; em quem não é, alguma coisa não fecha."""
    g = lambda a, nome, cx=0.5, cy=0.44, r=0.66, f=0.92, branco=0.86, gama=1.15: grava(noite(tom(a, 0.02, branco, gama), cx, cy, r, f), GENTE, nome, (640, 640))
    p = tem("v8_coveiro_b", "v8_coveiro_a")
    if p: g(de_noite(cinza(p), [(250, 100, 170, 82), (264, 230, 92, 150)], [(60, 512), (84, 420), (120, 350), (190, 318), (330, 318), (420, 356), (490, 420), (512, 512)], 0.26, 8)[10:502, 10:502], "coveiro")
    p = tem("v8_medico_a")
    if p: g(de_noite(cinza(p), (262, 150, 118, 168), [(0, 512), (12, 368), (105, 272), (190, 236), (335, 236), (430, 286), (496, 360), (512, 512)])[0:470, 25:495], "medico")
    p = tem("v8_eletricista_a")
    if p: g(de_noite(cinza(p), [(256, 62, 74, 50), (252, 150, 60, 92)], [(34, 512), (36, 428), (82, 308), (132, 264), (205, 226), (300, 226), (366, 264), (402, 332), (430, 428), (434, 512)], 0.14, 5)[6:426, 45:465], "eletricista")
    p = tem("v8_padre_b")
    if p: g(de_noite(cinza(p), (262, 206, 86, 108), [(36, 512), (56, 410), (140, 334), (208, 304), (314, 304), (390, 324), (456, 372), (498, 476), (504, 512)], 0.22, 6)[70:490, 52:472], "padre", 0.5, 0.40)
    p = tem("v8_motorista_a")
    if p: g(de_noite(cinza(p), [(284, 86, 100, 58), (290, 180, 74, 112)], [(60, 512), (74, 378), (132, 318), (215, 278), (352, 280), (438, 324), (482, 378), (500, 512)], 0.10, 5)[20:460, 62:502], "motorista")
    p = tem("v8_carteiro_a")
    if p: g(de_noite(cinza(p), [(256, 60, 72, 42), (254, 148, 56, 92)], [(88, 480), (80, 380), (118, 288), (180, 236), (215, 210), (300, 210), (372, 238), (402, 280), (496, 296), (482, 480)], 0.14, 5)[18:438, 60:480], "carteiro")
    p = tem("v8_jair_a")                                                               # os olhos abertos demais, e a pele sem poro
    if p:
        a = cera(cinza(p), 0.55)
        for x, y in ((187, 208), (325, 210)): a = lupa(a, x, y, 1.12, 1.62, 22)
        g(de_noite(a, (252, 248, 118, 212), [(0, 512), (0, 390), (92, 366), (170, 348), (340, 348), (430, 384), (512, 440), (512, 512)], 0.12, 6), "jair", gama=1.25)
    p = tem("v8_voce_a")                                                               # a farda é a sua. Embaixo do boné não tem ninguém
    if p: h_ = cinza(p); m = pinta(h_, [(204, 190), (330, 190), (328, 250), (306, 300), (284, 316), (250, 316), (226, 300), (206, 250)], 0.05, beira=7); g(de_noite(m, (264, 150, 100, 160), [(90, 512), (104, 380), (150, 330), (215, 300), (315, 300), (380, 330), (428, 380), (440, 512)], 0.42)[40:480, 44:484], "voce", branco=0.80)
    p = tem("v8_olavo_b", "v8_olavo_a")
    if p: g(cera(cinza(p), 0.3)[18:494, 24:500], "olavo", gama=1.3)
    p = tem("v8_cantores_a")
    if p: g(cinza(p)[86:486, 56:456], "cantores", 0.5, 0.5, 0.74, 0.85, gama=1.3)
    p = tem("v8_censo_a")                                                              # chega perto da câmera, e não muda nada
    if p: g(de_noite(sem_rosto(cinza(p), 267, 194, 68, 108), (267, 180, 80, 124), [(56, 512), (72, 402), (128, 350), (215, 286), (330, 286), (402, 328), (452, 400), (474, 512)], 0.12)[36:436, 67:467], "censo")
    p = tem("v8_flores_a")
    if p: g(cinza(p)[36:456, 92:512], "flores", 0.5, 0.48, 0.60, 0.95, gama=1.35)
    p = tem("v8_trouxa_a")
    if p:
        a = cera(cinza(p), 0.35)
        for x, y in ((222, 165), (300, 163)): a = poco(a, x, y, 15, 0.10, 0.9)
        g(a[0:440, 40:480], "trouxa", gama=1.2)
    p = tem("v8_auditor_a")
    if p: g(cinza(p)[122:472, 82:432], "auditor", 0.5, 0.45, 0.62, 0.95, gama=1.3)


def lente():
    """O rosto colado na lente (anomalia int_rosto_lente): só testa, olhos e nariz, enchendo o quadro."""
    p = tem("susto_c", "susto_d", "susto_a")
    if p:
        a = cinza(p, (0, 66, 512, 354)); yy, xx = np.mgrid[0:288, 0:512]; a = tom(a, 0.0, 0.96, 1.12, 0.02, 0.99)
        for x, y in ((143, 136), (319, 131)): a = np.clip(a * (1 + 0.9 * np.exp(-((xx - x) ** 2 / 900 + (yy - y) ** 2 / 160))) + 0.75 * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / 5.0), 0, 1)
        grava(a, J("project", "assets", "ela"), "lente", (640, 360), 86)


def papel79(im, sem=1, borda=46, raio=22):
    """Cópia de papel de 1979: cor gasta e amarelada, grão, poeira, riscos, o mesmo vinco e a mesma borda da foto do prólogo. Entra 1280 × 896."""
    r = np.random.default_rng(sem); a = np.asarray(im.filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255; lum = a.mean(2, keepdims=True); a = lum + (a - lum) * 0.62; a = a * np.array([0.98, 0.86, 0.66]) + np.array([0.07, 0.05, 0.05]); a = 0.07 + 0.86 * a
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); rad = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2); a *= np.clip(1 - 0.22 * rad ** 2.5, 0, 1)[..., None]; a += r.normal(0, 0.035, (h, w, 1)) + r.normal(0, 0.012, (h, w, 3))
    d = np.sqrt((xx - w * 0.92) ** 2 + (yy - h * 0.08) ** 2) / (w * 0.22); anel = np.exp(-((d - 1.0) / 0.06) ** 2) * 0.18 + np.clip(1 - d, 0, 1) * 0.06; a = a * (1 - anel[..., None] * np.array([0.2, 0.45, 0.8])); o = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); q = ImageDraw.Draw(o)
    for _ in range(260): x, y, s = r.integers(0, w), r.integers(0, h), r.integers(1, 3); q.ellipse((x, y, x + s, y + s), fill=(235, 228, 210) if r.random() < 0.7 else (25, 20, 16))
    v = Image.new("RGBA", o.size, (0, 0, 0, 0)); q = ImageDraw.Draw(v); x0 = int(w * 0.63); q.line([(x0, 0), (x0 + 40, h)], fill=(236, 228, 210, 70), width=3); q.line([(x0 + 3, 0), (x0 + 43, h)], fill=(30, 24, 18, 60), width=2)
    for _ in range(2): x, y0 = int(r.integers(w // 5, w)), int(r.integers(0, h // 2)); q.line([(x + np.sin(t / 60) * 4, t) for t in range(y0, min(h, y0 + int(r.integers(120, 380))), 10)], fill=(235, 228, 210, 90), width=1)
    o = o.convert("RGBA"); o.alpha_composite(v); W, H = w + 2 * borda, h + 2 * borda; b = np.zeros((H, W, 3), np.float32) + (236, 229, 210) + r.normal(0, 3.0, (H, W))[..., None]; yy, xx = np.mgrid[0:H, 0:W]; e = np.minimum.reduce([xx, yy, W - 1 - xx, H - 1 - yy]); b *= (1 - 0.18 * np.exp(-e / 10))[..., None]
    base = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)); base.paste(o.convert("RGB"), (borda, borda)); m = Image.new("L", (W, H), 0); q = ImageDraw.Draw(m); q.rounded_rectangle((0, 0, W - 1, H - 1), raio, fill=255); q.polygon([(W - 1, H - 70), (W - 1, H - 1), (W - 60, H - 1), (W - 30, H - 30)], fill=0); c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); c.paste(base, (0, 0), m); return c


def final():
    """A foto do final verdadeiro: a cadeira vazia e ela em pé ao lado, de olhos fechados, em paz."""
    p = os.path.join(FOTOS, "final.png")
    if os.path.isfile(p): papel79(Image.open(p).convert("RGB").resize((1280, 896), Image.LANCZOS), 1).save(os.path.join(FOTO, "final.webp"), quality=88, method=6); print("final")


def arquivo():
    """Fichas do Arquivo da Véu que não têm rosto: o rádio do Ademar, os Lavadores na van e o Vigia 12, de costas."""
    if os.path.isfile(J("build", "icone", "lavador.npz")):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import icone; c, m = icone.figura(1024); a = c @ np.array([0.10, 0.45, 0.45], np.float32) * m + 0.05 * (1 - m); a = a[70:680, 210:820]                    # o vermelho do ícone não entra: aqui é a ficha, em preto e branco
        im = Image.fromarray((np.clip(a * 1.05, 0, 1) * 255).astype("uint8")).resize((560, 560), Image.LANCZOS); grava(np.asarray(envelhece(im, 23, 0.95, 0.05, 2, 0.12, 0.025, 0.4), float) / 255, GENTE, "lavadores", (560, 560))
    for nome, arq, corta in (("ademar", "mesa", (372, 420, 692, 740)),):
        p = J("build", "guarita", arq + ".png")
        if os.path.isfile(p): im = Image.open(p).convert("L").crop(corta).resize((560, 560), Image.LANCZOS); a = tom(np.asarray(im, float) / 255, 0.04, 0.88, 0.85); grava(np.asarray(envelhece(Image.fromarray((a * 255).astype("uint8")), 21, 0.95, 0.05, 2, 0.12, 0.03, 0.5), float) / 255, GENTE, nome)
    p = os.path.join(TEX, "vigia_3.png")
    if os.path.isfile(p): im = Image.open(p).convert("L"); w, h = im.size; k = 560 / max(w, h); o = Image.new("L", (560, 560), 26); im = im.resize((int(w * k), int(h * k)), Image.LANCZOS); o.paste(im, ((560 - im.size[0]) // 2, (560 - im.size[1]) // 2)); grava(np.asarray(o, float) / 255, GENTE, "doze")


if __name__ == "__main__":
    quais = sys.argv[1:] or ["vigias", "gente", "gente8", "lente", "final", "arquivo"]
    for q in quais: globals()[q]()
