"""Móveis e objetos da casa. Cada peça é um grupo próprio (raiz), com a base em z = 0 e a frente em −Y, do tamanho real.
`apoia` assenta um grupo exatamente na superfície que está embaixo dele: nada afunda, nada flutua."""
import base
from comum import *


# ── assentar ────────────────────────────────────────────────────────
def _todos(gs): return {o.name for g in gs for o in [g] + filhos(g)}


def topo(x, y, z0=2.9, ig=()):
    """Altura da primeira superfície visível abaixo de z0 no ponto (x, y). ig = grupos ignorados."""
    dg = bpy.context.evaluated_depsgraph_get(); ig = _todos(ig); z = z0
    for _ in range(60):
        ok, p, n, i, ob, _m = bpy.context.scene.ray_cast(dg, (x, y, z), (0, 0, -1))
        if not ok: return 0.0
        if ob.original.hide_render or ob.original.name in ig or n.z < 0: z = p.z - 1e-4; continue
        return p.z
    return 0.0


def niveis(x, y, z0, z1=0.0, ig=()):
    """Alturas das prateleiras que existem nesta coluna, de cima para baixo."""
    r = []; z = z0
    while True:
        h = topo(x, y, z, ig)
        if h <= z1 or len(r) > 12: return r
        r.append(h); z = h - 0.02


def _verts(g):
    dg = bpy.context.evaluated_depsgraph_get(); v = []
    for o in [g] + filhos(g):
        if o.type not in ("MESH", "CURVE") or o.hide_render: continue
        e = o.evaluated_get(dg); me = e.to_mesh(); mw = e.matrix_world; v += [mw @ q.co for q in me.vertices]; e.to_mesh_clear()
    return v


def apoia(g, acima=0.12, folga=0.0008, ig=()):
    """Desce ou sobe o grupo até encostar no que está embaixo. acima = de onde o raio parte, contado da base dele (use pouco dentro de prateleira)."""
    bpy.context.view_layer.update(); v = _verts(g)
    if not v: return g
    zm = min(p.z for p in v); base_ = [p for p in v if p.z < zm + 0.012]; passo = max(1, len(base_) // 40); h = max(topo(p.x, p.y, zm + acima, [g, *ig]) for p in base_[::passo]); g.location.z += h + folga - zm; bpy.context.view_layer.update(); return g


def vara(a, b, r, mat, pai=None, lados=8):
    """Vareta reta de a até b."""
    a, b = Vector(a), Vector(b); d = b - a; o = torno([(r, 0), (r, d.length)], *a, mat, lados, pai, "vara"); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); return o


def em(g, x, y, z, rz=0): g.location = (x, y, z); g.rotation_euler[2] = rad(rz); return g


# ── cozinha ─────────────────────────────────────────────────────────
def pinguim(x, y, z, rz=0, alt=0.24):
    """O pinguim de louça que toda geladeira tinha."""
    g = vazio(x, y, z, rz, "pinguim"); g.scale = (alt / 0.24,) * 3; b, w, a = liso("ping_p", (0.012, 0.012, 0.015), 0.18, brilho=0.7), liso("ping_b", (0.78, 0.77, 0.73), 0.2, brilho=0.6), liso("ping_a", (0.62, 0.36, 0.08), 0.3, brilho=0.5)
    torno([(0.030, 0.008), (0.050, 0.02), (0.060, 0.055), (0.058, 0.10), (0.046, 0.145), (0.034, 0.17), (0.030, 0.18)], 0, 0, 0, b, 28, g); bola(0.040, 0, 0, 0.197, b, sz=1.02, pai=g, seg=22); bola(0.056, 0, -0.018, 0.082, w, sx=0.80, sy=0.80, sz=1.18, pai=g, seg=22)
    for s in (-1, 1):
        bola(0.017, s * 0.016, -0.027, 0.203, w, sz=1.15, sy=0.7, pai=g, seg=14); bola(0.0055, s * 0.015, -0.041, 0.205, b, pai=g, seg=10); q = bola(0.05, s * 0.060, -0.004, 0.105, b, sx=0.24, sy=0.52, sz=1.05, pai=g, seg=16); q.rotation_euler[1] = rad(s * -14); bola(0.024, s * 0.026, -0.036, 0.008, a, sx=0.8, sy=1.25, sz=0.35, pai=g, seg=14)
    cil(0.011, 0.034, 0, -0.054, 0.190, a, "Y", 12, 0.002, g).rotation_euler[0] = rad(90); return g


def relogio_parede(x, y, z, rz, r=0.15):
    g = vazio(x, y, z, rz, "relogio_parede"); aro = liso("aro_rel", (0.045, 0.043, 0.042), 0.35, brilho=0.5); torno([(r * 1.13, 0), (r * 1.15, 0.012), (r * 1.10, 0.034), (r * 1.0, 0.030), (r * 1.0, 0.02), (0.001, 0.02)], 0, 0, 0, aro, 44, g, rx=90)
    m = foto_mat("mostrador_coz", os.path.join(TEX, "mostrador_coz.png"), None, "UV", "FLAT", 1.0, 0.4); n = 40; malha("face", [(r * math.cos(2 * math.pi * k / n), -0.022, r * math.sin(2 * math.pi * k / n)) for k in range(n)], [tuple(range(n))], m, False, g, [(0.5 + 0.5 * math.cos(2 * math.pi * k / n), 0.5 + 0.5 * math.sin(2 * math.pi * k / n)) for k in range(n)])
    h, mi = vazio(0, -0.026, 0, 0, "hora", g), vazio(0, -0.029, 0, 0, "minuto", g); caixa(r * 0.10, 0.002, r * 0.54, 0, 0, -r * 0.08, M("breu"), 0, pai=h); caixa(r * 0.065, 0.002, r * 0.82, 0, 0, -r * 0.12, M("breu"), 0, pai=mi); h.rotation_euler[1] = rad(8); mi.rotation_euler[1] = rad(96); return dict(g=g, hora=h, minuto=mi)


def aluminio(): return liso("aluminio", (0.50, 0.50, 0.49), 0.34, 0.25, brilho=0.6)


def lata(x, y, z, r, h, pai=None):
    """Lata de mantimento de alumínio, com aro e tampa de pegador."""
    a = aluminio(); g = vazio(x, y, z, 0, "lata", pai); torno([(r * 0.97, 0), (r, 0.004), (r, h * 0.70), (r * 1.025, h * 0.72), (r * 1.025, h * 0.76), (r, h * 0.78), (r, h * 0.84), (r * 1.05, h * 0.85), (r * 1.05, h * 0.93), (r * 0.9, h * 0.965), (r * 0.2, h * 0.985), (0.001, h * 0.985)], 0, 0, 0, a, 26, g); bola(r * 0.17, 0, 0, h * 1.02, M("breu"), sz=0.8, pai=g, seg=12); return g


def paneleiro(x, y, z, comp=1.05):
    """Prateleira de parede com barrado de crochê, latas em cima e panelas penduradas embaixo. Costas em y."""
    g = vazio(x, y, z, 0, "paneleiro"); m = M("escura_x"); caixa(comp, 0.20, 0.026, 0, -0.10, 0, m, 0.004, pai=g)
    for s in (-1, 1): malha("mao_fr", [(s * comp * 0.38 + d, yy, zz) for d in (-0.011, 0.011) for yy, zz in ((-0.002, 0), (-0.16, 0), (-0.002, -0.17))], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], m, False, g)
    r = pano("croche_b", (0.74, 0.72, 0.66), 0.9, 60, 0.12); n = 12; grade("barrado", 96, 4, lambda u, v: ((u - 0.5) * comp, -0.203, 0.024 - v * (0.050 + 0.038 * abs(math.sin(u * n * math.pi)))), r, g, 0.002)
    k = 0; xx = -comp / 2 + 0.10
    for r_, h_ in ((0.082, 0.21), (0.074, 0.185), (0.066, 0.16), (0.058, 0.135), (0.050, 0.11)): lata(xx, -0.10, 0.027, r_, h_, g); xx += r_ + (0.074, 0.066, 0.058, 0.050, 0)[k] + 0.022; k += 1
    cil(0.007, comp * 0.92, 0, -0.165, -0.052, M("ferro"), "X", 10, pai=g); [cil(0.005, 0.055, s * comp * 0.43, -0.165, -0.026, M("ferro"), pai=g, lados=8) for s in (-1, 1)]
    for i, (px, q) in enumerate(((-0.40, "frig"), (-0.17, "tampa"), (0.03, "concha"), (0.13, "escum"), (0.32, "frig2"))):
        p = vazio(px * comp / 1.05, -0.165, -0.06, 0, "pende", g); p.rotation_euler[1] = rad((3, -2, 4, -3, 2)[i])
        if q.startswith("frig"): R = 0.115 if q == "frig" else 0.092; mt = M("breu") if q == "frig" else liso("cobre", (0.36, 0.17, 0.09), 0.35, 0.4); caixa(0.022, 0.010, 0.17, 0, 0, -0.17, M("ferro"), 0.003, pai=p); torno([(R * 0.80, 0), (R * 0.84, 0.004), (R, 0.040), (R * 0.96, 0.040), (R * 0.78, 0.010), (0.001, 0.010)], 0, 0.020, -0.16 - R, mt, 30, p, rx=90)
        elif q == "tampa": torno([(0.092, 0), (0.094, 0.006), (0.05, 0.022), (0.001, 0.026)], 0, 0.010, -0.115, aluminio(), 28, p, rx=90); bola(0.013, 0, -0.024, -0.115, M("breu"), pai=p, seg=12)
        else:
            caixa(0.012, 0.004, 0.24, 0, 0, -0.24, aluminio(), 0.001, pai=p)
            if q == "concha": bola(0.036, 0, -0.012, -0.262, aluminio(), sy=0.7, pai=p, seg=16)
            else: torno([(0.045, 0), (0.046, 0.004), (0.001, 0.007)], 0, 0.002, -0.272, aluminio(), 20, p, rx=90)
    return g


def tranca_alho(x, y, z, n=13, pai=None):
    """Réstia de alho pendurada na parede (costas em y)."""
    g = vazio(x, y, z, 0, "tranca", pai); rnd = random.Random(4); a, p = liso("alho", (0.66, 0.62, 0.53), 0.7), liso("palha", (0.42, 0.35, 0.21), 0.95); tubo([(0, -0.02, 0.05), (0.004, -0.025, -0.15), (-0.004, -0.025, -0.035 * n)], 0.013, p, g)
    for k in range(n): s = (-1, 1, 0)[k % 3]; bola(0.031, s * 0.036 + rnd.gauss(0, 0.003), -0.044 - 0.012 * (s == 0), -0.045 - 0.036 * k, a, sz=0.92, pai=g, seg=12)
    for k in range(9): t = k * 0.7; tubo([(0, -0.02, 0.03), (0.02 * math.cos(t), -0.03, 0.085), (0.05 * math.cos(t), -0.03 - 0.012 * math.sin(t), 0.12 + 0.02 * math.sin(3 * t))], 0.0025, p, g, res=2)
    return g


def prato(x, y, z, r=0.11, pai=None, inclina=0, rz=0, mat=None):
    p = vazio(x, y, z, rz, "prato", pai); q = torno([(r * 0.5, 0), (r * 0.62, 0.003), (r, 0.017), (r * 1.01, 0.021), (r * 0.63, 0.010), (0.002, 0.007)], 0, 0, 0, mat or M("louca"), 30, p)
    if inclina: q.rotation_euler[0] = rad(inclina); q.location.z = r * math.sin(rad(inclina))
    return p


LOUCA = {"raso": ((0.075, 0), (0.080, 0.003), (0.092, 0.006), (0.120, 0.016), (0.137, 0.021), (0.138, 0.0232), (0.135, 0.0238), (0.117, 0.0192), (0.088, 0.0090), (0.002, 0.0080)),
      "fundo": ((0.055, 0), (0.060, 0.004), (0.082, 0.020), (0.093, 0.034), (0.116, 0.041), (0.117, 0.0432), (0.114, 0.0438), (0.090, 0.0372), (0.077, 0.0225), (0.050, 0.0085), (0.002, 0.0075)),
      "tigela": ((0.036, 0), (0.038, 0.006), (0.058, 0.022), (0.072, 0.048), (0.076, 0.064), (0.0745, 0.0655), (0.0725, 0.0640), (0.068, 0.047), (0.053, 0.024), (0.030, 0.0115), (0.001, 0.0105)),
      "pires": ((0.040, 0), (0.043, 0.0025), (0.058, 0.0090), (0.074, 0.0150), (0.0745, 0.0168), (0.0725, 0.0172), (0.056, 0.0118), (0.040, 0.0060), (0.001, 0.0052))}


def face_louca(tipo, cima):
    """Altura da louça em função do raio: por cima (onde a de cima encosta) ou por baixo."""
    p = LOUCA[tipo]; k = max(range(len(p)), key=lambda i: p[i][0]); q = sorted(p[k:] if cima else p[:k + 1]); return [a for a, _ in q], [b for _, b in q]


