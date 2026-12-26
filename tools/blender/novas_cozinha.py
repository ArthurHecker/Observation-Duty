"""CAM 3 · Cozinha: as aparições da rodada 7. Cada função muda o cômodo parado (`comodo_cozinha.monta`) e desfaz sozinha no fim.
q de 0 a 1 nas que acontecem uma vez; número do quadro nas que se repetem."""
from comodo_cozinha import *
from mathutils import Matrix

suave = lambda t: (lambda k: k * k * (3 - 2 * k))(max(0.0, min(1.0, t)))
trecho = lambda q, a, b: suave((q - a) / (b - a))                                      # quanto já andou o que acontece entre a e b
TAMPO = MZ + 0.0075                                                                    # onde assenta o que fica em cima da toalha
vira_cam = lambda x, y: olha_camera(CAM, x, y)


def limpa_mesa(N, m, *fica):
    """Tira da mesa o que está posto, menos o que vier em fica (bule, pao, fruteira, xic)."""
    m.esconder(*[o for k, o in (("bule", N["bule"]), ("pao", N["pao"]), ("fruteira", N["fruteira"]), ("xic", N["xic"][0]), ("xic", N["xic"][1])) if k not in fica])


def caminho_de(pontos, passo, folga=0.0):
    """Pontos a cada passo ao longo de uma linha quebrada arredondada: (x, y, direção em graus)."""
    P = np.array(pontos, float); t = np.linspace(0, len(P) - 1, 900); S = np.stack([np.convolve(np.pad(np.interp(t, range(len(P)), P[:, k]), 60, "edge"), np.ones(121) / 121, "valid") for k in (0, 1)], 1); a = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]); r = []
    for d in np.arange(folga, a[-1], passo): i = min(int(np.searchsorted(a, d)), 898); q = S[i + 1] - S[i]; r.append((float(S[i][0]), float(S[i][1]), math.degrees(math.atan2(q[1], q[0]))))
    return r


# ── parede e chão ───────────────────────────────────────────────────
def _canecas(N, m, q=0):
    """As quatro canecas sumiram: ficaram os ganchos."""
    m.esconder(*N["canecas"])


def _ovos(N, m, q=0):
    """Ovos em pé no chão, em espiral, da parede até o meio."""
    g = m.novo(vazio(nome="ovos")); cs = (liso("ovo_a", (0.66, 0.62, 0.54), 0.45, brilho=0.35), liso("ovo_b", (0.52, 0.43, 0.33), 0.45, brilho=0.35)); rnd = random.Random(9); pf = [(max(0.0005, 0.0350 * math.sin(t) * (1 + 0.15 * math.cos(t))), 0.054 - 0.054 * math.cos(t)) for t in [math.pi * i / 13 for i in range(14)]]; th = 0.9
    while True:
        r = 0.045 + 0.200 * th / (2 * math.pi)
        if r > 0.565: break
        x, y = 1.34 + r * math.cos(-th + 2.2), 0.605 + r * math.sin(-th + 2.2); e = rnd.uniform(0.95, 1.06); o = torno([(a * e, h * e) for a, h in pf], x, y, -0.0008, cs[rnd.random() < 0.16], 16, g, "ovo"); o.rotation_euler = (rad(rnd.uniform(-3, 3)), rad(rnd.uniform(-3, 3)), 0); th += 0.122 / math.hypot(r, 0.0318)


def cabeca_alho(x, y, z, rz, pai, e=1.0):
    """Uma cabeça de alho em pé, com os gomos e o talo cortado."""
    pf = [(0.004, 0), (0.026, 0.002), (0.040, 0.014), (0.0435, 0.028), (0.037, 0.045), (0.021, 0.058), (0.0095, 0.067), (0.0072, 0.080), (0.0080, 0.094), (0.0010, 0.095)]; n = len(pf) - 1

    def f(u, v): i = min(int(v * n), n - 1); k = v * n - i; r, h = (pf[i][j] * (1 - k) + pf[i + 1][j] * k for j in (0, 1)); a = 2 * math.pi * u; r *= 1 - 0.13 * (1 - abs(math.sin(4.5 * a))) ** 2 * min(1, r / 0.03); return (r * math.cos(a) * e, r * math.sin(a) * e, h * e)
    o = grade("alho_c", 36, 18, f, liso("alho", (0.66, 0.62, 0.53), 0.7), pai); o.location = (x, y, z); o.rotation_euler[2] = rad(rz); return o


def _alho(N, m, q=0):
    """A réstia sumiu da parede: ficou o prego. As treze cabeças de alho estão no chão, em meia-lua na frente da porta."""
    m.esconder(N["alho"]); cil(0.004, 0.03, 2.975, P - 0.015, 2.03, M("ferro"), "Y", 8, pai=m.novo(vazio(nome="prego"))); g = m.novo(vazio(nome="alhos")); rnd = random.Random(3)
    for k in range(13): a = rad(-78 + 142 * k / 12); cabeca_alho(0.07 + 0.70 * math.cos(a), 1.39 + 0.42 * math.sin(a), 0, rnd.uniform(0, 360), g, rnd.uniform(1.18, 1.28)).rotation_euler[0] = rad(rnd.uniform(-5, 5))


def _torre(N, m, q=0):
    """As quatro cadeiras, uma em cima do assento da outra, até quase o teto."""
    x, y = 1.09, 1.84; d = vira_cam(x, y) + 24
    for k, (i, g) in enumerate(((0, 0), (2, 5), (3, -4), (1, 4))):
        c = N["cad"][i]; a = rad(d); s = -0.052 * k; m.mover(c, (x - s * math.sin(a), y + s * math.cos(a), 0.463 * k), (0, 0, d + g - math.degrees(c.rotation_euler[2])), abs_=True)


FAR = (0.15, 2.97, 0.06, 1.46)                                                         # o mesmo retângulo de tools/arte/r7_cozinha.py


