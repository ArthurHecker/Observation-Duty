#!/usr/bin/env python3
"""Imagens do jardim dos fundos (CAM 4): o chão do quintal visto de cima, as tábuas velhas, o céu de lua com nuvem, a folha da couve, a palha do chapéu e a marca da bota.
Saída: build/tex/r7_jardim_*.png. A planta (onde fica cada coisa) vem da linha PLANTA de tools/blender/comodo_jardim.py: mudou lá, rode de novo.
    python3 tools/arte/r7_jardim.py [chao tabua ceu couve palha cipreste mata moita bota]"""
import ast, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SAI = os.path.join(RAIZ, "build", "tex"); TEXT = os.path.join(RAIZ, "build", "ativos", "texturas")
COD = os.path.join(RAIZ, "tools", "blender", "comodo_jardim.py")
PLANTA = next({k.arg: ast.literal_eval(k.value) for k in n.value.keywords} for n in ast.parse(open(COD, encoding="utf-8").read()).body if isinstance(n, ast.Assign) and n.targets[0].id == "PLANTA")
LUM = np.array([0.2126, 0.7152, 0.0722], np.float32)


def salva(a, nome):
    p = os.path.join(SAI, "r7_jardim_%s.png" % nome)
    if os.path.islink(p): raise SystemExit("é atalho para o projeto: " + p)
    (a if isinstance(a, Image.Image) else Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))).save(p, optimize=False, compress_level=6); print(p, Image.open(p).size)


def lin(a): a = np.asarray(a, np.float32) / 255; return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055) * 255
def macio(a, r):
    """Borrado macio (três médias móveis seguidas): o do Pillow não aceita número quebrado."""
    a = np.asarray(a, np.float32); k = max(1, int(round(r)))
    for _ in range(3):
        for e in (0, 1): p = [(0, 0), (0, 0)]; p[e] = (k + 1, k); c = np.cumsum(np.pad(a, p, mode="edge"), e, dtype=np.float64); n = a.shape[e]; a = ((np.take(c, range(2 * k + 1, 2 * k + 1 + n), e) - np.take(c, range(n), e)) / (2 * k + 1)).astype(np.float32)
    return a