def louca_filete(tipo, pai=None, lados=44):
    """Peça de louça branca com o filete azul perto da borda, assentada em z = 0: (corpo, filete)."""
    lo = liso("louca_p", (0.66, 0.65, 0.61), 0.30, brilho=0.5); fil = liso("filete_p", (0.030, 0.055, 0.105), 0.32, brilho=0.5); a = torno(list(LOUCA[tipo]), 0, 0, 0, lo, lados, pai, "prato_" + tipo); ru, hu = face_louca(tipo, True); e = ru[-1]
    h = lambda r: float(sum(hu[i] + (hu[i + 1] - hu[i]) * (r - ru[i]) / (ru[i + 1] - ru[i]) for i in range(len(ru) - 1) if ru[i] <= r < ru[i + 1])); c = 2 * math.pi / lados
    return a, malha("filete_" + tipo, [(e * f * math.cos(c * k), e * f * math.sin(c * k), h(e * f) + 0.0005) for f in (0.90, 0.93, 0.965) for k in range(lados)], [(i * lados + k, i * lados + (k + 1) % lados, (i + 1) * lados + (k + 1) % lados, (i + 1) * lados + k) for i in (0, 1) for k in range(lados)], fil, True, pai)


def comida(x, y, z, pai=None):
    """Arroz, feijão e um pedaço de carne servidos num prato cuja base está em (x, y, z)."""
    rnd = random.Random(4); g = vazio(x, y, z, 0, "comida", pai); ar, fe, ca = pano("arroz", (0.62, 0.60, 0.53), 0.9, 90, 0.05), pano("feijao", (0.060, 0.030, 0.020), 0.9, 70, 0.0), pano("carne_p", (0.20, 0.115, 0.070), 0.9, 40, 0.3)
    bola(0.052, -0.025, 0.022, 0.022, ar, sx=1.15, sy=0.95, sz=0.62, pai=g, seg=26); bola(0.050, 0.027, 0.022, 0.018, fe, sx=1.0, sy=1.05, sz=0.45, pai=g, seg=26); bola(0.045, 0, -0.045, 0.020, ca, sx=1.35, sy=0.75, sz=0.40, pai=g, seg=24)
    for k in range(60): a = rnd.uniform(0, 6.28); t = rnd.random() ** 0.5; bola(0.0042, -0.025 + 0.055 * t * math.cos(a), 0.022 + 0.046 * t * math.sin(a), 0.022 + 0.031 * math.sqrt(max(0, 1 - t * t)), ar, sx=1.9, pai=g, seg=6)
    return g


def escorredor(x, y, z, rz=0):
    """Escorredor de arame com cinco pratos em pé e dois copos."""
    g = vazio(x, y, z, rz, "escorredor"); a = aluminio(); w, d = 0.36, 0.25
    for zz in (0.012, 0.085): tubo([(-w / 2, -d / 2, zz), (w / 2, -d / 2, zz), (w / 2, d / 2, zz), (-w / 2, d / 2, zz)], 0.0045, a, g, ciclico=True, res=2)
    for k in range(9): xx = -w / 2 + 0.03 + k * 0.0375; tubo([(xx, -d / 2, 0.085), (xx, -d / 2, 0.012), (xx, d / 2, 0.012), (xx, d / 2, 0.085)], 0.003, a, g, res=2)
    for k in range(5): p = torno([(0.05, 0), (0.062, 0.003), (0.102, 0.015), (0.103, 0.018), (0.062, 0.009), (0.002, 0.006)], -0.125 + 0.0375 * k, 0, 0.118, M("louca"), 28, g, ry=80)
    for k, yy in enumerate((-0.055, 0.045)): torno([(0.034, 0), (0.034, 0.10), (0.030, 0.10), (0.028, 0.006), (0.001, 0.006)], 0.115, yy, 0.018, liso("copo", (0.55, 0.57, 0.58), 0.1, brilho=0.8), 18, g)
    return g


def pao_tabua(x, y, z, rz=0):
    """Tábua com pão cortado e a faca de serra."""
    g = vazio(x, y, z, rz, "tabua"); caixa(0.36, 0.21, 0.018, 0, 0, 0, M("media"), 0.006, pai=g); c = liso("casca_pao", (0.34, 0.17, 0.065), 0.75); mi = liso("miolo", (0.72, 0.60, 0.40), 0.95)
    b = bola(0.075, -0.055, 0.02, 0.058, c, sx=1.45, sy=0.82, sz=0.62, pai=g, seg=24); [caixa(0.010, 0.085, 0.006, -0.115 + 0.038 * k, 0.02, 0.098 - 0.006 * abs(k - 1.5), mi, 0.002, rz=22, pai=g) for k in range(4)]
    for k in range(3): torno([(0.050, 0), (0.052, 0.005), (0.050, 0.012)], 0.088 + 0.030 * k, 0.02 - 0.008 * k, 0.020 + 0.008 * k, mi, 20, g, ry=16)
    caixa(0.20, 0.022, 0.003, -0.02, -0.078, 0.019, liso("aco", (0.62, 0.62, 0.62), 0.3, 0.5), 0.001, pai=g); caixa(0.10, 0.024, 0.016, 0.125, -0.078, 0.019, M("escura_x"), 0.004, pai=g); return g


def fruteira(x, y, z, rz=0):
    g = vazio(x, y, z, rz, "fruteira"); modelo("wooden_bowl_01", 0, 0, 0, 0, larg=0.32, pai=g, tom=0.9); v = liso("maca", (0.38, 0.06, 0.04), 0.35, brilho=0.5); la = liso("laranja", (0.66, 0.34, 0.07), 0.55)
    for k, (px, py, pz, r, m) in enumerate(((-0.062, -0.040, 0.070, 0.040, v), (0.040, -0.062, 0.070, 0.040, la), (-0.020, 0.062, 0.070, 0.041, la), (0.066, 0.030, 0.072, 0.039, v), (0.004, -0.004, 0.112, 0.040, v))): bola(r, px, py, pz, m, sz=0.93, pai=g, seg=20); cil(0.0022, 0.018, px, py, pz + r * 0.93 + 0.004, M("breu"), pai=g, lados=6)
    return g


def tapete_trancado(x, y, rx, ry, rz=0, cores=None, voltas=None):
    """Tapete oval de retalho trançado: anéis de pano, um dentro do outro."""
    g = vazio(x, y, 0.0, rz, "tapete_oval"); cs = cores or [(0.50, 0.46, 0.38), (0.20, 0.10, 0.08), (0.42, 0.38, 0.31), (0.13, 0.15, 0.19)]; n = voltas or max(4, int(ry / 0.045)); p = ry / n
    for k in range(n):
        a, b = rx - p * k - p / 2, ry - p * k - p / 2; m = pano("retalho%d" % (k % len(cs)), cs[k % len(cs)], 0.8, 40, 0.5); N_ = 72; v = []
        for i in range(N_): t = 2 * math.pi * i / N_; c, s = math.cos(t), math.sin(t); v += [((a + q) * c, (b + q) * s, zz) for q, zz in ((-p * 0.52, 0.002), (-p * 0.30, 0.010), (p * 0.30, 0.010), (p * 0.52, 0.002))]
        malha("anel_t", v, [(i * 4 + j, ((i + 1) % N_) * 4 + j, ((i + 1) % N_) * 4 + j + 1, i * 4 + j + 1) for i in range(N_) for j in range(3)], m, True, g)
    malha("miolo_t", [(0, 0, 0.009)] + [((rx - ry + p * 0.2) * math.cos(2 * math.pi * i / 40), p * 0.2 * math.sin(2 * math.pi * i / 40), 0.008) for i in range(40)], [(0, 1 + i, 1 + (i + 1) % 40) for i in range(40)], pano("retalho0", cs[0], 0.8, 40, 0.5), True, g); return g


def garrafa(x, y, z, h=0.27, cor=(0.03, 0.05, 0.025), pai=None, rotulo=False):
    r = h * 0.125; g = vazio(x, y, z, 0, "garrafa", pai); torno([(r * 0.9, 0), (r, 0.005), (r, h * 0.55), (r * 0.82, h * 0.66), (r * 0.40, h * 0.78), (r * 0.36, h * 0.94), (r * 0.44, h * 0.95), (r * 0.44, h), (0.001, h)], 0, 0, 0, liso("vidro_%d%d%d" % tuple(int(c * 99) for c in cor), cor, 0.08, brilho=0.9), 18, g)
    if rotulo: torno([(r * 1.012, 0), (r * 1.012, h * 0.24)], 0, 0, h * 0.17, M("papel"), 18, g)
    return g


def engradado(x, y, rz=0, nx=4, ny=3):
    """Engradado de ripa com garrafas de refrigerante."""
    g = vazio(x, y, 0, rz, "engradado"); m = M("media"); p = 0.088; w, d, h = nx * p + 0.03, ny * p + 0.03, 0.21; caixa(w, d, 0.014, 0, 0, 0.004, m, 0.002, pai=g)
    for z in (0.02, 0.135):
        for s in (-1, 1): caixa(w + 0.02, 0.014, 0.065, 0, s * d / 2, z, m, 0.002, pai=g); caixa(0.014, d, 0.065, s * w / 2, 0, z, m, 0.002, pai=g)
    for sx in (-1, 1):
        for sy in (-1, 1): caixa(0.026, 0.026, h, sx * (w / 2 - 0.02), sy * (d / 2 - 0.02), 0.004, m, 0.002, pai=g)
    rnd = random.Random(8); q = vazio(0, 0, 0, 0, "garrafas", g)
    for i in range(nx):
        for j in range(ny):
            if (i, j) in ((3, 0), (1, 2)): continue
            garrafa((i - (nx - 1) / 2) * p * 0.94, (j - (ny - 1) / 2) * p * 0.94, 0.019, 0.27, (0.05, 0.02, 0.01) if rnd.random() < 0.5 else (0.03, 0.055, 0.03), q)
    return dict(g=g, garrafas=q)


def latao_leite(x, y, rz=0, alt=0.62):
    """Latão de leite de fazenda, amassado."""
    g = vazio(x, y, 0, rz, "latao"); m = pano("zinco", (0.46, 0.46, 0.45), 0.15, 30, 0.75); s = alt / 0.62
    torno([(r * s, h * s) for r, h in ((0.150, 0), (0.158, 0.008), (0.158, 0.03), (0.152, 0.035), (0.153, 0.20), (0.158, 0.205), (0.158, 0.215), (0.153, 0.22), (0.153, 0.40), (0.140, 0.44), (0.100, 0.485), (0.095, 0.53), (0.112, 0.545), (0.118, 0.56), (0.105, 0.585), (0.04, 0.60), (0.001, 0.60))], 0, 0, 0, m, 32, g)
    for q in (-1, 1): tubo([(q * 0.100 * s, 0, 0.51 * s), (q * 0.165 * s, 0, 0.51 * s), (q * 0.170 * s, 0, 0.44 * s), (q * 0.146 * s, 0, 0.41 * s)], 0.009 * s, m, g)
    tubo([(-0.045 * s, 0, 0.60 * s), (-0.04 * s, 0, 0.635 * s), (0.04 * s, 0, 0.635 * s), (0.045 * s, 0, 0.60 * s)], 0.007 * s, m, g, res=3); return g


def xicara(x, y, z, rz=0, pai=None, cor=None):
    g = vazio(x, y, z, rz, "xicara", pai); l = liso("louca_%.2f" % cor[2], cor, 0.25, brilho=0.6) if cor else M("louca"); torno([(0.028, 0), (0.036, 0.002), (0.060, 0.010), (0.061, 0.013), (0.034, 0.006), (0.001, 0.005)], 0, 0, 0, l, 22, g); torno([(0.018, 0), (0.020, 0.004), (0.036, 0.030), (0.040, 0.056), (0.036, 0.056), (0.030, 0.026), (0.001, 0.014)], 0, 0, 0.007, l, 22, g); tubo([(0.036, 0, 0.052), (0.060, 0, 0.050), (0.058, 0, 0.026), (0.030, 0, 0.022)], 0.0045, l, g, res=4); return g


def louca_guarda(xs, y, zs, pai=None, semente=2):
    """Enche as prateleiras do guarda-louça: pratos em pé no fundo, xícaras, potes e uma sopeira. zs = alturas de cima para baixo; xs = (x0, x1)."""
    g = vazio(0, 0, 0, 0, "louca_guarda", pai); x0, x1 = xs; L_ = x1 - x0; az = liso("louca_a", (0.36, 0.42, 0.55), 0.25, brilho=0.5); l = M("louca")
    for i, z in enumerate(zs[:3]):
        if i == 0:
            for k in range(4): prato(x0 + L_ * (0.14 + 0.24 * k), y + 0.040, z + 0.002, 0.070, g, 74, 0, az if k % 2 else l)
        elif i == 1:
            for k in range(4): xicara(x0 + L_ * (0.13 + 0.245 * k), y - 0.005, z + 0.001, 30 * k, g)
        else:
            torno([(0.05, 0), (0.055, 0.01), (0.04, 0.022), (0.085, 0.06), (0.092, 0.095), (0.088, 0.10), (0.060, 0.125), (0.016, 0.135), (0.018, 0.15), (0.001, 0.155)], x0 + L_ * 0.5, y, z + 0.001, l, 28, g)
            for s in (-1, 1): torno([(0.038, 0), (0.040, 0.005), (0.040, 0.095), (0.043, 0.097), (0.043, 0.115), (0.001, 0.12)], x0 + L_ * (0.5 + s * 0.36), y, z + 0.001, az, 20, g)
    return g


