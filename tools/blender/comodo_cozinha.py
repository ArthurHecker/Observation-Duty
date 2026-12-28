"""CAM 3 · Cozinha. Medidas da maquete aprovada: 4,6 × 3,8 × 3,0 m."""
from medo import *

L, P, H = 4.6, 3.8, 3.0
CAM = dict(pos=(4.4, 0.2, 2.85), alvo=(1.3, 2.9), lente=16, inclina=37, ir=55)
PIVO = 0.29
LOCAL = dict(amb=1.45, k=0.22, suave=1.10)
MX, MY, MZ = 2.3, 1.8, 0.77


def geladeira(x, y, rz):
    """Geladeira dos anos 50, porta única. A porta gira no pivô; lá dentro, prateleiras e uma lâmpada."""
    g = vazio(x, y, 0, rz, "geladeira"); es = liso("esmalte", (0.62, 0.61, 0.57), 0.28, brilho=0.5); dentro = liso("esmalte_d", (0.60, 0.61, 0.60), 0.4); w, d, h = 0.72, 0.62, 1.58
    c = caixa(w, d, h, 0, 0.03, 0.06, es, 0.085, pai=g); c.modifiers[0].segments = 6
    oco = caixa(w - 0.12, d - 0.06, h - 0.20, 0, -0.06, 0.15, es, 0.02, pai=g); oco.hide_render = True; oco.display_type = "WIRE"; b = c.modifiers.new("oco", "BOOLEAN"); b.object = oco; b.operation = "DIFFERENCE"; b.solver = "FAST"
    caixa(w - 0.125, 0.01, h - 0.21, 0, 0.21, 0.155, dentro, 0, pai=g)
    for s in (-1, 1): caixa(0.008, d - 0.10, h - 0.21, s * (w / 2 - 0.066), -0.03, 0.155, dentro, 0, pai=g)
    pr = [caixa(w - 0.14, 0.42, 0.012, 0, -0.03, z, liso("grade_g", (0.45, 0.45, 0.45), 0.4, 0.3), 0, pai=g) for z in (0.45, 0.78, 1.10)]; caixa(w - 0.16, 0.40, 0.16, 0, -0.02, 1.33, dentro, 0.02, pai=g)
    for s in (-1, 1): caixa(0.08, 0.4, 0.07, s * 0.26, 0, 0, M("breu"), 0, pai=g)
    piv = vazio(w / 2 - 0.01, -d / 2 + 0.035, 0, 0, "porta_g", g); p = caixa(w, 0.075, h, -w / 2 + 0.01, -0.035, 0.06, es, 0.036, pai=piv); p.modifiers[0].segments = 5
    caixa(w - 0.14, 0.02, h - 0.2, -w / 2 + 0.01, 0.006, 0.16, dentro, 0.02, pai=piv); [caixa(w - 0.2, 0.09, 0.05, -w / 2 + 0.01, 0.05, z, dentro, 0.01, pai=piv) for z in (0.4, 0.75, 1.1)]
    tubo([(-w + 0.09, -0.08, 0.92), (-w + 0.09, -0.12, 0.96), (-w + 0.09, -0.12, 1.14), (-w + 0.09, -0.08, 1.18)], 0.013, M("latao"), piv); caixa(0.16, 0.008, 0.035, -w / 2, -0.077, 1.42, M("latao"), 0.004, pai=piv)
    comida = vazio(nome="comida", pai=g); [cil(0.045, 0.2, xx, -0.02, z + 0.11, mt, pai=comida, lados=14) for xx, z, mt in ((-0.2, 0.78, M("louca")), (-0.05, 0.78, M("barro")), (0.17, 0.45, M("louca")))]; torno([(0.05, 0), (0.12, 0.05), (0.13, 0.07), (0.004, 0.05)], 0.06, -0.03, 1.112, M("louca"), 20, comida)
    return dict(g=g, porta=piv, comida=comida, prat=pr)


def filtro_barro(x, y):
    """Filtro São João: dois andares de barro, torneira e copo emborcado em cima, no banquinho."""
    ban = vazio(x, y, 0, 0, "banco"); m = M("escura"); [torno([(0.02, 0), (0.026, 0.3), (0.02, 0.62)], sx * 0.13, sy * 0.13, 0, m, 10, ban) for sx in (-1, 1) for sy in (-1, 1)]; caixa(0.36, 0.36, 0.03, 0, 0, 0.62, M("escura_x"), 0.006, pai=ban)
    g = vazio(x, y, 0.65, 0, "filtro"); b = liso("barro_f", (0.50, 0.27, 0.15), 0.85)
    torno([(0.12, 0), (0.135, 0.01), (0.145, 0.14), (0.14, 0.27), (0.146, 0.285), (0.146, 0.30), (0.138, 0.31), (0.142, 0.44), (0.137, 0.55), (0.145, 0.56), (0.145, 0.575), (0.10, 0.60), (0.03, 0.615), (0.03, 0.64), (0.0, 0.645)], 0, 0, 0, b, 30, g)
    cil(0.012, 0.06, 0.155, -0.04, 0.05, M("latao"), "X", 10, pai=g); caixa(0.012, 0.012, 0.05, 0.18, -0.04, 0.05, M("latao"), 0.003, pai=g); return ban, g