def _farinha(N, m, q=0):
    """Um saco de farinha tombado, a farinha espalhada e o rastro de alguém que passou engatinhando até a porta."""
    x0, x1, y0, y1 = FAR; marca(m, "r7_cozinha_farinha.png", (x0 + x1) / 2, (y0 + y1) / 2, 0.0045, x1 - x0, y1 - y0, 0, 0, 0.95); g = m.novo(vazio(2.80, 0.50, 0, 158, "saco_farinha")); pn = foto_mat("tx_r7_cozinha_saco.png", os.path.join(TEX, "r7_cozinha_saco.png"), None, "UV", "FLAT", 1.0, 0.95); fa = liso("farinha_s", (0.74, 0.73, 0.70), 0.95); C, W_, A = 0.46, 0.150, 0.170

    def f(u, v):                                                                       # v = do fundo (0) à boca (1), ao longo de +X; u = em volta
        a = 2 * math.pi * u; c, s = math.cos(a), math.sin(a); e = lambda t, n: math.copysign(abs(t) ** (2 / n), t); fundo = min(1, (v / 0.10)) ** 0.5; b = 1 - 0.30 * suave((v - 0.62) / 0.38); w = W_ * (0.35 + 0.65 * fundo) * (1 + 0.10 * suave((v - 0.7) / 0.3)); h = A / 2 * (0.25 + 0.75 * fundo) * b * (1 + 0.05 * math.sin(9 * v + 3 * c)); ru = 0.005 * math.sin(26 * v + 5 * a) * v
        return (C * (v - 0.5) + 0.012 * c * v, w * e(c, 2.6) + ru, max(0.002, A / 2 * b + h * e(s, 2.6) + ru * 0.7))
    grade("saco_f", 48, 30, f, pn, g, 0.004); rnd = random.Random(2)
    grade("monte_f", 26, 18, lambda u, v: (0.17 + 0.32 * u, (v - 0.5) * 0.34, 0.003 + 0.105 * max(0.0, 1 - ((u - 0.12) / 0.88) ** 2 if u > 0.12 else 1 - 0.3 * ((0.12 - u) / 0.12) ** 2) ** 1.4 * max(0.0, 1 - ((v - 0.5) * 2 / (0.62 + 0.38 * u)) ** 2) ** 1.2 * (1 + 0.10 * math.sin(23 * u + 17 * v))), fa, g)


def _vassoura(N, m, q=0):
    """A vassoura de pé, sem ninguém, varrendo o meio da cozinha. q = 0 a 1: de um lado ao outro da varrida."""
    m.esconder(*[o for o in filhos(N["vassoura"]) if "broom" in o.name and "peneira" not in o.name]); cx, cy = 1.44, 0.50; h = Vector((0.900, 0.436, 0)); s = (q - 0.5) * 0.72; a = math.degrees(math.atan2(s, 1.30)); ca = m.novo(vazio(cx + h.x * s, cy + h.y * s, 0, math.degrees(math.atan2(h.y, h.x)), "vassoura_so")); i = vazio(0, 0, 0.225 * math.sin(rad(abs(a))) + 0.002, 0, "inclina", ca); i.rotation_euler = (0, rad(-a), 0)
    b = modelo("wooden_broom", 0, 0, 0, 0, alt=1.46, pai=i); b.rotation_euler[2] = rad(-12); d = vazio(cx + h.x * 0.64, cy + h.y * 0.64, 0, 26, "sujeira_monte"); m.novo(d); mt = textura("poeira_m", "worn_plaster_wall", 0.5, (0.30, 0.27, 0.23), rel=1.2, rugos=0.98); rnd = random.Random(4)
    grade("sujeira_m", 26, 18, lambda u, v: (lambda r, t: (0.25 * r * math.cos(t) * (1 + 0.13 * math.sin(3 * t + 1)), 0.135 * r * math.sin(t) * (1 + 0.16 * math.sin(4 * t)), 0.001 + 0.052 * (1 - r) ** 0.85 * (1 + 0.16 * math.sin(9 * t) * r)))(v, 2 * math.pi * u), mt, d)
    for _ in range(46): t, r = rnd.uniform(0, 6.283), rnd.uniform(0.25, 1.35); z = max(0.002, 0.050 * (1 - r)); caixa(rnd.uniform(0.012, 0.034), rnd.uniform(0.008, 0.018), rnd.uniform(0.004, 0.012), 0.25 * r * math.cos(t), 0.135 * r * math.sin(t), z, liso("cisco", (0.36, 0.30, 0.20), 0.95) if rnd.random() < 0.5 else M("breu"), 0, rnd.uniform(0, 180), rnd.uniform(-20, 20), pai=d)


# ── fogão ───────────────────────────────────────────────────────────
def _panela(N, m, q=0):
    """A panela ferve com o fogo apagado: o caldo branco sobe pela borda e escorre, a tampa pula. Seis quadros em roda."""
    k = int(q) % 6; p = N["fog"]["panela"]; bpy.context.view_layer.update(); o = p.matrix_world.translation; ta = next(c for c in filhos(p) if c.type == "MESH" and c.data.materials[0].name.startswith("aluminio")); sobe, gx, gy = ((0.012, 3, 0), (0.050, -6, 9), (0.078, -11, 4), (0.052, -4, -9), (0.016, 6, -5), (0.034, 9, 7))[k]
    R = Matrix.Rotation(rad(gx), 4, "X") @ Matrix.Rotation(rad(gy), 4, "Y"); c = Vector((0, 0, 0.140)); m.mover(ta, c - R @ c + Vector((0, 0, sobe)), (gx, gy, 0)); g = m.novo(vazio(o.x, o.y, o.z, 0, "caldo")); es = liso("espuma", (0.70, 0.68, 0.62), 0.35, brilho=0.6); rnd = random.Random(7)
    grade("caldo_t", 40, 8, lambda u, v: (lambda t, r: (r * math.cos(t), r * math.sin(t), 0.136 + 0.030 * (1 - v ** 3) + 0.007 * math.sin(5 * t + k * 1.05) * v + 0.008 * math.sin(11 * r / 0.12 + k * 2.1) * (1 - v)))(2 * math.pi * u, 0.146 * v), es, g)
    for j in range(26): t = 2 * math.pi * j / 26 + 0.05 * math.sin(k + j); bola(rnd.uniform(0.012, 0.019) * (1 + 0.12 * math.sin(k * 1.05 + j * 2)), 0.141 * math.cos(t), 0.141 * math.sin(t), 0.139 + 0.006 * math.sin(k * 1.05 + j), es, sz=0.8, pai=g, seg=10)
    for t, l, w in ((-20, 0.13, 0.020), (-52, 0.142, 0.030), (-83, 0.10, 0.016), (-112, 0.142, 0.024), (14, 0.142, 0.022), (40, 0.09, 0.015)):
        a0 = rad(t); po = lambda v, a: (lambda z, r: (r * math.cos(a), r * math.sin(a), z))(0.142 - l * v, float(np.interp(0.142 - l * v, (0, 0.03, 0.13, 0.142), (0.104, 0.129, 0.135, 0.146)))); grade("fio_c", 6, 14, lambda u, v: (lambda e, b: (lambda x, y, z: (x * (1 + b), y * (1 + b), z))(*po(v, a0 + e)))((u - 0.5) * w / 0.13 * (1.15 - 0.5 * v + 0.35 * (v > 0.88)), 0.075 * (1 - (2 * u - 1) ** 2) ** 0.5), es, g)
    for t, r, a, b in ((-52, 0.150, 0.080, 0.045), (-112, 0.150, 0.060, 0.040), (14, 0.150, 0.055, 0.045)): po_ = poca(o.x + r * math.cos(rad(t)), o.y + r * math.sin(rad(t)), a, b, o.z + 0.0012, 3 + t, t + 90, es); m.novo(po_)
    fu = m.novo(vazio(o.x - 0.127, o.y + 0.113, o.z + 0.13, vira_cam(o.x, o.y), "fumaca_v"))
    f_ = papel_plano("r7_cozinha_vapor_%d.png" % k, 0, 0, 0.56, 0.62, 1.12, 90, 0, fu, True, 1.0); f_.visible_shadow = False; f_.name = "fumaca_0"