def passo(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def ruido(w, h, cel, semente, octs=4, rug=0.55):
    """Nuvem de valores de 0 a 1; cel = tamanho da maior mancha, em pixels."""
    r = np.random.default_rng(semente); s = np.zeros((h, w), np.float32); a, t = 1.0, 0.0
    for k in range(octs):
        c = max(2.0, cel / 2 ** k); q = r.random((int(h / c) + 4, int(w / c) + 4)).astype(np.float32); m = Image.fromarray(q, "F").resize((int((q.shape[1]) * c), int(q.shape[0] * c)), Image.BICUBIC); s += a * np.asarray(m)[int(c):int(c) + h, int(c):int(c) + w]; t += a; a *= rug
    s /= t; return np.clip(0.5 + (s - s.mean()) / (4.2 * s.std()), 0, 1)


def ladrilha(nome, w, h, px, giro=0, desl=(0, 0)):
    """Textura do Poly Haven repetida até cobrir w × h; px = pixels de uma repetição."""
    im = Image.open(os.path.join(TEXT, nome, "cor.jpg")).convert("RGB").resize((int(px),) * 2, Image.LANCZOS)
    if giro: im = im.rotate(giro)
    a = np.asarray(im); y = (np.arange(h) + desl[1]) % a.shape[0]; x = (np.arange(w) + desl[0]) % a.shape[1]; return lin(a[y][:, x])


# ── o chão ────────────────────────────────────────────────────────
def chao():
    X0, Y0, X1, Y1 = PLANTA["mapa"]; E = 160; w, h = int((X1 - X0) * E), int((Y1 - Y0) * E); rnd = random.Random(9); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); X = X0 + (xx + 0.5) / E; Y = Y1 - (yy + 0.5) / E; tr = lambda x, y: ((x - X0) * E, (Y1 - y) * E); n0, n1, n2 = ruido(w, h, 420, 1, 6), ruido(w, h, 130, 2, 5), ruido(w, h, 36, 3, 4)
    terra = ladrilha("dirt_floor", w, h, 2.1 * E, 0, (40, 90)) * 0.5 + ladrilha("dirt_floor", w, h, 3.3 * E, 90, (300, 10)) * 0.5; bruta = ladrilha("grass_path_2", w, h, 2.9 * E, 0, (120, 60)) * 0.6 + ladrilha("grass_path_2", w, h, 4.1 * E, 90, (20, 400)) * 0.4; mato = ladrilha("withered_grass", w, h, 1.9 * E, 0, (0, 200)); horta = ladrilha("excavated_soil_wall", w, h, 1.6 * E)
    for q, m in ((terra, 0.30), (bruta, 0.23), (mato, 0.30), (horta, 0.09)): q *= m / float((q @ LUM).mean())

    def tira(pts, larg, mole):
        """Faixa de largura irregular ao longo de uma linha."""
        im = Image.new("L", (w // 4, h // 4), 0); d = ImageDraw.Draw(im); P = [tuple(c / 4 for c in tr(*p)) for p in pts]; d.line(P, fill=255, width=max(1, int(larg * E / 4)), joint="curve"); [d.ellipse([x - larg * E / 8, y - larg * E / 8, x + larg * E / 8, y + larg * E / 8], fill=255) for x, y in P]
        return np.asarray(Image.fromarray(macio(np.asarray(im, np.float32) / 255, mole * E / 4), "F").resize((w, h), Image.BICUBIC))
    def roda(x, y, rx, ry, mole=0.5): r = np.sqrt(((X - x) / rx) ** 2 + ((Y - y) / ry) ** 2); return 1 - passo(1 - mole, 1 + mole * 0.4, r + (n1 - 0.5) * 0.7)
    tri = np.zeros((h, w), np.float32)
    for pts, larg in PLANTA["trilhas"]: tri = np.maximum(tri, passo(0.34, 0.62, tira(pts, larg, 0.10) + (n1 - 0.5) * 0.55 + (n2 - 0.5) * 0.25))
    for x, y, rx, ry in PLANTA["gasto"]: tri = np.maximum(tri, roda(x, y, rx, ry) * 0.92)
    ver = np.maximum(passo(0.47, 0.66, n0 * 0.55 + n1 * 0.45), 0) * 0.9; bx0, bx1, by1 = PLANTA["cerca"]; perto = np.minimum(np.minimum(X - bx0, bx1 - X), by1 - Y); ver = np.maximum(ver, 1 - passo(0.15, 1.05, perto + (n1 - 0.5) * 0.9)); ver *= 1 - tri
    a = bruta * (0.80 + 0.30 * n0[..., None]); a = a * (1 - ver[..., None]) + mato * np.array([0.52, 0.56, 0.42], np.float32) * (0.62 + 0.5 * n2[..., None]) * ver[..., None]; a = a * (1 - tri[..., None]) + terra * (0.86 + 0.26 * n1[..., None]) * tri[..., None]
    so = np.zeros((h, w), np.float32); lh, ld = PLANTA["canteiro"]                       # terra preta que caiu em volta dos canteiros
    for cx, cy in PLANTA["horta"]: q = np.maximum(np.abs(X - cx) - lh / 2, np.abs(Y - cy) - ld / 2); so = np.maximum(so, 1 - passo(-0.02, 0.30, q + (n1 - 0.5) * 0.34 + (n2 - 0.5) * 0.14))
    a = a * (1 - 0.72 * so[..., None]) + horta * 0.72 * so[..., None]
    for x, y, rx, ry, f in PLANTA["molhado"]: a *= 1 - f * roda(x, y, rx, ry, 0.35)[..., None]           # respingo do tanque, xixi das galinhas
    d_ = Image.new("L", (w, h), 0); e_ = Image.new("L", (w, h), 0); D, S_ = ImageDraw.Draw(d_), ImageDraw.Draw(e_)
    for _ in range(5200):                                                                # pedrinhas, com a sombra delas
        x, y = rnd.uniform(0, w), rnd.uniform(0, h); r = min(7.0, abs(rnd.gauss(0, 1.9)) + 1.1); k = rnd.uniform(0.6, 1.0); S_.ellipse([x - r + 1.5, y - r * k - 1.5, x + r + 2.2, y + r * k - 0.6], fill=150); D.ellipse([x - r, y - r * k, x + r, y + r * k], fill=int(rnd.uniform(70, 235)))
    pe, se = np.asarray(d_, np.float32) / 255, np.asarray(e_, np.float32) / 255; livre = 1 - 0.85 * np.maximum(so, ver * 0.9); a = a * (1 - 0.55 * (se * livre)[..., None]); a = a * (1 - (pe * livre > 0.05)[..., None] * 0.85) + np.array([0.33, 0.31, 0.28], np.float32) * (pe * livre)[..., None] * 0.85
    fo = Image.new("RGBA", (w, h), (0, 0, 0, 0)); F = ImageDraw.Draw(fo); ax, ay, ar = PLANTA["folhas"]                                    # folhas caídas, já pisadas, embaixo da árvore
    for _ in range(1500):
        q = abs(rnd.gauss(0, 0.62)); t = rnd.uniform(0, 6.28); x, y = tr(ax + ar * q * math.cos(t), ay + ar * q * math.sin(t)); g = rnd.uniform(0, 3.14); c, s = math.cos(g), math.sin(g); L = rnd.uniform(4, 9); W = L * rnd.uniform(0.3, 0.5); v = rnd.uniform(0.35, 1.25); P = [(x + u * L * c - z * W * s, y + u * L * s + z * W * c) for u, z in ((-1, 0), (-0.4, 0.9), (0.3, 0.8), (1, 0), (0.3, -0.8), (-0.4, -0.9))]; F.polygon([(p + 1.5, r - 1.5) for p, r in P], fill=(0, 0, 0, 90)); F.polygon(P, fill=(int(150 * min(1, v)), int(118 * min(1, v)), int(78 * min(1, v)), 235))
    f = np.asarray(fo, np.float32); m = f[..., 3:] / 255; a = a * (1 - m) + lin(f[..., :3]) * m
    print("chao: luz média %.3f" % float((a @ LUM).mean())); salva(srgb(a), "chao")


# ── tábuas ────────────────────────────────────────────────────────
def tabua():
    """Dezesseis tábuas de pé, lado a lado, cada uma de um tom: cinza de sol, mais escura, com resto de cal. Embaixo a madeira bebeu a terra."""
    L = 2048; C = 128; r = np.random.default_rng(4); a = np.zeros((L, L, 3), np.float32); fontes = [lin(np.asarray(Image.open(os.path.join(TEXT, n, "cor.jpg")).convert("RGB"))) for n in ("brown_planks_03", "worn_planks")]
    tons = [0.165, 0.110, 0.200, 0.135, 0.090, 0.180, 0.125, 0.220, 0.150, 0.100, 0.290, 0.325, 0.270, 0.345, 0.300, 0.255]           # as seis últimas: madeira mais clara (portão, porta, cruzes)
    for k in range(16):
        f = fontes[0]; j = k % 9; x0 = int((j + 0.10) * L / 9.0) + 2; q = f[:, x0:x0 + 200]; q = np.roll(q, int(r.integers(0, L)), 0); q = np.stack([np.asarray(Image.fromarray(q[..., c], "F").resize((C, L), Image.LANCZOS)) for c in range(3)], -1); q = np.maximum(q, 0.002); m = float((q @ LUM).mean()); q = q / m; q = q ** (1.25 if k < 10 else 1.0); q /= float((q @ LUM).mean())
        veio = ruido(C, L, 30, 50 + k, 3); v2 = np.asarray(Image.fromarray(r.random((8, C)).astype(np.float32), "F").resize((C, L), Image.BICUBIC)); a[:, k * C:(k + 1) * C] = q * tons[k] * (0.80 + 0.22 * veio[..., None] + 0.24 * v2[..., None])
    y = np.arange(L, dtype=np.float32)[:, None] / L; n = ruido(L, L, 90, 77, 5); pe = passo(0.80, 1.0, y + (n - 0.5) * 0.22); a *= (1 - 0.62 * pe)[..., None]; topo = 1 - passo(0.0, 0.05, y + (n - 0.5) * 0.05); a *= (1 + 0.35 * topo)[..., None]
    im = Image.fromarray(srgb(a).astype(np.uint8)); d = ImageDraw.Draw(im); rn = random.Random(3)
    for k in range(16):
        d.line([(k * C, 0), (k * C, L)], fill=(26, 23, 20), width=3)
        for yy in (0.17, 0.72):
            for dx in (0.32, 0.68): x, z = (k + dx) * C + rn.uniform(-5, 5), yy * L + rn.uniform(-14, 14); d.ellipse([x - 4, z - 4, x + 4, z + 4], fill=(22, 18, 15)); d.line([(x, z), (x + rn.uniform(-2, 2), z + rn.uniform(30, 120))], fill=(52, 44, 38), width=3)      # prego e o escorrido da ferrugem
    salva(im, "tabua")


# ── céu ───────────────────────────────────────────────────────────
def ceu():
    """Faixa de céu de noite de lua com nuvem: cinza que clareia perto do horizonte, nuvens compridas com a beira acesa."""
    w, h = 2048, 768; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); v = 1 - yy / h; base = 0.30 + 0.22 * (1 - passo(0.0, 0.75, v)); q = np.zeros((h, w), np.float32)
    for k, (cel, est, p) in enumerate(((620, 3.4, 1.0), (300, 2.8, 0.62), (140, 2.2, 0.36), (64, 1.8, 0.20), (30, 1.5, 0.11))): n = ruido(int(w / est), h, cel / est, 20 + k, 2); q += p * np.asarray(Image.fromarray(n, "F").resize((w, h), Image.BICUBIC))
    q = (q - q.mean()) / q.std(); nu = passo(-0.35, 1.25, q); gx = np.roll(q, 10, 1) - np.roll(q, -10, 1); gy = np.roll(q, -8, 0) - np.roll(q, 8, 0); beira = np.clip(gx * 0.8 + gy * 1.1, -1, 1); lua = np.exp(-(((xx / w - 0.60) / 0.30) ** 2 + ((v - 0.62) / 0.55) ** 2))
    a = base * (0.72 + 0.34 * lua) + nu * (0.17 + 0.42 * lua) + np.clip(beira, 0, 1) * nu * (0.10 + 0.30 * lua) - np.clip(-beira, 0, 1) * nu * 0.12; r = np.random.default_rng(6)
    for _ in range(60):
        x, y = int(r.integers(2, w - 2)), int(r.integers(2, int(h * 0.7)))
        if nu[y, x] < 0.16: a[y:y + 2, x:x + 2] += r.uniform(0.15, 0.5)
    a = macio(np.clip(a, 0.05, 1.0), 1.2); salva(np.repeat(srgb(a)[..., None], 3, 2), "ceu"); print("céu: média %.3f" % float(a.mean()))


# ── folha da couve ────────────────────────────────────────────────
def couve():
    """A folha inteira, da base (embaixo) à ponta: nervura clara e grossa, veias que se abrem, a beira mais escura."""
    w, h = 384, 512; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u = xx / w * 2 - 1; v = 1 - yy / h; n = ruido(w, h, 70, 31, 4); a = 0.245 * (0.78 + 0.44 * n) * (1.06 - 0.22 * np.abs(u)); im = Image.new("L", (w * 2, h * 2), 0); d = ImageDraw.Draw(im)
    def vein(p, q, g0, g1, cor, cv): P = [(p[0] + (q[0] - p[0]) * t + cv * math.sin(t * math.pi) * 0.10, p[1] + (q[1] - p[1]) * t) for t in [k / 14 for k in range(15)]]; [d.line([((P[k][0] + 1) * w, (1 - P[k][1]) * 2 * h), ((P[k + 1][0] + 1) * w, (1 - P[k + 1][1]) * 2 * h)], fill=cor, width=max(1, int(g0 + (g1 - g0) * k / 14))) for k in range(14)]
    vein((0, 0), (0, 0.97), 34, 5, 255, 0)
    for k in range(8):
        z = 0.12 + 0.10 * k
        for s in (-1, 1): L = 0.92 - 0.35 * abs(z - 0.45); vein((0, z), (s * L, min(0.99, z + 0.25 + 0.02 * k)), 12 - k * 0.8, 3, 205, -s); [vein((s * L * t, z + (0.25 + 0.02 * k) * t), (s * min(1, L * t + 0.20), min(0.99, z + (0.25 + 0.02 * k) * t + 0.03)), 4, 2, 130, 0) for t in (0.35, 0.65)]
    m = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255; a = a * (1 - 0.30 * np.clip(macio(m, 5) * 1.6 - m, 0, 1)); a = a * (1 - m) + 0.56 * m; c = a[..., None] * np.array([0.86, 1.06, 0.80], np.float32); salva(srgb(c), "couve")


# ── palha trançada ────────────────────────────────────────────────
def palha():
    """Trança de palha em voltas (u = em volta, v = do meio para a beira), para o chapéu do espantalho."""
    w, h = 1024, 512; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); f = 32.0; r = yy % f / f; q = np.floor(yy / f); ph = (xx / 21.0 + q * 0.5) % 1; ta = np.abs(((xx / 21.0 + q * 0.5 + (r - 0.5) * 1.1) % 1) - 0.5) * 2; a = 0.44 * (0.62 + 0.38 * np.sin(r * math.pi) ** 0.6) * (0.72 + 0.34 * ta) * (0.70 + 0.5 * ruido(w, h, 120, 12, 5)); a *= 1 - 0.55 * ((r < 0.10) | (r > 0.95)); rn = np.random.default_rng(2)
    for _ in range(60): x, y = int(rn.integers(0, w - 40)), int(rn.integers(0, h - 6)); a[y:y + 3, x:x + int(rn.integers(8, 34))] *= rn.uniform(0.35, 1.45)
    salva(srgb(a[..., None] * np.array([1.12, 1.0, 0.70], np.float32)), "palha")