def fogao(x, y):
    """Fogão a lenha de alvenaria caiada: nicho da lenha embaixo, boca do fogo no meio, chapa de ferro com três bocas, forno com porta de ferro e a chaminé."""
    g = vazio(x, y, 0, 0, "fogao"); al = textura("alvenaria", "worn_plaster_wall", 1.6, (0.70, 0.67, 0.61), rel=1.0, sujeira=0.55, suj_esc=1.6); fe = M("ferro"); w = 1.26; br_ = M("breu")
    caixa(w, 0.66, 0.05, 0, 0, 0, al, 0.01, pai=g); [caixa(0.36, 0.66, 0.75, s * 0.45, 0, 0.05, al, 0.01, pai=g) for s in (-1, 1)]; caixa(0.55, 0.30, 0.75, 0, 0.18, 0.05, al, 0, pai=g); caixa(0.55, 0.66, 0.10, 0, 0, 0.70, al, 0, pai=g); caixa(0.55, 0.66, 0.05, 0, 0, 0.29, al, 0, pai=g)
    caixa(0.545, 0.004, 0.235, 0, 0.026, 0.05, br_, 0, pai=g); caixa(0.545, 0.004, 0.355, 0, 0.026, 0.34, br_, 0, pai=g); rl = random.Random(6); ca = madeira("tora", (0.20, 0.13, 0.08), (0.09, 0.055, 0.035), 1, 0.9); ce = liso("tora_c", (0.36, 0.26, 0.16), 0.9)
    for px, pz in ((-0.205, 0.090), (-0.120, 0.086), (-0.035, 0.092), (0.050, 0.087), (0.135, 0.090), (0.212, 0.088), (-0.160, 0.158), (-0.075, 0.160), (0.012, 0.162), (0.095, 0.158), (0.175, 0.160), (-0.03, 0.228), (0.06, 0.229)):                 # a lenha empilhada, com a ponta clara para fora
        r = rl.uniform(0.034, 0.040); yy = -0.155 - rl.uniform(0, 0.05); cil(r, 0.30, px, yy, pz, ca, "Y", 9, pai=g); cil(r * 0.93, 0.004, px, yy - 0.151, pz, ce, "Y", 9, pai=g)
    caixa(w + 0.05, 0.71, 0.035, 0, 0, 0.80, fe, 0.006, pai=g); [(torno([(0.118, 0), (0.120, 0.004), (0.100, 0.004), (0.098, 0.001), (0.094, 0.001), (0.092, 0.006), (0.03, 0.009), (0.0, 0.009)], xx, -0.03, 0.835, liso("boca_f", (0.13, 0.13, 0.13), 0.35, 0.4), 28, g)) for xx in (-0.38, -0.05, 0.28)]
    caixa(0.26, 0.018, 0.30, 0.45, -0.336, 0.36, fe, 0.008, pai=g); caixa(0.20, 0.010, 0.24, 0.45, -0.346, 0.39, liso("ferro_c", (0.10, 0.10, 0.10), 0.4, 0.4), 0.012, pai=g); vara((0.36, -0.375, 0.60), (0.54, -0.375, 0.60), 0.008, M("latao"), g); [vara((q, -0.340, 0.60), (q, -0.375, 0.60), 0.006, M("latao"), g) for q in (0.37, 0.53)]
    vara((-0.60, -0.395, 0.775), (0.60, -0.395, 0.775), 0.008, M("latao"), g); [vara((q, -0.35, 0.81), (q, -0.395, 0.775), 0.006, M("latao"), g) for q in (-0.58, 0, 0.58)]
    cil(0.075, 2.155, 0.46, 0.2, 1.9175, fe, pai=g, lados=18); [torno([(0.076, 0), (0.088, 0.01), (0.088, 0.03), (0.076, 0.04)], 0.46, 0.2, z, fe, 18, g) for z in (1.35, 2.05)]; torno([(0.12, 0), (0.115, 0.012), (0.078, 0.03)], 0.46, 0.2, 0.835, fe, 20, g)
    p = vazio(-0.38, -0.03, 0.8445, 0, "panela", g); torno([(0.10, 0), (0.125, 0.03), (0.13, 0.13), (0.137, 0.14), (0.125, 0.14), (0.11, 0.03), (0.003, 0.02)], 0, 0, 0, M("breu"), 24, p); torno([(0.134, 0.138), (0.134, 0.146), (0.06, 0.168), (0.012, 0.172), (0.012, 0.185), (0.020, 0.195), (0.001, 0.200)], 0, 0, 0, aluminio(), 26, p); [tubo([(s * 0.128, -0.03, 0.10), (s * 0.165, -0.02, 0.105), (s * 0.165, 0.02, 0.105), (s * 0.128, 0.03, 0.10)], 0.006, fe, p, res=3) for s in (-1, 1)]
    lenha = vazio(0, -0.1, 0.342, 0, "brasa", g); rnd = random.Random(3); br = luz_mat("brasa", 6.5, (1.0, 0.45, 0.14)); [bola(rnd.uniform(0.025, 0.05), rnd.uniform(-0.2, 0.2), rnd.uniform(-0.14, 0.05), 0.02 + rnd.uniform(0, 0.03), br if k % 3 else M("breu"), sz=0.7, pai=lenha, seg=8) for k in range(34)]
    for k in range(7): xx = -0.15 + 0.05 * k; grade("fogo", 6, 10, lambda u, v, xx=xx, k=k: (xx + (u - 0.5) * 0.09 * (1 - v) + 0.02 * math.sin(v * 5 + k), -0.05 + 0.02 * math.sin(k * 2.0), 0.03 + v * (0.16 + 0.06 * math.sin(k * 1.7))), luz_mat("chama_f", 14, (1.0, 0.6, 0.25)), lenha)
    grupo_luz(lenha, "out"); esconde(lenha); return dict(g=g, brasa=lenha, panela=p)


CUBA = (0.28, -0.02, 0.44, 0.34)                                                       # centro e medidas da cuba, no móvel da pia


def pia(x, y):
    """Armário da pia, esmaltado: três gavetas à esquerda, porta à direita, bancada de ardósia com a cuba funda de louça e a bica."""
    g = vazio(x, y, 0, 0, "pia"); m = madeira("pia_m", (0.46, 0.44, 0.39), (0.33, 0.31, 0.27), 0, 0.55); w, d = 1.22, 0.56; caixa(w - 0.06, d - 0.08, 0.07, 0, 0.02, 0, M("breu"), 0, pai=g)
    caixa(w, d - 0.03, 0.62, 0, 0.015, 0.06, m, 0.004, pai=g); [caixa(0.03, d - 0.03, 0.18, s * (w / 2 - 0.015), 0.015, 0.68, m, 0, pai=g) for s in (-1, 1)]; caixa(w, 0.03, 0.18, 0, -d / 2 + 0.045, 0.68, m, 0, pai=g); caixa(0.62, d - 0.06, 0.18, -0.29, 0.02, 0.68, m, 0, pai=g)
    ard = textura("ardosia", "worn_plaster_wall", 1.0, (0.36, 0.36, 0.37), rel=0.5, sujeira=0.4); cx, cy, cw, cd = CUBA; W, D, yc = w + 0.05, d + 0.04, -0.005; x0, x1, y0, y1 = cx - cw / 2, cx + cw / 2, cy - cd / 2, cy + cd / 2; z = 0.86
    [caixa(b - a, q - p, 0.04, (a + b) / 2, (p + q) / 2, z, ard, 0, pai=g) for a, b, p, q in ((-W / 2, x0, yc - D / 2, yc + D / 2), (x1, W / 2, yc - D / 2, yc + D / 2), (x0, x1, yc - D / 2, y0), (x0, x1, y1, yc + D / 2))]
    lo = liso("cuba", (0.66, 0.65, 0.62), 0.25, brilho=0.6); f = 0.150; zb = 0.900 - f                    # a cuba: borda arredondada, paredes e fundo com o ralo
    for a, b, p, q in ((x0 - 0.018, x0 + 0.014, y0 - 0.018, y1 + 0.018), (x1 - 0.014, x1 + 0.018, y0 - 0.018, y1 + 0.018), (x0, x1, y0 - 0.018, y0 + 0.014), (x0, x1, y1 - 0.014, y1 + 0.018)): caixa(b - a, q - p, 0.012, (a + b) / 2, (p + q) / 2, 0.898, lo, 0.005, pai=g)
    [caixa(b - a, q - p, f, (a + b) / 2, (p + q) / 2, zb, lo, 0, pai=g) for a, b, p, q in ((x0, x0 + 0.012, y0, y1), (x1 - 0.012, x1, y0, y1), (x0, x1, y0, y0 + 0.012), (x0, x1, y1 - 0.012, y1))]; caixa(cw, cd, 0.012, cx, cy, zb - 0.012, lo, 0, pai=g); torno([(0.030, 0), (0.030, 0.003), (0.020, 0.003), (0.001, 0.001)], cx, cy, zb, M("ferro"), 20, g)
    tubo([(cx, 0.186, 0.90), (cx, 0.186, 1.10), (cx, 0.155, 1.185), (cx, 0.07, 1.185), (cx, 0.04, 1.11)], 0.0145, M("latao"), g); torno([(0.030, 0), (0.028, 0.012), (0.018, 0.02)], cx, 0.186, 0.90, M("latao"), 18, g); vara((cx - 0.045, 0.186, 1.03), (cx + 0.045, 0.186, 1.03), 0.008, M("latao"), g)
    gav = []
    for k in range(3):
        z = 0.60 - 0.235 * k; q = vazio(-0.33, -d / 2 + 0.02, z, 0, "gaveta", g); caixa(0.50, 0.03, 0.215, 0, -0.018, 0, m, 0.01, pai=q); [caixa(0.012, 0.42, 0.15, s * 0.225, 0.21, 0.02, m, 0, pai=q) for s in (-1, 1)]; caixa(0.45, 0.42, 0.01, 0, 0.21, 0.02, M("breu"), 0, pai=q); caixa(0.45, 0.012, 0.15, 0, 0.42, 0.02, m, 0, pai=q); bola(0.02, 0, -0.045, 0.108, M("latao"), pai=q, seg=12); gav.append(q)
        for j in range(5): caixa(0.02, 0.24 - 0.02 * j, 0.008, -0.15 + 0.07 * j, 0.18, 0.05, liso("aco", (0.62, 0.62, 0.62), 0.3, 0.5), 0.002, rz=6 * (j - 2), pai=q)
    piv = vazio(0.27 + 0.30, -d / 2 + 0.002, 0.115, 0, "porta_pia", g); caixa(0.60, 0.028, 0.70, -0.30, 0, 0, m, 0.012, pai=piv); caixa(0.46, 0.012, 0.54, -0.30, -0.016, 0.08, m, 0.01, pai=piv); bola(0.018, -0.55, -0.032, 0.385, M("latao"), pai=piv, seg=12)
    fd = caixa(0.56, 0.004, 0.62, 0.27, -d / 2 + 0.026, 0.13, M("breu"), 0, pai=g); return dict(g=g, gav=gav, porta=piv)


