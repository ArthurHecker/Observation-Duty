#!/usr/bin/env python3
"""Texturas da casa, segunda leva: tapetes, mostrador, lousa, televisão e as marcas (sangue, fuligem, garras, terra). Saída: build/tex/.
    python3 tools/arte/texturas_casa.py [nomes]"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from texturas import ruido, fonte, salva, SAI, RAIZ


def _suave(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
def rgba(a, cor, nome): h, w = a.shape; im = np.zeros((h, w, 4), np.uint8); im[..., :3] = cor; im[..., 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8); salva(Image.fromarray(im), nome)


# ── tapetes ─────────────────────────────────────────────────────────
def _flor(d, x, y, r, c1, c2, n=8):
    for k in range(n):
        a = 2 * math.pi * k / n; px, py = x + math.cos(a) * r * 0.62, y + math.sin(a) * r * 0.62; d.ellipse((px - r * 0.34, py - r * 0.34, px + r * 0.34, py + r * 0.34), fill=c1)
    d.ellipse((x - r * 0.36, y - r * 0.36, x + r * 0.36, y + r * 0.36), fill=c2)


def _losango(d, x, y, a, b, **k): d.polygon([(x - a, y), (x, y - b), (x + a, y), (x, y + b)], **k)


def persa(nome, w, h, centro=True, passo=170, gasto=0.35, sem=4):
    """Tapete oriental de desenho miúdo: três barras, campo de flores, medalhão claro no meio. Nenhuma área lisa e escura, que de cima parece um buraco."""
    s = 2; W, H = w * s, h * s; im = Image.new("RGB", (W, H), (74, 30, 24)); d = ImageDraw.Draw(im); cr, az, oc, vm, pr = (196, 176, 138), (52, 62, 78), (168, 124, 66), (120, 42, 32), (30, 24, 24); m = 0
    for larg, fundo, motivo in ((26, cr, 0), (64, az, 1), (22, oc, 2), (12, pr, 0)):                # as barras, de fora para dentro
        q = larg * s; d.rectangle((m, m, W - m, H - m), fill=fundo); meio = m + q / 2; p = q * (0.9 if motivo == 1 else 1.1)
        if motivo:
            nx, ny = max(2, round((W - 2 * meio) / p)), max(2, round((H - 2 * meio) / p))
            for i in range(nx + 1):
                x = meio + (W - 2 * meio) * i / nx
                for y in (meio, H - meio): _flor(d, x, y, q * 0.42, cr if motivo == 1 else vm, vm if motivo == 1 else cr, 6)
            for j in range(ny + 1):
                y = meio + (H - 2 * meio) * j / ny
                for x in (meio, W - meio): _flor(d, x, y, q * 0.42, cr if motivo == 1 else vm, vm if motivo == 1 else cr, 6)
        m += q
    d.rectangle((m, m, W - m, H - m), fill=vm); P = passo * s / 2; n = 0; y = m + P / 2
    while y < H - m:
        x = m + (P / 2 if n % 2 else P)
        while x < W - m:
            _losango(d, x, y, P * 0.46, P * 0.46, outline=cr, width=3 * s); _flor(d, x, y, P * 0.26, oc, cr); [_flor(d, x + sx * P * 0.5, y, P * 0.10, cr, az, 5) for sx in (-1, 1)]; x += P
        y += P * 0.52; n += 1
    if centro:
        quadro = im.copy()
        cx, cy = W / 2, H / 2; a, b = (W / 2 - m) * 0.62, (H / 2 - m) * 0.78
        for k, c in ((1.0, pr), (0.95, cr), (0.86, az), (0.72, oc), (0.66, cr), (0.52, vm), (0.30, cr), (0.22, az)): d.polygon([(cx + math.cos(t) * a * k * (1 + 0.07 * math.cos(16 * t)), cy + math.sin(t) * b * k * (1 + 0.07 * math.cos(16 * t))) for t in [2 * math.pi * i / 260 for i in range(260)]], fill=c)
        for i in range(16): t = 2 * math.pi * i / 16; _flor(d, cx + math.cos(t) * a * 0.79, cy + math.sin(t) * b * 0.79, 15 * s, cr, vm, 6)
        for i in range(10): t = 2 * math.pi * i / 10; _flor(d, cx + math.cos(t) * a * 0.41, cy + math.sin(t) * b * 0.41, 13 * s, oc, cr, 6)
        for sx in (-1, 1):
            for sy in (-1, 1):
                x0, y0 = (m if sx < 0 else W - m), (m if sy < 0 else H - m); [d.ellipse((x0 - a * q, y0 - b * q * 1.19, x0 + a * q, y0 + b * q * 1.19), fill=c, outline=cr, width=3 * s) for q, c in ((0.54, az), (0.44, oc), (0.40, cr), (0.31, vm), (0.17, oc))]
                for i in range(7): t = math.pi / 2 * (i + 0.5) / 7; _flor(d, x0 - sx * math.cos(t) * a * 0.49, y0 - sy * math.sin(t) * b * 0.58, 11 * s, cr, vm, 6); _flor(d, x0 - sx * math.cos(t) * a * 0.355, y0 - sy * math.sin(t) * b * 0.42, 9 * s, az, oc, 6)
        tira = Image.new("L", (W, H), 255); ImageDraw.Draw(tira).rectangle((m, m, W - m, H - m), fill=0); im.paste(quadro, (0, 0), tira)
    im = im.resize((w, h), Image.LANCZOS); a = np.asarray(im, np.float32) / 255; g = ruido(w, h, 7, sem); t = ruido(w, h, 220, sem + 1, 2); f = np.clip((g - 0.42) * 3.2, 0, 1) * gasto                      # gasto onde se pisa, fio aparente
    a = a * (1 - f[..., None]) + np.array([0.46, 0.40, 0.32]) * f[..., None]; a *= (0.86 + 0.28 * t)[..., None]; salva(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)), nome)


def tapetes(): persa("tapete_sala.png", 1500, 1050); persa("passadeira.png", 420, 2900, False, 200, 0.45, 9); tapete_vo()


def tapete_vo():
    """O tapete da foto: escuro, miúdo, de lã gasta."""
    persa("tapete_vo.png", 1500, 1270, False, 150, 0.26, 12); a = np.asarray(Image.open(os.path.join(RAIZ, "build", "tex", "tapete_vo.png")).convert("RGB"), np.float32) / 255; salva(Image.fromarray((np.clip((a - 0.10) * 0.86, 0, 1) * 255).astype(np.uint8)), "tapete_vo.png")


def chita():
    """Tecido do vestido da Vó: flores miúdas claras e folhas num fundo escuro. Repete sem emenda; 1 imagem = 40 cm de pano."""
    n = 1024; s = 2; N = n * s; im = Image.new("RGB", (N, N), (58, 34, 40)); d = ImageDraw.Draw(im); rnd = random.Random(1961); g = 7; q = N / g

    def em(f, x, y): [f(x + i * N, y + j * N) for i in (-1, 0, 1) for j in (-1, 0, 1)]                        # o que sai de um lado entra do outro

    def flor(x, y, r, cor, giro):
        for k in range(3): a = giro + 2.1 * k + 0.5; fx, fy = x + math.cos(a) * r * 1.9, y + math.sin(a) * r * 1.9; d.polygon([(fx + math.cos(a + t) * r * w, fy + math.sin(a + t) * r * w) for t, w in ((0, 0.95), (1.2, 0.42), (3.14, 0.95), (-1.2, 0.42))], fill=(92, 98, 72))
        for k in range(5): a = giro + 2 * math.pi * k / 5; px, py = x + math.cos(a) * r * 0.72, y + math.sin(a) * r * 0.72; d.ellipse((px - r * 0.56, py - r * 0.56, px + r * 0.56, py + r * 0.56), fill=cor, outline=tuple(int(c * 0.72) for c in cor), width=3 * s)
        d.ellipse((x - r * 0.34, y - r * 0.34, x + r * 0.34, y + r * 0.34), fill=(150, 112, 58))
    for j in range(g):
        for i in range(g):
            x, y = (i + 0.5 + 0.5 * (j % 2) + rnd.uniform(-0.16, 0.16)) * q, (j + 0.5 + rnd.uniform(-0.16, 0.16)) * q; r = q * rnd.uniform(0.17, 0.25); cor = ((206, 186, 172), (196, 150, 146), (214, 204, 178))[rnd.randrange(3)]; gi = rnd.uniform(0, 6.28); em(lambda a, b: flor(a, b, r, cor, gi), x, y)
            u, v = x + q * 0.5, y + q * 0.42; em(lambda a, b: d.ellipse((a - q * 0.05, b - q * 0.05, a + q * 0.05, b + q * 0.05), fill=(170, 152, 138)), u, v)
    a = np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255; t = np.arange(n) * 2 * math.pi * 200 / n; salva(Image.fromarray((np.clip(a * (0.95 + 0.05 * np.sin(t)[:, None] * np.sin(t)[None])[..., None], 0, 1) * 255).astype(np.uint8)), "chita.png")


def colcha_croche():
    """Colcha de crochê: quadrados de linha crua com losangos em relevo, uma flor no meio de cada um e furinhos entre as carreiras. Repete sem emenda."""
    n = 768; s = 2; N = n * s; im = Image.new("L", (N, N), 196); d = ImageDraw.Draw(im); c = N / 2
    for k in range(9):                                                                      # carreiras do losango
        q = N * (0.485 - 0.050 * k); d.polygon([(c - q, c), (c, c - q), (c + q, c), (c, c + q)], outline=232 if k % 2 == 0 else 150, width=(11 if k % 2 == 0 else 7) * s)
        if k % 2: m = int(q / (13 * s)); [d.ellipse((x - 4 * s, y - 4 * s, x + 4 * s, y + 4 * s), fill=78) for i in range(m) for t in ((i + 0.5) / m,) for x, y in ((c - q + q * t, c - q * t), (c + q * t, c - q + q * t), (c + q - q * t, c + q * t), (c - q * t, c + q - q * t))]
    for cx, cy in ((0, 0), (N, 0), (0, N), (N, N), (c, c)):                                  # flores, no meio e nos quatro cantos
        for i in range(8): a = 2 * math.pi * i / 8; r = 44 * s; x, y = cx + math.cos(a) * r, cy + math.sin(a) * r; d.ellipse((x - 21 * s, y - 21 * s, x + 21 * s, y + 21 * s), fill=236, outline=112, width=3 * s)
        d.ellipse((cx - 17 * s, cy - 17 * s, cx + 17 * s, cy + 17 * s), fill=176, outline=96, width=3 * s)
    for i in range(5):
        for j in range(5):
            for cx, cy in ((0, 0), (N, 0), (0, N), (N, N)): x, y = cx + (i - 2) * 30 * s, cy + (j - 2) * 30 * s; r = math.hypot(x - cx, y - cy); (70 * s < r) and d.ellipse((x - 4 * s, y - 4 * s, x + 4 * s, y + 4 * s), fill=84)
    a = np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255; fio = 0.94 + 0.06 * np.sin(np.arange(n) * 2 * math.pi * 110 / n)[:, None] * np.sin(np.arange(n) * 2 * math.pi * 110 / n)[None]; a = a * fio
    salva(Image.fromarray((np.clip(np.stack([a * 0.96, a * 0.91, a * 0.80], -1), 0, 1) * 255).astype(np.uint8)), "colcha_croche.png")


def vigias_de_frente():
    """As fotos do porão com as pessoas viradas: quem estava de costas agora encara quem olha."""
    R = os.path.join(RAIZ, "build", "rostos")
    for i, (arq, cx) in enumerate((("fan_rosa_61", (0.10, 0.02, 0.98, 0.98)), ("susto_b", (0.06, 0.0, 0.94, 1.0)), ("fan_olavo_33", (0.10, 0.04, 0.90, 0.90)), ("cracha_c", (0.08, 0.0, 0.92, 1.0)))):
        f = Image.open(os.path.join(RAIZ, "build", "tex", f"vigia_{i}.png")).convert("L"); w, h = f.size; x0, y0, x1, y1 = int(w * 0.047), int(h * 0.036), int(w * 0.932), int(h * 0.888); im = Image.open(os.path.join(R, arq + ".png")).convert("L"); a, b = im.size; im = im.crop((int(cx[0] * a), int(cx[1] * b), int(cx[2] * a), int(cx[3] * b))); a, b = im.size; r = (x1 - x0) / (y1 - y0)
        if a / b > r: q = int((a - b * r) / 2); im = im.crop((q, 0, a - q, b))
        else: im = im.crop((0, 0, a, int(a / r)))
        g = np.asarray(im.resize((x1 - x0, y1 - y0), Image.LANCZOS), np.float32) / 255; g = np.clip((g - np.quantile(g, 0.02)) / (np.quantile(g, 0.985) - np.quantile(g, 0.02)), 0, 1); g = 0.10 + 0.72 * g + (np.random.default_rng(i).random(g.shape) - 0.5) * 0.08; o = np.asarray(f, np.float32) / 255; o = o.copy(); o[y0:y1, x0:x1] = g; salva(Image.fromarray((np.clip(np.stack([o, o * 0.98, o * 0.94], -1), 0, 1) * 255).astype(np.uint8)), f"vigia_frente_{i}.png")


def ele_sobe():
    from texturas import pintado
    pintado("ELE|SOBE", "ele_sobe.png", 1200, 900, 380, 11, (30, 9, 7), True, traco=15)


def cobertor():
    """Cobertor de lã cru, com três listras escuras em cada ponta."""
    w, h = 1400, 500; r = ruido(w, h, 3, 21); t = ruido(w, h, 60, 22, 2); im = np.ones((h, w, 3), np.float32) * np.array([0.50, 0.46, 0.38])
    for x, q in ((90, 26), (150, 12), (190, 26), (w - 90, 26), (w - 150, 12), (w - 190, 26)): im[:, x - q // 2:x + q // 2] = (0.13, 0.10, 0.09)
    fio = 0.90 + 0.10 * np.sin(np.arange(h) * 1.6)[:, None]; im *= (0.72 + 0.42 * r)[..., None] * (0.80 + 0.35 * t)[..., None] * fio[..., None]; salva(Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)), "cobertor.png")


# ── relógio, lousa, televisão ───────────────────────────────────────
def mostrador():
    """Mostrador quadrado de latão com o anel das horas esmaltado, como nos relógios de caixa de verdade."""
    n = 1024; r = ruido(n, n, 5, 3); im = np.ones((n, n, 3), np.float32) * np.array([0.40, 0.30, 0.15]) * (0.62 + 0.5 * r)[..., None]; im = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); c = n / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = c + sx * 408, c + sy * 408
            for k in range(3): d.arc((x - 66 + k * 18, y - 66 + k * 18, x + 66 - k * 18, y + 66 - k * 18), 0, 360, fill=(150, 118, 62), width=6)
            _flor(d, x, y, 40, (168, 134, 74), (92, 66, 32), 6)
    d.ellipse((c - 470, c - 470, c + 470, c + 470), fill=(38, 27, 14)); d.ellipse((c - 458, c - 458, c + 458, c + 458), fill=(222, 214, 194)); d.ellipse((c - 262, c - 262, c + 262, c + 262), fill=(60, 44, 24)); d.ellipse((c - 252, c - 252, c + 252, c + 252), fill=(176, 160, 126)); f = fonte("SpecialElite", 118)
    for k in range(60):
        a = rad = 2 * math.pi * k / 60; r0 = 420 if k % 5 else 404; d.line((c + math.sin(a) * r0, c - math.cos(a) * r0, c + math.sin(a) * 444, c - math.cos(a) * 444), fill=(24, 18, 12), width=5 if k % 5 else 12)
    for k, s in enumerate("XII I II III IIII V VI VII VIII IX X XI".split()):
        t = Image.new("L", (380, 200), 0); ImageDraw.Draw(t).text((190, 100), s, font=f, fill=255, anchor="mm", stroke_width=3, stroke_fill=255); t = t.resize((int(380 * 0.74), 200)); a = 2 * math.pi * k / 12; t = t.rotate(-math.degrees(a), expand=True, resample=Image.BICUBIC); im.paste((20, 15, 10), (int(c + math.sin(a) * 334 - t.width / 2), int(c - math.cos(a) * 334 - t.height / 2)), t)
    salva(im, "mostrador2.png")


def mostrador_cozinha():
    n = 768; im = Image.new("RGB", (n, n), (214, 208, 192)); d = ImageDraw.Draw(im); c = n / 2; f = fonte("Inter", 92)
    for k in range(60): a = 2 * math.pi * k / 60; r0 = 338 if k % 5 else 322; d.line((c + math.sin(a) * r0, c - math.cos(a) * r0, c + math.sin(a) * 356, c - math.cos(a) * 356), fill=(26, 24, 22), width=5 if k % 5 else 14)
    for k in range(12): a = 2 * math.pi * k / 12; d.text((c + math.sin(a) * 262, c - math.cos(a) * 262), str(k or 12), font=f, fill=(26, 24, 22), anchor="mm", stroke_width=2, stroke_fill=(26, 24, 22))
    a = np.asarray(im, np.float32) * (0.78 + 0.3 * ruido(n, n, 4, 8))[..., None]; salva(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), "mostrador_coz.png")


def calendario():
    """Folhinha de armazém: paisagem em cima, o mês embaixo, dias riscados até a véspera. E a outra: todo dia é 24."""
    for nome, errado in (("folhinha.png", False), ("folhinha_24.png", True)):
        rnd = random.Random(5); w, h = 700, 1000; im = Image.new("RGB", (w, h), (216, 206, 180)); d = ImageDraw.Draw(im); g = ruido(w, 430, 3, 11)
        for y in range(430): d.line((0, y, w, y), fill=tuple(int(v) for v in (150 - y * 0.10, 158 - y * 0.10, 160 - y * 0.12)))
        for k, (b, c) in enumerate(((210, (104, 110, 108)), (270, (78, 86, 78)), (330, (52, 60, 48)))): d.polygon([(0, 430)] + [(x, b + 46 * math.sin(x * 0.011 * (1 + 0.4 * k) + k * 2) + 16 * math.sin(x * 0.037 + k)) for x in range(0, w + 10, 10)] + [(w, 430)], fill=c)
        d.rectangle((300, 296, 420, 372), fill=(206, 198, 178)); d.polygon([(286, 298), (360, 240), (434, 298)], fill=(96, 58, 44)); d.rectangle((346, 322, 374, 372), fill=(58, 40, 30)); d.rectangle((0, 0, w - 1, 429), outline=(120, 104, 74), width=10)
        d.rectangle((0, 430, w, 500), fill=(134, 38, 30)); d.text((w / 2, 466), "DEZEMBRO 1998", font=fonte("Inter", 50), fill=(236, 226, 204), anchor="mm"); f = fonte("Inter", 46); f2 = fonte("Inter", 30); [d.text((60 + 97 * i, 530), s, font=f2, fill=(96, 82, 62), anchor="mm") for i, s in enumerate("DSTQQSS")]
        for dia in range(1, 32):
            i = dia + 1; x, y = 60 + 97 * (i % 7), 588 + 76 * (i // 7); d.text((x, y), "24" if errado else str(dia), font=f, fill=(150, 34, 26) if i % 7 == 0 or dia == 25 or errado else (32, 28, 24), anchor="mm", stroke_width=1)
            if dia < 21 and not errado: d.line((x - 27, y - 23 + rnd.uniform(-4, 4), x + 27, y + 23 + rnd.uniform(-4, 4)), fill=(28, 34, 92), width=6)
            if errado: d.ellipse((x - 38, y - 32, x + 38, y + 32), outline=(120, 16, 12), width=7)
        a = np.asarray(im, np.float32) * (0.80 + 0.30 * ruido(w, h, 4, 6))[..., None]; salva(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), nome)


def _giz(d, pts, c, larg, rnd):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 2))
        for k in range(n): t = k / n; x, y = x0 + (x1 - x0) * t + rnd.gauss(0, larg * 0.14), y0 + (y1 - y0) * t + rnd.gauss(0, larg * 0.14); r = larg * rnd.uniform(0.34, 0.56); d.ellipse((x - r, y - r, x + r, y + r), fill=c)


def lousas():
    """A lousa do Davi: a conta e a casa; e a outra, que ninguém viu desenhar."""
    for nome, medo in (("lousa_0.png", False), ("lousa_1.png", True)):
        w, h = 640, 900; rnd = random.Random(3); base = 0.10 + 0.10 * ruido(w, h, 3, 12) + 0.05 * _suave((ruido(w, h, 60, 14, 2) > 0.62).astype(np.float32), 6); im = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8)).convert("RGB"); d = ImageDraw.Draw(im); c = (222, 220, 212); f = fonte("PatrickHand", 96)
        if not medo:
            d.text((w / 2, 70), "DAVI", font=fonte("PatrickHand", 120), fill=c, anchor="mm", stroke_width=2); _giz(d, [(150, 420), (150, 270), (290, 170), (430, 270), (430, 420), (150, 420)], c, 13, rnd); _giz(d, [(150, 270), (430, 270)], c, 11, rnd); _giz(d, [(260, 420), (260, 330), (320, 330), (320, 420)], c, 10, rnd)
            _giz(d, [(520 + 44 * math.cos(t / 3), 190 + 44 * math.sin(t / 3)) for t in range(20)], c, 11, rnd); [_giz(d, [(520 + 60 * math.cos(a), 190 + 60 * math.sin(a)), (520 + 86 * math.cos(a), 190 + 86 * math.sin(a))], c, 9, rnd) for a in [k * 0.785 for k in range(8)]]
            for i, t in enumerate(("2 + 2 = 4", "3 + 4 = 7", "7 + 6 =")): d.text((w / 2, 530 + 112 * i), t, font=f, fill=c, anchor="mm", stroke_width=2)
        else:
            _giz(d, [(320, 250), (320, 560)], c, 20, rnd); _giz(d, [(320, 560), (210, 850)], c, 18, rnd); _giz(d, [(320, 560), (430, 850)], c, 18, rnd); _giz(d, [(320, 310), (120, 520), (70, 770)], c, 16, rnd); _giz(d, [(320, 310), (520, 520), (575, 770)], c, 16, rnd)      # alta demais, braços até o chão
            for s in (-1, 1): [_giz(d, [(320 + s * 252, 768), (320 + s * (238 + 14 * k), 835 + 8 * (k % 2))], c, 8, rnd) for k in range(5)]
            _giz(d, [(320 + 78 * math.cos(t / 4), 170 + 92 * math.sin(t / 4)) for t in range(27)], c, 15, rnd)
            for k in range(22): x = 236 + 8 * k; _giz(d, [(x + rnd.gauss(0, 4), 90 + rnd.uniform(-20, 30)), (x + rnd.gauss(0, 8), 330 + rnd.uniform(-30, 70))], c, 7, rnd)
            [d.ellipse((320 + s * 32 - 15, 160 - 15, 320 + s * 32 + 15, 160 + 15), fill=(8, 8, 8)) for s in (-1, 1)]; d.text((w / 2, 40), "7 + 6 = 13", font=fonte("PatrickHand", 74), fill=c, anchor="mm", stroke_width=2)
        salva(im.filter(ImageFilter.GaussianBlur(0.8)), nome)


def televisao():
    """Chiado com linhas, e o rosto que aparece no meio dele."""
    n = 512; rng = np.random.default_rng(7)
    for k in range(3):
        a = rng.random((n // 2, n // 2)).repeat(2, 0).repeat(2, 1)[:n, :n]; f = 0.62 + 0.38 * np.sin(np.arange(n) * 0.05 + k * 2.2)[:, None]; im = 0.20 + 0.80 * a ** 1.6 * f; y = (90 + 150 * k) % n; im[y:y + 46] = im[y:y + 46] * 0.4 + 0.55; salva(Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).convert("RGB"), f"tv_{k}.png")
    for k, arq in enumerate(("fan_rosto_43", "fan_rosto_19")):
        p = os.path.join(RAIZ, "build", "rostos", arq + ".png")
        if not os.path.isfile(p): print("falta", arq); continue
        r = Image.open(p).convert("L"); w, h = r.size; r = r.crop((int(w * 0.12), int(h * 0.10), int(w * 0.88), int(h * 0.10 + w * 0.76))).resize((n, n), Image.LANCZOS); r = np.asarray(r, np.float32) / 255; r = np.clip((r - np.quantile(r, 0.05)) / (np.quantile(r, 0.985) - np.quantile(r, 0.05)), 0, 1) ** 0.9
        g = rng.random((n // 2, n // 2)).repeat(2, 0).repeat(2, 1); li = 0.80 + 0.20 * (np.arange(n) % 6 < 3)[:, None]; b = np.roll(r, 26, 1); b[300:330] = np.roll(r[300:330], 70, 1); m = r.copy(); m[300:330] = b[300:330]; salva(Image.fromarray((np.clip((0.10 + 0.90 * m) * li + 0.16 * (g - 0.5), 0, 1) * 255).astype(np.uint8)).convert("RGB"), f"tv_rosto_{k}.png")


# ── marcas ──────────────────────────────────────────────────────────
SANGUE = (30, 8, 6)                                                                    # mais escuro que isto, o limpador de ruído do render acha que é luz e deixa granulado


def _fio(a, x, y, comp, larg, rnd):
    """Um escorrido: nasce largo, afina, e a gota pesa na ponta."""
    h, w = a.shape; dx = 0.0
    for j in range(int(comp)):
        t = j / comp; dx += rnd.gauss(0, 0.10); r = larg * (0.62 + 0.38 * (1 - t) ** 2 + (0.55 * math.exp(-((t - 0.985) / 0.018) ** 2))) * (0.92 + 0.1 * math.sin(j * 0.05)); yy = int(y + j); c = x + dx
        if yy >= h: break
        x0, x1 = max(0, int(c - r - 1)), min(w, int(c + r + 2)); xs = np.arange(x0, x1); a[yy, x0:x1] = np.maximum(a[yy, x0:x1], np.clip(r + 0.5 - np.abs(xs - c), 0, 1))


def sangue_parede():
    """Desce do teto (ou de trás dos quadros) em dezenas de fios; em cima, a mancha que alimenta."""
    w, h = 1400, 1300; rnd = random.Random(12); a = np.zeros((h, w), np.float32); topo = 70 + 60 * ruido(w, 8, 9, 4)[0] + 46 * np.sin(np.arange(w) * 0.013)
    for x in range(w): b = min(1.0, min(x, w - x) / 170); a[:int(max(0, topo[x] * b)), x] = 1
    for k in range(74):
        x = rnd.uniform(60, w - 60); b = min(1.0, min(x, w - x) / 260); _fio(a, x, 20, (rnd.random() ** 1.5 * 900 + 160) * (0.45 + 0.55 * b), rnd.choice((4, 6, 8, 11, 15)) * (0.6 + 0.4 * b), rnd)
    a = _suave(a, 1.6) * (0.90 + 0.10 * ruido(w, h, 40, 5, 2)); rgba(a, SANGUE, "sangue_parede.png")


def sangue_poca():
    w, h = 1200, 1000; n = ruido(w, h, 4, 21); yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot((xx - w / 2) / (w * 0.40), (yy - h / 2) / (h * 0.38)); a = np.clip((1.02 - r + (n - 0.5) * 0.9) * 14, 0, 1); rnd = random.Random(4)
    im = Image.fromarray((a * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for k in range(120): t = rnd.uniform(0, 6.28); q = rnd.uniform(0.95, 1.22); s = rnd.choice((3, 4, 6, 9, 14)); x, y = w / 2 + math.cos(t) * q * w * 0.40, h / 2 + math.sin(t) * q * h * 0.38; d.ellipse((x - s, y - s * 0.8, x + s, y + s * 0.8), fill=255)
    rgba(np.asarray(im.filter(ImageFilter.GaussianBlur(1.4)), np.float32) / 255, SANGUE, "sangue_poca.png")


def sangue_arrasto():
    """Alguém arrastado: faixa larga com riscos finos no sentido do movimento, e as mãos que tentaram segurar."""
    w, h = 640, 2600; rng = np.random.default_rng(3); yy = np.arange(h); c = w / 2 + 46 * np.sin(yy * 0.0031) + 20 * np.sin(yy * 0.0089 + 1); lar = 150 + 30 * np.sin(yy * 0.006 + 2) + 16 * np.sin(yy * 0.021); xx = np.arange(w)[None]; u = (xx - c[:, None]) / lar[:, None]
    fino = _suave(rng.random((40, 500)), 1.2); largo = _suave(rng.random((14, 90)), 1.0); g = lambda t: (lambda q: (q - q.mean()) / (q.std() + 1e-6))(np.asarray(Image.fromarray((t * 255).astype(np.uint8)).resize((900, h), Image.BICUBIC), np.float32) / 255); F, G = g(fino), g(largo)
    ix = np.clip(((u * 0.5 + 0.5) * 899), 0, 899).astype(int); iy = np.repeat(yy[:, None], w, 1); fib = 0.55 * F[iy, ix] + 0.75 * G[iy, ix]; borda = np.clip((1.0 - np.abs(u) + 0.10 * G[iy, ix]) * 6, 0, 1); seca = np.clip(1.25 - yy / h * 1.05, 0.10, 1)[:, None]
    a = borda * np.clip(0.30 + 0.62 * seca + 0.42 * fib, 0, 1) * np.clip(seca * 1.5, 0, 1); t = Image.new("L", (240, 260), 0); d = ImageDraw.Draw(t); d.ellipse((75, 120, 165, 215), fill=230)
    for ang, L in ((-62, 60), (-24, 88), (-4, 96), (16, 88), (38, 70)):
        g_ = math.radians(ang); p0, p1 = (120 + math.sin(g_) * 45, 160 - math.cos(g_) * 45), (120 + math.sin(g_) * (45 + L * 0.75), 160 - math.cos(g_) * (45 + L * 0.75)); d.line((*p0, *p1), fill=235, width=22); d.ellipse((p1[0] - 12, p1[1] - 12, p1[0] + 12, p1[1] + 12), fill=245)
    for y, x, f, r in ((1480, 10, 0.95, 14), (1850, 392, 0.9, -20), (2230, 30, 0.8, 8)): m = np.asarray(t.rotate(r, resample=Image.BICUBIC), np.float32) / 255; a[y:y + 260, x:x + 240] = np.maximum(a[y:y + 260, x:x + 240], m * f)
    for k in range(5): x = 62 + 26 * k; n = 300 - 30 * abs(k - 2); a[1690:1690 + n, x:x + 10] = np.maximum(a[1690:1690 + n, x:x + 10], np.linspace(0.8, 0.15, n)[:, None])
    rgba(_suave(np.clip(a, 0, 1), 1.0), SANGUE, "sangue_arrasto.png")


def _encharca(F, pano, nome, rng, gotas=(), cor=(36, 9, 7), forca=(0.62, 0.95), trama=False):
    """Líquido derramado, 1 ponto = 1 mm. F = quantos milímetros para dentro da beira (negativo = fora); pano = 0 no piso (borda limpa, um pouco mais clara onde secou) a 1 no tecido (o pano bebe: a borda esfiapa e o desenho dele aparece por baixo). gotas = (x, y, raio)."""
    h, w = F.shape; n2 = ruido(w, h, 90, 8, 2); fio = rng.random((h // 3 + 1, w // 9 + 1)).repeat(3, 0)[:h].repeat(9, 1)[:, :w]
    if trama: fio = (fio + rng.random((h // 9 + 1, w // 3 + 1)).repeat(9, 0)[:h].repeat(3, 1)[:, :w]) / 2
    chao = np.clip(F / 3.5, 0, 1) * (0.93 + 0.05 * n2); bebe = np.clip((F + (fio - 0.5) * 30 + (n2 - 0.5) * 34) / 34, 0, 1) * np.clip(forca[0] + F / 420 + (n2 - 0.5) * 0.30, forca[0] * 0.72, forca[1]); a = chao * (1 - pano) + bebe * pano
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for x, y, r in gotas: d.ellipse((x - r, y - r * rng.uniform(0.7, 1.2), x + r, y + r), fill=int(rng.uniform(170, 235)))
    a = _suave(np.asarray(im, np.float32) / 255, 0.9); beira = np.clip(1 - np.abs(F - 9) / 9, 0, 1) * (1 - pano); c = np.zeros((h, w, 3), np.float32) + np.array(cor, np.float32); c += beira[..., None] * np.array([26, 6, 4])
    q = np.zeros((h, w, 4), np.float32); q[..., :3] = c; q[..., 3] = np.clip(a, 0, 1) * 255; salva(Image.fromarray(q.astype(np.uint8)), nome)


def _bolhas(w, h, bs, k=16.0, ruga=46, sem=5):
    """Campo de várias poças que se juntam: (cx, cy, rx, ry, giro)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); t = np.zeros((h, w), np.float64)
    for cx, cy, rx, ry, g in bs: c, s = math.cos(math.radians(g)), math.sin(math.radians(g)); u, v = (xx - cx) * c + (yy - cy) * s, (yy - cy) * c - (xx - cx) * s; t += np.exp(np.clip((1 - np.hypot(u / rx, v / ry)) * min(rx, ry), -400, 400) / k)
    return (k * np.log(np.maximum(t, 1e-12))).astype(np.float32) + (ruido(w, h, 7, sem, 3) - 0.5) * ruga + (ruido(w, h, 26, sem + 1, 2) - 0.5) * ruga * 0.4