def moedor(x, y, z, rz=0):
    """Moedor de café de manivela, com a gavetinha."""
    g = vazio(x, y, z, rz, "moedor"); m = M("media"); caixa(0.13, 0.13, 0.11, 0, 0, 0.012, m, 0.004, pai=g); caixa(0.15, 0.15, 0.012, 0, 0, 0, M("escura_x"), 0.003, pai=g); caixa(0.15, 0.15, 0.012, 0, 0, 0.122, M("escura_x"), 0.003, pai=g); caixa(0.10, 0.006, 0.055, 0, -0.067, 0.03, M("escura_x"), 0.003, pai=g); bola(0.008, 0, -0.076, 0.057, M("latao"), pai=g, seg=10)
    torno([(0.030, 0), (0.052, 0.045), (0.056, 0.048), (0.050, 0.048), (0.001, 0.040)], 0, 0, 0.134, M("ferro"), 22, g); cil(0.006, 0.07, 0, 0, 0.205, M("ferro"), pai=g, lados=8); vara((0, 0, 0.236), (0.115, 0.02, 0.236), 0.006, M("ferro"), g); cil(0.005, 0.035, 0.115, 0.02, 0.250, M("ferro"), pai=g, lados=8); bola(0.015, 0.115, 0.02, 0.272, M("escura"), pai=g, seg=12); return g


# ── sala ────────────────────────────────────────────────────────────
def televisao(x, y, rz):
    """Televisor de tubo no móvel de rodízio, com o videocassete embaixo e a antena de chifre em cima."""
    g = vazio(x, y, 0, rz, "tv"); m, mx = M("escura"), M("escura_x"); w, d, h = 0.66, 0.44, 0.50
    for z in (0.09, 0.28, h - 0.025): caixa(w, d, 0.022, 0, 0, z, mx, 0.004, pai=g)
    for s in (-1, 1): caixa(0.022, d, h - 0.09, s * (w / 2 - 0.011), 0, 0.09, m, 0.003, pai=g); [cil(0.028, 0.02, s * (w / 2 - 0.05), q * (d / 2 - 0.05), 0.030, M("breu"), "X", 14, pai=g) for q in (-1, 1)]; [cil(0.006, 0.05, s * (w / 2 - 0.05), q * (d / 2 - 0.05), 0.068, M("ferro"), pai=g, lados=8) for q in (-1, 1)]
    caixa(0.40, 0.28, 0.085, 0, -0.03, 0.303, liso("vhs", (0.025, 0.025, 0.028), 0.4, brilho=0.5), 0.005, pai=g); caixa(0.17, 0.004, 0.028, -0.07, -0.171, 0.345, M("breu"), 0, pai=g); cx = liso("tv_cx", (0.055, 0.050, 0.046), 0.45, brilho=0.5); z0 = h
    caixa(0.60, 0.20, 0.47, 0, -0.10, z0, cx, 0.022, pai=g); caixa(0.50, 0.22, 0.38, 0, 0.09, z0 + 0.02, cx, 0.06, pai=g); caixa(0.455, 0.01, 0.365, -0.045, -0.198, z0 + 0.070, M("breu"), 0.030, pai=g)
    n, W, H = 14, 0.415, 0.325; v = []; uv = []
    for j in range(n + 1):
        for i in range(n + 1):
            u, q = i / n * 2 - 1, j / n * 2 - 1; k = 1 - 0.045 * q * q; k2 = 1 - 0.045 * u * u; v.append((-0.045 + u * W / 2 * k, -0.205 - 0.014 * (1 - (u * u + q * q) / 2), z0 + 0.252 + q * H / 2 * k2)); uv.append((i / n, j / n))
    tela = malha("tela_tv", v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], liso("tela_off", (0.045, 0.050, 0.050), 0.12, brilho=0.9), True, g, uv)
    for k in range(2): cil(0.024, 0.02, 0.240, -0.205, z0 + 0.385 - 0.075 * k, aluminio(), "Y", 18, pai=g)
    for k in range(5): caixa(0.05, 0.004, 0.006, 0.240, -0.201, z0 + 0.09 + 0.022 * k, M("breu"), 0, pai=g)
    caixa(0.10, 0.07, 0.03, 0.02, -0.06, z0 + 0.47, M("breu"), 0.008, pai=g)
    for s in (-1, 1): vara((0.02, -0.06, z0 + 0.49), (0.02 + s * 0.16, -0.05, z0 + 0.80), 0.0040, aluminio(), g); bola(0.007, 0.02 + s * 0.16, -0.05, z0 + 0.80, aluminio(), pai=g, seg=8)
    return dict(g=g, tela=tela, z=z0 + 0.25)


def mesa_centro(x, y, rz=0, w=1.05, d=0.55, h=0.42):
    """Mesinha baixa de madeira, pés torneados e prateleira de revistas."""
    g = vazio(x, y, 0, rz, "mesa_centro"); m, mx = M("escura"), M("escura_x"); caixa(w, d, 0.028, 0, 0, h - 0.028, mx, 0.012, pai=g); caixa(w - 0.12, d - 0.10, 0.055, 0, 0, h - 0.083, mx, 0.003, pai=g); caixa(w - 0.16, d - 0.14, 0.016, 0, 0, 0.13, mx, 0.004, pai=g)
    [torno([(0.017, 0), (0.026, 0.02), (0.016, 0.06), (0.028, 0.12), (0.028, 0.15), (0.017, 0.19), (0.030, 0.30), (0.030, h - 0.05)], sx * (w / 2 - 0.075), sy * (d / 2 - 0.07), 0, m, 14, g) for sx in (-1, 1) for sy in (-1, 1)]
    for k, (px, a, c) in enumerate(((-0.24, 6, (0.40, 0.36, 0.28)), (-0.23, -5, (0.14, 0.17, 0.22)), (0.20, 12, (0.45, 0.40, 0.32)))): caixa(0.20, 0.27, 0.012, px, 0.0, 0.147 + 0.0125 * (k % 2), liso("revista%d" % k, c, 0.5), 0.001, rz=a, pai=g)
    return g


def caminho(x, y, z, w, d, rz=0, queda=0.11):
    """Caminho de mesa de crochê, com as pontas caídas dos dois lados (w = o vão entre as bordas da mesa)."""
    g = vazio(x, y, z, rz, "caminho"); m = pano("croche_b", (0.74, 0.72, 0.66), 0.9, 60, 0.12); T = w + 2 * queda

    def f(u, v):
        s = (u - 0.5) * T; a = abs(s) - w / 2; b = (v - 0.5) * d
        if a <= 0: return (s, b, 0.003)
        t = max(0.0, a - 0.012); return (math.copysign(w / 2 + min(a, 0.012) + 0.002, s), b * (1 - 1.2 * t) + 0.004 * math.sin(v * 30), 0.003 - t - 0.012 * abs(math.sin(v * math.pi * 5)) * (a > queda * 0.93))
    grade("caminho_m", 70, 24, f, m, g, 0.003); return g


def roca(x, y, rz=0):
    """Roca de fiar. A roda gira no pivô."""
    g = vazio(x, y, 0, rz, "roca"); m, mx, my = M("media"), madeira("roca_x", (0.22, 0.13, 0.075), (0.12, 0.068, 0.038), 0), M("media"); b = caixa(0.72, 0.17, 0.045, 0.02, 0, 0.40, mx, 0.008, pai=g); b.rotation_euler[1] = rad(-9)
    for px, py, tx, ty, h in ((-0.27, -0.055, -0.36, -0.15, 0.37), (-0.27, 0.055, -0.36, 0.15, 0.37), (0.30, 0, 0.40, 0.0, 0.47)): tubo([(tx, ty, 0.0), ((px + tx) / 2, (py + ty) / 2, h / 2), (px, py, h)], 0.016, m, g, res=2)
    cz = 0.80; cx = 0.10
    for s in (-1, 1): caixa(0.045, 0.028, 0.44, cx, s * 0.075, 0.40, m, 0.006, pai=g); bola(0.026, cx, s * 0.075, 0.855, m, pai=g, seg=12)
    r = vazio(cx, 0, cz, 0, "roda", g); R = 0.335; n = 56; v = []
    for i in range(n): t = 2 * math.pi * i / n; v += [((R + a) * math.cos(t), q, (R + a) * math.sin(t)) for a, q in ((-0.026, -0.022), (0.026, -0.022), (0.026, 0.022), (-0.026, 0.022))]
    malha("aro", v, [(i * 4 + j, ((i + 1) % n) * 4 + j, ((i + 1) % n) * 4 + (j + 1) % 4, i * 4 + (j + 1) % 4) for i in range(n) for j in range(4)], m, False, r); cil(0.042, 0.075, 0, 0, 0, m, "Y", 20, pai=r); cil(0.009, 0.19, 0, 0, 0, M("ferro"), "Y", 10, pai=r)
    for k in range(10): t = 2 * math.pi * k / 10; c, s = math.cos(t), math.sin(t); tubo([(c * 0.03, 0, s * 0.03), (c * 0.17, 0, s * 0.17), (c * R, 0, s * R)], 0.0115, m, r, res=2)
    for s in (-1, 1): torno([(0.013, 0), (0.018, 0.03), (0.010, 0.07), (0.018, 0.16), (0.012, 0.21), (0.016, 0.23)], -0.27, s * 0.075, 0.37, m, 12, g)
    cil(0.036, 0.09, -0.27, 0, 0.565, pano("la_cl", (0.62, 0.58, 0.50), 0.9, 40, 0.1), "Y", 18, pai=g); cil(0.044, 0.008, -0.27, -0.05, 0.565, m, "Y", 18, pai=g); cil(0.044, 0.008, -0.27, 0.05, 0.565, m, "Y", 18, pai=g); cil(0.006, 0.20, -0.27, 0, 0.565, M("ferro"), "Y", 8, pai=g)
    for s in (-1, 1): vara((cx, 0.03, cz + s * R * 1.0), (-0.27, 0.03, 0.565 + s * 0.042), 0.0022, M("lencol"), g)
    return dict(g=g, roda=r)


def cesto_la(x, y, rz=0, esc=1.0):
    """Cesto de vime com novelos e as agulhas de tricô."""
    g = vazio(x, y, 0, rz, "cesto"); g.scale = (esc,) * 3; modelo("wicker_basket_01", 0, 0, 0, 0, larg=0.40, pai=g)
    for k, (px, py, pz, r, c) in enumerate(((-0.095, -0.045, 0.085, 0.058, (0.62, 0.58, 0.50)), (0.030, -0.060, 0.080, 0.054, (0.18, 0.05, 0.05)), (0.118, 0.010, 0.085, 0.056, (0.30, 0.32, 0.36)), (-0.030, 0.055, 0.085, 0.057, (0.10, 0.10, 0.12)), (0.020, 0.000, 0.145, 0.055, (0.66, 0.63, 0.56)))):
        m = pano("la%d" % k, c, 1.0, 30, 0.1); bola(r, px, py, pz, m, pai=g, seg=20)
        for j in range(5): a = j * 0.63 + k; tubo([(px + (r + 0.002) * (math.cos(t) * math.cos(a)), py + (r + 0.002) * (math.cos(t) * math.sin(a)), pz + (r + 0.002) * math.sin(t)) for t in [2 * math.pi * i / 12 for i in range(12)]], 0.0028, m, g, ciclico=True, res=2)
    for s in (-1, 1): vara((0.02, 0.0, 0.15), (0.02 + s * 0.13, 0.03, 0.31), 0.0040, aluminio(), g); bola(0.008, 0.02 + s * 0.13, 0.03, 0.31, M("breu"), pai=g, seg=8)
    return g