def cadeira(x, y, rz, pai=None): g = vazio(x, y, 0, rz, "cad", pai); modelo("painted_wooden_chair_02", 0, 0, 0, 0, alt=0.98, pai=g, tom=0.42); return g


def toalha_mesa(x, y, w, d, h, queda=0.26):
    m = pano("toalha", (0.76, 0.75, 0.71), 0.35, 200, 0.22); g = vazio(x, y, h, 0, "toalha")

    def f(u, v):
        px, py = (u - 0.5) * (w + 2 * queda), (v - 0.5) * (d + 2 * queda); ex, ey = max(0, abs(px) - w / 2), max(0, abs(py) - d / 2); q = max(ex, ey) if min(ex, ey) == 0 else math.hypot(ex, ey) * 0.86; q = min(q, queda * 1.1)
        dob = 0.02 * math.sin((px if ey > 0 else py) * 21) * (q / queda) ** 1.2; k = 0.08
        return (math.copysign(min(abs(px), w / 2 + 0.006) + (ex > 0) * (dob + q * k), px), math.copysign(min(abs(py), d / 2 + 0.006) + (ey > 0) * (dob + q * k), py), 0.004 - q)
    grade("toalha_m", 90, 74, f, m, g, 0.004); return g


def bule(x, y, z, rz=0):
    g = vazio(x, y, z, rz, "bule"); m = liso("agata", (0.10, 0.11, 0.13), 0.25, brilho=0.6); torno([(0.082, 0), (0.088, 0.006), (0.084, 0.07), (0.062, 0.15), (0.055, 0.175), (0.06, 0.18), (0.05, 0.19), (0.015, 0.205), (0.017, 0.222), (0.0, 0.228)], 0, 0, 0, m, 30, g)
    tubo([(0.075, 0, 0.05), (0.12, 0, 0.08), (0.135, 0, 0.14), (0.165, 0, 0.17)], 0.013, m, g); tubo([(-0.06, 0, 0.165), (-0.13, 0, 0.17), (-0.135, 0, 0.08), (-0.078, 0, 0.04)], 0.008, m, g); return g