def neblina(im, alto, forca, semente, cor=0.16):
    """Clareia o pé das árvores: a névoa baixa que separa a cerca do mato. alto = até onde ela sobe (parte da altura da imagem)."""
    a = np.asarray(im).copy(); h, w = a.shape[:2]; y = 1 - np.arange(h, dtype=np.float32)[:, None] / h; n = ruido(w, h, min(w, h) * 0.55, semente, 4); f = np.clip(1 - (y + (n - 0.5) * alto * 0.7) / alto, 0, 1) ** 1.25 * forca; c = lin(a[..., :3]); c = c * (1 - f[..., None]) + np.array([0.94, 1.0, 1.02], np.float32) * cor * f[..., None]; a[..., :3] = srgb(c); return Image.fromarray(a, "RGBA")


# ── o mato atrás da cerca ─────────────────────────────────────────
def _folhagem(w, h, dentro, luz, n, tam, semente, cor=(0.052, 0.058, 0.046), sobe=0.0):
    """Massa de folhas pinceladas: dentro(x, y) de 0 a 1 = onde há árvore; luz(x, y) = quanto a lua pega ali. Fundo transparente."""
    r = random.Random(semente); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); P = []
    while len(P) < n:
        x, y = r.uniform(0, w), r.uniform(0, h)
        if r.random() < dentro(x, y): P.append((x, y))
    P.sort(key=lambda p: r.random() + 0.6 * luz(*p))
    for x, y in P:
        k = luz(x, y) * r.uniform(0.55, 1.35); c = tuple(int(v) for v in srgb(np.array(cor) * (0.42 + 1.5 * k))); a = r.gauss(math.pi / 2, 0.55) if sobe else r.uniform(0, math.pi); L = tam * r.uniform(0.6, 1.5); q = L * r.uniform(0.22, 0.42) if not sobe else L * 0.16; ca, sa = math.cos(a) * L, -math.sin(a) * L; na, nb = -math.sin(a) * q, -math.cos(a) * q
        d.polygon([(x - ca, y - sa), (x - ca * 0.2 + na, y - sa * 0.2 + nb), (x + ca, y + sa), (x - ca * 0.2 - na, y - sa * 0.2 - nb)], fill=(*c, 255))
    return im