def cabideiro(x, y, rz=0):
    """Cabideiro de pé, com o casaco comprido e o chapéu do falecido. De longe, um homem parado."""
    g = vazio(x, y, 0, rz, "cabideiro"); m = M("escura"); torno([(0.020, 0.10), (0.024, 0.30), (0.018, 0.36), (0.024, 0.42), (0.018, 1.10), (0.024, 1.16), (0.016, 1.70), (0.026, 1.74), (0.001, 1.80)], 0, 0, 0, m, 16, g)
    for k in range(4): a = rad(45 + 90 * k); tubo([(0, 0, 0.16), (0.08 * math.cos(a), 0.08 * math.sin(a), 0.13), (0.16 * math.cos(a), 0.16 * math.sin(a), 0.05), (0.19 * math.cos(a), 0.19 * math.sin(a), 0.014)], 0.013, m, g)
    for k in range(4): a = rad(90 * k); tubo([(0, 0, 1.60), (0.07 * math.cos(a), 0.07 * math.sin(a), 1.59), (0.12 * math.cos(a), 0.12 * math.sin(a), 1.64), (0.11 * math.cos(a), 0.11 * math.sin(a), 1.69)], 0.008, m, g)
    r = vazio(0, 0, 0, 0, "roupa", g); c = pano("casaco", (0.030, 0.028, 0.030), 0.5, 60, 0.3)

    def corpo(u, v):                                                                # o casaco: ombros caídos no gancho, abre embaixo; a abertura fica na frente
        a = 2 * math.pi * (u + 0.25) + math.pi; o = min(1.0, v / 0.09); w = 0.045 + 0.112 * o ** 0.6 - 0.022 * math.sin(math.pi * min(1, v * 1.6)) + 0.055 * v; dp = 0.045 + 0.050 * o ** 0.7 + 0.040 * v; pr = 0.012 * math.sin(a * 7 + v * 3) * v
        return ((w + pr) * math.cos(a), (dp + pr) * math.sin(a), 1.58 - 1.04 * v - 0.045 * abs(math.cos(a)) * o)
    grade("casaco_c", 72, 26, corpo, c, r, 0.010)
    for s in (-1, 1): tubo([(s * 0.120, 0, 1.515), (s * 0.195, -0.010, 1.44), (s * 0.228, -0.030, 1.20), (s * 0.232, -0.055, 0.96), (s * 0.222, -0.070, 0.84)], 0.046, c, r); malha("lapela", [(s * 0.010, -0.112, 1.22), (s * 0.075, -0.112, 1.40), (s * 0.060, -0.100, 1.55), (s * 0.008, -0.098, 1.53)], [(0, 1, 2, 3)], pano("lapela", (0.075, 0.071, 0.070), 0.5, 60, 0.2), False, r)
    [bola(0.010, 0.0, -0.116 - 0.012 * k, 1.16 - 0.12 * k, M("latao"), sy=0.5, pai=r, seg=10) for k in range(3)]
    ch = vazio(0, -0.01, 1.735, 0, "chapeu", r); f = pano("feltro", (0.045, 0.040, 0.036), 0.6, 80, 0.3); torno([(0.150, 0.0), (0.155, 0.006), (0.100, 0.014), (0.093, 0.020), (0.088, 0.085), (0.070, 0.105), (0.040, 0.095), (0.001, 0.092)], 0, 0, 0, f, 34, ch); torno([(0.0955, 0.018), (0.0935, 0.044)], 0, 0, 0, M("breu"), 34, ch); ch.rotation_euler = (rad(7), rad(-4), 0)
    return dict(g=g, roupa=r, chapeu=ch)


def santa(x, y, z, rz=0, alt=0.27, pai=None, cabeca=True):
    """Nossa Senhora de gesso: manto em sino, mãos postas, coroa."""
    g = vazio(x, y, z, rz, "santa", pai); g.scale = (alt / 0.27,) * 3; mt, tu, pe = liso("manto_s", (0.13, 0.19, 0.34), 0.5), liso("tunica_s", (0.72, 0.69, 0.62), 0.5), liso("pele_s", (0.62, 0.48, 0.38), 0.5)
    torno([(0.050, 0), (0.052, 0.012), (0.040, 0.016), (0.040, 0.02)], 0, 0, 0, M("latao"), 24, g); grade("manto", 40, 12, lambda u, v: ((0.052 - 0.030 * v ** 1.3 + 0.004 * math.sin(u * 2 * math.pi * 7) * (1 - v)) * math.sin(2 * math.pi * u), -(0.046 - 0.026 * v ** 1.3 + 0.004 * math.sin(u * 2 * math.pi * 7) * (1 - v)) * math.cos(2 * math.pi * u), 0.018 + 0.182 * v), mt, g)
    grade("tunica", 12, 10, lambda u, v: ((u - 0.5) * (0.048 - 0.022 * v), -(0.050 - 0.026 * v ** 1.2), 0.018 + 0.165 * v), tu, g, 0.004); bola(0.012, 0, -0.036, 0.142, pe, sx=0.7, sz=1.6, pai=g, seg=12)
    if cabeca: bola(0.0215, 0, -0.004, 0.214, pe, sz=1.15, pai=g, seg=18); bola(0.0265, 0, 0.005, 0.217, mt, sz=1.12, pai=g, seg=18); torno([(0.020, 0), (0.021, 0.008), (0.028, 0.026), (0.024, 0.026), (0.001, 0.012)], 0, 0, 0.240, M("latao"), 18, g)
    return g


def oratorio(x, y, z, rz=0):
    """Oratório de parede: caixa de madeira com duas portinhas abertas, a santa, duas velas e flores. Costas em y."""
    g = vazio(x, y, z, rz, "oratorio"); m, mx = M("escura"), M("escura_x"); w, d, h = 0.30, 0.17, 0.42; cl = liso("forro_o", (0.42, 0.40, 0.36), 0.8); caixa(w + 0.05, d + 0.04, 0.025, 0, -d / 2, -0.025, mx, 0.006, pai=g); caixa(w, 0.012, h, 0, -0.006, 0, cl, 0, pai=g)
    for s in (-1, 1):
        caixa(0.016, d, h, s * (w / 2 - 0.008), -d / 2, 0, m, 0.003, pai=g); p = vazio(s * w / 2, -d, 0, 0, "portinha", g); caixa(w / 2, 0.012, h, s * w / 4, 0, 0, m, 0.004, pai=p); caixa(w / 2 - 0.05, 0.016, h - 0.10, s * w / 4, 0, 0.05, mx, 0.006, pai=p); p.rotation_euler[2] = rad(s * 28)
    caixa(w + 0.05, d + 0.04, 0.02, 0, -d / 2, h, mx, 0.006, pai=g); grade("cimalha", 20, 3, lambda u, v: ((u - 0.5) * (w + 0.05), -d - 0.01, h + 0.018 + v * 0.10 * math.sin(math.pi * u) ** 0.7), mx, g, 0.018); caixa(0.014, 0.014, 0.085, 0, -d - 0.01, h + 0.115, M("latao"), 0.002, pai=g); caixa(0.050, 0.014, 0.014, 0, -d - 0.01, h + 0.155, M("latao"), 0.002, pai=g)
    s = santa(0, -d * 0.52, 0.001, 0, 0.30, g); v = [vela(sx * 0.095, -d * 0.60, 0.075, 0.010, 0.001, False, g, semente=i) for i, sx in enumerate((-1, 1))]; return dict(g=g, santa=s, velas=v)


def abajur(x, y, alt=1.58, grupo="out"):
    """Abajur de pé com cúpula de tecido. Apagado; a luz é `acende_abajur`."""
    g = vazio(x, y, 0, 0, "abajur"); torno([(0.135, 0), (0.140, 0.010), (0.120, 0.024), (0.040, 0.040), (0.018, 0.075), (0.014, 0.12)], 0, 0, 0, M("latao"), 32, g); torno([(0.012, 0.10), (0.012, 0.55), (0.020, 0.58), (0.012, 0.61), (0.012, alt - 0.20)], 0, 0, 0, M("latao"), 14, g); cu = pano("cupula", (0.52, 0.45, 0.33), 0.4, 90, 0.3); r0, r1, h = 0.205, 0.115, 0.26
    c = grade("cupula_m", 60, 6, lambda u, v: ((r0 + (r1 - r0) * v + 0.004 * math.sin(u * 2 * math.pi * 20)) * math.cos(2 * math.pi * u), (r0 + (r1 - r0) * v + 0.004 * math.sin(u * 2 * math.pi * 20)) * math.sin(2 * math.pi * u), alt - h + h * v), cu, g, 0.003)
    for k in range(40): t = 2 * math.pi * k / 40; cil(0.0028, 0.045, r0 * math.cos(t), r0 * math.sin(t), alt - h - 0.020, cu, pai=g, lados=5)
    [vara((0, 0, alt - 0.22), (r1 * math.cos(t), r1 * math.sin(t), alt - 0.02), 0.002, M("latao"), g) for t in (0, 2.1, 4.2)]; return dict(g=g, cupula=c, z=alt - h * 0.55)


def acende_abajur(m, A, energia=26):
    b = luz_mat("cupula_acesa", 1.6, (1.0, 0.80, 0.52)); c = A["cupula"]; a = c.lightgroup; m._g(lambda: setattr(c, "lightgroup", a)); m.material(c, b); c.lightgroup = "out"; m.novo(ponto(A["g"].location.x, A["g"].location.y, A["z"] - 0.14, energia, "out", 0.07, (1.0, 0.80, 0.55)))


# ── corredor ────────────────────────────────────────────────────────
def crucifixo(x, y, z, rz=0, alt=0.62):
    """Crucifixo de parede: cruz de madeira escura, corpo claro, placa e resplendor. Costas em y, centro em z. Gira no pivô do prego."""
    g = vazio(x, y, z, rz, "crucifixo"); q = vazio(0, 0, alt * 0.42, 0, "prego", g); s = alt / 0.62; m = M("breu") if False else madeira("cruz_m", (0.060, 0.034, 0.020), (0.030, 0.017, 0.010), 2, 0.4); c = liso("marfim", (0.66, 0.58, 0.45), 0.45); z0 = -alt * 0.42
    caixa(0.055 * s, 0.024, alt, 0, -0.013, z0 - alt / 2, m, 0.005, pai=q); caixa(0.36 * s, 0.024, 0.055 * s, 0, -0.013, z0 + 0.105 * s, m, 0.005, pai=q)
    for px, pz in ((0, z0 + alt / 2), (0, z0 - alt / 2), (-0.18 * s, z0 + 0.1325 * s), (0.18 * s, z0 + 0.1325 * s)): bola(0.030 * s, px, -0.013, pz, M("latao"), sy=0.5, pai=q, seg=14)
    y = -0.036; caixa(0.075 * s, 0.004, 0.028 * s, 0, -0.027, z0 + 0.225 * s, M("papel"), 0.001, pai=q); torno([(0.062 * s, 0), (0.062 * s, 0.003), (0.052 * s, 0.003), (0.052 * s, 0)], 0, -0.026, z0 + 0.168 * s, M("latao"), 24, q, rx=90)
    bola(0.0195 * s, 0.006 * s, y - 0.008, z0 + 0.160 * s, c, sz=1.2, pai=q, seg=14); tubo([(0, y, z0 + 0.135 * s), (0.003 * s, y - 0.006, z0 + 0.07 * s), (0, y, z0 - 0.02 * s)], 0.0215 * s, c, q); bola(0.027 * s, 0, y, z0 - 0.022 * s, liso("perizonio", (0.74, 0.72, 0.66), 0.7), sx=1.15, sz=0.95, pai=q, seg=14)
    for a in (-1, 1): tubo([(a * 0.012 * s, y, z0 + 0.120 * s), (a * 0.075 * s, y + 0.002, z0 + 0.128 * s), (a * 0.155 * s, y + 0.006, z0 + 0.142 * s)], 0.0095 * s, c, q); tubo([(a * 0.012 * s, y, z0 - 0.03 * s), (a * 0.016 * s, y - 0.010, z0 - 0.11 * s), (a * 0.004 * s, y + 0.002, z0 - 0.21 * s)], 0.0125 * s, c, q)
    return dict(g=g, gira=q)


def telefone(x, y, z, rz=0, esc=1.0):
    """Telefone preto de disco. O fone é uma peça solta, no gancho."""
    g = vazio(x, y, z, rz, "telefone"); g.scale = (esc,) * 3; b = liso("baquelite", (0.018, 0.017, 0.017), 0.16, brilho=0.8); cr = aluminio()
    v = [(sx * a, sy, zz) for zz, a, y0, y1 in ((0.0, 0.105, -0.115, 0.105), (0.018, 0.105, -0.115, 0.105), (0.085, 0.068, 0.000, 0.082), (0.100, 0.064, 0.020, 0.078)) for sx, sy in ((-1, y0), (1, y0), (1, y1), (-1, y1))]; o = malha("corpo_t", v, [(3, 2, 1, 0)] + [(k * 4 + i, k * 4 + (i + 1) % 4, k * 4 + 4 + (i + 1) % 4, k * 4 + 4 + i) for k in range(3) for i in range(4)] + [(12, 13, 14, 15)], b, False, g); bv = o.modifiers.new("b", "BEVEL"); bv.width = 0.007; bv.segments = 3
    d = vazio(0, -0.062, 0.056, 0, "disco", g); d.rotation_euler[0] = rad(30); torno([(0.050, 0), (0.052, 0.004), (0.047, 0.009), (0.001, 0.009)], 0, 0, 0, cr, 32, d); torno([(0.021, 0.009), (0.020, 0.013), (0.001, 0.013)], 0, 0, 0, M("louca"), 22, d); [cil(0.0072, 0.003, 0.0345 * math.cos(rad(60 + 27 * k)), 0.0345 * math.sin(rad(60 + 27 * k)), 0.0095, M("breu"), pai=d, lados=14) for k in range(10)]
    for s in (-1, 1): caixa(0.018, 0.052, 0.026, s * 0.050, 0.050, 0.098, b, 0.005, pai=g)
    f = vazio(0, 0.050, 0.130, 0, "fone", g); tubo([(-0.088, 0, 0.0), (-0.045, 0, 0.020), (0.045, 0, 0.020), (0.088, 0, 0.0)], 0.0135, b, f); [torno([(0.026, -0.020), (0.030, -0.014), (0.026, 0.006), (0.010, 0.014)], s * 0.094, 0, -0.006, b, 20, f) for s in (-1, 1)]
    fio = tubo([(-0.10, 0.08, 0.012)] + [(-0.125 - 0.010 * math.cos(k * 1.9), 0.060 - 0.0062 * k, 0.012 + 0.010 * math.sin(k * 1.9)) for k in range(1, 22)] + [(-0.10, -0.085, 0.010)], 0.0034, b, g, res=4); return dict(g=g, fone=f, fio=fio, disco=d)