def monta():
    N = {}; al = textura("coz_parede", "worn_plaster_wall", 2.6, (0.80, 0.79, 0.74), rel=0.6, sujeira=0.5, suj_esc=0.8); piso = textura("piso_coz", "old_wooden_floor_02", 2.0, (0.66, 0.54, 0.42), giro=90, rel=1.2, sujeira=0.55, suj_esc=1.0)
    N["casca"] = casca(L, P, H, al, piso, buracos=[("N", 3.25, 4.15, 1.12, 2.22), ("W", 0.875, 1.725, 0, 2.62)])
    az = textura("azulejo", "long_white_tiles", 0.9, (0.80, 0.80, 0.77), rel=0.8, sujeira=0.4, suj_esc=1.2)                                  # barrado de azulejo até 1,45 m no fundo e na esquerda
    [caixa(b - a, 0.012, z1 - z0, (a + b) / 2, P - 0.006, z0, az, 0) for a, b, z0, z1 in ((0, 3.12, 0.17, 1.45), (3.12, 4.28, 0.17, 1.05), (4.28, L, 0.17, 1.45))]; [caixa(0.012, b - a, 1.28, 0.006, (a + b) / 2, 0.17, az, 0) for a, b in ((0, 0.77), (1.83, P))]
    N["porta"] = porta("W", 1.3, L, P, 0.85, 2.2, luz=0.10); N["janela"] = janela("N", 3.7, L, P, 0.9, 1.1, 1.12, 0.32, vidros=(2, 2), fora=(-0.20, -0.07, 1.72, 1.66), vista="fora_quintal.png"); ce = [o for o in filhos(N["janela"]) if o.name.startswith("vidraca")][0]; ce.location.y += 0.85; ce.scale = (2.2, 2.0, 1); N["luar"] = area(3.7, P + 0.6, 1.75, 26, (-0.35, -1, -0.55), 0.7, "out", (0.8, 0.86, 1.0), 1.0)
    N["gel"] = geladeira(0.42, 2.62, 90); N["ban"], N["filtro"] = filtro_barro(0.40, 2.04); N["fog"] = fogao(1.18, P - 0.35)
    N["guarda"] = modelo("painted_wooden_cabinet_02", 2.42, P - 0.300, 0, 0, alt=1.98, tom=0.55); N["pia"] = pia(3.72, P - 0.30)
    mt = modelo("WoodenTable_02", MX, MY, 0, 0, esc=None, larg=1.3, tom=0.5); esconde(mt); m = M("escura"); mm = vazio(MX, MY, 0, 0, "mesa"); [torno([(0.028, 0), (0.036, 0.03), (0.026, 0.1), (0.035, 0.5), (0.04, 0.7), (0.04, 0.74)], sx * 0.56, sy * 0.34, 0, m, 14, mm) for sx in (-1, 1) for sy in (-1, 1)]; caixa(1.3, 0.85, 0.03, 0, 0, 0.735, M("escura_x"), 0.004, pai=mm)
    N["toalha"] = toalha_mesa(MX, MY, 1.3, 0.85, MZ); N["bule"] = bule(MX - 0.06, MY + 0.06, MZ + 0.008, 30)
    N["cad"] = [cadeira(1.42, 1.82, 90), cadeira(3.18, 1.78, -92), cadeira(2.28, 1.10, 180), cadeira(2.34, 2.50, 0)]
    N["lampada"], N["luz"] = lampada(2.3, 1.8, H, 0.78, 52)
    N["pano_prato"] = grade("pano_p", 12, 16, lambda u, v: (3.50 + (u - 0.5) * 0.24, P - 0.648 - 0.012 * math.sin(u * 20) * v, 0.88 - 0.36 * v), M("lencol"), None, 0.004)
    # parede do fundo: prateleira com latas e panelas, réstia de alho; parede da porta: folhinha e relógio
    N["paneleiro"] = paneleiro(0.83, P - 0.013, 1.74, 1.02); N["alho"] = tranca_alho(2.975, P - 0.001, 1.98)
    N["calendario"] = vazio(0.013, 2.055, 1.80, 90, "calendario"); N["folhinha"] = plano(0.32, 0.457, 0, -0.004, 0, foto_mat("tx_folhinha.png", os.path.join(TEX, "folhinha.png"), None, "UV", "FLAT", 1.1, 0.9), 90, 0, N["calendario"], "folhinha"); caixa(0.32, 0.004, 0.457, 0, 0, -0.2285, M("papel"), 0, pai=N["calendario"])
    N["rel"] = relogio_parede(0.002, 2.62, 2.18, 90, 0.16); N["pinguim"] = pinguim(0.44, 2.52, 1.64, 78, 0.27)
    # louça no armário, escorredor, mesa do café, o que fica no chão
    zs = [z for z in niveis(2.42, P - 0.20, 1.90, 0.60, (N["paneleiro"],))]; N["louca"] = louca_guarda((2.13, 2.71), P - 0.215, zs[1:4]); N["jarra"] = modelo("jug_01", 2.26, P - 0.27, zs[4] + 0.001, 200, alt=0.21); N["moedor"] = moedor(2.56, P - 0.27, zs[4] + 0.001, 20)
    N["escorredor"] = escorredor(3.36, P - 0.28, 0.901, 4); N["fruteira"] = fruteira(MX - 0.43, MY + 0.16, MZ + 0.006, 20); N["pao"] = pao_tabua(MX - 0.36, MY - 0.24, MZ + 0.006, 14); N["xic"] = [xicara(MX + 0.40, MY + 0.20, MZ + 0.006, 40, cor=(0.045, 0.055, 0.11)), xicara(MX + 0.14, MY - 0.27, MZ + 0.006, 200, cor=(0.045, 0.055, 0.11))]
    N["vaso_j"] = modelo("planter_pot_clay", 3.34, P - 0.052, 1.1205, 0, alt=0.074, tom=0.9); N["planta_j"] = modelo("anthurium_botany_01", 3.335, P - 0.062, 0, 200, larg=0.15, so="_f"); N["planta_j"].parent = N["vaso_j"]; N["planta_j"].location = (0, -0.008, 0.060)
    N["tap_pia"] = tapete_trancado(3.72, 2.72, 0.44, 0.25); N["engradado"] = engradado(4.36, 2.52, 90); N["vassoura"] = modelo("wooden_broom", 0.10, 0.52, 0, 90, alt=1.42); N["balde"] = modelo("wooden_bucket_01", 0.36, 0.36, 0, 25, alt=0.44)
    # parede de azulejo da esquerda: três peneiras de palha e, em cima do azulejo, o trilho com quatro canecas esmaltadas (presos à vassoura: somem com ela no contorno queimado)
    def peneira(y, z, r):
        g = vazio(0.0125, y, z, 90, "peneira"); aro = madeira("aro_pen", (0.150, 0.092, 0.048), (0.085, 0.050, 0.026), 0, 0.7); torno([(r - 0.006, 0), (r, 0.002), (r, 0.048), (r - 0.003, 0.053), (r - 0.010, 0.053), (r - 0.013, 0.049), (r - 0.013, 0.002)], 0, 0, 0, aro, 48, g, "aro", 90)
        R = r - 0.012; po = [(R * i / 6 * math.cos(math.pi * k / 24), R * i / 6 * math.sin(math.pi * k / 24)) for i in range(7) for k in range(48)]; malha("palha_pen", [(a, -0.010 - 0.012 * (1 - (a * a + b * b) / R ** 2), b) for a, b in po], [(i * 48 + k, i * 48 + (k + 1) % 48, i * 48 + 48 + (k + 1) % 48, i * 48 + 48 + k) for i in range(6) for k in range(48)], foto_mat("tx_r7_cozinha_palha.png", os.path.join(TEX, "r7_cozinha_palha.png"), None, "UV", "FLAT", 1.0, 0.9), True, g, [(0.5 + a / 0.4, 0.5 + b / 0.4) for a, b in po])
        cil(0.0045, 0.034, 0, -0.016, r + 0.030, M("ferro"), "Y", 8, pai=g); tubo([(-0.010, -0.026, r - 0.004), (-0.006, -0.028, r + 0.024), (0, -0.028, r + 0.037), (0.006, -0.028, r + 0.024), (0.010, -0.026, r - 0.004)], 0.0022, liso("barbante", (0.40, 0.33, 0.21), 0.95), g, res=3); return g

    def caneca(k, pai):
        g = vazio((-0.255, -0.085, 0.085, 0.255)[k], -0.068, -0.050, (-46, -34, -52, -40)[k], "caneca", pai); g.scale = (1.14,) * 3; br, az_ = liso("agata_b", (0.68, 0.67, 0.63), 0.25, brilho=0.55), liso("agata_f", (0.018, 0.024, 0.050), 0.3, brilho=0.55); c = vazio(-0.048, 0, -0.086, 0, "copo", g); c.rotation_euler[1] = rad(90 - 7)
        torno([(0.040, 0), (0.046, 0.004), (0.0475, 0.010), (0.0475, 0.095), (0.0445, 0.095), (0.0440, 0.012), (0.001, 0.009)], 0, 0, 0, br, 30, c, "caneca_c"); torno([(0.0470, 0.0905), (0.0510, 0.0920), (0.0512, 0.0985), (0.0470, 0.1000), (0.0436, 0.0975), (0.0442, 0.0900)], 0, 0, 0, az_, 30, c, "caneca_f").data.polygons[-1].use_smooth = False
        tubo([(-0.026, 0, -0.042), (-0.030, 0, -0.012), (0, 0, 0.004), (0.030, 0, -0.012), (0.026, 0, -0.042)], 0.0050, az_, g, res=4); return g
    N["peneiras"] = [peneira(0.225, 1.185, 0.180), peneira(0.205, 0.815, 0.140), peneira(0.215, 0.520, 0.100)]; tr = N["trilho"] = vazio(0.001, 0.410, 1.735, 90, "trilho"); caixa(0.70, 0.018, 0.060, 0, -0.009, -0.030, M("escura_x"), 0.004, pai=tr); vara((-0.335, -0.055, 0), (0.335, -0.055, 0), 0.006, M("ferro"), tr); [vara((s * 0.315, -0.016, 0), (s * 0.315, -0.055, 0), 0.006, M("ferro"), tr) for s in (-1, 1)]
    [tubo([(x, -0.046, -0.012), (x, -0.046, 0.010), (x, -0.062, 0.012), (x, -0.066, -0.010), (x, -0.058, -0.034), (x, -0.062, -0.056), (x, -0.080, -0.054), (x, -0.082, -0.036)], 0.0030, M("ferro"), tr, "gancho", res=4) for x in (-0.255, -0.085, 0.085, 0.255)]; N["canecas"] = [caneca(k, tr) for k in range(4)]
    bpy.context.view_layer.update(); mi = N["vassoura"].matrix_world.inverted()
    for g in (*N["peneiras"], tr): g.parent = N["vassoura"]; g.matrix_parent_inverse = mi
    mundo(0.32, (0.62, 0.62, 0.62)); camera(**CAM); return N


