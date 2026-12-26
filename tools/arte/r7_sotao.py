"""Imagens do Sótão (CAM 10): etiquetas das malas (1 a 12), a noite atrás da janela redonda, letreiros do baú e da caixa de Natal, jornal velho e a folha da máquina.
    python3 tools/arte/r7_sotao.py   → build/tex/r7_sotao_*.png"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(os.path.dirname(os.path.dirname(AQUI)), "build", "tex")
F = lambda n, t: ImageFont.truetype(n, t)
MAO, SERIFA, SERIFA_N, MAQ = os.path.join(AQUI, "fontes", "PatrickHand-Regular.ttf"), "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"


def nuvem(w, h, escala, semente, oitavas=5):
    """Ruído macio 0–1, do tamanho pedido."""
    rng = np.random.default_rng(semente); s = np.zeros((h, w)); a, t = 1.0, 0.0
    for k in range(oitavas):
        n = max(2, int(max(w, h) / escala * 2 ** k)); g = Image.fromarray((rng.random((max(2, n * h // max(w, h) + 2), max(2, n * w // max(w, h) + 2))) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC); s += a * np.asarray(g, float) / 255; t += a; a *= 0.55
    s /= t; return (s - s.min()) / (s.max() - s.min())


def papel(w, h, cor, semente, sujo=0.3):
    """Papel velho: manchas largas, fibra fina e beirada escurecida."""
    n = nuvem(w, h, 160, semente); f = nuvem(w, h, 5, semente + 1, 2); y, x = np.mgrid[0:h, 0:w]; b = np.minimum(np.minimum(x, w - 1 - x) / w, np.minimum(y, h - 1 - y) / h * h / w); b = np.clip(b / 0.07, 0, 1)
    k = (1 - sujo * np.clip((n - 0.45) * 2.2, 0, 1)) * (0.94 + 0.10 * f) * (0.80 + 0.20 * b); return Image.fromarray(np.clip(np.array(cor)[None, None] * k[..., None], 0, 255).astype(np.uint8)).convert("RGBA")


def etiquetas():
    """Doze etiquetas de despacho (4 × 3): cartão cru, ilhós e o número à mão, em tinta grossa."""
    W, H = 300, 360; a = Image.new("RGBA", (W * 4, H * 3))
    for i in range(12):
        c = papel(W, H, (214, 202, 170), 40 + i, 0.32); d = ImageDraw.Draw(c); r = random.Random(i); s = str(i + 1); f = F(MAO, 372 if len(s) == 1 else 330); g = Image.new("L", (W * 2, H)); e = ImageDraw.Draw(g); b = e.textbbox((0, 0), s, font=f, stroke_width=10); e.text(((W * 2 - b[2] - b[0]) / 2, 214 - (b[3] + b[1]) / 2), s, font=f, fill=255, stroke_width=10); k = min(1.0, 246 / (b[2] - b[0])); g = g.resize((round(W * 2 * k), H), Image.LANCZOS); t = Image.new("L", (W, H)); t.paste(g, ((W - g.width) // 2, 0))
        t = t.rotate(r.uniform(-4, 4), Image.BICUBIC, center=(W / 2, 205)); falha = nuvem(W, H, 22, 90 + i, 3); t = Image.fromarray((np.asarray(t, float) * np.clip(1.35 - 0.55 * falha, 0, 1)).astype(np.uint8)); c.paste((34, 27, 24, 255), (0, 0), t)
        d.ellipse((W / 2 - 25, 16, W / 2 + 25, 66), fill=(150, 104, 70, 255)); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(58, 0), (W - 58, 0), (W, 62), (W, H), (0, H), (0, 62)], fill=255); ImageDraw.Draw(m).ellipse((W / 2 - 12, 29, W / 2 + 12, 53), fill=0); c.putalpha(m); a.paste(c, (i % 4 * W, i // 4 * H))
    a.save(os.path.join(TEX, "r7_sotao_etiquetas.png"))


def noite():
    """O que se vê pelo óculo: a lua atrás das nuvens, ciprestes, um galho seco e o telhado de lá."""
    w = h = 900; y, x = np.mgrid[0:h, 0:w] / w; n = nuvem(w, h, 420, 7, 6); lx, ly = 0.62, 0.25; d = np.hypot(x - lx, y - ly); ceu = 0.30 + 0.20 * y + 0.62 * np.exp(-(d / 0.26) ** 2) + 0.34 * np.exp(-(d / 0.60) ** 2); ceu *= 0.62 + 0.62 * n; ceu = np.where(d < 0.066, 1.25 - 0.18 * nuvem(w, h, 60, 9, 3), ceu); ceu = np.clip(ceu, 0, 1.0) * 238
    im = Image.fromarray(ceu.astype(np.uint8)); r = random.Random(4); morro = Image.new("L", (w, h)); dm = ImageDraw.Draw(morro); dm.polygon([(0, h)] + [(k * 30, h * (0.80 - 0.05 * math.sin(k * 0.19 + 0.8) - 0.012 * math.sin(k * 0.8))) for k in range(32)] + [(w, h)], fill=255); im.paste(92, (0, 0), morro)
    s = Image.new("L", (w, h)); e = ImageDraw.Draw(s)
    for cx, topo, larg in ((0.13, 0.20, 0.115), (0.30, 0.42, 0.090), (0.90, 0.34, 0.105)):                                     # ciprestes: fuso de beirada mordida
        lado = []
        for sg in (1, -1):
            pts = []
            for k in range(46): t = k / 45; b = larg * math.sin(math.pi * min(1, 0.06 + t * 0.62)) ** 0.8 * (0.86 + 0.26 * r.random()); pts.append(((cx + sg * b * 0.62) * w, (topo + (1.05 - topo) * t) * h))
            lado.append(pts)
        e.polygon([(cx * w, (topo - 0.035) * h)] + lado[0] + lado[1][::-1], fill=255)
    def galho(px, py, a, comp, esp, n):
        q = (px + math.cos(a) * comp, py + math.sin(a) * comp); e.line((px, py, *q), fill=255, width=max(2, int(esp)))
        if n: [galho(*q, a + da + r.uniform(-0.15, 0.15), comp * r.uniform(0.66, 0.84), esp * 0.66, n - 1) for da in (-0.42, 0.36)]
    galho(w * 1.02, h * 0.10, math.radians(168), 150, 20, 6); im.paste(20, (0, 0), s); im = im.filter(ImageFilter.GaussianBlur(2.2)); Image.merge("RGB", [im.point(lambda v, k=k: int(v * k)) for k in (0.90, 0.95, 1.0)]).save(os.path.join(TEX, "r7_sotao_noite.png"))


def letreiro(nome, linhas, fonte, tam, cor, W, H, gasto=0.5, semente=3, giro=0, traco=0, painel=None):
    """Letras com a tinta gasta, em fundo transparente ou num painel pintado de beirada comida."""
    t = Image.new("L", (W, H)); d = ImageDraw.Draw(t); f = F(fonte, tam); alt = tam * 1.06; y = (H - alt * len(linhas)) / 2
    for l in linhas: b = d.textbbox((0, 0), l, font=f, stroke_width=traco); d.text(((W - b[2] - b[0]) / 2, y + (alt - b[3] - b[1]) / 2), l, font=f, fill=255, stroke_width=traco); y += alt
    t = t.rotate(giro, Image.BICUBIC); g = nuvem(W, H, 26, semente, 4); a = np.asarray(t, float) / 255 * np.clip((1.15 - gasto * g * 1.6), 0, 1); im = np.zeros((H, W, 4), np.uint8); im[..., :3] = cor; im[..., 3] = np.clip(np.where(a > 0.42, 255, a * 200), 0, 255)
    if painel: y, x = np.mgrid[0:H, 0:W]; b = np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y)) / 26 + 1.5 * nuvem(W, H, 34, semente + 5, 4) - 0.75; k = im[..., 3:] / 255.0; f = np.array(painel) * (0.85 + 0.4 * nuvem(W, H, 60, semente + 6))[..., None]; im[..., :3] = im[..., :3] * k + f * (1 - k); im[..., 3] = np.where(b > 0.25, 255, 0)
    Image.fromarray(im).save(os.path.join(TEX, nome))


def jornal():
    """Primeira página dobrada ao meio: cabeçalho, manchete e colunas."""
    W, H = 700, 900; c = papel(W, H, (196, 188, 160), 70, 0.4); d = ImageDraw.Draw(c); p = (46, 42, 38, 255); r = random.Random(5); d.rectangle((40, 34, W - 40, 38), fill=p); t = "O DIÁRIO"; f = F(SERIFA_N, 88); d.text(((W - d.textlength(t, font=f)) / 2, 42), t, font=f, fill=p); d.rectangle((40, 152, W - 40, 156), fill=p)
    f = F(SERIFA_N, 41); y = 176
    for l in ("HOMEM ACHADO MORTO", "EM PORÃO DE CHÁCARA"): d.text(((W - d.textlength(l, font=f)) / 2, y), l, font=f, fill=p); y += 60
    d.rectangle((52, 316, 330, 540), fill=(104, 99, 88, 255)); d.polygon([(80, 540), (80, 430), (190, 370), (300, 430), (300, 540)], fill=(58, 54, 49, 255)); d.rectangle((150, 440, 196, 500), fill=(20, 18, 17, 255))
    for k, (x0, x1, y0) in enumerate(((52, 184, 560), (198, 330, 560), (346, 480, 316), (496, 648, 316))):
        yy = y0
        while yy < H - 40: d.rectangle((x0, yy, x0 + (x1 - x0) * (r.uniform(0.4, 0.8) if r.random() < 0.12 else 1), yy + 6), fill=(92, 87, 77, 255)); yy += 13 if r.random() > 0.08 else 26
    c.convert("RGB").save(os.path.join(TEX, "r7_sotao_jornal.png"))


def folha():
    """A folha que ficou na máquina: a mesma linha, até o fim do papel."""
    W, H = 420, 560; c = papel(W, H, (222, 215, 192), 81, 0.25); d = ImageDraw.Draw(c); f = F(MAQ, 25); r = random.Random(2)
    for k in range(15): d.text((34 + r.uniform(-1.5, 1.5), 30 + k * 34), "não pare de olhar", font=f, fill=(38, 34, 34, 255) if r.random() < 0.8 else (84, 78, 74, 255))
    c.convert("RGB").save(os.path.join(TEX, "r7_sotao_folha.png"))


def etiqueta_solta(txt, nome, semente):
    """Mais uma etiqueta, igual às das malas, com a imagem só dela."""
    W, H = 300, 350; c = papel(W, H, (218, 206, 174), semente, 0.30); d = ImageDraw.Draw(c); f = F(MAO, 330); g = Image.new("L", (W * 2, H)); e = ImageDraw.Draw(g); b = e.textbbox((0, 0), txt, font=f, stroke_width=11); e.text(((W * 2 - b[2] - b[0]) / 2, 208 - (b[3] + b[1]) / 2), txt, font=f, fill=255, stroke_width=11); k = min(1.0, 262 / (b[2] - b[0])); g = g.resize((round(W * 2 * k), H), Image.LANCZOS); t = Image.new("L", (W, H)); t.paste(g, ((W - g.width) // 2, 0)); t = t.rotate(-3, Image.BICUBIC, center=(W / 2, 205))
    c.paste((26, 20, 18, 255), (0, 0), t); d.ellipse((W / 2 - 25, 16, W / 2 + 25, 66), fill=(150, 104, 70, 255)); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(58, 0), (W - 58, 0), (W, 62), (W, H), (0, H), (0, 62)], fill=255); ImageDraw.Draw(m).ellipse((W / 2 - 12, 29, W / 2 + 12, 53), fill=0); c.putalpha(m); c.save(os.path.join(TEX, nome))


def ladrilho(L, fundo, desenha, semente, n, passo):
    """Estampa que emenda dos quatro lados: cada desenho sai também do outro lado da folha."""
    im = Image.new("RGB", (L, L), fundo); d = ImageDraw.Draw(im); r = random.Random(semente); pts = []
    for _ in range(n * 40):
        if len(pts) >= n: break
        x, y = r.uniform(0, L), r.uniform(0, L)
        if all(min(abs(x - a), L - abs(x - a)) ** 2 + min(abs(y - b), L - abs(y - b)) ** 2 > passo ** 2 for a, b in pts): pts.append((x, y))
    for k, (x, y) in enumerate(pts):
        a, e = r.uniform(0, 360), r.uniform(0.85, 1.2)
        for ox in (-L, 0, L):
            for oy in (-L, 0, L): desenha(d, x + ox, y + oy, a, e, k)
    return im


def chita():
    """Chita de Folia de Reis: flores graúdas claras em pano escuro."""
    def flor(d, x, y, a, e, k):
        t = 46 * e if k % 3 else 62 * e; c = ((214, 204, 184), (176, 166, 150), (232, 224, 206))[k % 3]
        for q in range(3): b = math.radians(a + 40 + 120 * q); fx, fy = x + math.cos(b) * t * 1.15, y + math.sin(b) * t * 1.15; d.ellipse((fx - t * 0.42, fy - t * 0.26, fx + t * 0.42, fy + t * 0.26), fill=(112, 112, 96))
        for q in range(6): b = math.radians(a + 60 * q); fx, fy = x + math.cos(b) * t * 0.55, y + math.sin(b) * t * 0.55; d.ellipse((fx - t * 0.40, fy - t * 0.40, fx + t * 0.40, fy + t * 0.40), fill=c)
        d.ellipse((x - t * 0.27, y - t * 0.27, x + t * 0.27, y + t * 0.27), fill=(70, 52, 44))
    ladrilho(768, (54, 44, 48), flor, 8, 24, 118).filter(ImageFilter.GaussianBlur(0.8)).save(os.path.join(TEX, "r7_sotao_chita.png"))


def embrulho():
    """Papel de presente de 1979: pinheiros e estrelas escuras em papel claro."""
    def fig(d, x, y, a, e, k):
        t = 40 * e; c = ((92, 34, 32), (44, 66, 46), (110, 88, 44))[k % 3]
        if k % 3 == 1: [d.polygon([(x, y - t * (1.25 - 0.45 * q)), (x - t * (0.45 + 0.17 * q), y - t * (0.45 - 0.55 * q)), (x + t * (0.45 + 0.17 * q), y - t * (0.45 - 0.55 * q))], fill=c) for q in range(3)]; d.rectangle((x - t * 0.12, y + t * 0.62, x + t * 0.12, y + t * 0.95), fill=c)
        else: d.polygon([(x + math.sin(math.radians(a + 36 * q)) * t * (1.0 if q % 2 == 0 else 0.42), y - math.cos(math.radians(a + 36 * q)) * t * (1.0 if q % 2 == 0 else 0.42)) for q in range(10)], fill=c)
    ladrilho(768, (214, 206, 186), fig, 5, 34, 98).filter(ImageFilter.GaussianBlur(0.8)).save(os.path.join(TEX, "r7_sotao_embrulho.png"))


def terra():
    """O que há atrás do vidro da janela redonda: terra socada, pedra e raiz."""
    w = h = 900; g = nuvem(w, h, 300, 31, 6); f = nuvem(w, h, 14, 32, 3); y, x = np.mgrid[0:h, 0:w] / w; b = 0.34 + 0.30 * (g - 0.5) + 0.34 * (f - 0.5) + 0.05 * np.sin(y * 46 + 5 * g); im = Image.fromarray((np.clip(b, 0.04, 1) * 235).astype(np.uint8)); d = ImageDraw.Draw(im); r = random.Random(6)
    for _ in range(46):
        px, py, t = r.uniform(0, w), r.uniform(0, h), r.uniform(9, 44); pts = [(px + math.cos(a) * t * r.uniform(0.75, 1.1), py + math.sin(a) * t * 0.72 * r.uniform(0.75, 1.1)) for a in [2 * math.pi * k / 9 for k in range(9)]]; v = int(r.uniform(110, 190)); d.polygon([(a + 3, c + 6) for a, c in pts], fill=22); d.polygon(pts, fill=v); d.polygon([(px + (a - px) * 0.7 - t * 0.12, py + (c - py) * 0.6 - t * 0.14) for a, c in pts], fill=min(235, v + 26))

    def raiz(px, py, a, esp, n):
        for _ in range(n):
            q = (px + math.cos(a) * 26, py + math.sin(a) * 26); d.line((px + 3, py + 5, q[0] + 3, q[1] + 5), fill=18, width=int(esp) + 2); d.line((px, py, *q), fill=int(170 + 30 * r.random()), width=max(2, int(esp))); px, py = q; a += r.uniform(-0.34, 0.34); esp *= 0.955
            if r.random() < 0.20 and esp > 5: raiz(px, py, a + r.choice((-0.8, 0.8)), esp * 0.62, n // 2)
    for px, a, e in ((120, 1.2, 24), (430, 1.7, 30), (690, 1.45, 21), (860, 2.0, 26)): raiz(px, -10, a, e, 34)
    im = im.filter(ImageFilter.GaussianBlur(1.6)); Image.merge("RGB", [im.point(lambda v, k=k: int(v * k)) for k in (1.0, 0.86, 0.70)]).save(os.path.join(TEX, "r7_sotao_terra.png"))


def tira():
    """O papel que não acabou: a mesma linha, metros dela, cada vez mais torta."""
    W, H = 420, 2800; c = papel(W, H, (224, 217, 194), 82, 0.18); d = ImageDraw.Draw(c); f = F(MAQ, 27); r = random.Random(3); y = 24
    while y < H - 40: t = 1 - y / H; g = Image.new("L", (W, 44)); ImageDraw.Draw(g).text((22 + r.uniform(-1, 1) * (2 + 12 * t), 4), "não pare de olhar", font=f, fill=255); g = g.rotate(r.uniform(-1, 1) * 3.4 * t, Image.BICUBIC); c.paste((30, 26, 26, 255) if r.random() < 0.85 else (86, 80, 76, 255), (0, int(y)), g); y += r.uniform(35, 41) - 9 * t * r.random()
    c.convert("RGB").save(os.path.join(TEX, "r7_sotao_tira.png"))


def slides():
    """O Natal de 1979 no projetor, cada vez mais perto: a foto inteira, a Albertina, a janela da foto e o que estava atrás da renda."""
    P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "referencias", "historia", "foto_1979_%s.webp")
    if not os.path.isfile(P % "frente"): print("sem a foto de 1979: os slides ficam como estão"); return
    fs = [Image.open(P % n).convert("RGB").crop((48, 48, 1324, 940)) for n in ("frente", "frente", "noite3_ela_saiu", "noite3_ela_saiu")]; W, H = 1000, 700      # na versão da Noite 3 o rosto da janela está mais nítido
    for k, (cx, cy, larg, ga, co) in enumerate(((0.500, 0.500, 1262, 1.75, 1.05), (0.440, 0.300, 470, 1.55, 1.10), (0.130, 0.345, 330, 1.35, 1.25), (0.0955, 0.330, 190, 1.15, 1.45))):
        lh = larg * H / W; x0 = min(max(0, cx * 1276 - larg / 2), 1276 - larg); y0 = min(max(0, cy * 892 - lh / 2), 892 - lh); i = fs[k].resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + larg, y0 + lh)).filter(ImageFilter.GaussianBlur((0.6, 1.2, 2.2, 3.6)[k])); a = np.asarray(i, float) / 255; me = a.mean(); a = np.clip((a - me) * co + me, 0, 1) * ga; y, x = np.mgrid[0:H, 0:W]; b = np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y)); a *= np.clip(b / 9.0 - 0.6 + 0.35 * nuvem(W, H, 70, 20 + k), 0, 1)[..., None]; Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(os.path.join(TEX, "r7_sotao_slide%d.png" % k))


def tv(folha, caixa, sai="r7_sotao_tv.png"):
    """A imagem da televisão da cena sot_tv: este mesmo sótão visto pela câmera, com ela em pé no meio (recorte 4:3 de uma prévia de ela_sotao:1), mais claro, com as linhas do tubo."""
    from PIL import Image, ImageFilter
    import numpy as np
    im = Image.open(folha).convert("L").crop(caixa).filter(ImageFilter.MedianFilter(3)).resize((640, 480), Image.LANCZOS)
    a = np.asarray(im, float) / 255; a = np.clip((a - 0.06) * 2.1, 0, 1) ** 0.85
    y, x = np.mgrid[0:480, 0:640]; a *= (1 - 0.28 * ((y // 3) % 2)) * (1 - 0.35 * (((x - 320) / 320) ** 2 + ((y - 240) / 240) ** 2) / 2)
    a = np.clip(a + np.random.default_rng(13).normal(0, 0.03, a.shape), 0, 1)
    Image.fromarray((a * 255).astype("uint8")).convert("RGB").save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "build", "tex", sai))


if __name__ == "__main__":
    etiquetas(); noite(); jornal(); folha(); letreiro("r7_sotao_olavo.png", ["OLAVO"], SERIFA_N, 196, (206, 198, 176), 900, 400, 0.45, painel=(40, 34, 31)); letreiro("r7_sotao_natal.png", ["NATAL", "79"], MAO, 230, (26, 22, 22), 640, 520, 0.25, 6, 3, 6); etiqueta_solta("13", "r7_sotao_etiq13.png", 53); chita(); embrulho(); terra(); tira(); slides(); print("r7_sotao: imagens em", TEX)