def cipreste():
    """Três ciprestes: chama estreita e alta, a beira de pincel, o lado esquerdo mais claro."""
    for k in range(3):
        w, h = 460, 1840; r = np.random.default_rng(80 + k); on = np.interp(np.arange(h), np.linspace(0, h, 34), r.normal(0, 0.055, 34)); torto = np.interp(np.arange(h), np.linspace(0, h, 7), r.normal(0, 14, 7) * np.linspace(0.4, 1, 7)[::-1])
        def raio(y): t = y / h; return max(0.0, w * 0.36 * (math.sin(math.pi * min(1, t * 0.62 + 0.02)) ** 0.85) * (1 + on[int(min(h - 1, y))] * 2.2)) * (1 if t < 0.93 else 0.75)
        dentro = lambda x, y: 0.0 if abs(x - w / 2 - torto[int(y)]) > raio(y) else 1.0; luz = lambda x, y: max(0.0, min(1.0, 0.42 - 0.52 * (x - w / 2 - torto[int(y)]) / max(8, raio(y)) + 0.10 * math.sin(y * 0.021 + x * 0.05)))
        im = _folhagem(w, h, dentro, luz, 15000, 17, 90 + k, sobe=1.0); d = ImageDraw.Draw(im); d.rectangle([w / 2 - 12, h - 60, w / 2 + 12, h], fill=(38, 36, 32, 255)); salva(neblina(im, 0.50, 0.62, 95 + k), "cipreste_%d" % k)