def estado2(N):
    N["sal"] = [linha_sal(0.09, 0.90, 0.09, 1.70, 0.055), linha_sal(3.42, P - 0.10, 4.12, P - 0.10, 0.028, semente=5)]; N["sal"][1].location.z = 1.13; N["arruda"] = arruda(0.008, 1.3, 1.95, 90, esc=1.2); N["saco"] = saco_sal(0.20, 0.735, olha_camera(CAM, 0.20, 0.735))


def estado3(N):
    esconde(*N["sal"], N["arruda"]); linha_sal(0.09, 0.90, 0.09, 1.70, 0.06, 0.9, 3); N["arruda"] = arruda(0.008, 1.3, 1.95, 90, True, esc=1.2)
    for i, (x, y, h) in enumerate(((0.70, 0.34, 0.09), (0.80, 0.24, 0.05), (4.48, 3.62, 0.08), (1.04, 0.40, 0.06))): toco(x, y, h, semente=i)


def _abre_gel(N, m, ang=88):
    """A porta abre em pé, rente ao fogão, sem encostar nele."""
    G = N["gel"]; m.mover(G["porta"], giro=(0, 0, ang)); m.novo(ponto(0.52, 2.62, 1.30, 4.2, "out", 0.05, (1.0, 0.97, 0.88))); m.novo(ponto(0.60, 2.62, 0.62, 2.0, "out", 0.05, (1.0, 0.97, 0.88)))


def _gel(N, m, q=0): _abre_gel(N, m)


def _cad(N, m, q=0): m.mover(N["cad"][1], (3.42, 1.08, 0), abs_=True); N["cad"][1].rotation_euler[2] = rad(48)


def _usado(p):
    """O prato de quem já jantou: o caldo raspado, uns grãos de arroz, o osso roído e o garfo largado em cima."""
    rnd = random.Random(9); al = aluminio(); os_ = liso("osso", (0.50, 0.42, 0.31), 0.45, brilho=0.4); ar = pano("arroz", (0.62, 0.60, 0.53), 0.9, 90, 0.05); cal = liso("caldo", (0.075, 0.034, 0.018), 0.22, brilho=0.7)
    raio = lambda a: 0.046 + 0.017 * math.sin(3 * a + 1.0) + 0.010 * math.sin(5 * a + 2.2) + 0.006 * math.sin(11 * a); n = 72; v = [(-0.010, 0.012, 0.0112)] + [(-0.010 + raio(2 * math.pi * k / n) * math.cos(2 * math.pi * k / n), 0.012 + raio(2 * math.pi * k / n) * math.sin(2 * math.pi * k / n), 0.0112) for k in range(n)]
    malha("caldo", v, [(0, k + 1, (k + 1) % n + 1) for k in range(n)], cal, True, p); [bola(rnd.uniform(0.002, 0.0055), 0.075 * math.cos(a), 0.075 * math.sin(a), 0.0105, cal, sz=0.25, pai=p, seg=10) for a in (0.4, 1.3, 2.9, 3.4, 4.6, 5.5)]
    for k in range(16): a = rnd.uniform(0, 6.28); r = 0.062 * rnd.random() ** 0.5; bola(0.0044, -0.012 + r * math.cos(a), 0.010 + r * math.sin(a), 0.0135, ar, sx=1.9, sz=0.8, pai=p, seg=8).rotation_euler[2] = rnd.uniform(0, 3.1)
    tubo([(-0.052, 0.030, 0.018), (-0.030, 0.040, 0.020), (0.002, 0.043, 0.018)], 0.0050, os_, p); [bola(0.0078, x, y, 0.018, os_, pai=p, seg=12) for x, y in ((-0.054, 0.024), (-0.057, 0.033), (0.004, 0.038), (0.007, 0.047))]
    tubo([(0.085, -0.120, 0.029), (0.040, -0.052, 0.021), (0.012, -0.012, 0.015)], 0.0036, al, p); [tubo([(0.012 + 0.0055 * j, -0.012 - 0.0036 * j, 0.015), (0.002 + 0.0060 * j, 0.006 - 0.0040 * j, 0.0165), (-0.010 + 0.0060 * j, 0.024 - 0.0040 * j, 0.0135)], 0.0013, al, p) for j in (-1.5, -0.5, 0.5, 1.5)]


def _posta(N, m, q=0):
    m.esconder(N["fruteira"], N["pao"], *N["xic"]); g = vazio(MX, MY, MZ + 0.008, 0, "posta"); aco = liso("aco", (0.62, 0.62, 0.62), 0.3, 0.5)
    for x, y, a in ((-0.42, 0, 90), (0.42, 0, -90), (0, -0.26, 0), (0.02, 0.27, 180)):
        p = vazio(x, y, 0, a, "prato", g); caixa(0.44, 0.29, 0.004, 0, 0, -0.002, pano("jogo", (0.10, 0.045, 0.035), 0.5, 160, 0.3), 0.001, pai=p); louca_filete("raso", vazio(0, 0, 0.002, 0, "raso", p)); [caixa(0.016, 0.19, 0.005, sx * 0.165, 0, 0.002, aco, 0.002, pai=p) for sx in ((-1, 1) if y != -0.26 else (1,))]
        torno([(0.03, 0), (0.034, 0.10), (0.031, 0.10), (0.028, 0.01), (0.002, 0.01)], 0.15, 0.17, 0, liso("copo", (0.55, 0.57, 0.58), 0.1, brilho=0.8), 18, p)
    _usado([c for c in g.children][2]); m.novo(g); m.mover(N["bule"], (MX + 0.02, MY + 0.02, MZ + 0.008), abs_=True)


def _fogao(N, m, q=0): m.mostrar(N["fog"]["brasa"]); m.novo(ponto(1.18, P - 0.86, 0.46, 9.0, "out", 0.06, (1.0, 0.62, 0.3)))


def _filtro(N, m, q=0):
    """O filtro sumiu: o banquinho ficou tombado e a água escorreu até a porta do quintal (o laudo diz que ele estava no jardim, cheio)."""
    m.esconder(N["filtro"]); m.mover(N["ban"], (0.74, 1.78, 0.17), giro=(0, 90, 24), abs_=True)
    for x, y, rx, ry, k in ((0.74, 1.50, 0.40, 0.27, 9), (0.40, 1.22, 0.24, 0.17, 4), (0.17, 1.10, 0.13, 0.10, 6), (1.20, 1.36, 0.09, 0.06, 2), (1.02, 1.10, 0.05, 0.05, 3)): m.novo(poca(x, y, rx, ry, 0.0045 + 0.0003 * k, k, 12 * k))


def _bule(N, m, q=0): m.mover(N["bule"], (MX + 0.60, MY - 0.33, MZ + 0.008), giro=(0, 0, 150), abs_=True)


