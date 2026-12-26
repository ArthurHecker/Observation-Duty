#!/usr/bin/env python3
"""Imagens do Corredor da rodada 7 (build/tex/r7_corredor_*.png): o letreiro e as plaquinhas do quadro de chaves, os olhos dos cacos, a renda do véu e a sombra do gato.
    python3 tools/arte/r7_corredor.py [nome …]"""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
T = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "build", "tex")
def fonte(tam, *nomes):
    for n in nomes + ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"):
        if os.path.isfile(n): return ImageFont.truetype(n, tam)
def poe(im, nome): im.save(os.path.join(T, "r7_corredor_" + nome + ".png")); print("r7_corredor_" + nome, im.size)


def chaves():
    """CHAVES pintado à mão no alto do quadro, e uma plaquinha para cada gancho."""
    f = fonte(118); im = Image.new("RGBA", (700, 140), (20, 14, 10, 0)); d = ImageDraw.Draw(im); x = 0; tx = "CHAVES"; ls = [d.textlength(c, font=f) for c in tx]; e = (700 - sum(ls) - 20) / (len(tx) - 1); x = 10
    for c, l in zip(tx, ls): d.text((x, 0), c, font=f, fill=(20, 14, 10, 255)); x += l + e
    poe(im, "chaves")
    for k, n in enumerate(("SALA", "VÓ", "DAVI", "SÓTÃO", "PORÃO")):
        im = Image.new("RGB", (270, 120), (206, 198, 176)); d = ImageDraw.Draw(im); d.rectangle([5, 5, 264, 114], outline=(60, 48, 36), width=5); t = 84
        while ImageDraw.Draw(im).textlength(n, font=fonte(t)) > 232: t -= 2
        g = fonte(t); b = d.textbbox((0, 0), n, font=g); d.text(((270 - b[2] - b[0]) / 2, (120 - b[3] - b[1]) / 2), n, font=g, fill=(18, 14, 12)); poe(im, "placa_%d" % k)


def veu_luto():
    """Filó preto do chapéu: rede fina com pontinhos e a barra de renda."""
    L_ = 768; im = Image.new("RGBA", (L_, L_), (16, 15, 16, 0)); a = Image.new("L", (L_, L_), 104); d = ImageDraw.Draw(a)
    for k in range(-L_, 2 * L_, 16): d.line([(k, 0), (k + L_, L_)], fill=142, width=2); d.line([(k, L_), (k + L_, 0)], fill=142, width=2)
    for i in range(14):
        for j in range(9): x, y = (i + 0.5 * (j % 2)) * 58 + 12, j * 70 + 40; d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=236)
    d.rectangle([0, 0, L_, 16], fill=244); d.rectangle([0, 700, L_, 712], fill=232)
    for k in range(0, L_ + 64, 64): d.ellipse([k - 34, 692, k + 34, 760], fill=226); d.ellipse([k - 13, 720, k + 13, 746], fill=120)
    m = Image.new("L", (L_, L_), 255); e = ImageDraw.Draw(m); e.rectangle([0, 728, L_, L_], fill=0); [e.ellipse([k - 34, 692, k + 34, 760], fill=255) for k in range(0, L_ + 64, 64)]
    im.putalpha(ImageChops.multiply(a, m)); poe(im, "veu_luto")


def sombra_gato():
    """A sombra que o gato faz: um homem em pé, de braços compridos. Os pés ficam embaixo (no gato), a cabeça em cima, já borrada pela distância."""
    E = 545; W, A = round(1.10 * E), round(2.33 * E); s = 3; im = Image.new("L", (W * s, A * s), 0); d = ImageDraw.Draw(im); X = lambda x: (W / 2 + x * E) * s; Y = lambda h: (A - 6 - h * (A - 30)) * s            # x em metros, h de 0 nos pés a 1 no alto da cabeça
    def forma(pts, espelha=True):
        d.polygon([(X(x), Y(h)) for x, h in pts], fill=255)
        if espelha: d.polygon([(X(-x), Y(h)) for x, h in pts], fill=255)
    forma([(0.030, 0.0), (0.135, 0.0), (0.128, 0.030), (0.118, 0.10), (0.130, 0.24), (0.140, 0.36), (0.160, 0.50), (0.0, 0.50), (0.006, 0.42), (0.030, 0.25), (0.036, 0.10)])
    forma([(0.0, 0.47), (0.160, 0.47), (0.150, 0.56), (0.142, 0.62), (0.165, 0.72), (0.225, 0.800), (0.205, 0.826), (0.110, 0.842), (0.060, 0.852), (0.054, 0.875), (0.0, 0.875)])
    forma([(0.190, 0.822), (0.232, 0.806), (0.262, 0.740), (0.276, 0.60), (0.292, 0.47), (0.300, 0.40), (0.330, 0.325), (0.316, 0.322), (0.300, 0.350), (0.306, 0.300), (0.290, 0.300), (0.282, 0.348), (0.276, 0.296), (0.260, 0.300), (0.262, 0.352), (0.244, 0.318), (0.234, 0.326), (0.250, 0.40), (0.244, 0.47), (0.226, 0.60), (0.200, 0.72)])
    d.ellipse([X(-0.098), Y(1.0), X(0.098), Y(0.855)], fill=255); im = im.resize((W, A), Image.LANCZOS); a, b = im.filter(ImageFilter.GaussianBlur(2.2)), im.filter(ImageFilter.GaussianBlur(7)); g = Image.linear_gradient("L").resize((W, A)); im = Image.composite(a, b, g).point(lambda v: round(v * 0.86)); o = Image.new("RGBA", (W, A), (16, 15, 14, 0)); o.putalpha(im); poe(o, "sombra_gato")


