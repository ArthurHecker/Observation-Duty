#!/usr/bin/env python3
"""Rodada 7: placas, papéis e marcas da guarita vista da rua (CAM 0) e da frente (CAM 1). Saída: build/tex/r7_guarita_*.png.
    python3 tools/arte/r7_guarita.py [nome…]"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from texturas import *
from texturas_gua import gasto

NEG = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


TEX_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "build", "tex")


def _f(t, arq=NEG): return ImageFont.truetype(arq, t)


def grava(im, nome): salva(im, "r7_guarita_%s.png" % nome)


# ── a guarita parada ────────────────────────────────────────────────
def placa13():
    """Placa esmaltada, funda e escura, com o 13 branco: o número do posto."""
    w, h = 660, 460; im = Image.new("RGB", (w, h), (18, 26, 52)); d = ImageDraw.Draw(im); d.rounded_rectangle((16, 16, w - 17, h - 17), 34, outline=(232, 230, 220), width=14)
    d.text((w / 2, h / 2 + 4), "13", font=_f(350), fill=(236, 234, 224), anchor="mm"); im = im.filter(ImageFilter.GaussianBlur(0.8)); a = np.asarray(im, np.float32); n = ruido(w, h, 9, 4); n2 = ruido(w, h, 60, 7)
    falha = np.clip((n - 0.63) * 14, 0, 1) * np.clip((n2 - 0.40) * 6, 0, 1); a = a * (1 - falha[..., None]) + np.array((58, 36, 24), np.float32) * falha[..., None]; a *= (0.90 + 0.14 * n2)[..., None]; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for x in (44, w - 44):
        for y in (44, h - 44): d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(70, 62, 54)); d.line((x - 6, y - 5, x + 6, y + 5), fill=(24, 20, 18), width=3)
    grava(im, "13")


def medidor():
    """O mostrador do relógio de luz: visor de números, escala e ponteiro."""
    s = 560; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = s / 2; d.ellipse((4, 4, s - 5, s - 5), fill=(222, 218, 204, 255), outline=(40, 38, 36, 255), width=16)
    for k in range(41):
        a = math.radians(200 + 140 * k / 40); r0 = 226 if k % 5 else 206; d.line((c + math.cos(a) * r0, c + math.sin(a) * r0, c + math.cos(a) * 240, c + math.sin(a) * 240), fill=(30, 28, 28, 255), width=4 if k % 5 else 8)
    d.rectangle((118, 262, 442, 344), fill=(16, 16, 18, 255)); [d.rectangle((126 + k * 63, 270, 126 + k * 63 + 54, 336), fill=(34, 34, 38, 255) if k < 4 else (150, 30, 24, 255)) for k in range(5)]
    for k, t in enumerate("19513"): d.text((153 + k * 63, 303), t, font=_f(50), fill=(240, 238, 230, 255), anchor="mm")
    d.text((c, 398), "kWh", font=_f(52), fill=(28, 28, 30, 255), anchor="mm"); d.rounded_rectangle((150, 440, 410, 470), 8, fill=(60, 58, 56, 255)); d.rectangle((262, 440, 292, 470), fill=(150, 30, 24, 255)); grava(im, "medidor")


# ── roupa ──────────────────────────────────────────────────────────
def estampa():
    """O vestido da Célia: folhas claras em cima de fundo escuro, emendando nas beiras."""
    s = 1024; sup = 2; S = s * sup; im = Image.new("RGB", (S, S), (34, 36, 44)); d = ImageDraw.Draw(im); r = random.Random(12)

    def folha(x, y, a, c, l, cor):
        P = [(t, l * math.sin(math.pi * t ** 0.8)) for t in [k / 14 for k in range(15)]]; pts = [(q[0] * c, q[1]) for q in P] + [(q[0] * c, -q[1]) for q in reversed(P)]; ca, sa = math.cos(a), math.sin(a)
        for ox in (-S, 0, S):
            for oy in (-S, 0, S): d.polygon([(x + ox + u * ca - v * sa, y + oy + u * sa + v * ca) for u, v in pts], fill=cor); d.line([(x + ox, y + oy), (x + ox + c * ca, y + oy + c * sa)], fill=(60, 62, 70), width=4)
    for _ in range(46):
        x, y, a0 = r.uniform(0, S), r.uniform(0, S), r.uniform(0, 6.28); k = r.choice((3, 5, 5, 7)); cor = r.choice(((226, 220, 204), (208, 200, 184), (170, 166, 160)))
        for i in range(k): folha(x, y, a0 + (i - (k - 1) / 2) * 0.62, r.uniform(120, 200), r.uniform(20, 34), cor)
    for _ in range(90):
        x, y, q = r.uniform(0, S), r.uniform(0, S), r.uniform(8, 18); [d.ellipse((x + ox - q, y + oy - q, x + ox + q, y + oy + q), fill=(190, 184, 172)) for ox in (-S, 0, S) for oy in (-S, 0, S)]
    grava(im.resize((s, s), Image.LANCZOS), "estampa")


# ── o que aparece ──────────────────────────────────────────────────
def placa14():
    """A mesma placa, mais nova, com o número do próximo."""
    w, h = 660, 460; im = Image.new("RGB", (w, h), (18, 26, 52)); d = ImageDraw.Draw(im); d.rounded_rectangle((16, 16, w - 17, h - 17), 34, outline=(238, 236, 228), width=14); d.text((w / 2, h / 2 + 4), "14", font=_f(350), fill=(242, 240, 232), anchor="mm")
    for x in (44, w - 44):
        for y in (44, h - 44): d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(150, 146, 136))
    grava(im.filter(ImageFilter.GaussianBlur(0.8)), "14")


def fotos():
    """Dez fotos de revelação na hora, todas de você, de costas, na cadeira: cada uma tirada de mais perto que a anterior. A última é a sua nuca."""
    o = Image.open(os.path.join(TEX_, "vigia_4.png")).convert("L"); q = o.crop((34, 34, 364, 400)); w, h = q.size; cx, cy = w * 0.445, h * 0.285
    for k in range(10):
        z = 1.0 + 0.36 * k; l, a = w / z, h / z; x0 = min(max(cx - l / 2, 0), w - l); y0 = min(max(cy - a * 0.50, 0), h - a); t = q.resize((400, 444), Image.BICUBIC, (x0, y0, x0 + l, y0 + a)); t = Image.eval(t, lambda v: int(min(255, 255 * (v / 255) ** 0.85 * 1.0))); im = Image.new("L", (460, 560), 226); im.paste(t, (30, 30)); d = ImageDraw.Draw(im); d.rectangle((29, 29, 430, 474), outline=120, width=2); d.ellipse((222, 8, 238, 24), fill=40); grava(im.convert("RGB"), "foto_%d" % k)


def vira():
    """VIRA, riscado na madeira com a unha até aparecer o miolo claro: um traço a mais em cada quadro (r7_guarita_vira_0 a _7)."""
    W, H = 1400, 900; r = random.Random(5); T = [[(110, 150), (235, 740)], [(360, 130), (238, 745)], [(520, 160), (505, 735)], [(690, 745), (700, 150)], [(700, 160), (930, 215), (925, 385), (705, 440)], [(735, 440), (940, 760)], [(1030, 755), (1165, 140)], [(1168, 145), (1310, 760)], [(1075, 520), (1275, 500)]]; im = Image.new("L", (W, H), 0); cl = Image.new("L", (W, H), 0); out = []
    for tr in T:
        for k in range(5):                                                              # cinco unhas, cada uma no seu sulco
            dx, dy = (k - 2) * 15 + r.uniform(-4, 4), r.uniform(-16, 16); P = []
            for (x0, y0), (x1, y1) in zip(tr, tr[1:]):
                for i in range(26): t = i / 25; P.append((x0 + (x1 - x0) * t + dx + r.gauss(0, 1.7), y0 + (y1 - y0) * t + dy * (0.4 + t) + r.gauss(0, 1.7)))
            d, e = ImageDraw.Draw(im), ImageDraw.Draw(cl); n = len(P)
            for i in range(n - 1): g = int(5 + 10 * math.sin(math.pi * min(1, 0.12 + i / n)) + r.uniform(-1, 2)); d.line((P[i], P[i + 1]), fill=255, width=g); e.line(((P[i][0] + 5, P[i][1] + 2), (P[i + 1][0] + 5, P[i + 1][1] + 2)), fill=255, width=g + 5)
        out.append((im.copy(), cl.copy()))
    for k, j in enumerate((0, 1, 2, 3, 4, 5, 7, 8)):
        a, c = (np.asarray(x.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255 for x in out[j]); c = np.clip(c - a, 0, 1); al = np.clip(a * 0.94 + c * 0.80, 0, 1); cor = (np.array((222, 194, 152), np.float32) * (a * 0.94)[..., None] + np.array((18, 11, 8), np.float32) * (c * 0.80)[..., None]) / np.maximum(al, 1e-3)[..., None]; grava(Image.fromarray(np.dstack([cor, al * 255]).clip(0, 255).astype(np.uint8), "RGBA"), "vira_%d" % k)


BASICOS = dict(placa13=placa13, medidor=medidor)
TUDO = dict(BASICOS, estampa=estampa, placa14=placa14, fotos=fotos, vira=vira)

if __name__ == "__main__":
    for n in (sys.argv[1:] or TUDO): TUDO[n]()