def banco(x, y, rz=0, w=0.98, d=0.27):
    """Banquinho estreito de corredor, com a manta dobrada em cima."""
    g = vazio(x, y, 0, rz, "banco_c"); m, mx = M("escura"), M("escura_x"); caixa(w, d, 0.030, 0, 0, 0.42, mx, 0.006, pai=g); [caixa(0.030, d - 0.04, 0.42, s * (w / 2 - 0.08), 0, 0, m, 0.004, pai=g) for s in (-1, 1)]; caixa(w - 0.18, 0.024, 0.07, 0, 0, 0.16, mx, 0.004, pai=g)
    mt = pano("manta", (0.090, 0.060, 0.050), 0.7, 60, 0.3); li = pano("manta_l", (0.42, 0.37, 0.28), 0.6, 60, 0.3); [caixa(0.34 - 0.012 * k, d - 0.03 - 0.006 * k, 0.034, -0.24 + 0.004 * k, 0, 0.4505 + 0.034 * k, mt, 0.013, pai=g) for k in range(3)]; [caixa(0.026, d - 0.034, 0.0375, -0.24 + s * 0.115, 0, 0.5165, li, 0.013, pai=g) for s in (-1, 1)]; return g


def planta_alta(x, y, semente=1, viva=False):
    """Coluna de madeira com um vaso de samambaia murcha."""
    g = vazio(x, y, 0, 0, "planta_alta"); modelo("side_table_tall_01", 0, 0, 0, 0, alt=0.74, pai=g, tom=0.7); modelo("planter_pot_clay", 0, 0, 0.741, 0, alt=0.17, pai=g); rnd = random.Random(semente); f = liso("folha_x", (0.10, 0.12, 0.06), 0.8)
    for k in range(17):
        a = 2.4 * k + rnd.uniform(-0.2, 0.2); c = rnd.uniform(0.12, 0.20); alt = rnd.uniform(0.06, 0.16); p = [(0.03 * math.cos(a), 0.03 * math.sin(a), 0.89), (c * 0.5 * math.cos(a), c * 0.5 * math.sin(a), 0.92 + alt), (c * math.cos(a), c * math.sin(a), 0.88 + alt * 0.3), (c * 1.15 * math.cos(a), c * 1.15 * math.sin(a), 0.78 - alt)]; n = 12; v, fc = [], []
        for i in range(n + 1):
            t = i / n; q = [sum(b * p[j][d] for j, b in enumerate(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3))) for d in range(3)]; w = 0.030 * math.sin(math.pi * min(1, t * 0.9 + 0.1)) * (0.65 + 0.35 * (i % 2)); v += [(q[0] - math.sin(a) * w, q[1] + math.cos(a) * w, q[2]), (q[0] + math.sin(a) * w, q[1] - math.cos(a) * w, q[2])]
        malha("fronde", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], f, False, g)
    return g


def espada_alta(x, y, semente=1):
    """Coluna de madeira com um vaso de espada-de-são-jorge, que se põe na entrada contra mau-olhado: folhas altas, em pé, de beirada clara."""
    g = vazio(x, y, 0, 0, "planta_alta"); modelo("side_table_tall_01", 0, 0, 0, 0, alt=0.62, pai=g, tom=0.7); modelo("planter_pot_clay", 0, 0, 0.621, 0, alt=0.21, pai=g, tom=1.25); rnd = random.Random(semente); f, b = liso("espada_f", (0.055, 0.085, 0.045), 0.45, brilho=0.4), liso("espada_b", (0.62, 0.60, 0.36), 0.5)
    for k in range(9):
        a = 2.4 * k + rnd.uniform(-0.2, 0.2); r = 0.016 + 0.040 * (k / 8); alt = rnd.uniform(0.40, 0.62) * (1.1 - 0.35 * k / 8); inc = 0.05 + 0.24 * (k / 8); w0 = rnd.uniform(0.026, 0.034); giro = a + rnd.uniform(-0.5, 0.5); n = 10; v, fc, fb = [], [], []
        for i in range(n + 1):
            s = i / n; cx, cy = math.cos(a) * (r + inc * alt * s ** 1.6), math.sin(a) * (r + inc * alt * s ** 1.6); w = w0 * (0.75 + 0.5 * math.sin(math.pi * min(1, s * 0.8 + 0.1))) * (1 - max(0, (s - 0.62) / 0.38) ** 1.7); dx, dy = -math.sin(giro + 0.5 * s), math.cos(giro + 0.5 * s)
            v += [(cx + dx * w * q, cy + dy * w * q, 0.80 + alt * s) for q in (-1, -0.62, 0.62, 1)]
        for i in range(n): p, q = i * 4, i * 4 + 4; fc.append((p + 1, p + 2, q + 2, q + 1)); fb += [(p, p + 1, q + 1, q), (p + 2, p + 3, q + 3, q + 2)]
        malha("folha", v, fc, f, False, g); malha("beira", v, fb, b, False, g)
    return g