# ── mesa ────────────────────────────────────────────────────────────
def talher(tipo, x, y, z, rz, pai, e=1.0):
    """Talher em pé, com o cabo para baixo: garfo, faca ou colher (27 cm)."""
    g = vazio(x, y, z, rz, "talher", pai); g.scale = (e,) * 3; a = liso("prata_t", (0.235, 0.235, 0.24), 0.32, 0.55, brilho=0.6); L_ = 0.27; cabo = lambda ate, c0=0.0105, c1=0.0050: grade("cabo_t", 4, 12, lambda u, v: ((u - 0.5) * 2 * (c0 + (c1 - c0) * v ** 0.7) * min(1, 0.35 + 6 * v), 0, ate * v), a, g, 0.0050)
    if tipo == "colher": cabo(0.175); grade("concha_t", 12, 14, lambda u, v: (lambda t: ((u - 0.5) * 2 * 0.0275 * max(0.10, math.sin(math.pi * (0.06 + 0.94 * t)) ** 0.62), 0.013 * (1 - (2 * u - 1) ** 2) * math.sin(math.pi * t) ** 0.8, 0.170 + 0.100 * v))(v), a, g, 0.0035)
    elif tipo == "garfo":
        cabo(0.165); grade("palma_t", 8, 8, lambda u, v: ((u - 0.5) * 2 * (0.0050 + 0.0170 * suave(v * 1.35)), 0.004 * math.sin(math.pi * v), 0.160 + 0.040 * v), a, g, 0.0040); [caixa(0.0055, 0.0042, 0.076, (k - 1.5) * 0.0128, 0, 0.196, a, 0.001, pai=g) for k in range(4)]
    else:
        caixa(0.021, 0.013, 0.108, 0, 0, 0, M("breu"), 0.005, pai=g); grade("lamina_t", 6, 14, lambda u, v: (-0.0115 + 0.0265 * u * (1 - 0.72 * max(0.0, (v - 0.72) / 0.28) ** 2) + 0.004 * v * (1 - u), 0, 0.106 + (L_ - 0.100) * v), a, g, 0.0030)
    return g


def _talheres(N, m, q=0):
    """Doze talheres de pé em cima da mesa, apontando para o teto: quatro garfos, quatro facas, quatro colheres."""
    limpa_mesa(N, m); g = m.novo(vazio(nome="talheres")); rnd = random.Random(12)
    for i in range(4):
        for j, t in enumerate(("garfo", "colher", "faca")): x, y = MX - 0.465 + 0.31 * i, MY - 0.255 + 0.255 * j; talher(t, x, y, TAMPO, vira_cam(x, y) + rnd.uniform(-9, 9), g, 1.06)


def saco_sentado(x, y, z, rz, pai, k=0, esc=1.08):
    """Um saco de farinha de pé, de boca amarrada, com o rótulo na frente (−Y) e nas costas; k muda o jeito de tombar."""
    g = vazio(x, y, z, rz, "saco_s", pai); g.scale = (esc,) * 3; pn = foto_mat("tx_r7_cozinha_saco.png", os.path.join(TEX, "r7_cozinha_saco.png"), None, "UV", "FLAT", 1.0, 0.95); lx, ly = ((0.035, -0.030), (-0.040, -0.020), (0.030, 0.020), (-0.030, -0.045))[k % 4]
    Z = (0, 0.004, 0.05, 0.15, 0.28, 0.38, 0.44, 0.475, 0.49, 0.51, 0.56, 0.590); WX = (0.01, 0.125, 0.164, 0.174, 0.160, 0.132, 0.092, 0.046, 0.038, 0.048, 0.086, 0.100); WY = (0.01, 0.100, 0.134, 0.142, 0.128, 0.104, 0.072, 0.040, 0.034, 0.043, 0.076, 0.088); e = lambda t, n: math.copysign(abs(t) ** (2 / n), t)

    def f(u, v, a0):                                                                   # u = meia volta, da esquerda para a direita de quem lê; v = do fundo (0) à boca (1)
        a = a0 + math.pi * u; h = float(np.interp(v, (0, 0.03, 0.5, 0.74, 1), (0, 0.004, 0.225, 0.345, 0.590))); pr = suave((h - 0.30) / 0.16); n = 2.5 - 0.5 * pr; t = (h / 0.59) ** 2
        r = 1 + 0.10 * pr * math.sin(15 * a + k) + 0.018 * math.sin(4 * a + 11 * h + 2 * k) * min(1, h / 0.05); return (float(np.interp(h, Z, WX)) * e(math.cos(a), n) * r + lx * t, float(np.interp(h, Z, WY)) * e(math.sin(a), n) * r + ly * t, h)
    for a0 in (math.pi, 0.0): grade("saco_m", 48, 64, lambda u, v, a0=a0: f(u, v, a0), pn, g, 0.004)
    t = (0.488 / 0.59) ** 2; [tubo([(0.045 * math.cos(2 * math.pi * i / 20) + lx * t, 0.040 * math.sin(2 * math.pi * i / 20) + ly * t, 0.484 + d) for i in range(20)], 0.0060, liso("barbante_s", (0.16, 0.11, 0.06), 0.9), g, "barbante", True) for d in (0, 0.010)]
    return g