def _pingos(F, rng, n, longe=150):
    """Respingos soltos em volta da poça, mais perto do que longe."""
    h, w = F.shape; g = []
    while len(g) < n:
        x, y = int(rng.integers(6, w - 6)), int(rng.integers(6, h - 6)); f = -F[y, x]
        if 10 < f < longe and rng.random() < 1.1 - f / longe: g.append((x, y, float(rng.choice((2, 2, 3, 3, 4, 6, 8)))))
    return g


def sangue_porta():
    """O que escorre por baixo de uma porta (a beira esquerda, x = 0) e chega ao tapete (x > 345)."""
    w, h = 1150, 1500; rng = np.random.default_rng(12); y = np.arange(h, dtype=np.float32); xx = np.arange(w, dtype=np.float32)[None]
    def onda(p, f): q = np.interp(y, np.linspace(0, h, p), rng.random(p) - 0.5) * 2 * f; k = np.hanning(2 * max(3, h // p // 2) + 1); return np.convolve(np.pad(q, len(k) // 2, "edge"), k / k.sum(), "valid")
    g = lambda c, l, a: a * np.exp(-((y - c) / l) ** 2)
    alc = g(880, 320, 390) + g(560, 80, 110) + onda(13, 40) + onda(44, 17) + onda(150, 4); alc = alc * np.clip((560 - np.abs(y - 880)) / 90, 0, 1)                      # até onde o sangue chega em cada altura, no assoalho
    F = np.maximum(alc[:, None] - xx + (ruido(w, h, 9, 5, 3) - 0.5) * 70, _bolhas(w, h, ((400, 930, 300, 215, 4), (640, 1000, 190, 135, 24), (800, 1085, 105, 78, 40), (500, 1190, 140, 80, -12), (470, 735, 110, 70, 10)), 26, 74, 15))      # e as poças que atravessam meio tapete: sem elas, da câmera só se via o assoalho escuro
    _encharca(F, np.clip((xx - 335) / 24, 0, 1) + F * 0, "sangue_porta.png", rng, _pingos(F, rng, 46), forca=(0.80, 0.97))


def sangue_pia():
    """A poça em frente à pia: metade no assoalho, metade no tapete oval (centro em 720, 480; 1 ponto = 1 mm; a imagem começa em x = 3,00 e y = 3,20 e desce)."""
    w, h = 1580, 1100; rng = np.random.default_rng(21); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); F = _bolhas(w, h, ((1020, 210, 470, 240, 0), (850, 430, 330, 180, -18), (560, 640, 190, 90, -38), (430, 760, 80, 46, -40), (1330, 380, 150, 90, 30)))
    _encharca(F, np.clip((1.0 - np.hypot((xx - 720) / 440, (yy - 480) / 250)) * 22, 0, 1), "sangue_pia.png", rng, _pingos(F, rng, 60, 170), forca=(0.80, 0.97))


def sangue_toalha():
    """Mancha que se abriu na toalha em volta de uma faca cravada (o centro): escura onde o pano está encharcado, com a beira esfiapada na trama."""
    w, h = 900, 800; rng = np.random.default_rng(33); F = _bolhas(w, h, ((440, 400, 230, 170, 8), (300, 520, 120, 80, 30), (590, 560, 70, 120, 10), (560, 270, 90, 60, -20)), 18, 60, 9); _encharca(F, F * 0 + 1, "sangue_toalha.png", rng, _pingos(F, rng, 22, 120), (52, 14, 10), (0.70, 0.96), True)


def sangue_cabeca():
    """O sangue da cabeça de boi na toalha: poça larga, com o pano bebendo em volta."""
    w, h = 1200, 820; rng = np.random.default_rng(41); F = _bolhas(w, h, ((600, 410, 400, 250, 6), (330, 520, 170, 110, 20), (880, 560, 150, 130, -30), (800, 240, 190, 90, 10)), 20, 70, 13); _encharca(F, np.clip(1 - F / 70, 0, 1), "sangue_cabeca.png", rng, _pingos(F, rng, 30, 110), (38, 9, 7), (0.70, 0.96), True)


def sangue_altar():
    """O que transbordou das quatro tigelas do porão, bebido pelo pano do altar: 1 ponto = 1 mm. As 300 linhas de cima são o tampo; dali para baixo, a frente do pano, com os escorridos."""
    w, h = 1300, 660; rng = np.random.default_rng(27); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); bs = []
    for k in range(4): x, r = 170 + 320 * k, 100 - 30 * (k % 2); bs += [(x + 6, r + 62, 74 + 8 * (k % 3), 104, (4, -8, 10, -4)[k]), (x + (18, -14, 10, -20)[k], 262, 40 + 7 * (k % 2), 62, 0)]
    F = _bolhas(w, h, bs, 14, 44, 71) * 2.1
    for k in range(4):
        for dx, L, g in (((-26, 150, 6.5), (8, 268, 9.0), (34, 92, 5.0)), ((-30, 96, 5.5), (-6, 214, 8.5)), ((-18, 236, 8.0), (16, 128, 6.5), (40, 176, 5.5)), ((-34, 118, 6.0), (0, 190, 9.0), (22, 70, 5.0)))[k]:
            xc = 170 + 320 * k + (18, -14, 10, -20)[k] + dx + 3.0 * np.sin(yy / 47 + k * 2 + dx) + 1.6 * np.sin(yy / 17 + dx); t = np.clip((yy - 270) / (30 + L), 0, 1); g_ = g * (1.15 - 0.45 * t); y1 = 300 + L; F = np.maximum(F, np.where(yy < 262, -99, np.where(yy < y1, g_ - np.abs(xx - xc), g * 1.15 - np.hypot(xx - xc, (yy - y1) * 0.8))) * 7.5)
    b = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)); _encharca(np.minimum(F, (b - 8) * 3), F * 0 + 1, "sangue_altar.png", rng, _pingos(F, rng, 16, 120), (34, 9, 7), (0.86, 0.98), True)


