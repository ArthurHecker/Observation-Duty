#!/usr/bin/env python3
"""Guarita colorida: PNG do Blender (build/guarita) → project/assets/guarita/*.webp, e as camadas 2D do vidro
(a mão que escorregou, as mãozinhas no alto, o homem que pede socorro). Acerta também project/data/guarita.json."""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = Path(__file__).resolve().parents[2]; E, S, D = R / "build/guarita", R / "project/assets/guarita", R / "project/data/guarita.json"; S.mkdir(parents=True, exist_ok=True)
d = json.loads(D.read_text()); rnd = np.random.default_rng(13)


def salva(im, nome, q=88): im.save(S / f"{nome}.webp", quality=q, method=6)
def ruido(w, h, b): return np.asarray(Image.fromarray((rnd.random((max(2, h // b), max(2, w // b))) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255


def mao(w, h, comp, x0, y0, giro=0.0, abre=1.0, arrasta=0, crianca=False):
    """Marca de mão no vidro: só o que encosta (almofadas dos dedos e da palma). comp = do punho à ponta, em pixels; (x0, y0) = punho; arrasta = quanto escorregou."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); c, q = math.cos(math.radians(giro)), math.sin(math.radians(giro)); X = ((xx - x0) * c - (y0 - yy) * q) / comp; Y = ((xx - x0) * q + (y0 - yy) * c) / comp; m = np.zeros((h, w), np.float32); gd = 1.16 if crianca else 1.0; cp = 0.84 if crianca else 1.0

    def oval(cx, cy, rx, ry, ang, f):
        nonlocal m; t = math.radians(ang); u = ((X - cx) * math.cos(t) - (Y - cy) * math.sin(t)) / rx; v = ((X - cx) * math.sin(t) + (Y - cy) * math.cos(t)) / ry; d = np.sqrt(u * u + v * v); k = np.clip((1 - d) / 0.22, 0, 1); k = k * k * (3 - 2 * k) * (0.72 + 0.28 * np.clip(d, 0, 1) ** 3); m = np.maximum(m, k * f)
    oval(0.0, 0.30, 0.215, 0.27, 0, 0.50); oval(0.105, 0.21, 0.098, 0.185, 22, 0.78); oval(-0.105, 0.22, 0.092, 0.205, -5, 0.74); oval(-0.005, 0.475, 0.205, 0.075, 0, 0.80)
    for bx, by, ang, falanges, g in ((-0.176, 0.525, -17, (0.095, 0.075, 0.072), 0.034), (-0.066, 0.578, -5, (0.125, 0.092, 0.080), 0.040), (0.046, 0.582, 3, (0.135, 0.100, 0.084), 0.041), (0.150, 0.532, 13, (0.120, 0.088, 0.080), 0.040), (0.205, 0.235, 52, (0.140, 0.115), 0.047)):
        ang *= abre; x, y = bx, by; T = sum(falanges) * cp; t = math.radians(ang); oval(bx + math.sin(t) * T * 0.5, by + math.cos(t) * T * 0.5, g * gd * 0.92, T * 0.55, ang, 0.60)
        for i, l in enumerate(falanges): l *= cp; t = math.radians(ang); mx, my = x + math.sin(t) * l * 0.5, y + math.cos(t) * l * 0.5; ponta = i == len(falanges) - 1; oval(mx, my, g * gd * (1.0 if ponta else 0.86), l * (0.58 if ponta else 0.52), ang, 1.0 if ponta else 0.80); x += math.sin(t) * l; y += math.cos(t) * l
    fio = np.asarray(Image.fromarray((rnd.random((1, max(4, w // 2))) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    if arrasta:
        r = np.zeros_like(m); n = 46
        for i in range(1, n): k = int(arrasta * i / n); r[k:] = np.maximum(r[k:], m[:h - k] * (1 - i / n) ** 1.25 * 0.62)
        m = np.maximum(m * 0.92, r * np.clip(0.25 + 1.25 * fio, 0, 1))
    return m * (0.74 + 0.26 * ruido(w, h, 3)) * (0.62 + 0.38 * ruido(w, h, max(8, int(comp / 9))))


def marca(a, cor, forca): h, w = a.shape; px = np.zeros((h, w, 4), np.uint8); px[..., :3] = cor; px[..., 3] = (np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1)), np.float32) * forca).clip(0, 255); return Image.fromarray(px, "RGBA")


# ── o lado de fora: névoa, o halo do poste, outro poste perdido lá longe ──
VIDROS = [[(453, 60), (783, 40), (783, 858), (453, 842)], [(808, 40), (1212, 42), (1207, 858), (812, 852)], [(1420, 224), (1646, 224), (1641, 531), (1419, 529)]]


def vidros(w, h, folga=0): m = Image.new("L", (w, h)); q = ImageDraw.Draw(m); [q.polygon([(x * w / 1920, y * h / 864) for x, y in v], fill=255) for v in VIDROS]; return np.asarray(m.filter(ImageFilter.GaussianBlur(1 + folga)), np.float32) / 255


def nevoa(im):
    a = np.asarray(im.convert("RGB"), np.float32); h, w = a.shape[:2]; k = w / 1920; y, x = np.mgrid[0:h, 0:w].astype(np.float32); y /= k; x /= k; ceu = a[int(300 * k), int(1000 * k)]; m = np.exp(-((a - ceu) ** 2).sum(-1) / 60); v = vidros(w, h)
    nuvem = 0.62 * ruido(w, h, int(210 * k)) + 0.38 * ruido(w, h, int(70 * k)); alto = np.exp(-np.clip(470 - y, 0, None) / 150)
    fundo = np.stack([8 + 40 * alto, 10 + 40 * alto, 15 + 39 * alto], -1) * (0.72 + 0.56 * nuvem[..., None]); a = a + (fundo - a) * m[..., None]
    chao = np.exp(-np.clip(y - 462, 0, None) / 34) * ((x > 843) & (x < 1118) & (y > 452)); escuro = np.maximum(np.clip((a.sum(-1) - 34) / 60, 0, 1), np.clip((492 - y) / 26, 0, 1) * ((x < 1050) | (x > 1096))); a += (np.array([47, 49, 53]) * (0.75 + 0.5 * nuvem[..., None]) - a) * (0.86 * chao * escuro)[..., None]
    longe = np.hypot(x - 934, (y - 432)); r = np.hypot(x - 1073, y - 122); luz = np.array([255, 205, 138], np.float32)[None, None] / 255
    halo = 74 * np.exp(-r / 34) + 46 * np.exp(-r / 120) + 19 * np.exp(-r / 330); a += (halo * v)[..., None] * luz * (0.8 + 0.4 * nuvem[..., None]); a += ((62 * np.exp(-longe / 7) + 26 * np.exp(-longe / 34)) * v * m)[..., None] * luz
    return Image.fromarray((a + rnd.normal(0, 0.7, a.shape)).clip(0, 255).astype(np.uint8))


def sem_ceu(p):
    """Recorte de quem está lá fora: tira a borda com a cor do céu antigo, que a névoa trocou."""
    f = np.asarray(Image.open(E / "janela.png").convert("RGB"), np.float32); ceu = f[f.shape[0] * 300 // 864, f.shape[1] * 1000 // 1920]; a = np.asarray(Image.open(p).convert("RGBA"), np.float32).copy(); r = d["janela"]["camadas"][p.stem.split("_", 1)[1]]
    x0, y0 = round(r[0] * f.shape[1]), round(r[1] * f.shape[0]); b = f[y0:y0 + a.shape[0], x0:x0 + a.shape[1]]; era = np.exp(-((b - ceu) ** 2).sum(-1) / 60); era = np.pad(era, ((0, a.shape[0] - era.shape[0]), (0, a.shape[1] - era.shape[1])), mode="edge")
    dist = np.sqrt(((a[..., :3] - ceu) ** 2).sum(-1)); k = np.clip((dist - 7) / 26, 0, 1); cheio = a[..., 3] > 128; dentro = np.asarray(Image.fromarray((cheio * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(13)), np.float32) / 255; a[..., 3] *= 1 - era * (1 - k) * (1 - dentro); return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


VALEM = {v + f for v in ("monitor", "mesa", "janela", "caida") for f in ("", "_escuro")} - {"caida_escuro"} | {f"{v}_{n}" for v in d for n in d[v].get("camadas", {})} - {"janela_bandido"} - {f"janela_ela{k}" for k in range(1, 7)}      # na pasta pode haver sobra de versões antigas
SO = "homem" in sys.argv or "ela" in sys.argv                                                                # python3 tools/arte/guarita.py homem: refaz só a figura e a marca da mão
for p in [] if SO else [p for p in sorted(E.glob("*.png")) if p.stem in VALEM]: salva(nevoa(Image.open(p)) if p.stem in ("janela", "janela_escuro") else Image.open(p) if "_" in p.stem and not p.stem.endswith("_escuro") else Image.open(p).convert("RGB"), p.stem, 90)
W, H = Image.open(E / "janela.png").size; c = d["janela"]["camadas"]; esc = W / 1920


def poe(nome, im, x, y): salva(im, f"janela_{nome}"); c[nome] = [round(x / W, 4), round(y / H, 4), round((x + im.width) / W, 4), round((y + im.height) / H, 4)]


# ── ela: uma pessoa de verdade, vista através ──
ELA = {"ela1": (0.40, 0.78, 0.40), "ela2": (0.15, 0.80, 0.42), "ela3": (0.06, 0.82, 0.46), "ela4": (0.02, 0.86, 0.60), "ela5": (0.0, 0.92, 0.70), "ela6": (0.0, 0.92, 0.70)}      # névoa na frente dela, opacidade na cabeça e nos pés


def ela(nome, neblina, alto, baixo):
    """O recorte já é a cena com ela dentro e a sombra dela no chão. Aqui entram a névoa e a transparência: a rua aparece através do corpo, mais nos pés que no rosto."""
    p = E / f"janela_{nome}.png"
    if nome not in c or not p.exists(): return
    a = np.asarray(Image.open(p).convert("RGBA"), np.float32); h, w = a.shape[:2]; x0, y0 = round(c[nome][0] * W), round(c[nome][1] * H); som = np.asarray(Image.open(E / f"janela_{nome}_sombra.png").convert("L"), np.float32)[..., None] / 255
    U = np.asarray(Image.open(E / "janela.png").convert("RGB"), np.float32)[y0:y0 + h, x0:x0 + w]; F = np.asarray(Image.open(S / "janela.webp").convert("RGB").resize((W, H)), np.float32)[y0:y0 + h, x0:x0 + w]; sil = a[..., 3:] / 255; ys = np.where(sil[..., 0].max(1) > 0.4)[0]
    t = np.clip((np.arange(h) - ys.min()) / max(1, ys.max() - ys.min()), 0, 1)[:, None, None]; op = alto + (baixo - alto) * t ** 1.3; corpo = a[..., :3] + (np.array([50, 52, 57], np.float32) - a[..., :3]) * neblina; ab = sil * op
    chao = F * np.clip((a[..., :3] + 5) / (U + 5), 0.25, 1.25); b = som * (1 - sil) * 0.85; A = 1 - (1 - ab) * (1 - b); C = (corpo * ab + chao * b * (1 - ab)) / np.maximum(A, 1e-3); salva(Image.fromarray(np.concatenate([C, A * 255], -1).clip(0, 255).astype(np.uint8), "RGBA"), f"janela_{nome}", 92)


for n_, q_ in ELA.items(): ela(n_, *q_)
e_ = lambda v: int(v * esc)
PUNHO, PALMO, GIRO = (1112, 322), 205, -10.0                                           # a mão esquerda de quem pede socorro: onde ela encosta e o tamanho; a marca que fica é a dela
def mao_dele(w, h, x, y, arrasta=0): return mao(w, h, PALMO * esc, w - x, y, GIRO, 1.55, arrasta)[:, ::-1]                      # polegar para o lado do rosto
poe("mao", marca(mao_dele(e_(300), e_(440), 150 * esc, 215 * esc, 170 * esc), (214, 214, 206), 1.3), (PUNHO[0] - 150) * esc, (PUNHO[1] - 215) * esc)
t = Image.new("RGBA", (e_(840), e_(230)))
for x, y, g in ((10, 70, -14), (112, 10, 9), (430, 34, -7), (532, 4, 15), (612, 84, -20)): t.alpha_composite(marca(mao(e_(130), e_(140), 104 * esc, 65 * esc, 126 * esc, g, 1.1, 0, True), (212, 212, 206), 0.72), (e_(x), e_(y)))
poe("maozinhas", t, W * 0.248, H * 0.085)
# ── o homem que pede socorro: o corpo do modelo quase some no escuro; o rosto e a mão são de uma foto gerada, com a luz de dentro; as folhas da janela cortam o resto ──
FOTO, LADO, FX, FY, ALTO = R / "build/rostos/vidro_d.png", 300, 792, 158, 60            # a foto, o tamanho e o canto dela na vista, em pontos de 1920; ALTO = quanto da touca a foto cortou
CUPULA = [(302 + 186 * math.cos(math.radians(g)), 20 - 72 * math.sin(math.radians(g))) for g in range(0, 181, 6)]
QUEM = [(106, 45), (102, 62), (104, 80), (101, 100), (104, 125), (112, 150), (124, 168), (137, 178), (139, 195), (147, 212), (149, 228), (146, 242), (149, 262), (155, 277), (163, 283), (164, 302), (170, 320), (177, 338), (158, 351), (146, 345), (133, 346), (129, 351), (133, 372), (95, 384), (60, 395), (30, 403), (0, 416), (0, 512), (512, 512), (512, 379), (485, 373), (462, 368), (451, 352), (438, 348), (424, 346), (430, 330), (437, 302), (441, 287), (450, 284), (458, 272), (461, 255), (460, 235), (457, 217), (463, 204), (472, 188), (476, 184), (490, 165), (503, 140), (510, 110), (511, 80), (508, 55), (500, 34), *CUPULA]
TOUCA = [(100, 60), (100, 110), (124, 168), (156, 176), (160, 150), (168, 132), (190, 116), (222, 104), (256, 97), (320, 94), (366, 101), (400, 114), (426, 136), (440, 166), (446, 184), (476, 184), (512, 110), (512, 50), *CUPULA]
MANCHAS = [(238, 236, 10), (199, 235, 6), (210, 260, 5), (256, 251, 4), (265, 137, 5), (325, 113, 6), (329, 129, 5), (304, 254, 5), (315, 249, 4), (318, 266, 4), (282, 262, 4), (405, 218, 5), (417, 216, 5), (402, 261, 4), (409, 262, 4), (214, 432, 4)]
suave = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))


def area(pontos, borda):
    m = Image.new("L", (2048, 2048 + 4 * ALTO)); ImageDraw.Draw(m).polygon([(x * 4, (y + ALTO) * 4) for x, y in pontos], fill=255); return np.asarray(m.filter(ImageFilter.GaussianBlur(borda * 4)).resize((512, 512 + ALTO), Image.BOX), np.float32) / 255


def linhas(w, h, x0, y0):
    """As dobras da palma e das juntas, na mesma mão de mao_dele: riscos escuros."""
    m = Image.new("L", (w * 3, h * 3)); q = ImageDraw.Draw(m); g = math.radians(GIRO); k = PALMO * esc
    def ponto(X, Y): return ((w - x0) + (X * math.cos(g) + Y * math.sin(g)) * k, y0 - (Y * math.cos(g) - X * math.sin(g)) * k)
    def risco(ps, l, f):
        n = 24; c = []
        for i in range(n + 1): u = i / n; a, b, d = ps; c.append(ponto(*[(1 - u) ** 2 * a[j] + 2 * u * (1 - u) * b[j] + u * u * d[j] for j in (0, 1)]))
        q.line([(x * 3, y * 3) for x, y in c], fill=int(255 * f), width=max(2, int(l * k * 3)), joint="curve")
    risco([(0.17, 0.44), (0.02, 0.40), (0.045, 0.10)], 0.016, 1.0); risco([(0.17, 0.455), (0.03, 0.42), (-0.15, 0.26)], 0.013, 0.8); risco([(-0.20, 0.42), (-0.06, 0.42), (0.05, 0.53)], 0.013, 0.85); risco([(-0.10, 0.05), (0.0, 0.03), (0.10, 0.05)], 0.012, 0.7)
    for bx, by, ang, fal in ((-0.176, 0.525, -17, (0.095, 0.075)), (-0.066, 0.578, -5, (0.125, 0.092)), (0.046, 0.582, 3, (0.135, 0.100)), (0.150, 0.532, 13, (0.120, 0.088))):
        r = math.radians(ang * 1.55); d = 0.0
        for l in (0.0, *fal): d += l; cx, cy = bx + math.sin(r) * d, by + math.cos(r) * d; risco([(cx - 0.035 * math.cos(r), cy + 0.035 * math.sin(r)), (cx, cy - 0.008), (cx + 0.035 * math.cos(r), cy - 0.035 * math.sin(r))], 0.010, 0.75)
    return np.asarray(m.resize((w, h), Image.BOX), np.float32)[:, ::-1] / 255


def bor(v, k):
    """Desfoque de um campo de números: separável, k em pontos de 1920."""
    k *= esc; n = max(1, int(k * 2.6)); g = np.exp(-np.arange(-n, n + 1) ** 2 / (2 * k * k)).astype(np.float32); g /= g.sum(); v = np.pad(v, n, mode="edge"); v = sum(g[i] * v[i:v.shape[0] - 2 * n + i] for i in range(2 * n + 1)); return sum(g[i] * v[:, i:v.shape[1] - 2 * n + i] for i in range(2 * n + 1))


def rosto_da_foto():
    a = np.asarray(Image.open(FOTO).convert("L"), np.float32).copy(); y, x = np.mgrid[0:512, 0:512].astype(np.float32)
    for mx, my, r in MANCHAS: q = np.hypot(x - mx, y - my); v = np.median(a[(q > r + 1) & (q < r + 6)]); k = suave((r + 2.5 - q) / 2.5); a += (v + 7 * (ruido(512, 512, 2) - 0.5) - a) * k      # os buracos pretos que a IA deixou na pele
    a = np.concatenate([a[ALTO:0:-1], a]) / 255; y, x = np.mgrid[-ALTO:512, 0:512].astype(np.float32); t = area(TOUCA, 2.0); a = a * (1 - t) + np.minimum(a, 0.42) * 1.25 * t; a = np.clip((a - 0.03) / 0.80, 0, 1) ** 1.12
    luz = 0.20 + 0.92 * np.exp(-((x - 292) ** 2 / (2 * 118 ** 2) + (y - 262) ** 2 / (2 * 150 ** 2))); mao = np.exp(-((x - 200) ** 2 / (2 * 74 ** 2) + (y - 420) ** 2 / (2 * 70 ** 2))); return a * np.maximum(luz, 0.86 * mao), area(QUEM, 1.4) * suave((512 - y) / 44) * (1 - suave((y - 345) / 25) * (1 - suave((512 - x) / 60) * suave(x / 50)))


def homem_no_vidro():
    f = np.asarray(sem_ceu(E / "janela_bandido.png"), np.float32) / 255; r = c["bandido"]; x0, y0 = round(r[0] * W), round(r[1] * H); h, w = f.shape[:2]; cor, al = f[..., :3].copy(), f[..., 3].copy(); y, x = np.mgrid[0:h, 0:w].astype(np.float32); x = (x + x0) / esc; y = (y + y0) / esc
    lado = suave((x - FX - LADO * 0.90) / 14); claro = cor.mean(-1); pele = suave((claro - 0.36) / 0.12) * lado
    solta = lado * suave((PUNHO[1] - 26 - y) / 12); al *= 1 - solta * (1 - bor(pele, 0.8))                                                                                          # entre os dedos passa a noite
    mx, my = round((PUNHO[0] - 150) * esc) - x0, round((PUNHO[1] - 215) * esc) - y0

    def aqui(b): v = np.zeros((h, w), np.float32); v[max(0, my):my + b.shape[0], mx:mx + b.shape[1]] = b[max(0, -my):h - my, : w - mx]; return v
    almofada = bor(aqui(mao_dele(e_(300), e_(440), 150 * esc, 215 * esc)), 2.2); dobra = bor(aqui(linhas(e_(300), e_(440), 150 * esc, 215 * esc)), 0.7); miolo = bor(pele, 9) ** 2
    pal = (bor(claro, 7) * 0.66 + 2.6 * (claro - bor(claro, 7)) + 0.05 * (ruido(w, h, 2) - 0.5) + 0.07 * (ruido(w, h, int(11 * esc)) - 0.5)) * (0.56 + 0.62 * almofada + 0.14 * miolo) * (1 - 0.50 * dobra) * (0.80 + 0.20 * suave((PUNHO[1] - y) / 90)); pal = pal[..., None] * np.array([1.0, 0.83, 0.655]); cor = cor * 0.30 * (1 - pele[..., None]) + pal * pele[..., None]                         # só a palma fica clara
    a, m = rosto_da_foto(); n = round(LADO * esc); v_ = round(n * (512 + ALTO) / 512); a, m = [np.asarray(Image.fromarray(v.astype(np.float32)).resize((n, v_), Image.LANCZOS)).clip(0, 1) for v in (a, m)]; px, py = round(FX * esc) - x0, round((FY - LADO * ALTO / 512) * esc) - y0; sx, sy = max(0, -px), max(0, -py); q = (slice(py + sy, min(h, py + v_)), slice(px + sx, min(w, px + n))); a = a[sy:sy + q[0].stop - q[0].start, sx:sx + q[1].stop - q[1].start]; m = m[sy:sy + a.shape[0], sx:sx + a.shape[1]]
    cor[q] += (np.stack([a * 0.86, a * 0.75, a * 0.605], -1) - cor[q]) * m[..., None]; al[q] = np.maximum(al[q], m)
    e = int(5 * esc); fio = np.clip(al - np.roll(np.roll(al, -e, 1), e, 0), 0, 1) * suave((620 - y) / 260) * (1 - 0.8 * solta); fio = np.asarray(Image.fromarray((fio * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6 * esc)), np.float32) / 255; cor += (fio * al)[..., None] * np.array([0.50, 0.37, 0.21])    # o poste, por trás
    bafo = 0.20 * np.exp(-(((x - FX - LADO * 0.60) / 46) ** 2 + ((y - FY - LADO * 0.80) / 34) ** 2)) * (0.7 + 0.6 * ruido(w, h, int(16 * esc))); novo = bafo + al * (1 - bafo); cor = (np.array([0.70, 0.68, 0.63]) * bafo[..., None] + cor * (al * (1 - bafo))[..., None]) / np.maximum(novo, 1e-4)[..., None]                # o bafo no vidro
    novo *= vidros(W, H)[y0:y0 + h, x0:x0 + w]; poe("bandido", Image.fromarray((np.concatenate([cor, novo[..., None]], -1).clip(0, 1) * 255).astype(np.uint8), "RGBA"), x0, y0)


if FOTO.exists() and (E / "janela_bandido.png").exists(): homem_no_vidro()
# máscara do vidro para a chuva (shaders/chuva_vidro.gdshader): R = vidro, G = sujeira
w, h = 960, 432; v = vidros(w, h); borda = 1 - np.asarray(Image.fromarray((v * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(26)), np.float32) / 255; y, x = np.mgrid[0:h, 0:w]
pano = 0.5 + 0.5 * np.sin(np.hypot(x - 420, y - 520) / 7.0 + 3 * ruido(w, h, 60)); suj = (0.05 + 0.55 * np.clip(borda * 1.5 - 0.12, 0, 1) ** 1.5 * (0.45 + 0.9 * ruido(w, h, 9)) + 0.050 * pano * ruido(w, h, 90)).clip(0, 0.6)
Image.fromarray((np.stack([v, suj * v, borda * v], -1) * 255).astype(np.uint8)).save(S / "janela_vidro.webp", quality=92, method=6)
D.write_text(json.dumps(d, ensure_ascii=False, indent=1)); print("camadas:", list(c), "|", round(sum(p.stat().st_size for p in S.glob("*.webp")) / 1e6, 2), "MB")