def _sacos(N, m, q=0):
    """Quatro sacos de farinha sentados nas cadeiras, em volta da mesa, como visitas na hora do café."""
    g = m.novo(vazio(nome="sacos"))
    for k, c in enumerate(N["cad"]): a = c.rotation_euler[2]; saco_sentado(c.location.x + 0.010 * math.sin(a), c.location.y - 0.010 * math.cos(a), 0.466, math.degrees(a) + (9, -8, 6, -10)[k], g, k)


def _bolo(N, m, q=0):
    """Um bolo de aniversário na mesa. As treze velas apagam uma por uma; a do meio fica acesa."""
    limpa_mesa(N, m, "fruteira"); x, y = 2.40, 1.70; g = m.novo(vazio(x, y, TAMPO, 0, "bolo")); lo = aluminio(); torno([(0.095, 0), (0.098, 0.006), (0.060, 0.014), (0.020, 0.030), (0.017, 0.075), (0.030, 0.092), (0.200, 0.100), (0.222, 0.108), (0.224, 0.113), (0.200, 0.108), (0.001, 0.106)], 0, 0, 0, lo, 44, g, "pe_bolo"); z = 0.107; ch, cr, cc = liso("massa_bolo", (0.40, 0.29, 0.17), 0.8), liso("glace", (0.72, 0.69, 0.63), 0.42, brilho=0.45), liso("choco", (0.060, 0.032, 0.018), 0.32, brilho=0.5); R, H_ = 0.178, 0.120
    torno([(R - 0.006, 0), (R, 0.005), (R, 0.050), (R - 0.003, 0.054), (R - 0.003, 0.060), (R, 0.064), (R, H_ - 0.006), (R - 0.008, H_), (0.001, H_)], 0, 0, z, ch, 56, g, "massa_b"); torno([(R - 0.002, 0.0515), (R + 0.0025, 0.054), (R + 0.0025, 0.060), (R - 0.002, 0.0625)], 0, 0, z, cr, 56, g, "recheio"); cai = lambda t: 0.020 + 0.040 * (0.5 + 0.5 * math.sin(9 * t + 1.3 * math.sin(2 * t))) ** 1.6

    def f(u, v):
        t = 2 * math.pi * u; s = v / 0.62
        if s <= 1: r = (R + 0.002) * s; h = H_ + 0.011 - 0.006 * s ** 6; return (r * math.cos(t), r * math.sin(t), z + h)
        w = (v - 0.62) / 0.38; r = R + 0.0075 * (1 - 0.65 * w ** 5); return (r * math.cos(t), r * math.sin(t), z + H_ + 0.003 - cai(t) * w)
    grade("cobertura", 144, 26, f, cc, g); [bola(0.0165, 0.156 * math.cos(2 * math.pi * k / 20), 0.156 * math.sin(2 * math.pi * k / 20), z + H_ + 0.016, cr, sz=0.85, pai=g, seg=12) for k in range(20)]
    k = min(7, round(q * 7)); acesas = (13, 11, 9, 7, 5, 4, 2, 1)[k]; ordem = [3, 8, 1, 10, 5, 0, 7, 11, 4, 9, 2, 6]; pos = [(0.112 * math.cos(2 * math.pi * i / 12 + 0.2), 0.112 * math.sin(2 * math.pi * i / 12 + 0.2)) for i in range(12)]; vm = [liso("vela_a", (0.66, 0.62, 0.56), 0.4), liso("vela_b", (0.50, 0.30, 0.27), 0.4)]; fo = luz_mat("chama_b", 14, (1.0, 0.75, 0.42)); fo.cycles.emission_sampling = "NONE"
    for n, (px, py) in enumerate([(0.0, 0.0)] + [pos[i] for i in reversed(ordem)]):
        zb = z + H_ + 0.006; h = 0.105 if n == 0 else 0.088; cil(0.0095, h, px, py, zb + h / 2, vm[n % 2], pai=g, lados=12); cil(0.0014, 0.012, px, py, zb + h + 0.005, M("breu"), pai=g, lados=6)
        if n < acesas: b = bola(0.0115, px, py, zb + h + 0.030, fo, sz=2.4, pai=g, seg=12); b.lightgroup = "out"; b.visible_shadow = b.visible_diffuse = b.visible_glossy = False


