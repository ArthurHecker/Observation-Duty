"""Imagens da Sala (CAM 2), rodada 7: as cartas da Célia, as letras do copo, a partitura, os quatro retratos abrindo a boca, o retrato da cadeira vazia, o pano do boi e a pena da coruja.
    python3 tools/arte/r7_sala.py [cartas letras partitura retratos cadeira boi coruja]   → build/tex/r7_sala_*.png"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI)); TEX = os.path.join(RAIZ, "build", "tex")
MAO, SERIFA = os.path.join(AQUI, "fontes", "PatrickHand-Regular.ttf"), "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F = lambda n, t: ImageFont.truetype(n, t)
suave = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


def salva(im, nome): im.save(os.path.join(TEX, "r7_sala_%s.png" % nome), optimize=True); print("r7_sala_%s.png" % nome, im.size)


def nuvem(w, h, escala, semente, oitavas=5):
    """Ruído macio 0–1, do tamanho pedido."""
    rng = np.random.default_rng(semente); s = np.zeros((h, w)); a, t = 1.0, 0.0
    for k in range(oitavas):
        n = max(2, int(max(w, h) / escala * 2 ** k)); g = Image.fromarray((rng.random((max(2, n * h // max(w, h) + 2), max(2, n * w // max(w, h) + 2))) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC); s += a * np.asarray(g, float) / 255; t += a; a *= 0.55
    s /= t; return (s - s.min()) / (s.max() - s.min())


def papel(w, h, cor, semente, sujo=0.25):
    """Papel velho: manchas largas, fibra fina e beirada escurecida."""
    n = nuvem(w, h, 160, semente); f = nuvem(w, h, 5, semente + 1, 2); y, x = np.mgrid[0:h, 0:w]; b = np.clip(np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / (0.06 * w), 0, 1)
    k = (1 - sujo * np.clip((n - 0.45) * 2.2, 0, 1)) * (0.94 + 0.10 * f) * (0.84 + 0.16 * b); return Image.fromarray(np.clip(np.array(cor)[None, None] * k[..., None], 0, 255).astype(np.uint8))


def rabisco(d, x, y, larg, alt, r, cor, esp=3):
    """Letra corrida que não se lê: laços e hastes."""
    p = []; q = x
    while q < x + larg:
        if r.random() < 0.13: d.line(p, fill=cor, width=esp, joint="curve") if len(p) > 1 else None; p = []; q += alt * r.uniform(0.5, 0.8); continue
        h = alt * (r.uniform(0.9, 1.5) if r.random() < 0.22 else r.uniform(0.35, 0.6)) * (-1 if r.random() < 0.10 else 1); w = alt * r.uniform(0.22, 0.42)
        p += [(q, y), (q + w * 0.55, y - h), (q + w * 0.35, y - h * 0.5), (q + w, y)]; q += w
    if len(p) > 1: d.line(p, fill=cor, width=esp, joint="curve")


def cartas():
    """Oito envelopes (4 × 2): em cima quatro frentes, com tarja de correio aéreo, selo, carimbo e endereço à mão; embaixo quatro versos, todos colados."""
    W, H = 512, 352; a = Image.new("RGB", (W * 4, H * 2))
    for i in range(8):
        r = random.Random(20 + i); im = papel(W, H, ((232, 224, 200), (222, 212, 186), (236, 230, 212), (214, 206, 184))[i % 4], 60 + i, 0.20); d = ImageDraw.Draw(im); tinta = ((30, 32, 58), (38, 28, 26), (26, 30, 48), (44, 30, 28))[i % 4]
        if i < 4:
            if i != 1:
                for k in range(-2, 40):                                                # a tarja
                    c = ((120, 28, 26), (34, 46, 96))[k % 2]; x = k * 30
                    for y0, y1 in ((0, 20), (H - 20, H)): d.polygon([(x, y0), (x + 15, y0), (x + 5, y1), (x - 10, y1)], fill=c)
                    if x < H:
                        for x0, x1 in ((0, 20), (W - 20, W)): d.polygon([(x0, x), (x0, x + 15), (x1, x + 5), (x1, x - 10)], fill=c)
            s = Image.new("RGB", (92, 112), (238, 232, 216)); e = ImageDraw.Draw(s); e.rectangle((8, 8, 83, 103), fill=((86, 58, 44), (52, 66, 60), (92, 44, 44), (58, 56, 78))[i]); e.ellipse((26, 26, 66, 74), fill=(206, 194, 168)); e.polygon([(18, 100), (46, 66), (74, 100)], fill=(190, 178, 150)); im.paste(s, (W - 134, 34))
            for q in (34, 42): d.ellipse((W - 214 - q, 84 - q, W - 214 + q, 84 + q), outline=(60, 54, 52), width=3)
            for k in range(4): d.line([(W - 176 + t * 6, 62 + k * 15 + 5 * math.sin(t * 0.9)) for t in range(24)], fill=(60, 54, 52), width=3)
            for k, (x, l) in enumerate(((104, 236), (104, 300), (148, 250), (196, 200))): rabisco(d, x, 172 + k * 40, l, 24, r, tinta, 4)
        else:
            m = (W / 2 + r.uniform(-6, 6), H * 0.60); g = Image.new("L", (W, H)); e = ImageDraw.Draw(g); e.polygon([(0, 0), (W, 0), m], fill=255); som = g.filter(ImageFilter.GaussianBlur(9)); im = Image.composite(Image.fromarray((np.asarray(im, float) * 0.70).astype(np.uint8)), im, Image.fromarray((np.asarray(som, float) * (np.asarray(g) == 0)).astype(np.uint8))); d = ImageDraw.Draw(im)
            d.line([(0, 0), m, (W, 0)], fill=(120, 108, 88), width=4); d.line([(0, H), (m[0] - 26, m[1] - 22)], fill=(168, 156, 132), width=3); d.line([(W, H), (m[0] + 26, m[1] - 22)], fill=(168, 156, 132), width=3); rabisco(d, 150, 58, 200, 20, r, tinta, 4)
            if i in (5, 7): d.ellipse((m[0] - 30, m[1] - 52, m[0] + 30, m[1] + 6), fill=(74, 20, 18)); d.ellipse((m[0] - 18, m[1] - 40, m[0] + 18, m[1] - 6), outline=(118, 46, 40), width=4)      # lacre
        a.paste(im, (i % 4 * W, i // 4 * H))
    salva(a, "cartas")


def letras():
    """Quarenta casas (8 × 5) de papel cortado à mão: A a Z, 0 a 9, SIM e NÃO (duas casas cada)."""
    T = 160; a = Image.new("RGB", (T * 8, T * 5), (0, 0, 0)); casas = [(c, 1) for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"] + [("SIM", 2), ("NÃO", 2)]; k = 0
    for i, (s, n) in enumerate(casas):
        r = random.Random(i); c = papel(T * n, T, (238, 231, 210), 200 + i, 0.16); g = Image.new("L", (T * n, T)); d = ImageDraw.Draw(g); f = F(MAO, 158 if n == 1 else 146); b = d.textbbox((0, 0), s, font=f, stroke_width=6); d.text(((T * n - b[2] - b[0]) / 2, (T - b[3] - b[1]) / 2), s, font=f, fill=255, stroke_width=6); g = g.rotate(r.uniform(-5, 5), Image.BICUBIC); c.paste((24, 19, 18), (0, 0), g); a.paste(c, (k % 8 * T, k // 8 * T)); k += n
    salva(a, "letras")


def partitura():
    W, H = 760, 520; im = papel(W, H, (232, 224, 202), 33, 0.22); d = ImageDraw.Draw(im); r = random.Random(6); d.line((W / 2, 0, W / 2, H), fill=(150, 138, 114), width=4)
    for pg in (0, 1):
        for p in range(5):
            y = 54 + p * 92; x0, x1 = 26 + pg * W // 2, W // 2 - 26 + pg * W // 2
            for k in range(5): d.line((x0, y + k * 9, x1, y + k * 9), fill=(70, 62, 54), width=2)
            x = x0 + 26
            while x < x1 - 12:
                k = r.randint(-2, 9); c = y + 36 - k * 4.5; d.ellipse((x - 7, c - 5, x + 7, c + 5), fill=(22, 18, 16)); s = -34 if k < 4 else 34; h = x + (6 if s < 0 else -6); d.line((h, c, h, c + s), fill=(22, 18, 16), width=3)
                if r.random() < 0.5: d.line((h, c + s, h + 22, c + s + r.choice((-5, 5))), fill=(22, 18, 16), width=6)
                x += r.uniform(20, 32)
    salva(im, "partitura")


# ── os retratos abrem a boca ───────────────────────────────────────
#        meio da boca, meia largura, queixo, quanto abre, meia largura do queixo, olhos (x, y, rx, ry), corte final (x0, y0, x1, y1)
ROSTOS = {"ret_vo": ((250, 314), 56, 398, 150, 120, ((195, 170, 40, 26), (308, 172, 36, 28)), (0, 0, 460, 600)), "ret_olavo3": ((246, 316), 46, 395, 145, 105, ((207, 186, 38, 27), (308, 196, 38, 30)), (0, 0, 460, 600)),
          "ret_celia2": ((283, 382), 58, 458, 135, 120, ((203, 238, 42, 25), (335, 236, 42, 25)), (0, 0, 460, 600)), "ret_rosa3": ((236, 150), 15, 183, 52, 34, ((224, 112, 9, 7), (247, 110, 10, 7)), (142, 28, 338, 284))}
QUADROS = 7


def boca_aberta(a, k, m, w, qx, abre, jw, olhos):
    """a = foto (h, w, 3) de 0 a 1; k de 0 a 1. O queixo desce, a pele em volta estica e no vão fica o escuro; as órbitas escurecem junto."""
    h, l = a.shape[:2]; A = abre * k; mx, my = m; w = w * (1 - 0.16 * k); ys = np.arange(-40, h + 260, dtype=float); sai = np.empty_like(a); vao = np.zeros((h, l)); Y = np.arange(h, dtype=float)
    for x in range(l):
        u = (x - mx) / w; s = math.sqrt(max(0.0, 1 - u * u)) ** 0.8 if abs(u) < 1 else 0.0; g = math.exp(-((x - mx) / jw) ** 4 / 1.2); kk = suave((ys - my) / (0.95 * w)); some = 1 - suave((ys - qx) / (A * 1.7 + 40)); baixo = my + A * s
        desce = np.where(ys >= my, A * (s * (1 - kk) + g * kk) * some, -0.16 * A * s * suave(1 - (my - ys) / (0.7 * w))); f = ys + desce; cima = my - 0.16 * A * s; ac, ab = ys < my, ys >= my
        yo = np.where(Y < cima, np.interp(Y, f[ac], ys[ac]), np.interp(Y, np.maximum.accumulate(f[ab]), ys[ab])); yo = np.clip(yo, 0, h - 1.001); i = yo.astype(int); t = (yo - i)[:, None]; sai[:, x] = a[i, x] * (1 - t) + a[np.minimum(i + 1, h - 1), x] * t; vao[:, x] = np.clip((Y - cima) / 3, 0, 1) * np.clip((baixo - Y) / 3, 0, 1) if s else 0
    y, x = np.mgrid[0:h, 0:l]; fundo = np.array((0.050, 0.036, 0.026)); dente = np.clip(1 - np.abs(y - (my - 0.10 * A + 0.05 * A)) / max(2.0, 0.055 * A), 0, 1) * (np.abs(x - mx) < w * 0.62) * (0.55 + 0.45 * np.abs(np.sin((x - mx) / w * 9.5))) * k; cor = fundo + dente[..., None] * np.array((0.34, 0.29, 0.21)); sai = sai * (1 - vao[..., None]) + cor * vao[..., None]
    for ox, oy, rx, ry in olhos: d = ((x - ox) / (rx * (1 + 0.15 * k))) ** 2 + ((y - oy) / (ry * (1 + 0.45 * k))) ** 2; e = np.clip(1.35 - d, 0, 1) * min(1, 1.25 * k); sai = sai * (1 - e[..., None]) + np.array((0.045, 0.032, 0.024)) * e[..., None]
    return sai


def retratos():
    for nome, (m, w, qx, abre, jw, olhos, fim) in ROSTOS.items():
        a = np.asarray(Image.open(os.path.join(TEX, nome + ".png")).convert("RGB"), float) / 255
        for q in range(QUADROS):
            k = (q + 1) / QUADROS; im = Image.fromarray((np.clip(boca_aberta(a, float(suave(k)), m, w, qx, abre, jw, olhos), 0, 1) * 255).astype(np.uint8)); t = float(suave(k)); z = [p + (f - p) * t for p, f in zip((0, 0, 460, 600), fim)]
            if fim[0]: im = im.crop([round(v) for v in z])                             # a Rosa está longe na foto: ela chega mais perto enquanto abre a boca
            salva(im.resize((345, 450), Image.LANCZOS), "%s_%d" % (nome, q))


# ── o quinto retrato ───────────────────────────────────────────────
def cadeira():
    """Foto de estúdio de uma cadeira de balanço vazia: o modelo da cadeira (Poly Haven, CC0) desenhado aqui mesmo, em sépia, com três quartos de volta."""
    P_ = os.path.join(RAIZ, "build", "ativos", "modelos", "Rockingchair_01"); g = json.load(open(os.path.join(P_, "Rockingchair_01.gltf"))); B = [open(os.path.join(P_, b["uri"]), "rb").read() for b in g["buffers"]]

    def ac(i): a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; t = {5126: "<f4", 5123: "<u2", 5125: "<u4"}[a["componentType"]]; n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; return np.frombuffer(B[v["buffer"]], t, a["count"] * n, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, n)
    q = g["meshes"][0]["primitives"][0]; V = ac(q["attributes"]["POSITION"]).astype(float); U = ac(q["attributes"]["TEXCOORD_0"]); T = ac(q["indices"]).reshape(-1, 3).astype(int); dif = np.asarray(Image.open(os.path.join(P_, "textures", "Rockingchair_01_diff_1k.jpg")).convert("L"), float) / 255
    V = V[:, [0, 2, 1]] * (1, -1, 1); V -= (V.min(0) + V.max(0)) / 2 * (1, 1, 0) + (0, 0, V[:, 2].min()); V /= V[:, 2].max(); a = math.radians(38); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); V = V @ R.T
    c = 2.2; L = 2.2; chao = np.array([(-c, -L, 0), (c, -L, 0), (c, 0.75, 0), (-c, 0.75, 0), (-c, 0.75, 3), (c, 0.75, 3)], float); n0 = len(V); V = np.vstack([V, chao]); U = np.vstack([U, np.zeros((6, 2))]); nt = len(T); T = np.vstack([T, np.array([(0, 1, 2), (0, 2, 3), (3, 2, 5), (3, 5, 4)]) + n0]); X = V[T]; N = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12

    def desenha(olho, alvo, f, W, H, tri):
        d = np.array(alvo, float) - olho; d /= np.linalg.norm(d); r = np.cross(d, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, d); Q = (X[tri] - olho) @ np.stack([r, u, d]).T; z = Q[..., 2]; sx = W / 2 + f * Q[..., 0] / z; sy = H / 2 - f * Q[..., 1] / z; zb = np.full((H, W), 1e9); idb = np.full((H, W), -1); wb = np.zeros((H, W, 3))
        for i in range(len(tri)):
            if z[i].min() < 0.05: continue
            x, y = sx[i], sy[i]; x0, x1, y0, y1 = max(0, int(x.min())), min(W - 1, int(x.max()) + 1), max(0, int(y.min())), min(H - 1, int(y.max()) + 1); A = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
            if x1 < x0 or y1 < y0 or abs(A) < 1e-9: continue
            py, px = np.mgrid[y0:y1 + 1, x0:x1 + 1] + 0.5; b = ((px - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (py - y[0])) / A; e = ((x[1] - x[0]) * (py - y[0]) - (px - x[0]) * (y[1] - y[0])) / A; ok = (b >= -1e-6) & (e >= -1e-6) & (b + e <= 1 + 1e-6)
            if not ok.any(): continue
            iz = (1 - b - e) / z[i, 0] + b / z[i, 1] + e / z[i, 2]; zz = 1 / iz; s = zb[y0:y1 + 1, x0:x1 + 1]; ok &= zz < s; s[ok] = zz[ok]; idb[y0:y1 + 1, x0:x1 + 1][ok] = tri[i]; wb[y0:y1 + 1, x0:x1 + 1][ok] = np.stack([(1 - b - e) / z[i, 0], b / z[i, 1], e / z[i, 2]], -1)[ok] * zz[ok][:, None]
        return zb, idb, wb, (r, u, d)
    W, H = 720, 940; olho = np.array((0.0, -3.3, 1.45)); _, idb, wb, _ = desenha(olho, (0.02, 0, 0.52), 2080, W, H, np.arange(len(T))); p = (X[idb] * wb[..., None]).sum(2); uv = (U[T][idb] * wb[..., None]).sum(2) % 1.0; al = np.where(idb < nt, 0.05 + 0.34 * dif[np.clip((uv[..., 1] * 1023).astype(int), 0, 1023), np.clip((uv[..., 0] * 1023).astype(int), 0, 1023)], 0.78); n = N[idb]; v = olho - p; n = np.where((n * v).sum(-1)[..., None] < 0, -n, n); L = np.zeros((H, W)); S = 620
    rng = np.random.default_rng(2)
    for j in range(7):                                                                  # janela grande à esquerda: sombra macia
        l = np.array((-2.3, -2.3, 2.5)) + rng.normal(0, 0.16, 3); zb, _, _, (r, u, d) = desenha(l, (0, 0, 0.35), 760, S, S, np.arange(nt)); q = (p - l) @ np.stack([r, u, d]).T; ix = np.clip((S / 2 + 760 * q[..., 0] / q[..., 2]).astype(int), 0, S - 1); iy = np.clip((S / 2 - 760 * q[..., 1] / q[..., 2]).astype(int), 0, S - 1); som = zb[iy, ix] < q[..., 2] - 0.03; w = l - p; dist = np.linalg.norm(w, axis=-1); L += np.clip((n * w).sum(-1) / dist, 0, 1) * (~som) * 9.5 / dist ** 2 / 7
    im = al * (L * 0.92 + 0.13 + 0.10 * np.clip(n[..., 2], 0, 1)); y, x = np.mgrid[0:H, 0:W]; im *= 1.12 - 0.55 * np.clip(np.hypot((x / W - 0.47) / 0.62, (y / H - 0.46) / 0.62), 0, 1.4) ** 2.2; im = 1 - np.exp(-1.75 * im); im = np.clip(im, 0, 1) ** (1 / 1.9); im = np.asarray(Image.fromarray((im * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.3)), float) / 255
    im = im * (0.90 + 0.16 * nuvem(W, H, 240, 5)) + rng.normal(0, 0.020, (H, W)); im = Image.fromarray(np.clip(np.stack([im * 232 + 14, im * 206 + 11, im * 162 + 9], -1), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); r = random.Random(3)
    for _ in range(26): a, b, e = r.uniform(0, W), r.uniform(0, H), r.uniform(0.8, 2.6); d.ellipse((a - e, b - e, a + e, b + e), fill=(222, 204, 168))
    salva(im.resize((460, 600), Image.LANCZOS), "cadeira")


# ── panos ──────────────────────────────────────────────────────────
def flor(d, x, y, r, n, cor, miolo, giro=0.0):
    for k in range(n): a = giro + 2 * math.pi * k / n; c = (x + math.cos(a) * r * 0.62, y + math.sin(a) * r * 0.62); e = r * 0.42; d.ellipse((c[0] - e, c[1] - e, c[0] + e, c[1] + e), fill=cor)
    d.ellipse((x - r * 0.32, y - r * 0.32, x + r * 0.32, y + r * 0.32), fill=miolo)


def boi():
    """O pano do boi: veludo escuro bordado de flores, folhas, estrela e lantejoula. A largura dá a volta no corpo (o meio é o dorso)."""
    W, H = 1400, 1000; im = papel(W, H, (34, 24, 27), 71, 0.25); d = ImageDraw.Draw(im); r = random.Random(14); C1, C2, C3, C4 = (226, 214, 184), (196, 70, 62), (214, 172, 82), (112, 138, 104)
    for lado in (0.25, 0.75):                                                          # um buquê grande de cada lado e a estrela
        cx, cy = W * lado, H * 0.50
        for k in range(16): a = 2 * math.pi * k / 16; q = [(cx + math.cos(a + 0.05 * j) * (70 + 26 * j), cy + math.sin(a + 0.05 * j) * (70 + 26 * j)) for j in range(9)]; d.line(q, fill=C4, width=7); [d.ellipse((p[0] - 13, p[1] - 8, p[0] + 13, p[1] + 8), fill=C4) for p in q[3::2]]
        for k in range(8): a = 2 * math.pi * k / 8 + 0.2; flor(d, cx + math.cos(a) * 235, cy + math.sin(a) * 235, 60, 6, (C1, C2)[k % 2], C3, a)
        e = [(cx + math.cos(-math.pi / 2 + math.pi * k / 5) * (118 if k % 2 == 0 else 50), cy + math.sin(-math.pi / 2 + math.pi * k / 5) * (118 if k % 2 == 0 else 50)) for k in range(10)]; d.polygon(e, fill=C1); d.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=C2)
    for cx in (0, W * 0.5, W):
        for k in range(6): flor(d, cx + r.uniform(-10, 10), 80 + k * 168, 52, 5, (C3, C1)[k % 2], C2, k)
    for _ in range(900):
        x, y = r.uniform(0, W), r.uniform(0, H)
        if im.getpixel((int(x), int(y)))[0] < 60: d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=r.choice((C1, C3, C1)))
    for y in (18, H - 18): d.line((0, y, W, y), fill=C3, width=14); [d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=C1) for x in range(0, W, 46)]
    salva(im, "boi")


def coruja():
    """Pena de coruja-branca, em fileiras de escama: dourado claro, salpicado, com uma gota escura na ponta de cada uma."""
    W = H = 720; im = Image.new("RGB", (W, H), (196, 178, 146)); d = ImageDraw.Draw(im); r = random.Random(9); lin = 18; col = 15; w, h = W / col, H / lin
    for j in range(lin, -2, -1):
        for i in range(-1, col + 1):
            x = (i + 0.5 * (j % 2)) * w; y = j * h; k = r.uniform(0.86, 1.10); c = tuple(int(min(255, v * k)) for v in (206, 190, 160)); d.ellipse((x, y - h * 0.9, x + w, y + h * 1.25), fill=c, outline=tuple(int(v * 0.70) for v in c), width=2); d.line((x + w / 2, y, x + w / 2, y + h * 1.15), fill=tuple(int(v * 0.84) for v in c), width=2)
            d.ellipse((x + w * 0.42, y + h * 0.72, x + w * 0.58, y + h * 1.06), fill=(64, 52, 44))
            for _ in range(5): p, q = x + r.uniform(0.15, 0.85) * w, y + r.uniform(0.1, 0.9) * h; d.ellipse((p - 1.6, q - 1.6, p + 1.6, q + 1.6), fill=(126, 108, 88))
    salva(im.filter(ImageFilter.GaussianBlur(0.8)), "coruja")


if __name__ == "__main__":
    for n in sys.argv[1:] or ("cartas", "letras", "partitura", "retratos", "cadeira", "boi", "coruja"): globals()[n]()