def sangue_poco():
    """O sangue que subiu pela boca do poço e passou da borda: meia volta do poço (1 ponto = 1 mm). Desce em línguas tortas que se juntam, engrossam nas juntas da pedra e param em alturas diferentes."""
    w, h = 1250, 640; rng = np.random.default_rng(61); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); n1, n2, n3 = ruido(w, h, 9, 400, 3) - 0.5, ruido(w, h, 34, 401, 3) - 0.5, ruido(w, h, 95, 402, 2) - 0.5; k = 5.0; soma = np.exp(np.clip((18 + 70 * n1[6][None] + 26 * n2[9][None] - yy) / k, -60, 60)); torto = 26 * n1 + 9 * n2
    for grupo in range(11):
        c = 40 + (w - 80) * (grupo + float(rng.uniform(0.15, 0.85))) / 11; forte = float(rng.uniform(0.25, 1.15))
        for _ in range(int(rng.integers(2, 6))):
            x = c + float(rng.normal(0, 26)); g = float(rng.choice((2.5, 3, 4, 5, 7, 10, 15))); L = h * forte * float(rng.uniform(0.45, 1.05)) * min(1.0, 0.5 + g / 14); t = np.clip(yy / L, 0, 1); q = g * (1.30 - 0.60 * t + 0.55 * n2 + 0.45 * np.exp(-((yy - L) / (g * 2.2 + 3)) ** 2)) + 9 * np.exp(-yy / 34)
            d = np.where(yy < L, q - np.abs(xx + torto - x), g * 1.15 - np.hypot(xx + torto - x, (yy - L) * 0.62)); soma += np.exp(np.clip(d / k * 1.6, -60, 60))
    F = k * np.log(np.maximum(soma, 1e-20)) + 7 * n3 + 5 * n2; b = np.minimum(xx, w - 1 - xx); _encharca(np.minimum(F * 1.6, (b - 6) * 1.5), F * 0 + 0.45, "sangue_poco.png", rng, _pingos(F, rng, 34, 46), (30, 8, 6), (0.80, 0.97))