def mata():
    """A mata fechada: copas de tamanhos diferentes, buracos de céu entre elas, o pé quase preto."""
    w, h = 4096, 640; r = random.Random(15); C = []
    x = -100
    while x < w + 100: rr = r.uniform(85, 190); C.append((x, h - r.uniform(170, 430) + rr * 0.2, rr, rr * r.uniform(0.7, 1.05))); x += rr * r.uniform(0.55, 0.95)
    for _ in range(26): C.append((r.uniform(0, w), h - r.uniform(130, 300), r.uniform(60, 120), r.uniform(60, 110)))
    A = np.zeros((h, w), np.float32); B = np.zeros((h, w), np.float32); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); n = ruido(w, h, 90, 61, 5)
    for a, b, p, q in C: m = np.sqrt(((xx - a) / p) ** 2 + ((yy - b) / q) ** 2) + (n - 0.5) * 0.75; k = np.clip((1.0 - m) / 0.16, 0, 1); A = np.maximum(A, k); l = np.clip(0.55 - 0.35 * (xx - a) / p - 0.55 * (yy - b) / q, 0, 1.2) * (k > 0); B = np.where(k > 0.4, np.maximum(B * 0.65, l), B)
    A = np.maximum(A, np.clip((yy - (h - 185) + (n - 0.5) * 120) / 14, 0, 1)); B = np.where(yy > h - 190, B * np.clip(1 - (yy - (h - 190)) / 210, 0.15, 1), B); G = lambda M: (lambda x, y: float(M[int(y), int(x)])); im = _folhagem(w, h, G(A), G(np.clip(B, 0, 1)), 120000, 9, 16)
    a = np.asarray(im).copy(); cheio = (macio(A, 2) > 0.62) & (a[..., 3] < 10); a[cheio] = (28, 30, 26, 255); im = Image.fromarray(a, "RGBA"); d = ImageDraw.Draw(im)
    for _ in range(34): x = r.uniform(0, w); y0 = h - r.uniform(120, 260); g = r.uniform(3, 8); d.polygon([(x - g, h), (x - g * 0.6, y0), (x + g * 0.6, y0), (x + g, h)], fill=(52, 50, 44, 255))
    salva(neblina(im, 0.62, 0.85, 98), "mata")