OLHOS = [("rostos/celia_a.png", (240, 202), 50), ("rostos/cracha_a.png", (309, 179), 50), ("tex/ret_celia.png", (277, 170), 43), ("rostos/cracha_b.png", (199, 192), 50), ("tex/vigia_frente_1.png", (105, 151), 72), ("rostos/celiap_a.png", (281, 192), 42),
         ("rostos/cracha_a.png", (211, 178), 50), ("tex/ret_celia.png", (361, 188), 43), ("rostos/celia_a.png", (358, 202), 50), ("tex/vigia_frente_1.png", (280, 151), 72), ("rostos/celiap_a.png", (199, 192), 42), ("rostos/cracha_b.png", (317, 188), 50)]


def olhos():
    """Doze olhos abertos, um para cada caco: recortes dos rostos da casa, todos com o mesmo claro e escuro."""
    B = os.path.dirname(T); rnd = random.Random(12)
    for k, (arq, (cx, cy), r) in enumerate(OLHOS):
        im = Image.open(os.path.join(B, arq)).convert("RGB").convert("L"); g = rnd.uniform(-13, 13); R_ = round(r * 1.6); q = im.crop((cx - R_, cy - R_, cx + R_, cy + R_)).resize((640, 640), Image.LANCZOS).rotate(g, Image.BICUBIC); q = q.crop((120, 120, 520, 520)).resize((320, 320), Image.LANCZOS); h = sorted(q.resize((40, 40)).getdata()); lo, hi = h[len(h) // 25], h[-len(h) // 40]; q = q.point(lambda v: max(10, min(238, round(14 + (v - lo) * 212 / max(1, hi - lo)))))
        med_ = sum(q.getdata()) / 102400; ga = math.log(0.47) / math.log(max(0.05, min(0.95, med_ / 255))); q = q.point(lambda v: round(255 * (v / 255) ** ga)); poe(q.convert("RGB"), "olho_%d" % k)


def veu_noiva():
    """O véu da noiva, de comprido: filó claro com flores bordadas e a barra de renda dos dois lados."""
    W, A = 640, 3400; a = Image.new("L", (W, A), 96); d = ImageDraw.Draw(a); rnd = random.Random(7); c = Image.new("L", (W, A), 172); e = ImageDraw.Draw(c)
    for k in range(-A, W + A, 11): d.line([(k, 0), (k + A, A)], fill=112, width=1); d.line([(k, A), (k + A, 0)], fill=112, width=1)
    def flor(x, y, r, f): [d.ellipse([x + r * 0.95 * math.cos(w) - r * 0.62, y + r * 0.95 * math.sin(w) - r * 0.62, x + r * 0.95 * math.cos(w) + r * 0.62, y + r * 0.95 * math.sin(w) + r * 0.62], fill=f) for w in [2 * math.pi * j / 5 for j in range(5)]]; d.ellipse([x - r * 0.36, y - r * 0.36, x + r * 0.36, y + r * 0.36], fill=70)
    for j in range(34):
        for i in range(4): flor(120 + i * 132 + (66 if j % 2 else 0) - 20, 60 + j * 100, 13 + rnd.randint(0, 5), 214)
    for y in range(20, A, 74):
        for x, s in ((46, 1), (W - 46, -1)): flor(x, y, 19, 240); d.line([(x + s * 22, y - 34), (x + s * 34, y), (x + s * 22, y + 34)], fill=226, width=5)
    m = Image.new("L", (W, A), 255); f = ImageDraw.Draw(m); f.rectangle([0, 0, 26, A], fill=0); f.rectangle([W - 26, 0, W, A], fill=0); [f.ellipse([x - 25, y - 38, x + 25, y + 38], fill=255) for y in range(20, A + 40, 74) for x in (26, W - 26)]; [d.arc([x - 24, y - 37, x + 24, y + 37], 0, 360, fill=246, width=5) for y in range(20, A + 40, 74) for x in (26, W - 26)]
    o = Image.merge("RGB", (c, c, c)).convert("RGBA"); o.putalpha(ImageChops.multiply(a, m)); poe(o, "veu_noiva")


if __name__ == "__main__":
    for n in sys.argv[1:] or ("chaves", "veu_luto", "sombra_gato", "olhos", "veu_noiva"): globals()[n]()