def unhas():
    """Unhas de quem foi arrastado para dentro do poço. Na pedra (2 pontos = 1 mm): a unha risca claro e quebrado, o dedo borra sangue em volta. Na terra (1,5 ponto = 1 mm): cinco sulcos fundos, com a terra levantada dos lados."""
    for mao in (0, 1):
        w, h = 760, 1100; rng = np.random.default_rng(13 + mao); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); salta = ruido(w, h, 34, 300 + mao, 3); fino = ruido(w, h, 120, 310 + mao, 2); sg, ri = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
        for k in range(4):
            y0 = 34 + (52, 0, 18, 84)[k]; y1 = y0 + (0.78, 1.0, 0.93, 0.70)[k] * (h - 150); t = np.clip((yy - y0) / (y1 - y0), 0, 1); dentro = ((yy > y0) & (yy < y1)).astype(np.float32); env = np.minimum(1, 9 * t + 0.35) * np.minimum(1, 2.4 * (1 - t) + 0.10)
            xc = 150 + k * 120 + (1 if mao else -1) * (22 + 10 * k * (1 if mao else -1)) * t ** 2 + np.interp(yy[:, 0], np.linspace(0, h, 24), rng.normal(0, 2.4, 24))[:, None]; bw = 27 * env + 0.1; u = (xx - xc) / bw
            fib = np.interp(np.clip(u, -1, 1), np.linspace(-1, 1, 15), rng.random(15)); sg = np.maximum(sg, dentro * np.clip((1 - np.abs(u)) * 3.2, 0, 1) * np.clip(1.02 - 0.72 * t + 0.55 * (fib - 0.5), 0, 1) * np.clip(0.45 + 1.7 * (salta - 0.38), 0, 1))
            for of, gr in ((-0.50, 2.2), (0.02, 8.0), (0.46, 2.6)): lin = xc + of * bw + np.interp(yy[:, 0], np.linspace(0, h, 60), rng.normal(0, 0.9, 60))[:, None]; ri = np.maximum(ri, dentro * np.clip(gr * env + 0.6 - np.abs(xx - lin), 0, 1) * np.clip((salta * 0.7 + fino * 0.3 - (0.44 if gr < 5 else 0.36)) / 0.08, 0, 1) * np.minimum(1, 1.3 - 0.4 * t))
        cor = np.zeros((h, w, 3), np.float32) + np.array([34, 9, 7]); cor = cor * (1 - ri[..., None]) + np.array([244, 238, 224], np.float32) * (0.80 + 0.35 * fino)[..., None].clip(0, 1.04) * ri[..., None]; im = np.zeros((h, w, 4), np.float32); im[..., :3] = cor; im[..., 3] = np.clip(np.maximum(sg * 0.90, ri), 0, 1) * 255; salva(Image.fromarray(im.astype(np.uint8)), "unhas_pedra_%d.png" % mao)
    w, h = 1000, 1700; rng = np.random.default_rng(5); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); n1, n2 = ruido(w, h, 60, 321, 3), ruido(w, h, 150, 322, 2); fu, mo = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    for k in range(5):
        L = (0.62, 0.88, 1.0, 0.94, 0.66)[k] * (h - 120); y0 = 40 + (30, 8, 0, 12, 40)[k]; t = np.clip((yy - y0) / L, 0, 1); dentro = np.clip((yy - y0) / 6, 0, 1) * np.clip((y0 + L - yy) / 6, 0, 1); env = np.minimum(1, 6 * t + 0.45) * np.minimum(1, 1.9 * (1 - t) + 0.12)
        xc = w / 2 + 1.5 * ((k - 2) * 75 + 50 * np.sin(3.0 * t - 0.6) + (k - 2) * 38 * t + 6 * np.sin(15 * t + 2.1 * k)) + 9 * (ruido(8, h, 40, 330 + k, 2)[:, :1] - 0.5); d = xx - xc; g = 13.5 * env * (0.78 + 0.5 * n1); fu = np.maximum(fu, dentro * np.clip((g - np.abs(d)) / 3.0, 0, 1))
        for s_ in (-1, 1): c = d * s_ - g - 9 * env; mo = np.maximum(mo, dentro * np.exp(-(c / (8.5 * env + 1)) ** 2) * np.clip(1.5 * n2 + 0.9 * n1 - 0.55, 0, 1) * np.minimum(1, env * 1.4))
        for _ in range(26): ty = rng.uniform(0.03, 1.02); py = y0 + ty * L; px = float(np.interp(py, np.arange(h), xc[:, 0])) + rng.choice((-1, 1)) * rng.uniform(16, 52); q = rng.uniform(1.8, 5.5); mo = np.maximum(mo, np.clip((q - np.hypot(xx - px, (yy - py))) / 1.4, 0, 1) * 0.9)
    cor = np.array([150, 131, 106], np.float32) * (0.72 + 0.5 * n2)[..., None]; cor = cor * (1 - fu[..., None]) + np.array([22, 17, 13], np.float32) * fu[..., None]; sombra = np.roll(np.roll(mo, 5, 0), 4, 1) * (1 - mo) * 0.55; a = np.maximum(np.maximum(fu * 0.96, mo * 0.92), sombra); cor = np.where((sombra > np.maximum(fu, mo))[..., None], np.array([20, 16, 12], np.float32), cor)
    im = np.zeros((h, w, 4), np.float32); im[..., :3] = np.clip(cor, 0, 255); im[..., 3] = np.clip(a, 0, 1) * 255; salva(Image.fromarray(im.astype(np.uint8)), "unhas_terra.png")