def moita():
    """Moita escura e solta, mais alta no meio: fecha os lados do quintal sem mostrar onde a folha acaba."""
    for k in range(2):
        w, h = 1400, 700; r = random.Random(33 + k); A = np.zeros((h, w), np.float32); B = np.zeros((h, w), np.float32); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); n = ruido(w, h, 110, 71 + k, 5)
        for _ in range(46):
            t = r.uniform(-0.92, 0.92); top = (1 - abs(t) ** 2.4) * (0.62 + 0.38 * math.sin(t * 5 + k * 2 + 1)); p, q = r.uniform(70, 150), r.uniform(60, 130); a, b = w / 2 + t * (w / 2 - 130), h - r.uniform(0.05, 1.0) * top * (h - 170) - 30; m = np.sqrt(((xx - a) / p) ** 2 + ((yy - b) / q) ** 2) + (n - 0.5) * 0.8; c = np.clip((1.0 - m) / 0.16, 0, 1); A = np.maximum(A, c); l = np.clip(0.55 - 0.40 * (xx - a) / p - 0.55 * (yy - b) / q, 0, 1.2) * (c > 0); B = np.where(c > 0.4, np.maximum(B * 0.6, l), B)
        G = lambda M: (lambda x, y: float(M[int(y), int(x)])); im = _folhagem(w, h, G(A), G(np.clip(B, 0, 1)), 42000, 11, 26 + k); a = np.asarray(im).copy(); a[(macio(A, 2) > 0.62) & (a[..., 3] < 10)] = (24, 26, 22, 255); salva(Image.fromarray(a, "RGBA"), "moita_%d" % k)