def bola_brinquedo(x, y, z=0.0, rz=0, r=0.105, rx=0):
    """A bola de borracha do Davi: seis gomos, um claro e um escuro. De relance, na câmera, só pode ser bola."""
    g = vazio(x, y, z + r, rz, "bola_d"); a, b = liso("gomo_a", (0.30, 0.045, 0.035), 0.45, brilho=0.35), liso("gomo_b", (0.74, 0.71, 0.62), 0.45, brilho=0.35); NU, NV = 48, 24; v = [(r * math.sin(math.pi * j / NV) * math.cos(2 * math.pi * i / NU), r * math.sin(math.pi * j / NV) * math.sin(2 * math.pi * i / NU), r * math.cos(math.pi * j / NV)) for j in range(NV + 1) for i in range(NU)]
    for m_, par in ((a, 0), (b, 1)): malha("gomos", v, [(j * NU + i, (j + 1) * NU + i, (j + 1) * NU + (i + 1) % NU, j * NU + (i + 1) % NU) for j in range(NV) for i in range(NU) if (i // 8) % 2 == par], m_, True, g)
    for s in (-1, 1): torno([(0.022, 0), (0.016, 0.003), (0.001, 0.004)], 0, 0, s * r * 0.985, b if s > 0 else a, 18, g, rx=0 if s > 0 else 180)
    g.rotation_euler = (rad(62 + rx), rad(18), rad(rz)); return g


# ── quarto do Davi ──────────────────────────────────────────────────
def lousa(x, y, rz=0, img="lousa_0.png"):
    """Cavalete de criança com o quadro-negro, a canaleta e o giz."""
    g = vazio(x, y, 0, rz, "lousa"); m, mx = M("media"), madeira("media_x", (0.22, 0.13, 0.075), (0.12, 0.068, 0.038), 0); w, h = 0.54, 0.76; fr = vazio(0, -0.02, 0, 0, "frente_l", g); fr.rotation_euler[0] = rad(-11)
    for s in (-1, 1): caixa(0.040, 0.022, 1.14, s * (w / 2 + 0.02), 0, 0.0, m, 0.004, pai=fr); caixa(w + 0.08, 0.024, 0.040, 0, 0, 0.30 if s < 0 else 0.30 + h + 0.03, mx, 0.004, pai=fr)
    q = plano(w, h, 0, -0.006, 0.335 + h / 2, foto_mat("tx_" + img, os.path.join(TEX, img), None, "UV", "FLAT", 1.15, 0.85), 90, 0, fr, "quadro_l"); caixa(w, 0.010, h, 0, 0.004, 0.335, M("breu"), 0, pai=fr); caixa(w, 0.050, 0.012, 0, -0.030, 0.318, mx, 0.002, pai=fr); [caixa(0.045, 0.011, 0.010, px, -0.034, 0.330, M("lencol"), 0.002, rz=a, pai=fr) for px, a in ((-0.12, 8), (0.02, -14), (0.14, 3))]
    tr = vazio(0, 0.0, 1.10, 0, "tras_l", g); [vara((s * (w / 2 + 0.02), 0.205, 0.02), (s * (w / 2 + 0.02), 0.43, -1.098), 0.013, m, tr) for s in (-1, 1)]; tr.location.y = 0.0; caixa(w, 0.016, 0.03, 0, 0.36, -0.75, mx, 0.003, pai=tr); return dict(g=g, quadro=q)


def trem(x, y, rz=0, esc=1.0):
    """Trilho oval de madeira com locomotiva e dois vagões. poe_trem(t) coloca o trem na volta t (0 a 1)."""
    g = vazio(x, y, 0, rz, "trem"); g.scale = (esc,) * 3; m, me = M("media"), M("escura"); a, b = 0.42, 0.27; pt = lambda t, r=0.0: ((a + r) * math.cos(2 * math.pi * t), (b + r) * math.sin(2 * math.pi * t)); n = 64; v = []
    for i in range(n):
        for r, z in ((-0.032, 0.001), (-0.030, 0.012), (-0.016, 0.012), (-0.014, 0.007), (0.014, 0.007), (0.016, 0.012), (0.030, 0.012), (0.032, 0.001)): p = pt(i / n, r); v.append((*p, z))
    malha("trilho", v, [(i * 8 + j, ((i + 1) % n) * 8 + j, ((i + 1) % n) * 8 + j + 1, i * 8 + j + 1) for i in range(n) for j in range(7)], m, False, g); C = []
    ver, az, am = liso("tr_v", (0.42, 0.05, 0.04), 0.4, brilho=0.5), liso("tr_a", (0.07, 0.14, 0.30), 0.4, brilho=0.5), liso("tr_m", (0.62, 0.45, 0.12), 0.4, brilho=0.5)
    for k in range(3):
        c = vazio(0, 0, 0, 0, "vagao", g); caixa(0.115, 0.050, 0.014, 0, 0, 0.022, me, 0.003, pai=c); [cil(0.013, 0.008, sx * 0.036, sy * 0.026, 0.0255, M("breu"), "Y", 16, pai=c) for sx in (-1, 1) for sy in (-1, 1)]
        if k == 0: cil(0.024, 0.066, 0.018, 0, 0.060, ver, "X", 22, pai=c); caixa(0.040, 0.050, 0.062, -0.034, 0, 0.036, ver, 0.004, pai=c); caixa(0.052, 0.058, 0.008, -0.034, 0, 0.098, M("breu"), 0.002, pai=c); torno([(0.008, 0), (0.008, 0.022), (0.013, 0.036), (0.010, 0.036)], 0.036, 0, 0.080, M("breu"), 14, c); bola(0.008, 0.014, 0, 0.086, M("latao"), pai=c, seg=10)
        else: caixa(0.104, 0.050, 0.042, 0, 0, 0.036, (az, am)[k - 1], 0.004, pai=c); [bola(0.014, sx * 0.028, sy * 0.012, 0.082, me, pai=c, seg=8) for sx in (-1, 0, 1) for sy in (-1, 1)]
        C.append(c)

    def poe(t):
        for k, c in enumerate(C): u = t - 0.066 * k; p, q = pt(u), pt(u + 0.004); c.location = (p[0], p[1], 0.0); c.rotation_euler[2] = math.atan2(q[1] - p[1], q[0] - p[0])
    poe(0.62); return dict(g=g, vagoes=C, poe=poe)


def pipa(x, y, z, rz=0, torto=-24, esc=1.0):
    """Pipa de papel de seda pregada na parede, com a rabiola. Costas em y."""
    g = vazio(x, y, z, rz, "pipa"); g.scale = (esc,) * 3; q = vazio(0, 0, 0, 0, "gira", g); q.rotation_euler[1] = rad(torto); a, b = liso("seda1", (0.55, 0.12, 0.09), 0.85), liso("seda2", (0.72, 0.66, 0.50), 0.85); P_ = [(0, -0.012, 0.29), (0.215, -0.012, 0.06), (0, -0.012, -0.31), (-0.215, -0.012, 0.06), (0, -0.016, 0.06)]
    malha("seda_a", P_, [(4, 1, 0), (4, 3, 2)], a, False, q); malha("seda_b", P_, [(4, 0, 3), (4, 2, 1)], b, False, q); [vara(p, r, 0.0045, M("media"), q) for p, r in (((0, -0.018, 0.29), (0, -0.018, -0.31)), ((-0.215, -0.018, 0.06), (0.215, -0.018, 0.06)))]
    c = [(0.0, -0.014, -0.31), (0.05, -0.016, -0.42), (-0.05, -0.016, -0.55), (0.04, -0.016, -0.69), (-0.03, -0.016, -0.82)]; tubo(c, 0.0028, M("lencol"), q)
    for k in range(9): t = 0.12 + 0.86 * k / 8; i = min(3, int(t * 4)); u = t * 4 - i; px, pz = (c[i][j] + (c[i + 1][j] - c[i][j]) * u for j in (0, 2)); malha("laco", [(px, -0.018, pz), (px - 0.040, -0.020, pz + 0.020), (px - 0.040, -0.020, pz - 0.020), (px + 0.040, -0.020, pz + 0.020), (px + 0.040, -0.020, pz - 0.020)], [(0, 1, 2), (0, 4, 3)], a if k % 2 else b, False, q)
    return dict(g=g, gira=q)


# ── fora, porão ─────────────────────────────────────────────────────
def camera_vigia(x, y, z, alvo, rz_haste=None, esc=1.0, luz=True):
    """A câmera da Véu: caixa de alumínio com viseira, lente, braço de fixação e a luz vermelha acesa. (x, y, z) = o corpo dela; alvo = para onde olha."""
    g = vazio(x, y, z, 0, "camera_veu"); g.scale = (esc,) * 3; d = Vector(alvo) - Vector((x, y, z)); g.rotation_euler = (math.asin(max(-1, min(1, d.normalized().z))) * 1.0, 0, math.atan2(d.y, d.x) + math.pi / 2); g.rotation_euler[0] *= -1; cx = liso("cam_cx", (0.56, 0.56, 0.54), 0.4, brilho=0.5)
    caixa(0.105, 0.26, 0.088, 0, 0.02, -0.044, cx, 0.007, pai=g); caixa(0.128, 0.33, 0.006, 0, -0.01, 0.052, cx, 0.002, pai=g); [caixa(0.005, 0.33, 0.034, s * 0.0635, -0.01, 0.022, cx, 0.001, pai=g) for s in (-1, 1)]; cil(0.034, 0.03, 0, -0.122, 0, M("breu"), "Y", 26, pai=g); cil(0.027, 0.006, 0, -0.138, 0, liso("lente_c", (0.02, 0.025, 0.035), 0.05, brilho=1.0), "Y", 24, pai=g)
    if luz: b = bola(0.0085, 0.038, -0.114, -0.026, luz_mat("led_v", 40, (1.0, 0.10, 0.06)), pai=g, seg=10); b.lightgroup = "out"
    return g


def pote_vidro(x, y, z, r=0.055, h=0.16, cont=(0.20, 0.13, 0.05), pai=None, enche=0.75):
    """Pote de conserva: vidro, conteúdo e tampa de rosca."""
    g = vazio(x, y, z, 0, "pote", pai); torno([(r * 0.93, 0), (r, 0.006), (r, h * 0.80), (r * 0.82, h * 0.90), (r * 0.82, h * 0.94)], 0, 0, 0, liso("cons_%d_%d" % (int(cont[0] * 99), int(cont[1] * 99)), cont, 0.12, brilho=0.8), 22, g); torno([(r * 0.88, 0), (r * 0.88, h * 0.10), (0.001, h * 0.105)], 0, 0, h * 0.90, M("ferro"), 20, g); torno([(r * 1.012, 0), (r * 1.012, h * 0.28)], 0, 0, h * 0.28, M("papel"), 22, g); return g


def varal(x0, y0, x1, y1, z=1.95, postes=True, semente=3):
    """Varal com dois lençóis e uma camisola."""
    g = vazio(0, 0, 0, 0, "varal"); L_ = math.hypot(x1 - x0, y1 - y0); a = math.degrees(math.atan2(y1 - y0, x1 - x0)); g.location = (x0, y0, 0); g.rotation_euler[2] = rad(a); fl = lambda t: z - 0.10 * math.sin(math.pi * t / L_)
    tubo([(t, 0, fl(t)) for t in [L_ * k / 8 for k in range(9)]], 0.0035, M("breu"), g)
    if postes: [cil(0.035, z + 0.06, px, 0, (z + 0.06) / 2, M("escura"), pai=g, lados=12) for px in (0, L_)]
    P_ = []
    for k, (t0, w, h) in enumerate(((0.12, 0.40, 0.42), (0.55, 0.38, 0.38))):
        t0 *= L_; w *= L_; o = grade("lencol_v", 60, 20, lambda u, v, t0=t0, w=w, h=h, k=k: (t0 + w * u + 0.02 * math.sin(v * 3 + k), (0.045 + 0.050 * v) * math.sin(u * 13 + k * 2 + 0.8 * v) * v ** 0.6 + 0.022 * math.sin(u * 31 + 2 * v) * v ** 0.5, fl(t0 + w * u) - 1.15 * (1 + 0.02 * math.sin(u * 7)) * v), M("lencol"), g, 0.004); P_.append(o)
        [caixa(0.012, 0.022, 0.055, t0 + w * u, 0, fl(t0 + w * u) - 0.035, M("media"), 0.002, pai=g) for u in (0.03, 0.5, 0.97)]
    return dict(g=g, panos=P_)


# ── o que as anomalias usam ─────────────────────────────────────────
def sangue_mat(): return liso("sangue_f", (0.020, 0.003, 0.002), 0.26, brilho=0.55)


def marca(m, img, x, y, z, larg, alt, rx=0, rz=0, rugos=0.35):
    """Mancha, escrito ou marca de build/tex colada numa superfície. rx = 90: na parede, virada para −Y girada por rz; rx = 0: no chão. Não faz sombra: a folha fica a milímetros da parede, e com luz rasante a sombra denunciava o vão (parecia descolada)."""
    o = papel_plano(img, x, y, z, larg, alt, rx, rz, None, True, rugos); o.name = "mancha_nova"; o.visible_shadow = False; m.novo(o); return o


def mancha_deitada(m, sobre, img, x0, x1, y0, y1, chao=0.0045, rugos=0.9, ganho=1.0, vira=False, nome="mancha_nova", folga=0.0025, brilho=None):
    """Imagem de build/tex deitada, acompanhando o degrau e a onda do que está embaixo (sobre = tapete ou toalha; uma folha reta some debaixo da onda e fica no ar na beira). u cresce com x, v com y; vira = meia-volta. Onde não há pano, fica na altura chao. brilho = quanto reflete (sangue num corredor claro reflete a parede e fica cinza: use pouco)."""
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update(); dep = bpy.context.evaluated_depsgraph_get(); V, F = [], []
    for o in filhos(sobre):
        if o.type == "MESH" and not o.hide_render: e = o.evaluated_get(dep); k = len(V); V += [e.matrix_world @ q.co for q in e.data.vertices]; F += [[k + i for i in p.vertices] for p in e.data.polygons]
    bv = BVHTree.FromPolygons(V, F)

    def f(u, v):
        u, v = (1 - u, 1 - v) if vira else (u, v); p = Vector((x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, 1.6))
        for d in ((0, 0), (-0.013, 0), (0.013, 0), (0, -0.013), (0, 0.013)):                # um passo para fora da beira ainda fica por cima: senão a quina do pano fura a imagem
            h = bv.ray_cast(p + Vector((*d, 0)), Vector((0, 0, -1)))[0]
            if h: return (p.x, p.y, max(chao, h.z + folga))
        return (p.x, p.y, chao)
    mt = foto_mat("tx_" + img, os.path.join(TEX, img), None, "UV", "FLAT", ganho, rugos, alfa="canal")
    if brilho is not None: next(q for q in mt.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Specular IOR Level"].default_value = brilho
    n = lambda t: max(48, round(t / 0.012)); o = grade(nome, n(x1 - x0), n(y1 - y0), f, mt); o.visible_shadow = False; m.novo(o); return o


def veste_cor(f, peca_, mat, so=None):
    """Troca o pano de uma peça da figura já posta na cena (nome começa com peca_; so = só onde o material de agora se chama assim)."""
    for o in filhos(f):
        if o.type == "MESH" and o.name.startswith(peca_):
            for sl in o.material_slots:
                if sl.material and (so is None or sl.material.name.split(".")[0] == so): sl.material = mat


def coque(f, costas, cor=(0.012, 0.011, 0.010)):
    """Escurece o cabelo curto da figura já posta na cena e prende um coque atrás da cabeça. costas = para que lado do mundo ela está de costas."""
    bpy.context.view_layer.update(); mt = liso("cab_coque", cor, 0.7, brilho=0.25)
    for o in filhos(f):
        if o.type not in CORPO or o.hide_render or not o.name.startswith("cabelo_c"): continue
        for sl in o.material_slots: sl.material = mt
        d = Vector(costas).normalized(); vs = [o.matrix_world @ Vector(v) for v in pontos(o)[::7]]; c = sum(vs, Vector()) / len(vs); e = max((v - c) @ d for v in vs); p = c + d * (e + 0.018) + Vector((0, 0, 0.004)); b = bola(0.050, p.x, p.y, p.z, mt, 1.0, 0.86, 0.92, nome="coque")
        t = bpy.data.textures.new("fio_c", "CLOUDS"); t.noise_scale = 0.012; k = b.modifiers.new("d", "DISPLACE"); k.texture = t; k.strength = 0.010; return b
    raise SystemExit("figura sem cabelo curto")


def some_peca(f, nome):
    for o in filhos(f):
        if o.name.startswith(nome): o.hide_render = True


def _local(o):
    """A matriz local de agora. A do Blender (matrix_local) só se atualiza na próxima avaliação da cena: lida logo depois de desfazer, ainda vem com a porta aberta."""
    return o.matrix_parent_inverse @ o.matrix_basis


def dobradica(m, o, lado, ang):
    """Gira a porta de um modelo em volta da própria dobradiça (lado −1: a da esquerda de quem olha de frente; +1: a da direita)."""
    a = _local(o); bb = [a @ Vector(c) for c in o.bound_box]; h = Vector(((min if lado < 0 else max)(p.x for p in bb), max(p.y for p in bb), 0)); b = o.matrix_basis.copy(); m._g(lambda: setattr(o, "matrix_basis", b)); o.matrix_local = Matrix.Translation(h) @ Matrix.Rotation(rad(ang), 4, "Z") @ Matrix.Translation(-h) @ a


def puxa(m, o, d):
    a, b = _local(o), o.matrix_basis.copy(); m._g(lambda: setattr(o, "matrix_basis", b)); o.matrix_local = Matrix.Translation(d) @ a


def olha_camera(cam, x, y): return math.degrees(math.atan2(cam["pos"][0] - x, y - cam["pos"][1]))


def voa(m, o, q, dx=0, dy=0, dz=0.8, rx=0, ry=0, rz=0, fase=0.0, sobe=0.06, balanca=5.0):
    """Tira o objeto do chão e deixa no ar. q = 0, 1, 2: três instantes do balanço (o jogo passa de um para o outro)."""
    a = 2 * math.pi * (q / 3.0) + fase; m.mover(o, (dx + 0.02 * math.cos(a), dy, dz + sobe * math.sin(a)), (rx + balanca * math.sin(a + 1.1), ry + balanca * math.cos(a), rz + balanca * 0.8 * math.sin(a * 1.0 + 2.0)))


def faca(x, y, z, pai=None, compr=0.17):
    """Faca de cozinha cravada até o meio, apontada para −Y do grupo pai (o cabo fica do lado de −Y)."""
    g = vazio(x, y, z, 0, "faca_c", pai); aco = liso("aco_c", (0.60, 0.60, 0.60), 0.22, 0.4); malha("lam", [(-0.002, 0, -0.020), (0.002, 0, -0.020), (0.002, 0, 0.018), (-0.002, 0, 0.018), (-0.002, -compr * 0.55, -0.020), (0.002, -compr * 0.55, -0.020), (0.002, -compr * 0.55, 0.018), (-0.002, -compr * 0.55, 0.018)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], aco, False, g); caixa(0.022, 0.135, 0.034, 0, -compr * 0.55 - 0.066, -0.018, liso("cabo_c", (0.62, 0.54, 0.40), 0.5), 0.006, pai=g); return g


def facao(x, y, z, pai=None, compr=0.36):
    """Faca de açougue, das grandes, cravada pela ponta: a folha larga e clara para fora, o cabo preto na outra ponta. Apontada como `faca`: o cabo para −Y do pai."""
    g = vazio(x, y, z, 0, "faca_c", pai); aco = liso("aco_a", (0.80, 0.80, 0.79), 0.42, 0.10); L = compr * 0.62; h = 0.034; e = 0.0025; cb = liso("cabo_a", (0.030, 0.022, 0.017), 0.5)
    pf = [(0.03, -0.010), (0.03, 0.004), (-L * 0.45, h * 0.62), (-L, h), (-L, -h * 0.86), (-L * 0.62, -h), (-L * 0.25, -h * 0.72)]                    # (comprimento, altura) da folha: a ponta fina entra na madeira
    n = len(pf); v = [(-e, a, b) for a, b in pf] + [(e, a, b) for a, b in pf]; malha("lam", v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(k, k + n, (k + 1) % n + n, (k + 1) % n) for k in range(n)], aco, False, g)
    caixa(0.026, 0.020, 0.044, 0, -L - 0.008, -0.020, liso("virola_a", (0.50, 0.48, 0.44), 0.35, 0.5), 0.003, pai=g); caixa(0.028, compr * 0.38, 0.040, 0, -L - 0.018 - compr * 0.19, -0.018, cb, 0.009, pai=g); return g


def fosca(g, cor, ponta=(0.70, 0.64, 0.52), corte=(0.27, 0.33)):
    """Tira o metal de um busto escaneado: pelo fosco, e os chifres (o que passa de `corte` para os lados) cor de osso."""
    for o in filhos(g):
        if o.type != "MESH": continue
        o.data = o.data.copy()
        for i, m in enumerate(o.data.materials):
            if m is None: continue
            m2 = m.copy(); nt = m2.node_tree; N, L = nt.nodes, nt.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
            for k in ("Base Color", "Metallic", "Roughness"): [L.remove(l) for l in list(b.inputs[k].links)]
            b.inputs["Metallic"].default_value = 0.0; b.inputs["Roughness"].default_value = 0.92; b.inputs["Specular IOR Level"].default_value = 0.12; c = N.new("ShaderNodeTexCoord"); s = N.new("ShaderNodeSeparateXYZ"); L.new(c.outputs["Generated"], s.inputs[0])
            d = N.new("ShaderNodeMath"); d.operation = "SUBTRACT"; L.new(s.outputs["X"], d.inputs[0]); d.inputs[1].default_value = 0.5; ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L.new(d.outputs[0], ab.inputs[0]); r = N.new("ShaderNodeMapRange"); L.new(ab.outputs[0], r.inputs["Value"]); r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = corte
            mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (70, 70, 16); L.new(c.outputs["Generated"], mp.inputs["Vector"]); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.0; no.inputs["Detail"].default_value = 3; L.new(mp.outputs[0], no.inputs["Vector"]); pelo = rampa(nt, no.outputs["Fac"], 0.35, 0.65, tuple(0.55 * q for q in cor), tuple(1.25 * q for q in cor))
            L.new(mistura(nt, pelo, ponta, r.outputs[0], "MIX"), b.inputs["Base Color"]); o.data.materials[i] = m2


def rato(x, y, rz, z=0.0, esc=1.9, tom=0.55): g = modelo("street_rat", x, y, z, rz, esc=esc); tingir(g, tom); return g


def mao_do_chao(x, y, rz, z=0.0, pai=None): return figura("mao", x, y, z, rz, 0, pai)


def retrato(nome, x, y, z, larg, alt, rz, torto=0.0, mold="escura"):
    """Quadro com um retrato da família (build/tex/<nome>.png)."""
    return quadro(x, y, z, larg, alt, rz, None, mold, torto=torto, mat_img=foto_mat("tx_" + nome, os.path.join(TEX, nome + ".png"), None, "UV", "FLAT", 1.45, 0.35))


def esvazia(m, g, nome):
    """A pessoa saiu do retrato."""
    mt = foto_mat("tx_" + nome + "_v", os.path.join(TEX, nome + "_v.png"), None, "UV", "FLAT", 2.1, 0.35); [m.material(o, mt) for o in filhos(g) if o.name.startswith("imagem")]


def empurra(fig, x, lado, y0, y1, z0, z1, mat, maximo=0.13, nx=120, nz=150, tira=0.992, luz=None, forca=0.5):
    """Papel de parede esticado por cima de alguém que empurra a parede por dentro. fig = figura encostada na parede x (lado +1: o cômodo está em −X; −1: em +X)."""
    from mathutils.bvhtree import BVHTree
    import numpy as np
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V, F = [], []
    for o in filhos(fig):
        if o.type != "MESH" or o.hide_render: continue
        e = o.evaluated_get(dg); me = e.to_mesh(); mw = e.matrix_world; n = len(V); V += [mw @ q.co for q in me.vertices]; F += [tuple(i + n for i in p.vertices) for p in me.polygons]; e.to_mesh_clear()
    t = BVHTree.FromPolygons(V, F); H_ = np.zeros((nz + 1, nx + 1), np.float32)
    for j in range(nz + 1):
        for i in range(nx + 1):
            h = t.ray_cast(Vector((x - lado * 0.6, y0 + (y1 - y0) * i / nx, z0 + (z1 - z0) * j / nz)), Vector((lado, 0, 0)), 1.2)
            H_[j, i] = lado * (x - h[0].x) if h[0] is not None else -9.0
    H_ = np.maximum(0.0, H_ - (float(H_.max()) - maximo)); b = H_.copy()               # só o que está a menos de `maximo` da frente dele aparece; pano esticado: cada ponto não pode cair mais que um tanto do vizinho
    for _ in range(40): v = (np.roll(b, 1, 0) + np.roll(b, -1, 0) + np.roll(b, 1, 1) + np.roll(b, -1, 1)) / 4; b = np.maximum(H_, v * tira); b[0] = b[-1] = 0; b[:, 0] = b[:, -1] = 0
    for _ in range(2): b[1:-1, 1:-1] = 0.5 * b[1:-1, 1:-1] + 0.125 * (b[:-2, 1:-1] + b[2:, 1:-1] + b[1:-1, :-2] + b[1:-1, 2:])
    bo = np.minimum(1, np.minimum(np.minimum(np.arange(nx + 1), nx - np.arange(nx + 1))[None] / 10, np.minimum(np.arange(nz + 1), nz - np.arange(nz + 1))[:, None] / 10)); b = b * bo; o = grade("empurrado", nx, nz, lambda u, v: (x - lado * (0.0015 + float(b[round(v * nz), round(u * nx)])), y0 + (y1 - y0) * u, z0 + (z1 - z0) * v), mat, None, 0.0)
    if luz is None: return o
    # a lâmpada do cômodo pega o relevo pelas costas: a claridade dele é calculada aqui (vem de `luz`), só onde o papel saiu do lugar, para não abrir um quadrado claro na parede
    gz, gy = np.gradient(b, (z1 - z0) / nz, (y1 - y0) / nx); n = np.stack([np.full_like(b, -lado), -gy, -gz], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); l = np.array(luz, np.float32); l /= np.linalg.norm(l)
    larga = b.copy()
    for _ in range(60): larga[1:-1, 1:-1] = (larga[:-2, 1:-1] + larga[2:, 1:-1] + larga[1:-1, :-2] + larga[1:-1, 2:]) / 4
    cova = np.clip((larga - b) / 0.010, 0, 1); q = np.clip(b / 0.022, 0, 1); q = q * q * (3 - 2 * q); e = (q * np.clip(n @ l, 0, 1) ** 1.4 * (1 - 0.85 * cova)).ravel(); at = o.data.color_attributes.new("luz", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", np.stack([e, 1 - 0.7 * (cova * q).ravel(), e, np.ones_like(e)], -1).astype(np.float32).ravel())
    m2 = mat.copy(); m2.name = "papel_esticado"; nt = m2.node_tree; b_ = nt.nodes["Principled BSDF"]; v = nt.nodes.new("ShaderNodeAttribute"); v.attribute_name = "luz"; s = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(v.outputs["Color"], s.inputs[0])
    cor = b_.inputs["Base Color"].links[0].from_socket; c = mistura(nt, cor, s.outputs[1], 1.0); nt.links.new(c, b_.inputs["Base Color"]); nt.links.new(mistura(nt, cor, s.outputs[0], 1.0), b_.inputs["Emission Color"]); b_.inputs["Emission Strength"].default_value = forca
    o.data.materials.clear(); o.data.materials.append(m2); o.lightgroup = "lamp"; return o


def velas_fila(m, pontos, luzes, h=0.11, energia=14, r=0.018):
    """Muitas velas acesas: a chama de cada uma aparece, mas quem ilumina são poucas luzes largas (luzes = [(x, y)]), senão a imagem vira chuvisco."""
    for i, (x, y) in enumerate(pontos): m.novo(vela(x, y, h * (0.75 + 0.12 * (i * 7 % 5)), r, 0.0, True, energia=0, semente=i))
    for x, y in luzes: l = ponto(x, y, 0.42, energia, "out", 0.16, (1.0, 0.68, 0.36)); l.visible_glossy = False; l.visible_camera = False; m.novo(l)


def alguem_no_lencol(x, y, rz=0, alt=1.18, mat=None):
    """Alguém de pé embaixo de um lençol (a figura "lencol": o pano caiu por cima de um corpo). alt escolhe quem: adulto, adulto de braço erguido ou pequeno. Frente em −Y."""
    from elenco import figura
    v, h = (0, 1.74) if alt > 1.66 else ((1, 1.60) if alt > 1.36 else (2, 1.18)); f = figura("lencol", x, y, 0.0, rz, v); f.scale = (alt / h,) * 3
    if mat: veste_cor(f, "lencol_p", mat)
    return f


def tela_acesa(img, forca=2.2, ganho=1.0):
    """Material de tela ligada: a imagem emite luz."""
    nome = "tela_" + img
    if nome in base._mats: return base._mats[nome]
    m, nt, N, L, b = base.novo_mat(nome); t = N.new("ShaderNodeTexImage"); t.image = base.imagem(os.path.join(TEX, img)); v = base.coord(nt, "UV", (1, 1, 1)); L.new(v, t.inputs["Vector"]); b.inputs["Base Color"].default_value = (0, 0, 0, 1); L.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = forca; base._mats[nome] = m; return m


def liga_tv(m, T, img, energia=16, forca=2.2):
    """A televisão acende sozinha: a imagem na tela e a luz dela na sala."""
    o = T["tela"]; a = o.lightgroup; m._g(lambda: setattr(o, "lightgroup", a)); m.material(o, tela_acesa(img, forca)); o.lightgroup = "out"; g = T["g"]; r = g.rotation_euler[2]; d = Vector((math.sin(r), -math.cos(r), 0)); p = g.location + d * 0.42 + Vector((0, 0, T["z"]))
    l = area(p.x, p.y, p.z, energia, (d.x, d.y, -0.18), 0.36, "out", (0.80, 0.88, 1.0)); l.visible_camera = False; l.visible_glossy = False; m.novo(l)


def cortina_com_gente(x0, x1, y, z0, z1, cx, mat, alt=1.72, fundo=0.22):
    """A cortina fechada com alguém parado atrás dela: a testa, os ombros e o peito empurram o pano para −Y."""
    def corpo(px, z):
        t = z / alt
        if t > 1.03: return 0.0
        hw = 0.085 if t > 0.86 else (0.085 + (0.235 - 0.085) * min(1, (0.86 - t) / 0.055)) if t > 0.78 else 0.225 - 0.02 * math.sin((0.78 - t) * 4); f = (0.86 if t > 0.86 else 0.92); b = 1 / (1 + (abs(px - cx) / hw) ** 5); topo_ = min(1.0, max(0.0, (1.03 - t) / 0.05)); return f * b * topo_

    def f(u, v):
        px = x0 + (x1 - x0) * u; z = z1 - (z1 - z0) * v; c = corpo(px, z); lado = sum(corpo(px + k * 0.05, z) for k in (-2, -1, 1, 2)) / 4; c = 0.55 * c + 0.45 * lado; pr = 0.038 * math.sin(u * (x1 - x0) * 46 + 0.6 * math.sin(z * 3)) * (1 - 0.85 * c); cai = 0.10 * max(0.0, 1 - z / 1.0) * (1 if abs(px - cx) < 0.25 else 0); return (px, y + pr - fundo * c, z)
    return grade("cortina_gente", 150, 110, f, mat, None, 0.006)


def pegadas(m, pontos, z=0.004, larg=0.115, cor="pegada.png", rugos=0.3):
    """Rastro de pés descalços: pontos = o caminho, em linhas retas; um pé a cada 34 cm, esquerdo e direito alternados. cor = uma imagem, ou várias, da mais carregada à mais gasta: vão se trocando ao longo do caminho."""
    cores = (cor,) if isinstance(cor, str) else cor; total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pontos, pontos[1:])); feito = 0.0; pe = 1; acc = 0.0
    for (ax, ay), (bx, by) in zip(pontos, pontos[1:]):
        L_ = math.hypot(bx - ax, by - ay); dx, dy = (bx - ax) / L_, (by - ay) / L_; t = -acc if acc < 0 else (0.34 - acc) % 0.34
        while t < L_:
            x, y = ax + dx * t - dy * 0.085 * pe, ay + dy * t + dx * 0.085 * pe; o = marca(m, cores[min(len(cores) - 1, int((feito + t) / total * len(cores)))], x, y, z + 0.0004 * (pe > 0), larg, larg * 2.13, 0, math.degrees(math.atan2(dy, dx)) - 90 - 7 * pe, rugos); o.scale.x = pe; pe = -pe; t += 0.34
        acc = (L_ - t + 0.34) % 0.34; feito += L_


def mala(x, y, rz, alt=0.42, pai=None, tom=0.8): return modelo("vintage_suitcase", x, y, 0, rz, alt=alt, pai=pai, tom=tom)


def pes_descalcos(x, y, z, rz):
    """Pés e canelas de alguém deitado de costas: a sola em (x, y), o corpo para o lado de +Y girado por rz."""
    g = vazio(x, y, z, rz, "pes_g"); f = figura("pes", 0, 0, 0, 0, 0, g); f.rotation_euler[0] = rad(-90); return g


def pano_fino(nome, cor, passa=0.55, frente=1.0):
    """Pano contra a luz: deixa passar a claridade de trás, e a sombra de quem está entre ele e a janela."""
    if nome in base._mats: return base._mats[nome]
    m, nt, N, L, b = base.novo_mat(nome); b.inputs["Base Color"].default_value = (*[c * frente for c in cor], 1); b.inputs["Roughness"].default_value = 1.0; b.inputs["Specular IOR Level"].default_value = 0.0; t = N.new("ShaderNodeBsdfTranslucent"); t.inputs["Color"].default_value = (*[min(1, c * 1.25) for c in cor], 1); mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = passa; L.new(b.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2]); s = [n for n in N if n.type == "OUTPUT_MATERIAL"][0]; L.new(mx.outputs[0], s.inputs["Surface"]); base._mats[nome] = m; return m


def pano_escrito(nome, cor, img, passa=0.42, larg=1.0):
    """O mesmo pano fino, com letras de build/tex pintadas nele (a imagem inteira cabe no pano)."""
    if nome in base._mats: return base._mats[nome]
    m, nt, N, L, b = base.novo_mat(nome); uv = N.new("ShaderNodeUVMap"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / larg, -1, 1); mp.inputs["Location"].default_value = (0.5 - 0.5 / larg, 1, 0); L.new(uv.outputs[0], mp.inputs["Vector"]); t = N.new("ShaderNodeTexImage"); t.image = imagem(os.path.join(TEX, img)); t.extension = "CLIP"; L.new(mp.outputs[0], t.inputs["Vector"])
    mx = N.new("ShaderNodeMixRGB"); mx.inputs[1].default_value = (*cor, 1); mx.inputs[2].default_value = (0.016, 0.003, 0.002, 1); L.new(t.outputs["Alpha"], mx.inputs[0]); L.new(mx.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 1.0; b.inputs["Specular IOR Level"].default_value = 0.0
    tr = N.new("ShaderNodeBsdfTranslucent"); L.new(mx.outputs[0], tr.inputs["Color"]); ms = N.new("ShaderNodeMixShader"); ms.inputs[0].default_value = passa; L.new(b.outputs[0], ms.inputs[1]); L.new(tr.outputs[0], ms.inputs[2]); s = [n for n in N if n.type == "OUTPUT_MATERIAL"][0]; L.new(ms.outputs[0], s.inputs["Surface"]); base._mats[nome] = m; return m


# ── quarto da Vó ────────────────────────────────────────────────────
def _corpo(pai, passos, mat, lados=20, nome="corpo"):
    """Casca lisa ao longo de um caminho no plano XZ. passos = [(x, z, meia espessura no plano, meia espessura em Y)]."""
    P_ = [Vector((x, 0, z)) for x, z, _, _ in passos]; v, f, n = [], [], len(passos)
    for i, (_, _, a, b) in enumerate(passos):
        t = (P_[min(i + 1, n - 1)] - P_[max(i - 1, 0)]).normalized(); lado = Vector((-t.z, 0, t.x))
        for k in range(lados): q = 2 * math.pi * k / lados; v.append(tuple(P_[i] + lado * (a * math.cos(q)) + Vector((0, b * math.sin(q), 0))))
    f = [(i * lados + k, i * lados + (k + 1) % lados, (i + 1) * lados + (k + 1) % lados, (i + 1) * lados + k) for i in range(n - 1) for k in range(lados)]; f += [tuple(range(lados))[::-1], tuple((n - 1) * lados + k for k in range(lados))]
    o = malha(nome, v, f, mat, True, pai); es = o.modifiers.new("s", "SUBSURF"); es.levels = es.render_levels = 1; return o


def maquina_costura(x, y, rz=0):
    """Máquina de costura de pedal: mesa de madeira com gavetinhas, pés de ferro em X, roda, pedal e a máquina preta com um pano por fazer."""
    g = vazio(x, y, 0, rz, "costura"); m, mx, fe = M("escura"), M("escura_x"), liso("ferro_c", (0.030, 0.030, 0.032), 0.40, 0.55, brilho=0.6); W, D, Z = 0.84, 0.42, 0.765
    caixa(W, D, 0.028, 0, 0, Z - 0.028, mx, 0.007, pai=g); caixa(W - 0.36, D - 0.10, 0.05, 0, 0, Z - 0.078, mx, 0.003, pai=g)
    for s in (-1, 1):
        caixa(0.17, D - 0.05, 0.125, s * (W / 2 - 0.095), 0, Z - 0.153, m, 0.004, pai=g); caixa(0.145, 0.010, 0.095, s * (W / 2 - 0.095), -(D / 2 - 0.022), Z - 0.138, mx, 0.004, pai=g); bola(0.011, s * (W / 2 - 0.095), -(D / 2 - 0.010), Z - 0.090, M("latao"), pai=g, seg=12)
        px = s * 0.315
        for k in (-1, 1): tubo([(px, k * 0.175, 0.012), (px, k * 0.150, 0.13), (px, -k * 0.030, 0.33), (px, -k * 0.135, 0.50), (px, -k * 0.150, Z - 0.152)], 0.0115, fe, g, res=8)
        tubo([(px, 0.052 * math.cos(q), 0.300 + 0.052 * math.sin(q)) for q in [2 * math.pi * i / 10 for i in range(10)]], 0.008, fe, g, ciclico=True, res=4); vara((px, -0.185, 0.012), (px, 0.185, 0.012), 0.012, fe, g)
    vara((-0.315, 0.0, 0.248), (0.315, 0.0, 0.248), 0.008, fe, g); vara((-0.315, 0.13, 0.49), (0.315, 0.13, 0.49), 0.008, fe, g)
    pd = vazio(0, -0.02, 0.075, 0, "pedal", g); pd.rotation_euler[0] = rad(9); [vara((-0.15, -0.10 + 0.04 * k, 0), (0.15, -0.10 + 0.04 * k, 0), 0.0075, fe, pd) for k in range(6)]; [vara((q, -0.105, 0), (q, 0.105, 0), 0.0085, fe, pd) for q in (-0.15, -0.05, 0.05, 0.15)]
    ry, rz_ = 0.02, 0.33; R = 0.150; tubo([(0.245, ry + R * math.cos(q), rz_ + R * math.sin(q)) for q in [2 * math.pi * i / 20 for i in range(20)]], 0.010, fe, g, ciclico=True, res=4); cil(0.020, 0.030, 0.245, ry, rz_, fe, "X", 14, pai=g)
    for k in range(5): q = 2 * math.pi * k / 5 + 0.3; vara((0.245, ry, rz_), (0.245, ry + R * math.cos(q), rz_ + R * math.sin(q)), 0.0062, fe, g)
    vara((0.232, ry + 0.05, rz_ - 0.03), (0.150, 0.04, 0.092), 0.0055, fe, g)
    # a máquina
    e = 1.12; k = vazio(0.02, 0.045, Z, 0, "maq", g); k.scale = (e, e, e); pt = liso("esmalte_p", (0.010, 0.010, 0.011), 0.18, brilho=0.9); ou = liso("ouro_c", (0.60, 0.44, 0.16), 0.35, 0.6, brilho=0.6); cr = aluminio()
    caixa(0.37, 0.165, 0.022, 0, 0, 0, pt, 0.008, pai=k); caixa(0.345, 0.002, 0.003, 0, -0.083, 0.010, ou, 0, pai=k)
    _corpo(k, [(0.128, 0.018, 0.052, 0.046), (0.128, 0.045, 0.043, 0.038), (0.127, 0.095, 0.036, 0.033), (0.124, 0.150, 0.037, 0.033), (0.108, 0.196, 0.040, 0.033), (0.072, 0.222, 0.036, 0.031), (0.030, 0.226, 0.030, 0.028), (-0.020, 0.224, 0.027, 0.026), (-0.070, 0.222, 0.027, 0.026),
               (-0.112, 0.217, 0.030, 0.027), (-0.140, 0.195, 0.031, 0.028), (-0.150, 0.160, 0.027, 0.027), (-0.152, 0.120, 0.024, 0.025), (-0.152, 0.092, 0.018, 0.020)], pt)
    cil(0.0050, 0.075, -0.152, 0, 0.058, cr, pai=k, lados=8); caixa(0.016, 0.026, 0.006, -0.152, -0.006, 0.026, cr, 0.001, pai=k); cil(0.021, 0.004, -0.152, -0.0275, 0.150, cr, "Y", 18, pai=k); cil(0.012, 0.016, -0.080, -0.030, 0.222, cr, "Y", 14, pai=k)
    cil(0.062, 0.017, 0.190, 0, 0.190, pt, "X", 30, pai=k); cil(0.063, 0.006, 0.190, 0, 0.190, cr, "X", 30, pai=k); cil(0.026, 0.026, 0.192, 0, 0.190, cr, "X", 18, pai=k); vara((0.196, 0.0, 0.243), (0.225, 0.0, 0.243), 0.006, cr, k)
    tubo([(0.092, -0.0300, 0.2235), (0.03, -0.0285, 0.2300), (-0.04, -0.0270, 0.2265), (-0.105, -0.0280, 0.2210)], 0.0020, ou, k); tubo([(0.092, -0.0330, 0.2050), (0.03, -0.0280, 0.2140), (-0.04, -0.0265, 0.2120), (-0.105, -0.0285, 0.2080)], 0.0016, ou, k)
    cil(0.0025, 0.055, 0.058, 0, 0.275, cr, pai=k, lados=6); torno([(0.017, 0), (0.017, 0.004), (0.013, 0.006), (0.014, 0.034), (0.017, 0.036), (0.017, 0.040), (0.001, 0.040)], 0.058, 0, 0.254, pano("linha_b", (0.80, 0.78, 0.72), 0.6, 60, 0.0), 14, k)
    tubo([(0.045, -0.012, 0.275), (-0.06, -0.024, 0.262), (-0.140, -0.028, 0.205), (-0.153, -0.012, 0.075)], 0.0011, M("lencol"), k)

    def fita(u, v):                                                                         # o pano: passa por baixo da agulha e cai na frente da mesa
        s = v * 0.62; y0 = 0.13 - s; b = -D / 2 - 0.007; xx = -0.150 + (u - 0.5) * 0.27 + 0.012 * math.sin(v * 5); sob = 0.0262 if -0.050 < y0 < 0.130 and xx > -0.200 else 0.0262 * max(0.0, 1 - max(-0.050 - y0, -0.200 - xx, 0) / 0.045)
        if y0 >= b: return (xx, y0, Z + 0.0035 + sob + 0.0030 * math.sin(u * 17 + v * 6) ** 2)
        d = b - y0; return (xx + 0.018 * math.sin(d * 9), b - 0.010 * math.sin(u * 15) ** 2 - 0.004, Z + 0.002 - d)
    grade("pano_c", 40, 64, fita, pano("algodao_c", (0.74, 0.70, 0.62), 0.6, 60, 0.05), g, 0.0025); return g


def banquinho(x, y, rz=0, alt=0.43): return modelo("wooden_stool_01", x, y, 0, rz, alt=alt, tom=0.42)


def cadeira_roupa(x, y, rz=0):
    """Cadeira de quarto com a roupa do dia dobrada no assento e o xale no encosto."""
    g = vazio(x, y, 0, rz, "cad_vo"); modelo("painted_wooden_chair_02", 0, 0, 0, 0, alt=0.98, pai=g, tom=0.55); bpy.context.view_layer.update(); z = topo(*(g.matrix_world @ Vector((0, -0.05, 0))).xy, 0.80)
    for k, (w, d, h, c, a) in enumerate(((0.33, 0.29, 0.032, (0.62, 0.58, 0.50), 3), (0.31, 0.27, 0.030, (0.16, 0.17, 0.22), -4), (0.29, 0.25, 0.026, (0.70, 0.67, 0.60), 2))): caixa(w, d, h, 0.0, -0.045, z + 0.001 + sum((0.033, 0.031, 0.027)[:k]), pano("roupa_d%d" % k, c, 0.7, 60, 0.15), 0.011, rz=a, pai=g)
    return g


def moringa(x, y, z, pai=None, e=1.0):
    """Moringa de barro com o copo emborcado em cima."""
    g = vazio(x, y, z, 0, "moringa", pai); g.scale = (e, e, e); b = M("barro"); torno([(0.045, 0), (0.052, 0.006), (0.078, 0.050), (0.086, 0.090), (0.076, 0.130), (0.046, 0.160), (0.029, 0.178), (0.028, 0.205), (0.035, 0.214), (0.030, 0.216), (0.001, 0.206)], 0, 0, 0, b, 30, g)
    torno([(0.041, 0), (0.043, 0.003), (0.036, 0.066), (0.030, 0.070), (0.001, 0.071)], 0, 0, 0.186, liso("barro_c", (0.42, 0.22, 0.12), 0.85), 24, g); return g


def criado_vo(x, y, rz=0):
    """Criado-mudo dela: toalhinha de crochê, moringa, xícara e a Bíblia."""
    g = vazio(x, y, 0, rz, "criado_vo"); modelo("ClassicNightstand_01", 0, 0, 0, 0, alt=0.60, pai=g, tom=0.62); bpy.context.view_layer.update(); z = topo(*(g.matrix_world @ Vector((0, 0, 0))).xy, 1.2)
    n = 72; v = [(0, 0, 0.0025)] + [((0.185 + 0.010 * abs(math.sin(9 * math.pi * k / n * 2))) * math.cos(2 * math.pi * k / n), (0.135 + 0.010 * abs(math.sin(9 * math.pi * k / n * 2))) * math.sin(2 * math.pi * k / n), 0.002) for k in range(n)]
    t = malha("toalhinha_c", v, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], pano("croche_c", (0.80, 0.78, 0.71), 0.9, 60, 0.05), True, g); t.location.z = z
    moringa(0.110, -0.055, z + 0.003, g, 0.95); xicara(-0.075, -0.085, z + 0.003, 40, g).scale = (1.15,) * 3
    b = vazio(-0.040, 0.050, z + 0.003, -118, "biblia", g); caixa(0.125, 0.175, 0.030, 0, 0, 0, liso("biblia_c", (0.018, 0.014, 0.013), 0.5, brilho=0.4), 0.004, pai=b); caixa(0.112, 0.165, 0.022, 0.004, -0.002, 0.004, M("papel"), 0.001, pai=b); ou = liso("ouro_c", (0.60, 0.44, 0.16), 0.35, 0.6, brilho=0.6)
    caixa(0.010, 0.080, 0.001, 0, 0.010, 0.030, ou, 0, pai=b); caixa(0.046, 0.010, 0.001, 0, 0.026, 0.0302, ou, 0, pai=b)
    return g
