#!/usr/bin/env python3
"""Texturas desenhadas por código para as cenas (riscos, escritos, manchas, papéis, desenhos do Davi). Saída: build/tex/."""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SAI = os.path.join(RAIZ, "build", "tex"); FO = os.path.join(RAIZ, "project", "assets", "fontes"); TV = os.path.join(RAIZ, "docs", "referencias", "_ferramentas", "tex_quarto_vo")
os.makedirs(SAI, exist_ok=True)


def fonte(nome, t):
    for p in (FO, os.path.join(os.path.dirname(os.path.abspath(__file__)), "fontes")):    # as do jogo e as que só aparecem em texturas
        for f in os.listdir(p):
            if f.lower().startswith(nome.lower()) and f.lower().endswith((".ttf", ".otf")): return ImageFont.truetype(os.path.join(p, f), t)
    raise SystemExit("fonte " + nome)


def ruido(w, h, esc, sem=1, oit=5):
    rng = np.random.default_rng(sem); a = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(oit):
        n = max(2, int(esc * 2 ** o)); m = max(2, int(esc * 2 ** o * h / w)); g = Image.fromarray(rng.random((m + 1, n + 1)).astype(np.float32)).resize((w, h), Image.BICUBIC); a += np.asarray(g) * amp; tot += amp; amp *= 0.55
    return a / tot


def salva(im, nome): im.save(os.path.join(SAI, nome)); print(nome, im.size)


def retrato_riscado():
    im = Image.open(os.path.join(RAIZ, "docs", "referencias", "rodada1", "bruto", "06_retrato_dona.png")).convert("L"); w, h = im.size; im = im.crop((int(w * 0.13), 0, int(w * 0.87), h)); g = Image.new("L", (608, 800), 30); im = im.resize((560, 752), Image.LANCZOS); g.paste(im, (24, 24))
    im = Image.merge("RGB", [g.point(lambda v, k=k: int(20 + v * k)) for k in (0.86, 0.76, 0.6)]); w, h = im.size; im.save(os.path.join(SAI, "retrato_rosa.png")); d = ImageDraw.Draw(im); rnd = random.Random(7)
    def traco(x, y, a, L, lg):                                                         # sulco: a emulsão raspada (branca) com a borda funda (preta); grosso, senão some na câmera
        c = rnd.randint(214, 252); n = 26; ux, uy = math.cos(a), math.sin(a); curva = rnd.gauss(0, 0.05) * L; sobe, desce = [], []
        for i in range(n + 1):
            t = i / n; q = (t - 0.5) * L; e = curva * math.sin(math.pi * t); r = lg * 0.62 * min(1.0, 5.5 * t + 0.12, 2.4 * (1 - t) + 0.06) * rnd.uniform(0.72, 1.18); sobe.append((x + ux * q - uy * (e + r), y + uy * q + ux * (e + r))); desce.append((x + ux * q - uy * (e - r), y + uy * q + ux * (e - r)))
        g = sobe + desce[::-1]; d.polygon([(u + lg * 0.5, v + lg * 0.45) for u, v in g], fill=(9, 7, 6)); d.polygon(g, fill=(c, c - 8, c - 20))
    for ex, ey in ((0.335, 0.430), (0.715, 0.432)):                                    # os dois olhos, até furar
        d.ellipse((ex * w - 44, ey * h - 30, ex * w + 44, ey * h + 30), fill=(8, 6, 5))
        for k in range(17): traco(ex * w + rnd.gauss(0, 26), ey * h + rnd.gauss(0, 20), rnd.choice((0.75, 0.75, -0.6)) + rnd.gauss(0, 0.28), rnd.uniform(0.16, 0.34) * w, rnd.choice((6, 8, 11, 14)))
    for k in range(9): traco(w * rnd.uniform(0.36, 0.68), h * rnd.uniform(0.56, 0.74), rnd.gauss(0.2, 0.35), rnd.uniform(0.2, 0.42) * w, rnd.choice((6, 9, 13)))      # a boca
    for k in range(6): traco(w * rnd.uniform(0.42, 0.60), h * rnd.uniform(0.36, 0.60), rnd.gauss(0.95, 0.12), rnd.uniform(0.55, 0.85) * w, rnd.choice((9, 13, 16)))      # de ponta a ponta
    salva(im, "retrato_riscado.png")