def _moedor(N, m, q=0):
    """Um moedor de carne preso na beira da mesa gira sozinho, e o que sai dele é terra. Oito quadros por volta."""
    m.esconder(N["xic"][1], N["bule"]); k = int(q) % 8; g = m.novo(vazio(2.70, 1.375, 0.735, 90, "moedor_carne")); fe, cl = liso("ferro_m", (0.150, 0.150, 0.152), 0.38, 0.45, brilho=0.55), liso("ferro_m2", (0.26, 0.26, 0.265), 0.35, 0.5, brilho=0.6); te = textura("terra_m", "worn_plaster_wall", 0.4, (0.060, 0.046, 0.034), rel=1.6, rugos=1.0)      # +X local = para dentro da mesa
    caixa(0.075, 0.050, 0.016, 0.022, 0, 0.040, fe, 0.005, pai=g); caixa(0.022, 0.050, 0.130, -0.022, 0, -0.074, fe, 0.005, pai=g); caixa(0.075, 0.046, 0.018, 0.012, 0, -0.080, fe, 0.005, pai=g); cil(0.0080, 0.095, 0.030, 0, -0.080, cl, pai=g, lados=12); cil(0.0190, 0.007, 0.030, 0, -0.030, fe, pai=g, lados=16); vara((0.030, -0.036, -0.126), (0.030, 0.036, -0.126), 0.0060, cl, g)
    torno([(0.030, 0), (0.024, 0.02), (0.022, 0.06), (0.030, 0.10)], 0.010, 0, 0.052, fe, 18, g); zc = 0.195; torno([(0.030, -0.105), (0.038, -0.095), (0.048, -0.02), (0.052, 0.045), (0.066, 0.052), (0.068, 0.058), (0.068, 0.082), (0.058, 0.086), (0.052, 0.080), (0.001, 0.080)], 0.010, 0, zc, fe, 30, g, "corpo_m", ry=90); torno([(0.030, 0), (0.030, 0.085), (0.036, 0.098), (0.078, 0.150), (0.082, 0.152), (0.078, 0.156), (0.072, 0.153), (0.026, 0.098), (0.001, 0.090)], -0.010, 0, zc + 0.028, fe, 30, g, "funil")
    e = vazio(-0.105, 0, zc, 0, "manivela", g); e.rotation_euler = (rad(45 * k), 0, 0); cil(0.013, 0.050, -0.018, 0, 0, cl, "X", 12, pai=e); caixa(0.014, 0.024, 0.190, -0.040, 0, -0.012, fe, 0.004, pai=e); cil(0.016, 0.090, -0.090, 0, 0.165, M("media"), "X", 14, pai=e); cil(0.0065, 0.10, -0.085, 0, 0.165, cl, "X", 8, pai=e); torno([(0.004, 0), (0.017, 0.002), (0.017, 0.010), (0.004, 0.012)], -0.052, 0, 0, cl, 6, e, ry=90); rnd = random.Random(6); ch = MZ + 0.004 - 0.735
    for i in range(12):                                                                # os fios de terra saem dos furos e quebram
        a = i * 2.4; r = 0.046 * math.sqrt((i + 0.5) / 12); y0, z0 = r * math.cos(a), zc + r * math.sin(a); L_ = 0.045 + 0.060 * ((i * 0.37 + k / 8) % 1.0); tubo([(0.090, y0, z0), (0.090 + L_ * 0.5, y0 * 1.05, z0 - 0.004), (0.090 + L_ * 0.85, y0 * 1.12, z0 - 0.022), (0.090 + L_, y0 * 1.15, z0 - 0.022 - L_ * 0.5)], 0.0085, te, g, "terra_fio", res=3)
    mo = lambda x, y: (lambda r: 0.118 * max(0.0, 1 - r) ** 0.80 * (1 + 0.10 * math.sin(31 * x + 11 * y) + 0.10 * math.sin(27 * y - 19 * x)))(math.hypot((x - 0.205) / 0.185, y / 0.165)); grade("terra_monte", 40, 36, lambda u, v: (lambda t, r: (0.205 + 0.20 * r * math.cos(t) * (1 + 0.10 * math.sin(5 * t)), 0.178 * r * math.sin(t) * (1 + 0.12 * math.sin(3 * t + 1)), ch + 0.0015 + mo(0.205 + 0.20 * r * math.cos(t), 0.178 * r * math.sin(t))))(2 * math.pi * u, v), te, g)
    for i in range(46):
        t, r = rnd.uniform(0, 6.283), rnd.uniform(0.3, 1.35); px, py = 0.205 + 0.20 * r * math.cos(t), 0.178 * r * math.sin(t)
        if px < 0.05: continue
        bola(rnd.uniform(0.006, 0.013), px, py, ch + mo(px, py) + 0.004, te, sz=0.75, pai=g, seg=8)
    for i in range(6): f_ = (k / 8 + i / 6) % 1.0; bola(0.009 + 0.003 * (i % 3), 0.165 + 0.012 * (i % 3), -0.036 + 0.014 * i, zc - 0.02 - (zc - 0.02 - ch - 0.10) * f_ ** 2, te, pai=g, seg=8)


# ── pia ─────────────────────────────────────────────────────────────
def _tapete_gira(N, m, q=0):
    """O tapete oval gira como água descendo por um ralo: os anéis viraram espiral e o meio afunda no preto. Oito quadros a cada quarto de volta."""
    m.esconder(N["tap_pia"]); k = int(q) % 8; g = m.novo(vazio(3.72, 2.72, 0, 0, "tapete_gira")); A, B = 0.46, 0.28; cs = [(0.52, 0.48, 0.40), (0.115, 0.060, 0.048)]; nr, nt, br = 13, 32, 8; ro = [0.13 + 0.87 * (i / nr) ** 0.92 for i in range(nr + 1)]; alt = lambda r: 0.004 + 0.052 * suave((r - 0.10) / 0.62) * (1 - 0.55 * suave((r - 0.86) / 0.14)); fase = -math.radians(11.25 * k)
    for i in range(nr):
        for c in (0, 1):
            f_ = min(1.0, 0.16 + 0.92 * suave((i + 0.6) / 6.5)); mt = pano("giro_%d_%d" % (i, c), tuple(max(0.006, v * f_) for v in cs[c]), 0.8, 40, 0.35); V, F = [], []
            for b in range(4):
                a0 = 2 * math.pi * (b + c * 0.5) / 4
                for j in range(9):
                    for r in (ro[i], ro[i + 1]): t = a0 + (math.pi / 4) * j / 8 + fase + 1.75 * math.log(r); gi = 0.006 * math.sin(math.pi * j / 8) ** 0.5; V.append((A * r * math.cos(t), B * r * math.sin(t), alt(r) + gi * min(1, r * 1.5)))
                n = len(V) - 18; F += [(n + 2 * j, n + 2 * j + 1, n + 2 * j + 3, n + 2 * j + 2) for j in range(8)]
            malha("faixa_g", V, F, mt, True, g)
    tubo([(A * 1.005 * math.cos(2 * math.pi * i / 40), B * 1.008 * math.sin(2 * math.pi * i / 40), 0.018) for i in range(40)], 0.0155, pano("retalho1", (0.20, 0.10, 0.08), 0.8, 40, 0.5), g, "beira_g", True); malha("ralo_g", [(0, 0, 0.0035)] + [(A * 0.150 * math.cos(2 * math.pi * i / 40), B * 0.150 * math.sin(2 * math.pi * i / 40), 0.0040) for i in range(40)], [(0, 1 + i, 1 + (i + 1) % 40) for i in range(40)], liso("ralo_preto", (0.0045, 0.0045, 0.0045), 1.0, brilho=0.0), False, g)


# ── a segunda leva ──────────────────────────────────────────────────
def dentro(g, x, y, z, folga=0.004):
    """As peças do grupo que cabem inteiras nesta caixa, nas medidas dele (só serve para móvel que não está girado)."""
    bpy.context.view_layer.update(); c = g.matrix_world.translation; r = []
    for o in filhos(g):
        if o.type in ("MESH", "CURVE") and all(a - folga <= (o.matrix_world @ Vector(p) - c)[i] <= b + folga for p in o.bound_box for i, (a, b) in enumerate((x, y, z))): r.append(o)
    return r