# ── marca de bota ─────────────────────────────────────────────────
def bota():
    """Sola de bota de borracha marcada em terra úmida: frisos na planta e no salto. Fundo transparente; a ponta para cima."""
    w, h = 220, 560; im = Image.new("L", (w * 2, h * 2), 0); d = ImageDraw.Draw(im); P = [(0.30, 0.02), (0.55, 0.0), (0.78, 0.05), (0.92, 0.16), (0.93, 0.30), (0.84, 0.44), (0.76, 0.56), (0.27, 0.56), (0.14, 0.42), (0.10, 0.26), (0.15, 0.11)]; S = [(0.26, 0.66), (0.77, 0.66), (0.83, 0.80), (0.79, 0.93), (0.66, 1.0), (0.38, 1.0), (0.24, 0.93), (0.20, 0.80)]
    for q in (P, S): d.polygon([(x * w * 2, y * h * 1.98 + 4) for x, y in q], fill=205)
    d.polygon([(x * w * 2, y * h * 1.98 + 4) for x, y in ((0.28, 0.55), (0.75, 0.55), (0.76, 0.67), (0.27, 0.67))], fill=105)
    for k in range(13):
        y = (0.05 + 0.040 * k) * h * 2; d.line([(0, y + 16), (w, y - 12), (w * 2, y + 16)], fill=60, width=11)
    for k in range(6): y = (0.69 + 0.052 * k) * h * 2; d.line([(0, y), (w * 2, y)], fill=60, width=11)
    m = Image.new("L", (w * 2, h * 2), 0); e = ImageDraw.Draw(m); [e.polygon([(x * w * 2, y * h * 1.98 + 4) for x, y in q], fill=255) for q in (P, S, [(0.28, 0.55), (0.75, 0.55), (0.76, 0.67), (0.27, 0.67)])]
    a = np.minimum(np.asarray(im, np.float32), np.asarray(m, np.float32)) / 255; a = np.asarray(Image.fromarray(macio(a, 2.4), "F").resize((w, h), Image.BOX)); n = ruido(w, h, 60, 8, 5); a = np.clip(a * np.clip(0.35 + 1.3 * n, 0, 1.15), 0, 1); q = np.zeros((h, w, 4), np.uint8); q[..., :3] = np.array([44, 36, 28])[None, None] * (0.7 + 0.6 * n[..., None]); q[..., 3] = np.clip(a * 255, 0, 255); salva(Image.fromarray(q, "RGBA"), "bota")


def _traco(im, pts, r, semente, falha=0.30):
    """Passa um pincel de pó pela linha: carimbos redondos de beira gasta. im = mapa 0..1."""
    rnd = np.random.default_rng(semente); h, w = im.shape; P = np.array(pts, float)
    for a, b in zip(P, P[1:]):
        n = max(2, int(np.hypot(*(b - a)) / (r * 0.30)))
        for k in range(n):
            c = a + (b - a) * k / n + rnd.normal(0, r * 0.10, 2); q = r * rnd.uniform(0.78, 1.12); x0, x1, y0, y1 = int(max(0, c[0] - q)), int(min(w, c[0] + q + 1)), int(max(0, c[1] - q)), int(min(h, c[1] + q + 1))
            if x1 <= x0 or y1 <= y0: continue
            yy, xx = np.mgrid[y0:y1, x0:x1]; d = np.hypot(xx - c[0], yy - c[1]) / q; im[y0:y1, x0:x1] = np.maximum(im[y0:y1, x0:x1], (1 - passo(0.55, 1.0, d)) * rnd.uniform(1 - falha, 1.0))


LETRAS = {"E": [[(.95, .02), (.05, 0), (0, .98), (.98, 1)], [(.03, .50), (.72, .47)]], "L": [[(.05, 0), (0, 1), (.90, .97)]], "A": [[(0, 1), (.46, 0), (1, 1.02)], [(.20, .64), (.80, .60)]], "T": [[(0, .03), (1, 0)], [(.52, 0), (.47, 1)]], "N": [[(.02, 1), (0, 0), (.94, .98), (1, .02)]], "H": [[(.04, 0), (0, 1)], [(.96, .02), (1, 1)], [(.02, .52), (.98, .47)]], "D": [[(.05, 0), (0, 1), (.52, .92), (.96, .52), (.55, .08), (.03, .02)]],
          "O": [[(.5 + .5 * np.sin(t), .5 - .52 * np.cos(t)) for t in np.linspace(0.1, 6.4, 18)]], "1": [[(.20, .22), (.62, 0), (.58, 1)], [(.25, 1), (.95, .98)]], "3": [[(.06, .10), (.55, 0), (.94, .22), (.50, .47), (.98, .72), (.55, 1), (.02, .88)]]}


def _escreve(im, txt, x, y, la, al, r, semente, torto=0.05, junta=0.30, acento=None):
    rnd = np.random.default_rng(semente)
    for k, c in enumerate(txt):
        if c != " ":
            g = rnd.normal(0, torto); e = rnd.uniform(0.90, 1.10); dy = rnd.normal(0, al * 0.045)
            for tr in LETRAS[c]: _traco(im, [(x + (px + (py - 0.5) * g) * la * e, y + dy + py * al * e) for px, py in tr], r, semente * 50 + k)
            if acento == k: _traco(im, [(x + la * 0.42, y - al * 0.12), (x + la * 0.80, y - al * 0.30)], r, 7)
        x += la * (1 + junta) * (0.75 if c == " " else 1.0)