def fuligem():
    """Alguém queimado na superfície: em pé (parede) e caído (chão). O contorno é o de um corpo de verdade, com roupa (tools/blender/sombras.py -- corpos): quase inteiro no miolo, esfumaçado na borda, e a fumaça sobe."""
    for nome, corpo, w, h in (("vulto_parede.png", "corpo_pe.png", 760, 1700), ("vulto_chao.png", "corpo_caido.png", 1240, 1800)):
        c = Image.open(os.path.join(RAIZ, "build", "tex", corpo)).getchannel("A"); c = c.crop(c.getbbox()); k = min(0.80 * w / c.width, 0.88 * h / c.height); c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS); m = Image.new("L", (w, h), 0); m.paste(c, ((w - c.width) // 2, (h - c.height) // 2 + 20))
        a = np.asarray(m, np.float32) / 255; n = ruido(w, h, 8, 31); n2 = ruido(w, h, 44, 32, 3); a = np.clip(_suave(a, 4) * 0.85 + _suave(a, 34) * 0.50, 0, 1) * np.clip(0.62 + (n - 0.35) * 1.4, 0.28, 1) * (0.76 + 0.45 * n2); esc = _suave(np.roll(a, -60, 0), 55) * 0.32
        yy, xx = np.mgrid[0:h, 0:w]; b = np.clip(np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / 50, 0, 1); rgba(np.clip(a + esc, 0, 0.97) * b, (19, 17, 16), nome)


def garras():
    """Quatro unhas que desceram a parede, três vezes: sulcos que rasgam o papel e entram no reboco. O fundo é escuro, o reboco quebra em lascas (mais de um lado que do outro), e aqui e ali uma tira de papel se solta e enrola."""
    w, h = 1100, 1700; rng = np.random.default_rng(8); fundo, reb, claro, escuro, som = (np.zeros((h, w), np.float32) for _ in range(5)); n = 520; t = np.linspace(0, 1, n)
    def onda(passos, forca_): return np.interp(t, np.linspace(0, 1, passos), rng.random(passos)) * forca_                   # ruído macio ao longo do risco: muitos passos = miúdo
    def lascas(quantas, larg):                                                              # o reboco que saltou de um lado do risco: sobe de repente e morre devagar
        r = np.zeros(n)
        for _ in range(quantas): c, L, g = rng.uniform(0.06, 0.86), rng.uniform(0.008, 0.030), rng.uniform(0.35, 1.0) * larg; u = (t - c) / L; r = np.maximum(r, g * np.where(u < 0, np.clip(1 + u * 3.2, 0, 1), np.clip(1 - u, 0, 1) ** 0.7))
        return r
    def faixa(x, y, a, b):                                                                 # o que fica entre a beira esquerda (x − a) e a direita (x + b)
        im = Image.new("L", (w * 2, h * 2), 0); ImageDraw.Draw(im).polygon([(2 * (p - q), 2 * v) for p, q, v in zip(x, a, y)] + [(2 * (p + q), 2 * v) for p, q, v in zip(x[::-1], b[::-1], y[::-1])], fill=255); return np.asarray(im.resize((w, h), Image.BOX), np.float32) / 255
    for x0, y0, dx, L, gir in ((170, 70, 250, 1180, 0.0), (470, 330, 170, 1240, 0.4), (90, 760, 300, 820, 1.1)):
        for k in range(4):
            comp = L * (0.84, 1.0, 0.95, 0.74)[k]; f = np.minimum(1, 7 * t + 0.04) * np.minimum(1, 2.0 * (1 - t) + 0.01) * (0.78 + onda(9, 0.44)); y = y0 + (30, 0, 8, 46)[k] + comp * t
            x = x0 + k * (66 + 10 * gir) + dx * t ** 1.15 + 14 * np.sin(t * 2.6 + gir) + onda(26, 5.0) + onda(90, 2.2); fu = 6.2 * f
            a, b = (fu * 0.5 + 0.4 + onda(120, 2.2) * f for _ in range(2)); fundo = np.maximum(fundo, faixa(x, y, a, b)); s = rng.choice((-1, 1)); e = [a + (1.0 + onda(70, 3.6) + onda(230, 2.0) + lascas(q, 13)) * f for q in ((9, 4) if s < 0 else (4, 9))]; m = faixa(x, y, *e); reb = np.maximum(reb, m); som = np.maximum(som, m)
            for _ in range(int(rng.integers(1, 4))):                                           # a tira de papel: nasce fina na beira do risco, alarga e enrola na ponta; um lado pega luz, o outro fica na sombra
                i = int(rng.integers(40, n - 170)); c = int(rng.integers(46, 110)); q = np.linspace(0, 1, c); s = rng.choice((-1, 1)); bx = x[i:i + c] + s * (e[0] if s < 0 else e[1])[i:i + c]; lar = rng.uniform(7, 13) * np.sin(np.pi * np.minimum(1, 0.10 + q * 0.80)) ** 0.8; sai = s * rng.uniform(4, 13) * q ** 2; yy = y[i:i + c] + 5 * q
                p1, p2 = np.stack([bx + sai, yy], 1), np.stack([bx + sai + s * lar, yy + 2], 1); meio = p1 * 0.42 + p2 * 0.58
                for A, B, alvo in ((p1, meio, claro), (meio, p2, escuro)): im = Image.new("L", (w * 2, h * 2), 0); ImageDraw.Draw(im).polygon([tuple(v * 2) for v in A] + [tuple(v * 2) for v in B[::-1]], fill=255); np.maximum(alvo, np.asarray(im.resize((w, h), Image.BOX), np.float32) / 255, out=alvo)
    pap = np.maximum(claro, escuro); sombra = np.clip(_suave(np.roll(np.roll(np.maximum(som, pap), 4, 0), 3, 1), 3.5) * 0.55, 0, 1); g = 0.62 + 0.38 * ruido(w, h, 10, 6, 3); g2 = 0.55 + 0.45 * ruido(w, h, 60, 7, 2); fundo = _suave(fundo, 0.8); borda = np.clip(reb - np.roll(np.roll(reb, 3, 0), 2, 1), 0, 1)
    cor = np.zeros((h, w, 3), np.float32) + np.array([10, 9, 8]); mist = lambda c, v, k: c * (1 - k[..., None]) + np.array(v, np.float32) * k[..., None]
    cor = mist(cor, (150, 141, 124), reb); cor *= np.where(reb > 0.02, g * (0.75 + 0.25 * g2), 1)[..., None]; cor = mist(cor, (70, 64, 55), borda * 0.7); cor = mist(cor, (15, 12, 10), fundo * 0.95); cor = mist(cor, (188, 180, 162), claro); cor = mist(cor, (112, 106, 94), escuro)
    im = np.zeros((h, w, 4), np.float32); im[..., :3] = cor; im[..., 3] = np.clip(np.maximum(np.maximum(reb, pap), np.maximum(sombra, fundo)), 0, 1) * 255; salva(Image.fromarray(im.astype(np.uint8)), "garras.png")


def garranchos():
    """A parede do quarto do Davi coberta de rabisco preto de giz de cera, do chão até onde nenhuma criança alcança."""
    w, h = 1500, 1500; rnd = random.Random(17); m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    for k in range(15):
        cx, cy, R = rnd.uniform(140, w - 140), rnd.uniform(140, h - 140), rnd.uniform(70, 190); pts = []; a = rnd.uniform(0, 6); q = 0.0
        while q < 1: a += 0.33; q += 0.0042 * 190 / R; r = R * (0.15 + 0.85 * abs(math.sin(q * 9))) * rnd.uniform(0.86, 1.1); pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r * 0.92))
        d.line(pts, fill=255, width=rnd.choice((5, 7, 8)), joint="curve")
    for k in range(9):                                                                     # figuras compridas no meio dos rabiscos
        x, y, s = rnd.uniform(150, w - 150), rnd.uniform(250, h - 420), rnd.uniform(0.7, 1.3); d.ellipse((x - 26 * s, y - 60 * s, x + 26 * s, y), outline=255, width=8); d.line((x, y, x, y + 210 * s), fill=255, width=9); [d.line((x, y + 30 * s, x + q * 70 * s, y + 250 * s), fill=255, width=8) for q in (-1, 1)]; [d.line((x, y + 210 * s, x + q * 40 * s, y + 380 * s), fill=255, width=8) for q in (-1, 1)]
    a = np.asarray(m, np.float32) / 255; a = _suave(a, 0.9) * np.clip(0.35 + ruido(w, h, 170, 9, 2) * 1.1, 0, 1); rgba(a, (18, 16, 18), "garranchos.png")