def pintado(texto, nome, w=1600, h=900, tam=300, sem=3, cor=(20, 12, 10), escorre=True, fnt="ReenieBeanie", traco=10):
    """Letras grandes pintadas com a mão, com falhas e escorridos (RGBA)."""
    rnd = random.Random(sem); m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); f = fonte(fnt, tam); y = 20
    for ln in texto.split("|"):
        x = 40 + rnd.randint(0, 60)
        for ch in ln:
            t = Image.new("L", (tam * 2, tam * 2), 0); ImageDraw.Draw(t).text((tam // 2, tam // 3), ch, font=f, fill=255, stroke_width=traco, stroke_fill=255); t = t.rotate(rnd.uniform(-9, 9), resample=Image.BICUBIC)
            m.paste(255, (int(x - tam // 2), int(y - tam // 3 + rnd.uniform(-16, 16))), t); x += d.textlength(ch, font=f) * 1.02 + 10
        y += int(tam * 0.86)
    a = np.asarray(m, np.float32) / 255; n = ruido(w, h, 26, sem); a = a * np.clip((n - 0.30) * 6, 0.25, 1)
    if escorre:
        cols = np.where(a.max(0) > 0.6)[0]
        for k in range(26):
            x = rnd.choice(list(cols)); ys = np.where(a[:, x] > 0.6)[0]; y0 = ys.max(); L = rnd.randint(30, 170); g = rnd.randint(2, 5)
            for j in range(L):
                if y0 + j < h: a[y0 + j, max(0, x - g):x + g] = np.maximum(a[y0 + j, max(0, x - g):x + g], 0.85 * (1 - j / L * 0.6))
    im = np.zeros((h, w, 4), np.uint8); im[..., :3] = cor; im[..., 3] = (np.clip(a, 0, 1) * 245).astype(np.uint8); salva(Image.fromarray(im).filter(ImageFilter.GaussianBlur(1.2)), nome)


LETRA = {"E": [[(1, 0), (0, .02), (.02, 1), (1, .97)], [(0, .5), (.78, .47)]], "U": [[(0, 0), (.02, .74), (.26, 1), (.72, 1), (.97, .74), (1, 0)]], "A": [[(0, 1), (.5, 0), (1, 1)], [(.17, .64), (.86, .62)]], "I": [[(.5, 0), (.5, 1)]],
         "N": [[(0, 1), (.02, 0), (.98, 1), (1, 0)]], "D": [[(.04, 0), (.05, 1)], [(-.05, .02), (.62, .08), (1, .48), (.66, .92), (-.05, .99)]], "M": [[(0, 1), (.08, 0), (.5, .62), (.92, 0), (1, 1)]], "R": [[(.02, 1), (.03, 0)], [(-.05, .02), (.66, .03), (.96, .25), (.62, .50), (.04, .52)], [(.42, .52), (1, 1)]],
         "L": [[(.04, 0), (.02, 1), (1, .96)]], "H": [[(.03, 0), (0, 1)], [(1, .02), (.97, 1)], [(0, .52), (1, .47)]], "Ã": [[(0, 1), (.5, .06), (1, 1)], [(.17, .66), (.86, .64)], [(.06, -.13), (.34, -.25), (.64, -.12), (.94, -.24)]],
         "O": [[(.5, 0), (.08, .2), (0, .55), (.2, .95), (.55, 1), (.94, .78), (1, .4), (.8, .06), (.5, 0)]], "Q": [[(.5, 0), (.08, .2), (0, .55), (.2, .95), (.55, 1), (.94, .78), (1, .4), (.8, .06), (.5, 0)], [(.58, .70), (1.08, 1.10)]]}


def pintado_dedo(linhas, nome, w=1600, h=1240, sem=3, cor=(8, 5, 4)):
    """Letras de forma feitas com a mão molhada de tinta: cada traço são quatro dedos, que falham no fim, e escorre (RGBA).
    linhas: (texto, altura da letra, largura da letra, grossura do traço)."""
    rnd = random.Random(sem); a = np.zeros((h, w), np.float32); y = 30

    def curva(pts, n=60):                                                            # Catmull-Rom, para a mão não fazer quina
        P = [pts[0]] + list(pts) + [pts[-1]]; out = []
        for i in range(1, len(P) - 2):
            for k in range(n):
                s = k / n; p0, p1, p2, p3 = (np.array(P[i + j], float) for j in (-1, 0, 1, 2)); q = 0.5 * ((2 * p1) + (-p0 + p2) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s * s + (-p0 + 3 * p1 - 3 * p2 + p3) * s ** 3); out.append(p1 + (q - p1) * 0.75 + ((p2 - p1) * s) * 0.25)
        return np.array(out + [P[-2]])
    for ln, alt, larg, traco in linhas:
        esp = [larg * (0.36 if c == "I" else 1.12 if c == "M" else 1.0) if c != " " else larg * 0.42 for c in ln]; vao = (w - 90 - sum(esp)) / max(1, len(ln) - 1); x = 45
        for c, l in zip(ln, esp):
            g, dy, ex = rnd.uniform(-0.07, 0.07), rnd.uniform(-20, 20), rnd.uniform(0.93, 1.07)
            for tr in LETRA.get(c, []):
                P = curva(tr); X = (P[:, 0] - 0.5) * l * ex; Y = (P[:, 1] - 0.5) * alt; px = x + l / 2 + X * math.cos(g) - Y * math.sin(g); py = y + alt / 2 + dy + X * math.sin(g) + Y * math.cos(g); T = np.gradient(np.stack([px, py], 1), axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-6
                for d_ in range(4):                                                  # os dedos
                    o = (d_ - 1.5) * traco * 0.27; f0, seca = rnd.uniform(0, 0.03), rnd.uniform(0.72, 1.15); im = Image.new("L", (w, h), 0); dr = ImageDraw.Draw(im); N = len(px)
                    for k in range(N):
                        s = k / N
                        if s < f0: continue
                        v = 1.0 if s < seca - 0.2 else max(0.35, 1 - (s - seca + 0.2) * 1.6); r = traco * 0.175 * (0.9 + 0.2 * math.sin(k * 0.13 + d_)); cx, cy = px[k] - T[k, 1] * o, py[k] + T[k, 0] * o; dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=int(255 * v))
                    a = np.maximum(a, np.asarray(im, np.float32) / 255)
            x += l + vao
        y += int(alt * 1.25)
    a = a * np.clip((ruido(w, h, 30, sem) - 0.24) * 7, 0.45, 1); cols = np.where(a.max(0) > 0.6)[0]
    for k in range(34):
        x = rnd.choice(list(cols)); ys = np.where(a[:, x] > 0.6)[0]; y0 = ys.max() if rnd.random() < 0.6 else rnd.choice(list(ys)); L = rnd.randint(50, 240); g = rnd.randint(3, 7)
        for j in range(L):
            if y0 + j < h: a[y0 + j, max(0, x - g):x + g] = np.maximum(a[y0 + j, max(0, x - g):x + g], 0.92 * (1 - j / L * 0.5))
    im = np.zeros((h, w, 4), np.uint8); im[..., :3] = cor; im[..., 3] = (np.clip(a, 0, 1) * 250).astype(np.uint8); salva(Image.fromarray(im).filter(ImageFilter.GaussianBlur(1.0)), nome)


def rosto_mancha(nome="rosto_mancha.png", w=700, h=900, sem=5):
    """Mancha de umidade que tem cara de gente se você olhar bastante."""
    yy, xx = np.mgrid[0:h, 0:w]; x = (xx - w / 2) / (w / 2); y = (yy - h / 2) / (h / 2); n = ruido(w, h, 5, sem, 6) - 0.5; n2 = ruido(w, h, 14, sem + 1, 5) - 0.5
    x = x + n2 * 0.18; y = y + n * 0.18; g = lambda cx, cy, rx, ry, p=2: np.exp(-(np.abs((x - cx) / rx) ** p + np.abs((y - cy) / ry) ** p))
    a = 0.42 * g(0, -0.05, 0.62, 0.78, 4) + 0.75 * g(-0.25, -0.2, 0.15, 0.10) + 0.75 * g(0.25, -0.18, 0.15, 0.11) + 0.72 * g(0.02, 0.38, 0.17, 0.2) + 0.25 * g(0, 0.1, 0.05, 0.16) + 0.4 * g(-0.5, 0.3, 0.12, 0.5) + 0.3 * g(0.48, 0.55, 0.1, 0.5)
    a = np.clip(a * (0.75 + n * 2.2), 0, 0.93); im = np.zeros((h, w, 4), np.uint8); im[..., :3] = (22, 17, 12); im[..., 3] = (a * 255).astype(np.uint8); salva(Image.fromarray(im), nome)


def folha(w, h, cor=(222, 208, 176), sem=1):
    n = ruido(w, h, 6, sem, 6); b = np.minimum(np.minimum(np.arange(w)[None], w - 1 - np.arange(w)[None]), np.minimum(np.arange(h)[:, None], h - 1 - np.arange(h)[:, None])) / 40
    a = np.array(cor, np.float32)[None, None] * (0.82 + 0.3 * n[..., None]) * (0.75 + 0.25 * np.clip(b, 0, 1))[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def escrito_mao(d, x, y, w, linhas, f, cor, passo, rnd):
    for ln in linhas:
        d.text((x + rnd.randint(-3, 5), y + rnd.randint(-3, 3)), ln, font=f, fill=cor); y += passo
    return y


def lombada(im):
    """Livro aberto: o vinco escuro no meio e a folha que cai para ele."""
    w, h = im.size; a = np.asarray(im).astype(np.float32); u = np.abs(np.arange(w) / w - 0.5); a *= (1 - 0.62 * np.exp(-(u / 0.030) ** 1.4) - 0.16 * np.exp(-(u / 0.12) ** 2))[None, :, None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def diario():
    w, h = 1200, 820; im = folha(w, h, (206, 190, 152), 3); d = ImageDraw.Draw(im); rnd = random.Random(4); f = fonte("HomemadeApple", 52); c = (22, 18, 34)      # letra grande: na câmera cada linha vira um risco escuro
    for x in (60, w // 2 + 40):
        for y in range(120, h - 40, 92): d.line((x, y, x + w // 2 - 110, y), fill=(150, 138, 112), width=2)
    escrito_mao(d, 62, 64, 0, ["1951.", "Mamãe morreu", "olhando.", "", "Agora sou eu."], f, c, 92, rnd); escrito_mao(d, w // 2 + 46, 64, 0, ["Não é difícil.", "", "É só não", "parar."], f, c, 92, rnd)
    salva(lombada(im), "diario.png")


def livro_visitas():
    w, h = 1200, 820; im = folha(w, h, (158, 150, 131), 5); d = ImageDraw.Draw(im); rnd = random.Random(6); fs = [(fonte(n, t), g) for n, t, g in (("HomemadeApple", 34, 1), ("ReenieBeanie", 62, 2), ("NothingYouCouldDo", 40, 2), ("PatrickHand", 44, 1))]      # papel escuro: a lâmpada da Sala fica logo acima
    nomes = "Maria do Carmo|José Aparecido|Fam. Teixeira|Nelson e Ivone|Pe. Anselmo|Lourdes Faria|Benedito S.|Família Prado|Aurora Lima|Tião da venda|D. Quitéria|Os vizinhos do 9|Irmã Clara|Sebastiana|João Ramos|Zulmira".split("|")
    d.text((70, 22), "Visitas  ·  12-11-1998", font=fonte("SpecialElite", 40), fill=(34, 26, 20))
    for i in range(16):
        x = 60 if i < 9 else w // 2 + 46; y = 92 + (i if i < 9 else i - 9) * 78; f, g = rnd.choice(fs); d.line((x, y + 58, x + w // 2 - 120, y + 58), fill=(112, 102, 84), width=2); d.text((x + rnd.randint(0, 26), y), nomes[i], font=f, fill=(20, 20, 40), stroke_width=g, stroke_fill=(20, 20, 40))
    im = lombada(im); d = ImageDraw.Draw(im); d.text((w // 2 + 44, 634), "Vigia 12. 16-12-98.", font=fonte("ReenieBeanie", 74), fill=(5, 5, 6), stroke_width=2, stroke_fill=(5, 5, 6)); d.text((w // 2 + 70, 708), "Eu entrei.", font=fonte("ReenieBeanie", 92), fill=(5, 5, 6), stroke_width=3, stroke_fill=(5, 5, 6)); salva(im, "livro_visitas.png")


def maos(nome="maos.png", w=900, h=1500, n=13, sem=9):
    """Marcas de mão de criança subindo a parede."""
    rnd = random.Random(sem); im = Image.new("L", (w, h), 0)
    for k in range(n):
        t = Image.new("L", (240, 260), 0); d = ImageDraw.Draw(t); d.ellipse((75, 120, 165, 215), fill=230)
        for i, (a, L) in enumerate(((-62, 60), (-24, 88), (-4, 96), (16, 88), (38, 70))):
            x, y = 120 + math.sin(math.radians(a)) * 45, 160 - math.cos(math.radians(a)) * 45; x2, y2 = 120 + math.sin(math.radians(a)) * (45 + L * 0.75), 160 - math.cos(math.radians(a)) * (45 + L * 0.75); d.line((x, y, x2, y2), fill=235, width=22); d.ellipse((x2 - 12, y2 - 12, x2 + 12, y2 + 12), fill=245)
        if k % 2: t = t.transpose(Image.FLIP_LEFT_RIGHT)
        t = t.rotate(rnd.uniform(-22, 22), resample=Image.BICUBIC); y = int(h - 270 - (h - 300) * (k / (n - 1)) ** 0.9); x = int(w / 2 - 120 + math.sin(k * 1.9) * w * 0.26); im.paste(255, (x, y), t)
    a = np.asarray(im, np.float32) / 255; a *= np.clip((ruido(w, h, 22, sem) - 0.3) * 4, 0.2, 1); q = np.zeros((h, w, 4), np.uint8); q[..., :3] = (24, 16, 12); q[..., 3] = (np.clip(a, 0, 1) * 225).astype(np.uint8); salva(Image.fromarray(q), nome)


def riscos(n, nome, w=1600, h=420, sem=2):
    """Riscos de unha, cada um mais fraco; o último pela metade."""
    rnd = random.Random(sem); im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
    for k in range(n):
        x = 60 + k * (w - 160) / max(1, n - 1); f = 255 * (1 - 0.62 * k / n); L = h * (0.82 if k < n - 1 else 0.4)
        for j in range(3): xx = x + j * 9 + rnd.uniform(-3, 3); d.line([(xx + 22, 20 + rnd.uniform(0, 16)), (xx + 8 + rnd.uniform(-5, 5), 20 + L / 2), (xx - 8, 20 + L - j * 12)], fill=int(f), width=rnd.choice((4, 5, 6)))
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255; q = np.zeros((h, w, 4), np.uint8); q[..., :3] = (214, 190, 150); q[..., 3] = (a * 255).astype(np.uint8); salva(Image.fromarray(q), nome)


def giz(d, pts, cor, rnd, larg=7):
    for _ in range(3): d.line([(x + rnd.gauss(0, 1.8), y + rnd.gauss(0, 1.8)) for x, y in pts], fill=cor, width=larg - _ * 2, joint="curve")


def desenho(k):
    """Desenhos do Davi. 0 a 3: os de sempre; 4: a casa, a guarita, o homem de costas e a vó comprida (E5)."""
    w, h = 900, 660; im = folha(w, h, (232, 226, 210), 20 + k); d = ImageDraw.Draw(im); r = random.Random(30 + k); pr, az, vm, vd, am, mr = (30, 28, 30), (50, 70, 130), (160, 40, 40), (60, 110, 60), (190, 160, 50), (96, 66, 44)

    def casa(x, y, s, c=pr): giz(d, [(x, y), (x + s, y), (x + s, y + s * 0.7), (x, y + s * 0.7), (x, y)], c, r); giz(d, [(x - s * 0.1, y), (x + s / 2, y - s * 0.45), (x + s * 1.1, y)], vm, r); giz(d, [(x + s * 0.4, y + s * 0.7), (x + s * 0.4, y + s * 0.35), (x + s * 0.6, y + s * 0.35), (x + s * 0.6, y + s * 0.7)], mr, r)

    def boneco(x, y, s, c=pr, cabelo=None, braco=0.35, saia=False, costas=False):
        rr = s * 0.13; giz(d, [(x + math.cos(t / 9 * 6.28) * rr, y + math.sin(t / 9 * 6.28) * rr) for t in range(10)], c, r)
        if costas: [giz(d, [(x - rr + j * rr / 3.5, y - rr * 0.5), (x - rr + j * rr / 3.5 + 3, y + rr * 0.7)], c, r, 6) for j in range(8)]
        else: [d.ellipse((x + q * rr * 0.4 - 4, y - 6, x + q * rr * 0.4 + 4, y + 2), fill=c) for q in (-1, 1)]
        giz(d, [(x, y + rr), (x, y + s * 0.6)], c, r); giz(d, [(x - s * braco * 0.6, y + s * (0.3 + braco)), (x, y + s * 0.25), (x + s * braco * 0.6, y + s * (0.3 + braco))], c, r); giz(d, [(x - s * 0.12, y + s), (x, y + s * 0.6), (x + s * 0.12, y + s)], c, r)
        if cabelo: [giz(d, [(x - rr + j * rr / 3, y - rr), (x - rr * 1.3 + j * rr / 2.4, y + s * 0.3)], cabelo, r, 5) for j in range(7)]
    if k == 0: casa(300, 270, 260); [giz(d, [(80 + i * 130, 560), (90 + i * 130, 520)], vd, r) for i in range(7)]; giz(d, [(760 + math.cos(t / 9 * 6.28) * 50, 110 + math.sin(t / 9 * 6.28) * 50) for t in range(10)], am, r)
    if k == 1: boneco(260, 240, 260); boneco(520, 180, 330, az, (120, 120, 120)); d.text((180, 560), "eu e a vó", font=fonte("GochiHand", 64), fill=pr)
    if k == 2: giz(d, [(200, 420), (300, 330), (560, 330), (640, 420), (560, 500), (260, 500), (200, 420)], mr, r); giz(d, [(560, 330), (650, 230), (720, 260), (680, 330)], mr, r); d.text((250, 560), "meu cavalo", font=fonte("GochiHand", 60), fill=az)
    if k == 3: [giz(d, [(450 + math.cos(t / 14 * 6.28) * q, 330 + math.sin(t / 14 * 6.28) * q * 0.7) for t in range(15)], pr, r, 9) for q in (60, 95, 130, 165, 200)]; d.text((300, 580), "o poço", font=fonte("GochiHand", 60), fill=pr)
    if k == 4:
        casa(70, 280, 230); giz(d, [(520, 330), (740, 330), (740, 560), (520, 560), (520, 330)], az, r); boneco(630, 380, 170, pr, costas=True); boneco(800, 110, 480, (40, 40, 44), (90, 90, 94), braco=0.62); d.text((60, 590), "o moço da guarita e a vó comprida", font=fonte("GochiHand", 48), fill=pr)
    salva(im, "desenho_%d.png" % k)


def rotulos():
    dias = "SEGUNDA TERÇA QUARTA QUINTA SEXTA SÁBADO DOMINGO".split(); im = Image.new("RGB", (7 * 200, 100), (226, 216, 190)); d = ImageDraw.Draw(im)
    for i, t in enumerate(dias): d.rectangle((i * 200 + 4, 4, i * 200 + 195, 95), outline=(90, 70, 50), width=3); d.text((i * 200 + 100, 50), t, font=fonte("PatrickHand", 42), fill=(30, 26, 30), anchor="mm")
    salva(im, "rotulos.png")


def bilhete(linhas, nome, w=520, h=420, fnt="ReenieBeanie", tam=76, cor=(20, 20, 26), papel=(226, 218, 196), sem=1):
    im = folha(w, h, papel, sem); d = ImageDraw.Draw(im); escrito_mao(d, 36, 34, 0, linhas, fonte(fnt, tam), cor, int(tam * 0.95), random.Random(sem)); salva(im, nome)


def treze():
    """Letras dos cubos do Davi: A 1 V 3 em cima, D 7 I 0 embaixo (a ordem das casas de comodo_davi.cubo_letra)."""
    im = Image.new("RGB", (512, 256), (196, 176, 140)); d = ImageDraw.Draw(im)
    for i, t in enumerate("A1V3D7I0"): x, y = i % 4 * 128, i // 4 * 128; d.rectangle((x + 6, y + 6, x + 121, y + 121), outline=(70, 52, 40), width=6); d.text((x + 64, y + 66), t, font=fonte("Inter", 92), fill=(50, 34, 30), anchor="mm")
    salva(im, "cubos.png")


def cracha(nome, t1, t2, cor):
    im = Image.new("RGB", (320, 460), (228, 226, 218)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 320, 80), fill=cor); d.text((160, 40), "VÉU", font=fonte("Inter", 48), fill=(240, 240, 236), anchor="mm"); d.rectangle((80, 110, 240, 310), fill=(120, 118, 114)); d.text((160, 350), t1, font=fonte("Inter", 34), fill=(30, 30, 34), anchor="mm"); d.text((160, 402), t2, font=fonte("Inter", 58), fill=(30, 30, 34), anchor="mm"); salva(im, nome)


def nota_relogio():
    """Mostrador do relógio de pêndulo (sem ponteiros)."""
    im = Image.new("RGB", (512, 512), (214, 204, 178)); d = ImageDraw.Draw(im); d.ellipse((10, 10, 502, 502), fill=(224, 214, 190), outline=(60, 44, 30), width=8)
    for i, t in enumerate("XII I II III IIII V VI VII VIII IX X XI".split()): a = i / 12 * 2 * math.pi; d.text((256 + math.sin(a) * 196, 256 - math.cos(a) * 196), t, font=fonte("SpecialElite", 50), fill=(26, 20, 16), anchor="mm")
    salva(im, "mostrador.png")


if __name__ == "__main__":
    retrato_riscado(); pintado_dedo([("EU AINDA", 296, 146, 48), ("MORO", 338, 300, 62), ("AQUI", 338, 318, 62)], "escrito.png"); rosto_mancha(); diario(); livro_visitas(); maos(); riscos(12, "riscos12.png"); riscos(13, "riscos13.png", sem=8); [desenho(k) for k in range(5)]; rotulos(); treze(); nota_relogio()
    bilhete(["NÃO OLHE", "NO NASCER", "DO SOL.", "        — 12"], "bilhete12.png", sem=2); bilhete(["O sal não", "segura ele.", "Segura você."], "bilhete_zefa.png", 560, 400, "HomemadeApple", 44, (40, 34, 60), sem=7)
    cracha("cracha12.png", "VIGIA", "12", (52, 60, 92)); cracha("cracha11.png", "VIGIA", "11", (52, 60, 92)); cracha("cracha_azul.png", "SUPERVISOR", "—", (40, 70, 150))