def leva_junto(m, T, *objs):
    """Move peças soltas como se fossem uma só. T = a mudança, nas medidas do cômodo."""
    bpy.context.view_layer.update()
    for o in objs: l, r = o.location.copy(), o.rotation_euler.copy(); m._g(lambda o=o, l=l, r=r: (setattr(o, "location", l), setattr(o, "rotation_euler", r))); W = T @ o.matrix_world; o.location = W.to_translation(); o.rotation_euler = W.to_euler()


def _massa(N, m, q=0):
    """A massa do pão cresce em cima da tábua, um rosto sai de dentro dela e abre a boca. Ao lado, o rolo e a farinha."""
    limpa_mesa(N, m); x, y = 2.42, 1.79; k = min(7, round(q * 7)); g = m.novo(vazio(x, y, TAMPO, 0, "massa_cena")); caixa(0.82, 0.60, 0.022, 0, 0, 0, madeira("tabua_massa", (0.17, 0.105, 0.058), (0.095, 0.056, 0.032), 0, 0.8), 0.006, pai=g); figura("massa_rosto", 0.02, 0.0, 0.0215, vira_cam(x, y), k, g); md = madeira("rolo_m", (0.40, 0.27, 0.155), (0.27, 0.175, 0.095), 2, 0.6); r = vazio(-0.60, 0.02, 0.031, 82, "rolo", g); torno([(0.001, -0.150), (0.028, -0.149), (0.031, -0.140), (0.031, 0.140), (0.028, 0.149), (0.001, 0.150)], 0, 0, 0, md, 24, r, ry=90)
    for s in (-1, 1): torno([(0.009, 0), (0.009, 0.018), (0.015, 0.030), (0.016, 0.070), (0.010, 0.088), (0.001, 0.091)], s * 0.150, 0, 0, md, 16, r, ry=90 * s)
    rnd = random.Random(5); fa = liso("farinha_s", (0.74, 0.73, 0.70), 0.95); [bola(1.0, 0.40 * rnd.uniform(-1, 1), 0.285 * rnd.uniform(-1, 1), 0.0222, fa, rnd.uniform(0.006, 0.022), rnd.uniform(0.005, 0.016), 0.0012, g, "farinha", 10) for _ in range(70)]


def _padeiro(N, m, q=0):
    """O padeiro da madrugada sentado à mesa, de touca, com a cesta de pão na frente e as mãos nela. Só a cabeça virou para a câmera."""
    limpa_mesa(N, m); x, y, a = 2.32, 2.51, 8; c = N["cad"][3]; m.mover(c, (x, y - 0.01, 0), abs_=True); c.rotation_euler[2] = rad(a); f = m.novo(escurece(figura("padeiro_mesa", x, y, 0, a), 0.55)); clareia(m, f, CAM, 0.10, 1.0, alvo=(x + 0.05, y - 0.1, 1.2))


def pilha_pratos(x, y, z0, z1, mat, passo=0.0225):
    """Uma pilha de pratos até z1, torta como fica quem empilhou sem parar."""
    rnd = random.Random(8); V, F = [], []; n = 40; pf = ((0.060, 0.0), (0.078, 0.002), (0.118, 0.016), (0.1275, 0.0205), (0.1265, 0.0235), (0.114, 0.0200), (0.070, 0.0060)); z = z0; k = 0
    while z < z1 - 0.0236:
        t = (z - z0) / (z1 - z0); cx = x + 0.026 * math.sin(3.4 * t * math.pi) * t ** 0.5 + rnd.uniform(-0.004, 0.004); cy = y + 0.016 * math.sin(2.3 * t * math.pi + 1) * t + rnd.uniform(-0.004, 0.004); e = rnd.uniform(0.965, 1.03); b = len(V); V += [(cx + r * e * math.cos(2 * math.pi * j / n), cy + r * e * math.sin(2 * math.pi * j / n), z + h) for r, h in pf for j in range(n)]; F += [(b + i * n + j, b + i * n + (j + 1) % n, b + (i + 1) * n + (j + 1) % n, b + (i + 1) * n + j) for i in range(len(pf) - 1) for j in range(n)]; z += passo; k += 1
    return malha("pilha", V, F, mat, True)


def _lavador_louca(N, m, q=0):
    """Um Lavador de costas lava a louça. A pilha de pratos limpos, ao lado dele, já encostou no teto."""
    m.esconder(N["escorredor"]); f = m.novo(figura("lavador_pia", 3.975, 2.878, 0.014, 180)); clareia(m, f, CAM, 0.24, 1.0, alvo=(3.95, 2.9, 1.25)); lo = liso("louca_p", (0.66, 0.65, 0.61), 0.30, brilho=0.5); m.novo(pilha_pratos(3.315, 3.465, 0.9012, 2.996, lo)); g = m.novo(vazio(3.72 + CUBA[0], P - 0.30 + CUBA[1], 0, 0, "cuba_cheia")); caixa(CUBA[2] - 0.026, CUBA[3] - 0.026, 0.004, 0, 0, 0.862, liso("agua_l", (0.16, 0.16, 0.165), 0.08, brilho=1.0), 0, pai=g); es = liso("espuma_l", (0.68, 0.68, 0.67), 0.4, brilho=0.4); rnd = random.Random(3)
    for _ in range(90): a, r = rnd.uniform(0, 6.283), rnd.random() ** 0.6; bola(rnd.uniform(0.010, 0.026), -0.05 + 0.13 * r * math.cos(a), 0.09 * r * math.sin(a), 0.868 + 0.030 * (1 - r), es, pai=g, seg=10)
    for dx, dy, ry in ((0.11, 0.02, 62), (0.145, 0.0, 66)): e = vazio(dx, dy, 0.905, 0, "prato_c", g); e.rotation_euler = (0, rad(ry), rad(12)); louca_filete("raso", e)


def _vo_pequena(N, m, q=0):
    """Uma velha do tamanho de uma jarra, sentada na beira do armário, entre a louça, as pernas penduradas. Olha para a câmera."""
    x = 2.425; beira = next(y for y in [3.00 + 0.005 * i for i in range(140)] if topo(x, y, 1.30) > 0.70); z = topo(x, beira + 0.05, 1.30); e = 0.40; f = m.novo(escurece(figura("albertina", x, beira + 0.110, z - 0.44 * e + 0.006, 4, 4), 0.65)); f.scale = (-e, e, e); print("VO beira %.3f tampo %.3f" % (beira, z), flush=True)