def terra():
    """Barro trazido de fora: respingos, torrões e as marcas de quem pisou."""
    w, h = 1100, 1500; n = ruido(w, h, 6, 41); n2 = ruido(w, h, 60, 42, 3); yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot((xx - w / 2) / (w * 0.42), (yy - h / 2) / (h * 0.44)); a = np.clip((0.86 - r + (n - 0.5) * 1.2) * 5, 0, 1) * np.clip(n2 * 2.4 - 0.55, 0, 1); im = Image.fromarray((a * 255).astype(np.uint8)); d = ImageDraw.Draw(im); rnd = random.Random(6)
    for k in range(260): x, y, s = rnd.gauss(w / 2, w * 0.24), rnd.gauss(h / 2, h * 0.25), rnd.choice((2, 3, 4, 6, 9)); d.ellipse((x - s, y - s, x + s, y + s), fill=rnd.randint(170, 255))
    rgba(np.asarray(im.filter(ImageFilter.GaussianBlur(1.0)), np.float32) / 255 * 0.95, (38, 25, 16), "terra.png")


def escritos():
    from texturas import pintado
    pintado("NÃO|PARE DE|OLHAR", "escrito_cor.png", 1100, 1150, 330, 5, SANGUE, True, traco=13); pintado("13", "treze.png", 700, 620, 520, 9, SANGUE, True, traco=20); nao_olhe()


def nao_olhe():
    """Escrito no lençol do varal."""
    from texturas import pintado_dedo
    pintado_dedo([(" ", 90, 10, 10), ("NÃO", 400, 240, 60), ("OLHE", 400, 175, 60)], "nao_olhe.png", 1200, 1300, 12, SANGUE); p = os.path.join(RAIZ, "build", "tex", "nao_olhe.png"); im = Image.open(p).resize((880, 953), Image.LANCZOS); o = Image.new("RGBA", (960, 1080), (*SANGUE, 0)); o.paste(im, (40, 70)); o.save(p)


def retratos():
    """Os retratos da família (Rosa, Olavo, Célia), e a versão em que a pessoa saiu do quadro."""
    R = os.path.join(RAIZ, "build", "rostos")
    for nome, arq, cx in (("ret_rosa", "fan_rosa_61", (0.10, 0.02, 0.98, 0.98)), ("ret_rosa2", "fan_rosa_4", (0.12, 0.10, 0.90, 0.95)), ("ret_olavo", "fan_olavo_66", (0.06, 0.05, 0.94, 0.95)), ("ret_olavo2", "fan_olavo_33", (0.10, 0.04, 0.90, 0.90)), ("ret_celia", "celia_c", (0.08, 0.0, 0.92, 1.0)), ("ret_olavo3", "fan_olavo_7", (0.08, 0.04, 0.92, 0.92)),
                          ("ret_rosa3", "fan_rosa_16", (0.10, 0.03, 0.92, 0.70)), ("ret_vo", "paz_a", (0.0, 0.0, 1.0, 1.0)), ("ret_celia2", "celia_a", (0.04, 0.0, 0.96, 1.0))):
        im = Image.open(os.path.join(R, arq + ".png")).convert("L"); w, h = im.size; im = im.crop((int(cx[0] * w), int(cx[1] * h), int(cx[2] * w), int(cx[3] * h))); w, h = im.size; a = 0.77
        if w / h > a: q = int((w - h * a) / 2); im = im.crop((q, 0, w - q, h))
        else: q = int(h - w / a); im = im.crop((0, 0, w, h - q))
        W, H = 460, 600; g = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255; g = np.clip((g - np.quantile(g, 0.02)) / (np.quantile(g, 0.985) - np.quantile(g, 0.02)), 0, 1); yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / (W * 0.62), (yy - H * 0.46) / (H * 0.62)); vin = np.clip(1.25 - 0.75 * r ** 2.2, 0.18, 1)
        def tom(b): b = np.clip(0.07 + 0.80 * b * vin, 0, 1); return Image.fromarray((np.stack([b * 0.98, b * 0.88, b * 0.70], -1) * 255).astype(np.uint8))
        salva(tom(g), nome + ".png"); lado = np.concatenate([g[:, :int(W * 0.10)], g[:, -int(W * 0.10):]], 1); base = np.quantile(lado, 0.55, axis=1); base = np.convolve(np.pad(base, 60, mode="edge"), np.ones(121) / 121, "valid")[:, None]        # a parede do estúdio que ficou, com a sombra de quem estava ali
        s_ = np.exp(-(((xx - W / 2) / (W * 0.17)) ** 2 + ((yy - H * 0.60) / (H * 0.36)) ** 2) * 1.4); v = np.clip(base * (0.9 + 0.25 * ruido(W, H, 5, 8)) - 0.10 * s_, 0.04, 1); v = v + 0.05 * (np.random.default_rng(2).random((H, W)) - 0.5); salva(tom(v), nome + "_v.png")