def _agachado(N, m, q=0):
    """De costas, agachado na frente da geladeira, com a cabeça contra a luz de dentro (contra a lateral branca não se via); depois ela vira toda para trás. A cadeira foi empurrada para ele passar."""
    _abre_gel(N, m); f = m.novo(figura("agachado", 1.075, 2.30, 0, -106, (0, 2)[int(q)])); veste_cor(f, "regata", pano("regata_e", (0.045, 0.042, 0.04), 0.4, 90, 0.7)); m.mover(N["cad"][0], (1.22, 0.92, 0), abs_=True); N["cad"][0].rotation_euler[2] = rad(128)


def _rosto(N, m, q=0):
    """Ela do lado de fora, o rosto entre os cabelos, olhando para a câmera."""
    from mathutils import Matrix
    g = vazio(nome="la_fora"); m.novo(g); f = figura("ela_pe", 3.60, P + 0.56, 0.06, -4, 0, g); reparte(f); ergue(f, 35)
    clareia(m, g, CAM, 0.55, 1.0, alvo=(3.65, P + 0.35, 1.7)); l = ponto(3.36, P + 0.20, 2.14, 3.0, "out", 0.04, (0.9, 0.95, 1.0)); l.visible_camera = False; m.novo(l)


def _gavetas(N, m, q=1):
    for k, g in enumerate(N["pia"]["gav"]):
        a = max(0.0, min(1.0, q * 3 - k)); m.mover(g, (0, -0.34 * a * (1 - 0.12 * k), 0))


def _faca(N, m, q=0):
    """A faca do pão, das grandes, cravada até o meio na mesa, com a mancha se abrindo na toalha em volta."""
    m.esconder(*N["xic"]); x, y = MX + 0.31, MY + 0.03; g = vazio(x, y, MZ + 0.004, olha_camera(CAM, x, y) + 8, "faca"); f = vazio(0, 0, 0, 0, "f", g); f.rotation_euler = (rad(8), rad(13), 0); w, h = 0.064, 0.215
    v = [(0.55 * w, 0, -0.03), (-0.10 * w, 0, -0.03), (-0.55 * w, 0, 0.035), (-0.86 * w, 0, 0.09), (-w, 0, 0.15), (-w, 0, h), (0.55 * w, 0, h)]; o = malha("lamina", v, [tuple(range(7))], liso("aco_f", (0.62, 0.62, 0.63), 0.38, 0.35), False, f); s = o.modifiers.new("e", "SOLIDIFY"); s.thickness = 0.005; s.offset = 0
    cb = liso("cabo_f", (0.035, 0.026, 0.020), 0.55); caixa(0.040, 0.026, 0.018, 0.10 * w, 0, h - 0.002, liso("virola_f", (0.45, 0.44, 0.42), 0.35, 0.5), 0.003, pai=f); caixa(0.036, 0.027, 0.150, 0.08 * w, 0, h + 0.014, cb, 0.010, pai=f); caixa(0.044, 0.030, 0.026, 0.02 * w, 0, h + 0.150, cb, 0.010, pai=f); m.novo(g)
    mancha_deitada(m, N["toalha"], "sangue_toalha.png", x - 0.47, x + 0.43, y - 0.42, y + 0.38, MZ + 0.0105, 0.7)