def _forno(N, m, q=0):
    """A portinha do forno abre devagar; um braço comprido demais, coberto de cinza, sai de lá e vai até a fruteira da mesa."""
    k = min(7, round(q * 7)); ang = (14, 44, 80, 112, 134, 148, 150, 150)[k]; var = (None, None, 0, 0, 1, 2, 3, 4)[k]; G = N["fog"]["g"]; m.esconder(*dentro(G, (0.262, 0.638), (-0.39, 0.336), (0.042, 0.804))); al, fe = textura("alvenaria", "worn_plaster_wall"), M("ferro"); fu = liso("fuligem_f", (0.012, 0.011, 0.010), 1.0, brilho=0.05); g = m.novo(vazio(1.18, P - 0.35, 0, 0, "forno_aberto")); x0, x1, z0, z1 = 0.345, 0.555, 0.385, 0.635
    for b in ((x0 - 0.27, 0.66, 0.75, (0.27 + x0) / 2, 0, 0.05), (0.63 - x1, 0.66, 0.75, (x1 + 0.63) / 2, 0, 0.05), (x1 - x0, 0.66, z0 - 0.05, 0.45, 0, 0.05), (x1 - x0, 0.66, 0.80 - z1, 0.45, 0, z1), (x1 - x0, 0.20, z1 - z0, 0.45, 0.23, z0)): caixa(*b, al, 0, pai=g)
    for b in ((0.004, 0.45, z1 - z0, x0 + 0.002, -0.105, z0), (0.004, 0.45, z1 - z0, x1 - 0.002, -0.105, z0), (x1 - x0, 0.45, 0.004, 0.45, -0.105, z0), (x1 - x0, 0.45, 0.004, 0.45, -0.105, z1 - 0.004), (x1 - x0, 0.004, z1 - z0, 0.45, 0.127, z0)): caixa(*b, fu, 0, pai=g)
    for b in ((x0 - 0.32, 0.018, 0.30, (0.32 + x0) / 2, -0.336, 0.36), (0.58 - x1, 0.018, 0.30, (x1 + 0.58) / 2, -0.336, 0.36), (x1 - x0, 0.018, z0 - 0.36, 0.45, -0.336, 0.36), (x1 - x0, 0.018, 0.66 - z1, 0.45, -0.336, z1)): caixa(*b, fe, 0.003, pai=g)
    p = vazio(x0 - 0.006, -0.350, 0, -ang, "porta_forno", g); caixa(0.222, 0.012, 0.262, 0.111, 0, 0.379, liso("ferro_c", (0.10, 0.10, 0.10), 0.4, 0.4), 0.010, pai=p); vara((0.030, -0.030, 0.600), (0.195, -0.030, 0.600), 0.008, M("latao"), p); [vara((u, -0.004, 0.600), (u, -0.030, 0.600), 0.006, M("latao"), p) for u in (0.040, 0.185)]; [cil(0.008, 0.034, 0.0, -0.002, z, fe, pai=p, lados=10) for z in (0.425, 0.595)]
    if var is not None: m.novo(figura("braco_forno", 1.63, 3.11, 0.51, 0, var)).scale = (1.35,) * 3


def toalha_vao(x0, meia=0.13, queda=0.26):
    """A toalha da mesa (comodo_cozinha.toalha_mesa) com a barra da frente erguida em arco no lugar por onde sai a cabeça de quem está embaixo. x0 = onde, ao longo da mesa."""
    w, d = 1.3, 0.85; mt = pano("toalha", (0.76, 0.75, 0.71), 0.35, 200, 0.22); g = vazio(MX, MY, MZ, 0, "toalha_erguida")

    def f(u, v):
        px, py = (u - 0.5) * (w + 2 * queda), (v - 0.5) * (d + 2 * queda); ex, ey = max(0, abs(px) - w / 2), max(0, abs(py) - d / 2); s = max(ex, ey) if min(ex, ey) == 0 else math.hypot(ex, ey) * 0.86; s = min(s, queda * 1.1); s = min(s, 0.008 + queda * 1.1 * suave((abs(px - x0) - meia) / 0.17)) if py < -d / 2 else s; dob = 0.02 * math.sin((px if ey > 0 else py) * 21) * (s / queda) ** 1.2; k = 0.08
        return (math.copysign(min(abs(px), w / 2 + 0.006) + (ex > 0) * (dob + s * k), px), math.copysign(min(abs(py), d / 2 + 0.006) + (ey > 0) * (dob + s * k), py), 0.004 - s)
    grade("toalha_m", 120, 74, f, mt, g, 0.004); return g


QUEM = (2.43, 1.440, 24)                                                               # onde ficam os pés de quem levanta a mesa, e para onde ele olha


def _mesa_levanta(N, m, q=0):
    """A mesa sobe devagar, com tudo em cima: há um homem embaixo, com ela nas costas. A cabeça dele sai pela frente e abre a boca."""
    k = min(7, round(q * 7)); x, y, a = QUEM; f = m.novo(figura("levanta_mesa", x, y, 0, a, k)); z0, ang = next(o for o in filhos(f) if o.name.split(".")[0] == "v%d" % k)["mesa"]; Q = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rad(a), 4, "Z"); T = Q @ Matrix.Translation((0, 0, max(z0, 0.737))) @ Matrix.Rotation(rad(-ang), 4, "X") @ Matrix.Translation((0, 0, -0.735)) @ Q.inverted(); m.esconder(N["toalha"]); t = m.novo(toalha_vao(x + math.tan(rad(a)) * (y - (MY - 0.425)) - MX, 0.21))
    leva_junto(m, T, bpy.data.objects["mesa"], N["bule"], N["pao"], N["fruteira"], *N["xic"], t); c = N["cad"][2]; m.mover(c, (1.44, 0.82, 0), abs_=True); c.rotation_euler[2] = rad(152); clareia(m, f, CAM, 0.38, 1.0, alvo=(2.55, 1.17, 0.95))