def espelho():
    """O que aparece no espelho: ela, perto demais, saindo do escuro."""
    p = os.path.join(RAIZ, "build", "rostos", "fan_rosto_31.png"); g = np.asarray(Image.open(p).convert("L").resize((640, 640), Image.LANCZOS), np.float32) / 255; H, W = 960, 640; a = np.zeros((H, W), np.float32); a[150:790] = g; yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / (W * 0.46), (yy - 470) / (H * 0.36)); m = np.clip(1.35 - r ** 2.6, 0, 1); a = np.clip(a * 1.15, 0, 1); q = np.stack([a, a, a, np.clip(m * 1.1, 0, 1) * np.clip(0.35 + a * 1.4, 0, 1)], -1); salva(Image.fromarray((q * 255).astype(np.uint8)), "espelho_ela.png")


def _sola():
    """A sola de um pé descalço (esquerdo), em milímetros acima do chão. Medida no modelo 3D do corpo: em tools/arte/pe_sola.png, 255 = encosta e 0 = 12 mm ou nada."""
    return (1 - np.asarray(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pe_sola.png")).convert("L"), np.float32) / 255) * 12


def pegada():
    """Rastro de pé descalço: molhado (escuro), de sal e de barro seco. O barro sai em três gastos, do primeiro passo ao último."""
    z = _sola(); h, w = z.shape; f = lambda e, k: ruido(w, h, e, k); z = z + (f(26, 3) - 0.5) * 2.2; cheio = lambda ate, borda: _suave(np.clip((ate - z) / borda, 0, 1), 1.6)
    a = cheio(6.4, 1.8); beira = np.clip(a - cheio(4.6, 2.2), 0, 1); rgba(np.clip(a * (0.50 + 0.55 * f(14, 5)) + beira * 0.35, 0, 1), (26, 18, 13), "pegada.png")      # a água seca do meio para a beira: o contorno fica mais escuro
    rnd = np.random.default_rng(21); gr = _suave((rnd.random((h, w)) < 0.30).astype(np.float32), 1.1); gr = np.clip((gr - 0.20) / 0.20, 0, 1); s_ = cheio(6.8, 2.6) * np.clip(0.25 + 1.1 * f(20, 9), 0, 1); rgba(np.clip(s_ * (0.35 + 0.95 * gr), 0, 1), (214, 210, 200), "pegada_sal.png")
    for k, (gasto, ate) in enumerate(((0.10, 7.4), (0.36, 6.4), (0.60, 5.4))):              # barro: placas que descascam, rachas finas e a beira grossa que espirrou para fora
        a = cheio(ate, 1.5); t = 0.55 * f(10, 30 + k) + 0.30 * f(34, 40 + k) + 0.15 * f(110, 50 + k); t = (t - t.min()) / np.ptp(t); falta = np.clip((gasto + 0.30 * (z > ate - 2.2) - t) / 0.10, 0, 1); r = np.abs(f(22, 60 + k) - f(23, 70 + k)); racha = np.clip(1 - r / 0.018, 0, 1) * 0.8
        fora = np.clip(cheio(ate + 2.6, 1.4) - a, 0, 1) * np.clip((f(40, 80 + k) - 0.62) / 0.10, 0, 1); al = np.clip(a * (1 - falta) * (1 - racha) + 0.7 * fora, 0, 1) * (1 - 0.25 * k)
        lu = 0.62 + 0.55 * f(48, 90 + k) - 0.20 * np.clip((z - 2.5) / 3, 0, 1); im = np.zeros((h, w, 4), np.uint8); im[..., :3] = np.clip(np.array((172, 152, 126), np.float32) * lu[..., None], 0, 255); im[..., 3] = (al * 255).astype(np.uint8); salva(Image.fromarray(im), f"pegada_barro_{k}.png")


def umido():
    """A pedra escurecida em volta de um pé que passou pingando: beira irregular, respingos soltos, mais escura no meio."""
    w, h = 320, 480; yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot((xx - w / 2) / (w * 0.40), (yy - h / 2) / (h * 0.41)); n = 0.60 * ruido(w, h, 5, 201) + 0.40 * ruido(w, h, 17, 202); a = np.clip((1.10 - r - (n - 0.5) * 1.15) / 0.20, 0, 1); rnd = np.random.default_rng(8)
    for _ in range(46): t = rnd.uniform(0, 6.28); d = rnd.uniform(0.82, 1.18); cx, cy, q = w / 2 + math.cos(t) * d * w * 0.40, h / 2 + math.sin(t) * d * h * 0.40, rnd.uniform(2.0, 7.5); a = np.maximum(a, np.clip((q - np.hypot(xx - cx, yy - cy)) / 1.6, 0, 1))
    m = np.clip(np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / 6, 0, 1); rgba(a * m * (0.34 + 0.16 * n), (20, 15, 12), "umido.png")


def saco_sal():
    """Frente do saco de sal grosso: algodão cru, carimbo azul gasto. Letra grande: na câmera o saco tem uns 50 pontos de altura."""
    w, h = 460, 540; n = ruido(w, h, 9, 31); n2 = ruido(w, h, 90, 32, 3); base = np.array((196, 184, 156), np.float32) * (0.80 + 0.26 * n + 0.10 * (n2 - 0.5))[..., None]; yy, xx = np.mgrid[0:h, 0:w]
    base *= (1 - 0.06 * ((xx // 3 + yy // 3) % 2))[..., None]; m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    for txt, y, t in (("SAL", 134, 190), ("GROSSO", 318, 84)):
        f = fonte("DejaVuSansMono-Bold", t); b = d.textbbox((0, 0), txt, font=f); d.text(((w - b[2] + b[0]) / 2 - b[0], y - b[1]), txt, fill=255, font=f, stroke_width=4 if t > 100 else 1, stroke_fill=255)
    d.rectangle((70, 96, 390, 108), fill=255); d.rectangle((70, 412, 390, 424), fill=255); a = np.asarray(m.filter(ImageFilter.GaussianBlur(1.0)), np.float32) / 255 * np.clip(0.70 + (n2 - 0.35) * 1.1, 0.45, 1); im = base * (1 - a[..., None]) + np.array((28, 42, 92), np.float32) * a[..., None]
    salva(Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)), "saco_sal.png")


def fora_noite():
    """O que se vê pelas janelas: céu de lua com nuvem rala, a copa pelada de uma árvore, o telhado do vizinho, o poste e o muro. Sem nada que pareça gente."""
    w, h = 1800, 1400; yy = np.linspace(0, 1, h)[:, None]; n = ruido(w, h, 4, 61); n2 = ruido(w, h, 14, 62, 4); ceu = 0.44 + 0.40 * yy ** 1.3 + 0.26 * (n - 0.5) + 0.10 * (n2 - 0.5); x0, y0 = 0.36 * w, 0.20 * h; xx, yy2 = np.meshgrid(np.arange(w), np.arange(h)); ceu = ceu + 0.30 * np.exp(-(((xx - x0) / 260.0) ** 2 + ((yy2 - y0) / 230.0) ** 2))
    im = Image.fromarray((np.clip(ceu, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); rnd = random.Random(17); d.ellipse((x0 - 40, y0 - 40, x0 + 40, y0 + 40), fill=250)
    longe = [(0, h)] + [(x, h * (0.735 + 0.025 * math.sin(x / 190.0) + 0.012 * math.sin(x / 47.0 + 1))) for x in range(0, w + 40, 20)] + [(w, h)]; d.polygon(longe, fill=92)                                 # mato no horizonte
    d.polygon([(1080, h * 0.70), (1270, h * 0.575), (1560, h * 0.575), (1760, h * 0.70)], fill=58); d.rectangle((1110, h * 0.70, 1730, h), fill=74); d.rectangle((1470, h * 0.535, 1516, h * 0.60), fill=54)       # a casa ao lado
    d.line((760, h, 772, h * 0.33), fill=40, width=17); d.line((690, h * 0.375, 852, h * 0.365), fill=40, width=11)
    for k, y in enumerate((0.352, 0.358, 0.366)): d.line([(772 + (x - 772), h * (y + 0.05 * math.sin(math.pi * min(1, abs(x - 772) / 900.0)) * 0.6)) for x in range(0, w, 25)], fill=62, width=3)
    d.rectangle((0, h * 0.885, w, h), fill=44); [d.line((x, h * 0.885, x + 2, h), fill=34, width=3) for x in range(0, w, 74)]                                                                                    # o muro do quintal

    def galho(x, y, a, c, e):
        if c < 14 or e < 1: return
        x2, y2 = x + math.cos(a) * c, y - math.sin(a) * c; d.line((x, y, x2, y2), fill=26, width=max(2, int(e))); d.ellipse((x2 - e / 2, y2 - e / 2, x2 + e / 2, y2 + e / 2), fill=26); m = 2 if e > 5 or rnd.random() < 0.8 else 1
        for k in range(m + (rnd.random() < 0.35)): galho(x2, y2, a + rnd.uniform(-0.62, 0.62) + (0.05 if a < 1.57 else -0.05), c * rnd.uniform(0.68, 0.90), e * rnd.uniform(0.58, 0.76))
    galho(250, h, 1.50, 330, 58); galho(230, h * 0.72, 2.1, 190, 24); galho(1700, h, 1.72, 300, 40)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(2.2)), np.float32) / 255; salva(Image.fromarray((np.clip(np.stack([a * 0.94, a * 0.97, a], -1), 0, 1) * 255).astype(np.uint8)), "fora_noite.png")


def _fios(a, xs, y0, comp, larg, rnd):
    for x in xs: _fio(a, x + rnd.uniform(-14, 14), y0, rnd.uniform(*comp), rnd.uniform(*larg), rnd)


def rosto_parede():
    """O rosto que a umidade desenhou: cabelo comprido escuro em volta, dois buracos e a boca aberta. Lê-se do outro lado do quarto."""
    w, h = 900, 1200; yy, xx = np.mgrid[0:h, 0:w]; x = (xx - w / 2) / (w / 2) + (ruido(w, h, 9, 5, 5) - 0.5) * 0.13; y = (yy - h / 2) / (h / 2) + (ruido(w, h, 9, 8, 5) - 0.5) * 0.11; rnd = random.Random(31)
    e = lambda cx, cy, rx, ry, p=2: np.exp(-(np.abs((x - cx) / rx) ** p + np.abs((y - cy) / ry) ** p)); mecha = 0.62 + 0.62 * ruido(w, 40, 60, 3, 3)[20][None, :] * (0.7 + 0.6 * ruido(w, h, 12, 4, 4))
    cab = np.maximum(e(0, -0.20, 0.74, 0.66, 5), np.maximum(e(-0.56, 0.36, 0.21, 0.60, 4), e(0.56, 0.32, 0.21, 0.56, 4))); f = e(0, 0.06, 0.45, 0.66, 5); a = 0.90 * cab * mecha * (1 - f) + 0.13 * f
    for s in (-1, 1): a = a + 0.95 * e(s * 0.20, -0.10, 0.125, 0.105, 3) + 0.34 * e(s * 0.20, -0.25, 0.17, 0.06) + 0.34 * e(s * 0.31, 0.25, 0.07, 0.24) + 0.40 * e(s * 0.045, 0.135, 0.032, 0.030)
    a = np.clip(a + 0.97 * e(0, 0.42, 0.135, 0.215, 3), 0, 1).astype(np.float32); furo = np.clip(1.7 * (e(-0.20, -0.10, 0.125, 0.105, 3) + e(0.20, -0.10, 0.125, 0.105, 3) + e(0, 0.42, 0.135, 0.215, 3)), 0, 1); _fios(a, [w * (0.5 + 0.5 * u) for u in (-0.22, -0.17, 0.18, 0.23)], int(h * 0.47), (160, 420), (4, 8), rnd); _fios(a, [w * (0.5 + 0.5 * u) for u in (-0.07, 0.0, 0.06)], int(h * 0.76), (120, 270), (6, 11), rnd)
    borda = np.clip(np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / 60, 0, 1); rgba(np.maximum(_suave(a * (0.80 + 0.30 * ruido(w, h, 30, 6, 4)) * borda, 2.2) * 0.96, _suave(furo.astype(np.float32), 3) * 0.99), (22, 17, 14), "rosto_parede.png")


def sangue_quadro():
    """Sai de trás do retrato e desce até o rodapé: poucos fios, grossos, que a câmera consegue ver do outro lado do quarto."""
    w, h = 1200, 1500; rnd = random.Random(8); a = np.zeros((h, w), np.float32); topo = 190 + 90 * ruido(w, 8, 7, 4)[0] + 40 * np.sin(np.arange(w) * 0.021)
    yy, xx = np.mgrid[0:h, 0:w]; k = np.clip((yy - 100) / 190, 0, 1); meia = 0.195 + 0.165 * k * k * (3 - 2 * k) + 0.03 * (ruido(w, h, 9, 14, 3) - 0.5) * k; a[(np.abs(xx / w - 0.5) < meia) & (yy < topo[None, :])] = 1

    def desce(us, comp, larg):                                                           # cada fio nasce onde a poça já chegou
        for u in us:
            x = int(w * u); ys = np.where(a[:, x] > 0.5)[0]
            if len(ys): y0 = int(ys.min()) + 12; _fio(a, x, y0, min(rnd.uniform(*comp), h - y0 - 40), rnd.uniform(*larg), rnd)
    desce((0.16, 0.20, 0.25, 0.30, 0.355, 0.41, 0.45, 0.50, 0.54, 0.585, 0.635, 0.68, 0.73, 0.78, 0.83), (520, 1330), (11, 27)); desce([rnd.uniform(0.17, 0.83) for _ in range(12)], (300, 900), (6, 11))
    rgba(_suave(a, 1.8) * (0.93 + 0.07 * ruido(w, h, 40, 5, 2)), SANGUE, "sangue_quadro.png")


def treze_grande():
    """O número pintado com a mão, do tamanho de uma pessoa agachada."""
    w, h = 1100, 900; rnd = random.Random(6); m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); g = 58
    def traco(P):
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            for k in range(41): t = k / 40; r = g * (0.92 + 0.10 * math.sin((x0 + y0) * 0.02 + t * 5)); x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    traco([(150, 210), (255, 105), (262, 300), (250, 520)])
    c = lambda cx, cy, rx, ry, a0, a1: [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / 18)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / 18))) for k in range(19)]
    traco(c(760, 200, 165, 115, 200, 440)); traco(c(750, 415, 185, 125, 280, 520))
    a = np.asarray(m, np.float32) / 255; n = ruido(w, h, 22, 9); seco = np.clip((ruido(w, h, 60, 4, 3) - 0.22) * 5, 0.45, 1); a = a * np.clip((n - 0.20) * 7, 0.55, 1) * seco; xs = np.where(a.max(0) > 0.6)[0]
    for k in range(20): x = int(rnd.choice(list(xs))); y0 = int(np.where(a[:, x] > 0.6)[0].max()); _fio(a, x, y0 - 6, min(rnd.uniform(60, 330), h - y0 - 30), rnd.uniform(5, 13), rnd)
    rgba(_suave(a, 1.6), SANGUE, "treze_grande.png")