def escrito():
    """Cal no chão, letra de criança: ELA TÁ NO / TELHADO."""
    w, h = 1200, 800; im = np.zeros((h, w), np.float32); _escreve(im, "ELA TÁ NO".replace("Á", "A"), 40, 118, 96, 232, 21, 3, 0.10, 0.26, 5); _escreve(im, "TELHADO", 70, 470, 116, 262, 22, 4, 0.10, 0.27); g = ruido(w, h, 7, 5, 3); im = im * passo(0.22, 0.52, g + 0.30 * im); po = passo(0.72, 0.80, ruido(w, h, 9, 8, 2)) * passo(0.02, 0.4, macio(im, 26)) * 0.55; a = np.clip(np.maximum(im, po), 0, 1); c = np.full((h, w, 3), 214.0); c *= (0.86 + 0.18 * ruido(w, h, 40, 2, 4))[..., None]; salva(np.dstack([c, a * 255]), "escrito")


def treze():
    """13 a pincel preto, para a tábua da cruz."""
    w, h = 520, 400; im = np.zeros((h, w), np.float32); _escreve(im, "13", 78, 60, 150, 280, 30, 6, 0.03, 0.36); a = im * passo(0.10, 0.34, ruido(w, h, 9, 5, 3) + 0.25 * im); salva(np.dstack([np.full((h, w, 3), 22.0), a * 255]), "treze")


def colete():
    """Colete de vigia: pano escuro, faixa refletiva e o 13 branco no peito."""
    w, h = 640, 640; c = np.full((h, w, 3), (36.0, 37.0, 43.0)); c *= (0.80 + 0.40 * ruido(w, h, 60, 3, 5))[..., None]; yy, xx = np.mgrid[0:h, 0:w]
    for y0, y1 in ((440, 500),): f = passo(y0 - 2, y0 + 2, yy) * (1 - passo(y1 - 2, y1 + 2, yy)); c = c * (1 - f[..., None]) + f[..., None] * (176.0 * (0.80 + 0.30 * ruido(w, h, 30, 9, 4)))[..., None]
    c[:, 317:323] *= 0.45; im = np.zeros((h, w), np.float32); _escreve(im, "13", 158, 84, 138, 290, 30, 9, 0.0, 0.34); a = (im * passo(0.05, 0.25, ruido(w, h, 12, 5, 3) + 0.3 * im))[..., None]; c = c * (1 - a) + 206.0 * a; m = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)); c *= (0.55 + 0.45 * passo(4, 26, m))[..., None]; salva(c, "colete")


def fogo():
    """Seis quadros de fogo: línguas que sobem e se soltam, miolo claro."""
    w, h = 384, 640; yy, xx = np.mgrid[0:h, 0:w]; v = 1 - yy / (h - 1.0); u = (xx / (w - 1.0) - 0.5) * 2; W2, H2 = w, h * 3; gr, fi = ruido(W2, H2, 120, 11, 4), ruido(W2, H2, 46, 12, 4)
    for k in range(6):
        d1, d2 = int(k * 150) % (H2 - h), int(k * 260) % (H2 - h); n = 0.62 * gr[d1:d1 + h] + 0.38 * fi[d2:d2 + h]; de = (gr[(d1 + 300) % (H2 - h):][:h] - 0.5) * 0.9 * v; la = 0.80 * (1 - v ** 1.25) ** 0.75 + 0.03; q = 1 - np.abs(u + de) / np.maximum(la, 0.02); i = q * 1.05 + (n - 0.5) * (1.4 + 2.2 * v) - 0.55 * v ** 1.6; i *= passo(0.0, 0.05, v) * (1 - passo(0.90, 1.0, v)); a = passo(0.02, 0.42, i); b = np.clip(0.30 + 0.95 * passo(0.10, 0.95, i), 0, 1); c = np.dstack([255 * b ** 0.5, 255 * b ** 1.0, 255 * b ** 1.9]); salva(np.dstack([c, a * 255 * 0.96]), "fogo_%d" % k)


if __name__ == "__main__":
    for f in sys.argv[1:] or ("chao", "tabua", "ceu", "couve", "palha", "cipreste", "mata", "moita", "bota"): globals()[f]()