def _pia_porta(N, m, q=0):
    """A porta do armário da pia abre devagar. Lá dentro há alguém deitado, olhando para a câmera: a mão dele sai, pega a beira da porta e puxa de volta."""
    k = min(7, round(q * 7)); ang = (14, 42, 66, 78, 78, 72, 66, 62)[k]; var = (0, 0, 0, 0, 1, 2, 3, 4)[k]; p = N["pia"]; m.esconder(*dentro(p["g"], (-0.612, 0.612), (-0.262, 0.290), (0.055, 0.686))); m.mover(p["porta"], giro=(0, 0, ang)); g = m.novo(vazio(3.72, P - 0.30, 0, 0, "pia_aberta")); mp, md = madeira("pia_m"), madeira("pia_d", (0.13, 0.115, 0.095), (0.075, 0.066, 0.054), 0, 0.8)
    [caixa(*b, mp, 0, pai=g) for b in ((0.585, 0.020, 0.62, -0.3175, -0.240, 0.06), (0.020, 0.53, 0.62, -0.600, 0.015, 0.06), (0.030, 0.53, 0.62, 0.595, 0.015, 0.06))]; [caixa(*b, md, 0, pai=g) for b in ((0.585, 0.53, 0.022, -0.3175, 0.015, 0.06), (0.585, 0.012, 0.62, -0.3175, 0.270, 0.06))]; [caixa(*b, md, 0, pai=g) for b in ((0.600, 0.53, 0.022, 0.278, 0.015, 0.06), (0.600, 0.012, 0.62, 0.278, 0.270, 0.06), (0.600, 0.53, 0.012, 0.278, 0.015, 0.690), (0.006, 0.52, 0.60, 0.576, 0.015, 0.08))]
    m.novo(figura("dobrado_pia", 3.93, 3.24, 0.085, 0, var))


def _gemeas(N, m, q=0):
    """Três mulheres iguais, de avental, sentadas à mesa. Cada uma leva à boca uma colher da terra que está no prato, e as três olham para a câmera."""
    limpa_mesa(N, m); C = N["cad"]; te = textura("terra_p", "worn_plaster_wall", 0.4, (0.060, 0.046, 0.034), rel=1.8, rugos=1.0); lu = [(0, 1.42, 1.80, 90, 0), (3, 1.98, 2.50, 0, 1), (1, 2.66, 2.50, 0, 2)]
    for c, x, y, a, v in lu:
        m.mover(C[c], (x, y, 0), abs_=True); C[c].rotation_euler[2] = rad(a); f = m.novo(escurece(figura("gemea_terra", x, y, 0, a, v), 0.55)); clareia(m, f, CAM, 0.12, 1.0, alvo=(x, y, 1.15)); r = rad(a); px, py = x + 0.43 * math.sin(r), y - 0.43 * math.cos(r); g = m.novo(vazio(px, py, TAMPO, a, "prato_terra")); louca_filete("fundo", g); rnd = random.Random(4)
        grade("terra_m", 30, 12, lambda u, w: (lambda t, s: (0.100 * s * math.cos(t) * (1 + 0.07 * math.sin(5 * t)), 0.100 * s * math.sin(t) * (1 + 0.06 * math.sin(3 * t + 1)), 0.022 + 0.042 * (1 - s ** 2) ** 0.8 * (1 + 0.16 * math.sin(6 * t + 9 * s))))(2 * math.pi * u, w), te, g); [bola(rnd.uniform(0.005, 0.010), 0.085 * rnd.uniform(-1, 1), 0.085 * rnd.uniform(-1, 1) * 0.8, 0.040, te, pai=g, seg=7) for _ in range(16)]; [bola(rnd.uniform(0.004, 0.009), 0.20 * rnd.uniform(-1, 1), rnd.uniform(0.09, 0.17), 0.005, te, pai=g, seg=7) for _ in range(14)]


ANOM = {"coz_canecas": _canecas, "coz_ovos": _ovos, "coz_alho": _alho, "coz_torre": _torre, "coz_farinha": _farinha, "coz_vassoura": _vassoura, "coz_panela": _panela, "coz_talheres": _talheres, "coz_sacos": _sacos, "coz_bolo": _bolo, "coz_moedor": _moedor, "coz_tapete_gira": _tapete_gira,
        "coz_massa": _massa, "coz_padeiro": _padeiro, "coz_lavador_louca": _lavador_louca, "coz_vo_pequena": _vo_pequena, "coz_forno": _forno, "coz_mesa_levanta": _mesa_levanta, "coz_pia_porta": _pia_porta, "coz_gemeas": _gemeas}
NOITES = {"coz_ovos": [1, 2], "coz_vo_pequena": [2, 3], "coz_forno": [2, 3], "coz_mesa_levanta": [2, 3], "coz_pia_porta": [2, 3], "coz_gemeas": [2, 3]}
OITO = [0.0, 0.143, 0.286, 0.429, 0.571, 0.714, 0.857, 1.0]
QUADROS = {"coz_panela": [0, 1, 2, 3, 4, 5], "coz_vassoura": [0, 0.17, 0.33, 0.5, 0.67, 0.83, 1.0], "coz_bolo": OITO, "coz_moedor": list(range(8)), "coz_tapete_gira": list(range(8)),
           "coz_massa": OITO, "coz_forno": OITO, "coz_mesa_levanta": OITO, "coz_pia_porta": OITO}
PODE = [("cad", "cad"), ("massa_cena", "toalha"), ("padeiro_mesa", "cad"), ("padeiro_mesa", "toalha"), ("gemea_terra", "cad"), ("gemea_terra", "toalha"), ("prato_terra", "toalha"), ("lavador_pia", "tapete"), ("lavador_pia", "cuba_cheia"), ("pia", "cuba_cheia"), ("pia", "pilha"), ("albertina", "painted_wooden_cabinet_02"), ("fogao", "forno_aberto"), ("braco_forno", "fogao"), ("braco_forno", "forno_aberto"), ("braco_forno", "fruteira"),
        ("levanta_mesa", "mesa"), ("levanta_mesa", "toalha_erguida"), ("mesa", "toalha_erguida"), ("bule", "toalha_erguida"), ("pao", "toalha_erguida"), ("fruteira", "toalha_erguida"), ("xicara", "toalha_erguida"), ("pia", "pia_aberta"), ("dobrado_pia", "pia"), ("dobrado_pia", "pia_aberta"), ("bolo", "toalha"), ("talheres", "toalha"), ("sacos", "cad"), ("moedor_carne", "toalha"), ("moedor_carne", "mesa"), ("caldo", "fogao"), ("vassoura_so", "sujeira_monte")]