def fora_muro():
    """O que a janela do banheiro vê: o muro de pedra do vizinho a um metro dali, o cano da caixa-d'água, a trepadeira e uma tira de céu."""
    w, h = 700, 760; D_ = os.path.join(RAIZ, "build", "ativos", "texturas", "old_stone_wall"); q = 900; pega = lambda a: np.asarray(Image.open(os.path.join(D_, a)).convert("RGB").resize((q, q), Image.LANCZOS), np.float32)[60:60 + h, 40:40 + w] / 255
    c = pega("cor.jpg") @ np.array([0.21, 0.72, 0.07], np.float32); n_ = pega("normal.jpg") * 2 - 1; l = np.array([-0.55, 0.62, 0.56]); s = np.clip((n_ * l).sum(-1), 0, 1.4); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); yy /= h; xx /= w
    a = np.clip(c * (0.28 + 1.05 * s) * (1.25 - 0.95 * yy), 0, 1); topo = 0.225 + 0.012 * np.sin(xx * 9) + 0.006 * np.sin(xx * 31); nv = ruido(w, h, 4, 71); ceu = 0.50 + 0.30 * (nv - 0.5) + 0.25 * np.exp(-((xx - 0.18) ** 2 / 0.05 + (yy - 0.05) ** 2 / 0.02)); a = np.where(yy < topo, ceu, a)
    b_ = (yy >= topo) & (yy < topo + 0.045); a = np.where(b_, 0.40 - 3.4 * (yy - topo) + 0.10 * (ruido(w, h, 30, 72) - 0.5), a); a = np.where((yy >= topo + 0.045) & (yy < topo + 0.085), a * 0.42, a)                      # a pedra de cima do muro e a sombra dela
    x0 = 0.70; r_ = 0.030; d = (xx - x0) / r_; a = np.where((np.abs(xx - x0 - 0.052) < r_ * 1.1) & (yy >= topo), a * 0.45, a); a = np.where(np.abs(d) < 1, 0.10 + 0.34 * np.sqrt(np.clip(1 - (d + 0.35) ** 2, 0, 1)), a)                                 # o cano e a sombra
    for y in (0.40, 0.80): a = np.where((np.abs(d) < 1.35) & (np.abs(yy - y) < 0.013), 0.16 + 0.22 * np.sqrt(np.clip(1 - (d / 1.35 + 0.3) ** 2, 0, 1)), a)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); dr = ImageDraw.Draw(im); rnd = random.Random(23)
    for i in range(420):                                                              # a trepadeira desce do alto, à esquerda
        x = rnd.uniform(0, 0.36) ** 1.0 * w; y = h * (0.20 + rnd.random() ** 1.7 * (0.55 - x / w)); e = rnd.uniform(5, 12); g_ = rnd.randint(26, 74); t = rnd.uniform(0, 3.14); dr.polygon([(x + e * math.cos(t + k) * (1.0 if j % 2 else 0.55), y + e * math.sin(t + k) * (1.0 if j % 2 else 0.55)) for j, k in enumerate(np.linspace(0, 6.28, 7)[:-1])], fill=g_)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(0.9)), np.float32) / 255; salva(Image.fromarray((np.clip(np.stack([a * 0.94, a * 0.97, a], -1), 0, 1) * 255).astype(np.uint8)), "fora_muro.png")


TUDO = dict(fora_muro=fora_muro, sangue_porta=sangue_porta, sangue_pia=sangue_pia, sangue_toalha=sangue_toalha, sangue_cabeca=sangue_cabeca, sangue_altar=sangue_altar, sangue_poco=sangue_poco, unhas=unhas, fora_noite=fora_noite, saco_sal=saco_sal, nao_olhe=nao_olhe, pegada=pegada, umido=umido, tapete_vo=tapete_vo, cobertor=cobertor, vigias_de_frente=vigias_de_frente, ele_sobe=ele_sobe, colcha_croche=colcha_croche, chita=chita, retratos=retratos, espelho=espelho, tapetes=tapetes, mostrador=mostrador, mostrador_cozinha=mostrador_cozinha, calendario=calendario, lousas=lousas, televisao=televisao, sangue_parede=sangue_parede, sangue_poca=sangue_poca, sangue_arrasto=sangue_arrasto, fuligem=fuligem, garras=garras, garranchos=garranchos, terra=terra, escritos=escritos, rosto_parede=rosto_parede, sangue_quadro=sangue_quadro, treze_grande=treze_grande)
if __name__ == "__main__":
    for n in sys.argv[1:] or TUDO: TUDO[n]()