def _potes(N, m, q=0):
    _abre_gel(N, m); m.esconder(N["gel"]["comida"]); g = vazio(0, 0, 0, 0, "potes", N["gel"]["g"]); vi = liso("vidro_p", (0.34, 0.33, 0.29), 0.12, brilho=0.8); rt = foto_mat("tx_rotulos", os.path.join(TEX, "rotulos.png"), None, "UV", "FLAT", 1.4, 0.9)
    for k in range(7):
        xx, z = (-0.21 + 0.21 * (k % 3), (1.112, 0.79, 0.46)[k // 3]) if k < 6 else (0.0, 0.46); torno([(0.075, 0), (0.08, 0.01), (0.08, 0.16), (0.066, 0.18)], xx, -0.10, z, vi, 20, g); torno([(0.07, 0), (0.07, 0.03)], xx, -0.10, z + 0.18, M("latao"), 18, g)
        o = plano(0.12, 0.085, xx, -0.185, z + 0.09, rt, 90, 0, g); u = o.data.uv_layers[0].data; [setattr(u[i], "uv", ((k + c[0]) / 7, c[1])) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    m.novo(g)


def _relance(N, m, q=0): m.novo(figura("ela_pe", 0.62, 1.30, 0, 98, 0))


ELA = [(1.02, 0.98, 116), (3.30, 2.62, 22)]


def _ela(N, m, q=0): x, y, _ = ELA[int(q)]; m.novo(figura("ela_olha", x, y, 0, olha_camera(CAM, x, y)))


# ── segunda leva ───────────────────────────────────────────────────
def _cadeiras_voam(N, m, q=0):
    """As quatro cadeiras soltas no ar em volta da mesa, girando devagar."""
    for c, (dx, dy, dz, rx, ry, rz, f) in zip(N["cad"], ((-0.12, -0.10, 0.86, 18, 22, -20, 0.0), (0.16, -0.22, 1.02, -24, 14, 30, 1.7), (-0.62, -0.30, 0.94, 20, -34, 28, 3.1), (0.20, 0.10, 1.12, -16, 26, -34, 4.4))): voa(m, c, q, dx, dy, dz, rx, ry, rz, f)


def _armarios(N, m, q=0):
    """Tudo o que abre está aberto: armário, gavetas e o móvel da pia."""
    dobradica(m, peca(N["guarda"], "_door")[0], 1, 112); puxa(m, peca(N["guarda"], "_drawer")[0], (0, -0.24, 0)); m.mover(N["pia"]["porta"], giro=(0, 0, 108)); m.esconder(N["pano_prato"]); [m.mover(g, (0, -0.32 + 0.09 * k, 0)) for k, g in enumerate(N["pia"]["gav"])]


def _sangue_pia(N, m, q=0):
    """A pia transbordou: a cuba cheia, o pano do móvel lavado de escuro, a poça no chão e no tapete."""
    x, y = 3.72 + CUBA[0], P - 0.30 + CUBA[1]; sg = sangue_mat(); o = caixa(CUBA[2] - 0.026, CUBA[3] - 0.026, 0.004, x, y, 0.896, sg, 0); o.name = "sangue_c"; m.novo(o); m.novo(poca(x, y - 0.225, 0.235, 0.062, 0.9012, 5, 0, sg)); marca(m, "sangue_parede.png", x - 0.02, P - 0.30 - 0.309, 0.505, 0.62, 0.79, 90, 0, 0.12)
    mancha_deitada(m, N["tap_pia"], "sangue_pia.png", 3.00, 4.58, 2.10, 3.20, 0.0045, 0.42)


def _fuligem(N, m, q=0):
    """O contorno queimado de alguém, em pé, no azulejo ao lado da porta."""
    m.esconder(N["vassoura"], N["balde"]); marca(m, "vulto_parede.png", 0.0145, 0.40, 0.93, 0.74, 1.72, 90, 90, 0.9)


def _facas(N, m, q=0):
    """Facas de açougue cravadas na porta, a ponta de cada uma encostada no contorno de uma pessoa: a folha aparece inteira, o cabo para fora."""
    from mathutils import Matrix, Vector
    m.esconder(*[N[k] for k in ("arruda",) if k in N]); g = vazio(0.0, 1.3, 0, 90, "facas"); s60, c60 = math.sin(rad(24)), math.cos(rad(24))
    for dy, z, ang in ((0.0, 1.98, 90), (-0.15, 1.90, 145), (0.15, 1.90, 35), (-0.17, 1.62, 178), (0.17, 1.62, 2), (-0.24, 1.36, 160), (0.24, 1.36, 20), (-0.25, 1.04, 188), (0.25, 1.04, -8), (-0.22, 0.70, 200), (0.22, 0.70, -20), (-0.18, 0.47, 181), (0.18, 0.36, -35)):
        r = Vector((math.cos(rad(ang)) * c60, -s60, math.sin(rad(ang)) * c60)); ey = -r; ex = Vector((0, -1, 0)); ex = (ex - ex.dot(ey) * ey).normalized(); ez = ex.cross(ey); f = facao(0, 0, 0, g, 0.40)            # o cabo aponta para −Y da faca; a face da folha olha para fora da porta
        f.matrix_parent_inverse = Matrix.Identity(4); f.matrix_local = Matrix.Translation((dy, 0.004, z)) @ Matrix((ex, ey, ez)).transposed().to_4x4()
    m.novo(g)


def _pratos_voam(N, m, q=0):
    """A louça do armário rodando em volta da lâmpada."""
    m.esconder(N["louca"]); g = vazio(MX, MY, 0, 0, "roda_louca"); rnd = random.Random(12)
    for k in range(13):
        a = 2 * math.pi * k / 13 + rad(7 * q) + rnd.uniform(-0.08, 0.08); r = 0.62 + 0.20 * (k % 3) / 2 + 0.05 * math.sin(k); z = 1.62 + 0.34 * math.sin(k * 2.1) + 0.03 * math.sin(q * 2.1 + k); p = vazio(r * math.cos(a), r * math.sin(a), z, math.degrees(a), "solto", g); p.rotation_euler[0] = rad(rnd.uniform(-75, 75) + 6 * q); p.rotation_euler[1] = rad(rnd.uniform(-60, 60) - 5 * q)
        if k % 4 == 3: xicara(0, 0, -0.02, 0, p)
        else: louca_filete(("raso", "fundo", "raso", "tigela")[k % 4] if k != 6 else "pires", vazio(0, 0, -0.01, 0, "louca", p))
    m.novo(g)


def _pinguim(N, m, q=0): m.esconder(N["pinguim"], *N["xic"]); x, y = MX + 0.40, MY - 0.18; m.novo(pinguim(x, y, MZ + 0.008, olha_camera(CAM, x, y), 0.36))


def _folhinhas(N, m, q=0):
    """A parede coberta de folhinhas. Em todas, todo dia é 24."""
    m.esconder(N["calendario"], N["rel"]["g"]); rnd = random.Random(9); mt = foto_mat("tx_folhinha_24.png", os.path.join(TEX, "folhinha_24.png"), None, "UV", "FLAT", 1.1, 0.9)
    for k, (y, z) in enumerate(((2.04, 1.80), (2.02, 2.32), (2.42, 1.98), (2.40, 2.52), (2.80, 1.92), (2.78, 2.42), (3.17, 2.02), (3.16, 2.56), (3.54, 1.88), (3.53, 2.38))): o = plano(0.32, 0.457, 0.010 + 0.0015 * k, y + rnd.uniform(-0.02, 0.02), z + rnd.uniform(-0.03, 0.03), mt, 90, 90, None, "papel_f"); o.rotation_euler[1] = 0; o.rotation_euler.rotate_axis("Z", rad(rnd.uniform(-9, 9))); m.novo(o)


def _ratos(N, m, q=0):
    """Ratazanas em cima da mesa, no pão e nas frutas, e outras atravessando o chão. Escuras no pano claro, claras no assoalho escuro."""
    m.esconder(*N["xic"])
    for x, y, rz in ((-0.02, -0.25, 262), (0.25, 0.23, 300), (0.42, -0.18, 130), (-0.15, 0.31, 290)): m.novo(rato(MX + x, MY + y, rz, MZ + 0.008, 2.6, 0.6))
    for x, y, rz in ((3.30, 1.02, 40), (2.86, 0.74, 20), (1.36, 0.86, 330), (3.86, 1.62, 80)): m.novo(rato(x, y, rz, 0.0, 3.0, 2.2))


def _maos_mesa(N, m, q=0):
    """Mãos compridas saindo de baixo da toalha."""
    m.esconder(N["cad"][2]); m.mover(N["cad"][1], (3.90, 1.42, 0), abs_=True)
    for x, y, rz in ((2.92, 1.17, 38), (2.40, 1.08, 6), (1.84, 1.14, -26), (3.24, 1.74, 80), (3.24, 1.99, 93)): m.novo(mao_do_chao(x, y, rz))


def _mulher_fogao(N, m, q=0):
    """De costas, no fogão, fora da frente da lâmpada. Vestido claro contra o ferro preto, cabelo escuro contra o azulejo: de véu preto ela sumia na parede."""
    f = m.novo(figura("enlutada", 1.50, 2.70, 0, 176, 0)); some_peca(f, "veu"); veste_cor(f, "", pano("vestido_claro", (0.30, 0.295, 0.28), 0.35, 80, 0.2), "crepe_v"); m.novo(coque(f, (0, -1, 0)))


def _cabeca(N, m, q=0):
    """No lugar da fruteira, a cabeça cortada de um boi, virada para a câmera, no meio do sangue."""
    m.esconder(N["fruteira"], N["pao"], N["bule"], *N["xic"]); x, y = MX - 0.04, MY + 0.04; sg = sangue_mat(); b = modelo("bull_head", x, y, MZ - 0.156, olha_camera(CAM, x, y), alt=0.86); fosca(b, (0.16, 0.115, 0.08)); m.novo(b)             # a base do pescoço fica abaixo do tampo
    mancha_deitada(m, N["toalha"], "sangue_cabeca.png", MX - 0.61, MX + 0.59, MY - 0.42, MY + 0.40, MZ + 0.0105, 0.42); marca(m, "sangue_parede.png", x + 0.10, MY - 0.462, 0.655, 0.34, 0.26, 90, 0, 0.12)


def _garrafas(N, m, q=0):
    """As garrafas saíram do engradado e estão em fila, até a porta."""
    m.esconder(N["engradado"]["garrafas"])
    for k, (x, y) in enumerate(((4.02, 2.02), (3.80, 1.66), (3.52, 1.34), (3.20, 1.06), (2.84, 0.84), (2.46, 0.70), (2.06, 0.66), (1.66, 0.70), (1.28, 0.82), (0.92, 1.00), (0.58, 1.22))): m.novo(garrafa(x, y, 0.0, 0.30, (0.05, 0.02, 0.01) if k % 2 else (0.03, 0.055, 0.03), None, True))


def _geladeira_anda(N, m, q=0):
    """A geladeira atravessou a cozinha sozinha; ficou o arranhado no assoalho."""
    m.esconder(N["cad"][0]); m.mover(N["gel"]["g"], (1.42, 0.92, 0), abs_=True); N["gel"]["g"].rotation_euler[2] = rad(74); m.mover(N["pinguim"], (1.42, 0.86, 1.64), abs_=True)
    for k, dy in enumerate((-0.20, 0.20)): pts = [(0.62, 2.62 + dy), (0.80, 2.16 + dy * 0.9), (0.98, 1.66 + dy * 0.7), (1.10, 1.30 + dy * 0.5)]; o = tubo([(x + dy * 0.5, y, 0.0015) for x, y in pts], 0.012, liso("arranhado", (0.50, 0.40, 0.29), 0.95), None); o.name = "mancha_risco"; m.novo(o)


# ── rodada 5: ficam paradas até alguém limpar ──────────────────────
def _jantar(N, m, q=0):
    """Quatro pessoas sentadas à mesa com um saco de pano na cabeça e as mãos no tampo, em volta de uma vela. Esperando."""
    m.esconder(N["fruteira"], N["pao"], N["bule"], *N["xic"]); m.novo(vela(MX, MY, 0.17, 0.026, MZ + 0.008, True, energia=0.5))
    for x, y, rz, v in ((1.41, 1.82, 90, 0), (3.19, 1.78, -92, 2), (2.28, 1.09, 180, 1), (2.34, 2.51, 0, 3)): m.novo(escurece(figura("jantar", x, y, 0, rz, v), 0.42))


def _grita(N, m, q=0):
    """Uma mulher parada ao lado da mesa, com o queixo caído até o peito e dois buracos no lugar dos olhos."""
    x, y = 3.86, 1.98; g = figura("grita", x, y, 0, olha_camera(CAM, x, y)); m.novo(g); clareia(m, g, CAM, 0.16, 1.0)


def _ladrao(N, m, q=0):
    """As gavetas da pia abertas, uma no chão, os talheres espalhados. Quem as revirou anda no jogo (core/ladroes.gd)."""
    _gavetas(N, m, 1.0); m.novo(gaveta(2.96, 2.72, 0.004, 0.34, 0.40, 0.10, M("escura_x"), 36)); p = liso("aco_t", (0.62, 0.62, 0.63), 0.35, 0.4)
    for x, y, a in ((3.02, 2.30, 20), (3.22, 2.22, 75), (2.86, 2.42, -40), (3.30, 2.44, 10), (3.10, 2.06, 130)): m.novo(caixa(0.018, 0.19, 0.006, x, y, 0.003, p, 0.002, rz=a))


def _ladrao_facas(N, m, q=0):
    """O ladrão morto no chão, de costas, e as facas da casa cravadas no assoalho em volta dele, na linha do corpo."""
    cx, cy = 2.42, 0.56; m.mover(N["cad"][2], (0.0, 0.26, 0)); m.novo(figura("ladrao_morto", cx, cy, 0.004, 90, 0)); g = vazio(nome="facas_chao"); m.novo(g); rnd = random.Random(6)
    for x, y in ((1.36, 0.42), (1.30, 0.72), (1.52, 0.98), (1.86, 1.02), (2.18, 1.03), (2.50, 1.10), (2.84, 1.04), (3.14, 0.96), (3.44, 0.80), (3.50, 0.52), (3.32, 0.24), (2.96, 0.16), (2.58, 0.13), (2.20, 0.13), (1.84, 0.15), (1.52, 0.20)):
        a = vazio(x, y, 0.0, rnd.uniform(0, 180), "faca_c", g); a.rotation_euler[0] = rad(rnd.uniform(-9, 9)); a.rotation_euler[1] = rad(rnd.uniform(-9, 9)); f = facao(0, 0, 0, a, 0.40); f.matrix_parent_inverse = Matrix.Identity(4); f.location = (0, 0, -0.05); f.rotation_euler = (rad(-90), 0, 0)


def _cadeira_sumiu(N, m, q=0): m.esconder(N["cad"][2])


def _sombra(N, m, q=0): sombra(m, "sombra_mao.png", MX - 0.02, MY - 0.06, MZ + 0.012, 1.02, 1.30, 0, 90)


def _geladeira_funda(N, m, q=0):
    """A geladeira aberta não tem fundo: é um buraco escuro, e tem mãos saindo de dentro."""
    G = N["gel"]; m.mover(G["porta"], giro=(0, 0, 88)); m.esconder(G["comida"]); br = liso("fundo_buraco", (0.0012, 0.0011, 0.001), 1.0, brilho=0.0); m.novo(caixa(0.010, 0.60, 1.36, 0.672, 2.62, 0.17, br, 0)); g = maos_beira(m, [(1.18, 2.50, 0.86, 82, 4), (1.06, 2.80, 1.14, 100, -6), (1.10, 2.74, 0.46, 96, 10), (1.24, 2.40, 0.20, 74, 6)], 1.35, 1.55); clareia(m, g, CAM, 0.20, 1.0, alvo=(1.0, 2.6, 0.8))


PODE = [("poca", "toalha"), ("agachado", "geladeira"), ("faca", "toalha"), ("faca", "mesa"), ("facas", "porta"), ("mao", "toalha")]
ESTADOS = {2: estado2, 3: estado3}
ANOM = {"coz_geladeira": _gel, "coz_cadeira_meio": _cad, "coz_mesa_posta": _posta, "coz_fogao": _fogao, "coz_filtro": _filtro, "coz_bule": _bule, "coz_agachado": _agachado, "coz_rosto_janela": _rosto, "coz_gavetas": _gavetas, "coz_faca": _faca, "davi_coelho_fora": lambda N, m, q=0: (m.esconder(N["bule"], *N["xic"]), coelho_em(m, CAM, MX + 0.28, MY - 0.15, MZ + 0.01, 1.8)), "coz_potes": _potes,
        "ela_relance_cozinha": _relance, "ela_cozinha": _ela,
        "coz_cadeiras_voam": _cadeiras_voam, "coz_armarios": _armarios, "coz_sangue_pia": _sangue_pia, "coz_fuligem": _fuligem, "coz_facas": _facas, "coz_pratos_voam": _pratos_voam, "coz_pinguim": _pinguim, "coz_folhinhas": _folhinhas, "coz_ratos": _ratos, "coz_maos_mesa": _maos_mesa,
        "coz_mulher_fogao": _mulher_fogao, "coz_cabeca": _cabeca, "coz_garrafas": _garrafas, "coz_geladeira_anda": _geladeira_anda,
        "coz_jantar": _jantar, "coz_grita": _grita, "coz_ladrao": _ladrao, "coz_ladrao_facas": _ladrao_facas, "coz_cadeira_sumiu": _cadeira_sumiu, "coz_sombra": _sombra, "coz_geladeira_funda": _geladeira_funda}
QUADROS = {"coz_gavetas": [0.34, 0.67, 1.0], "ela_cozinha": [0, 1], "coz_agachado": [0, 1], "coz_cadeiras_voam": [0, 1, 2], "coz_pratos_voam": [0, 1, 2]}
NOITES = {"ela_relance_cozinha": [1, 3], "ela_cozinha": [3], "coz_potes": [2], "davi_coelho_fora": [3],
          "coz_jantar": [2, 3], "coz_grita": [1, 2, 3], "coz_ladrao": [1, 2, 3], "coz_ladrao_facas": [2, 3], "coz_cadeira_sumiu": [1, 2], "coz_sombra": [1, 2, 3], "coz_geladeira_funda": [3]}
historia(globals())
