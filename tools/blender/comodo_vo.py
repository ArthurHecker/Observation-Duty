"""CAM 6 · Quarto da Vó: a foto de 1979, 19 anos depois (docs/HISTORIA.md, seção 4).
monta() devolve o dicionário de peças; ESTADOS muda a base por noite; ANOM são as anomalias."""
from medo import *

L, P, H = 4.6, 5.0, 3.1
CAM = dict(pos=(0.32, 0.3, 2.9), alvo=(2.6, 3.5), lente=15, inclina=33, ir=70)
EXPO = 1.0
PIVO = 0.27
LOCAL = dict(amb=1.55, k=0.26, suave=1.06)                                             # mais contraste, como na referência aprovada


def colcha_cama(mat, forma=False, nome="colcha"):
    """Colcha de renda sobre a cama: topo com travesseiros, caindo até o chão com barra ondulada.
    forma=True: alguém comprido demais deitado embaixo."""
    x0, x1, y0, y1, zt = 0.115, 1.605, 0.30, 2.36, 0.62
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hx, hy = (x1 - x0) / 2, (y1 - y0) / 2; cai = 0.56

    def f(u, v):
        a, b = (u - 0.5) * 2 * (hx + cai), (v - 0.5) * 2 * (hy + cai)
        ox, oy = max(abs(a) - hx, 0), max(abs(b) - hy, 0); px = min(max(a, -hx), hx); py = min(max(b, -hy), hy)
        q = min(math.hypot(ox, oy), cai)
        z = zt + 0.012 * math.sin(a * 9 + 1) * math.sin(b * 7) + 0.008 * math.sin(a * 23 + b * 17)
        if q <= 0:
            for tx in (-0.37, 0.37): z += 0.15 * math.exp(-(((a - tx) / 0.3) ** 4 + ((b + hy - 0.27) / 0.2) ** 4))
            if forma:
                t = (b + hy) / (2 * hy); eixo = 0.05 + 0.05 * math.sin(t * 7); larg = 0.16 + 0.05 * math.sin(t * 3.1 + 0.6)
                corpo = 0.23 * math.exp(-((a - eixo) / larg) ** 2) * (0.75 + 0.25 * math.cos(t * 9)); cab = 0.27 * math.exp(-(((a - 0.0) / 0.13) ** 2 + ((b + hy - 0.2) / 0.16) ** 2)); pes = 0.24 * math.exp(-(((a - 0.09) / 0.12) ** 2 + ((b - hy + 0.06) / 0.09) ** 2))
                z += max(corpo, cab, pes)
            return (cx + a, cy + b, z)
        ang = (a * 5.2 + b * 5.2); onda = 0.035 * math.sin(ang * 2.4) * (q / cai) + 0.018 * math.sin(ang * 5.3) * (q / cai)
        r = 0.05 * (1 - math.exp(-q * 14)); s = 1 if ox > 0 else 0; t = 1 if oy > 0 else 0; n = math.hypot(ox, oy) or 1
        dx, dy = math.copysign(ox / n, a) * s, math.copysign(oy / n, b) * t
        extra = 0.0
        if forma and oy > 0 and b > 0: extra = 0.16 * math.exp(-((a - 0.09) / 0.14) ** 2) * math.exp(-q * 2)
        return (cx + px + dx * (r + onda), cy + py + dy * (r + onda + extra), max(0.02 + 0.012 * math.sin(ang * 6), z - q * 1.02 + r * 0.4))
    g = vazio(nome=nome)
    grade(nome + "_m", 150, 170, f, mat, g, 0.012)
    return g


def abajur_pe(x, y, mat_cup):
    """O abajur da foto: coluna torneada de madeira escura e cúpula clara."""
    g = vazio(x, y, 0, 0, "abajur"); m = M("escura")
    torno([(0.17, 0), (0.17, 0.02), (0.15, 0.035), (0.09, 0.05), (0.05, 0.08), (0.035, 0.14), (0.026, 0.2), (0.022, 0.6), (0.04, 0.64), (0.045, 0.68), (0.028, 0.72), (0.02, 0.8),
           (0.018, 1.2), (0.032, 1.25), (0.036, 1.3), (0.02, 1.34), (0.014, 1.42), (0.012, 1.52)], 0, 0, 0, m, 24, g)
    c = torno([(0.235, 0), (0.236, 0.004), (0.13, 0.31), (0.129, 0.31)], 0, 0, 1.5, mat_cup, 32, g, "cupula")
    me = c.data; import bmesh                                                       # cúpula aberta em cima e embaixo
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context="FACES_ONLY"); bm.to_mesh(me); bm.free()
    b = bola(0.035, 0, 0, 1.6, luz_mat("bulbo_abajur", 30), pai=g, sz=1.2); b.lightgroup = "lamp"; b.visible_shadow = False
    c.lightgroup = "lamp"
    return g, c


def cupula_mat(nome="cupula", acesa=True):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; N.clear()
    o = N.new("ShaderNodeOutputMaterial"); ad = N.new("ShaderNodeAddShader"); mx = N.new("ShaderNodeMixShader"); d = N.new("ShaderNodeBsdfDiffuse"); t = N.new("ShaderNodeBsdfTranslucent"); e = N.new("ShaderNodeEmission")
    d.inputs[0].default_value = (0.7, 0.62, 0.48, 1); t.inputs[0].default_value = (0.7, 0.55, 0.36, 1); mx.inputs[0].default_value = 0.45
    e.inputs[0].default_value = (1.0, 0.8, 0.55, 1); e.inputs[1].default_value = 1.1 if acesa else 0.0
    nt.links.new(d.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ad.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], o.inputs[0])
    return m


def arandela(x, y, z, rz, energia):
    g = vazio(x, y, z, rz, "arandela"); l = M("latao")
    torno([(0.055, 0), (0.05, 0.012), (0.02, 0.02)], 0, 0, 0, l, 20, g, rx=90)
    tubo([(0, -0.01, 0), (0, -0.07, -0.05), (0, -0.14, -0.04), (0, -0.16, 0.02)], 0.008, l, g)
    torno([(0.012, 0), (0.04, 0.012), (0.042, 0.02), (0.018, 0.026), (0.016, 0.12)], 0, -0.16, 0.02, M("lencol"), 18, g)
    b = bola(0.017, 0, -0.16, 0.175, luz_mat("vela_eletrica", 45), sz=1.9, pai=g); b.lightgroup = "out"; b.visible_shadow = False
    p = ponto(0, -0.16, 0.18, energia, "out", 0.03, (1.0, 0.72, 0.42)); p.parent = g
    return g, p


def etagere(x, y, flores="seca"):
    """Mesinha de dois andares do canto da foto."""
    g = vazio(x, y, 0, 0, "etagere"); m = madeira("eta", (0.045, 0.026, 0.016), (0.02, 0.012, 0.008), 2, 0.4); w, d = 0.74, 0.36
    for sx in (-1, 1):
        for sy in (-1, 1):
            torno([(0.018, 0), (0.024, 0.02), (0.018, 0.06), (0.022, 0.2), (0.016, 0.26), (0.024, 0.42), (0.016, 0.5), (0.022, 0.62), (0.016, 0.72), (0.022, 0.95)], sx * (w / 2 - 0.035), sy * (d / 2 - 0.035), 0, m, 14, g)
    for zz in (0.2, 0.58): caixa(w, d, 0.025, 0, 0, zz, M("escura_x"), 0.006, pai=g)
    caixa(w + 0.06, d + 0.05, 0.03, 0, 0, 0.95, M("escura_x"), 0.01, pai=g); caixa(w, 0.02, 0.1, 0, d / 2 - 0.01, 0.84, m, 0.004, pai=g)
    caixa(w - 0.04, 0.02, 0.2, 0, d / 2, 0.98, M("escura_x"), 0.03, pai=g)
    q = vazio(-0.14, 0.03, 0.605, 0, "porta_retrato", g)                               # porta-retrato no andar do meio
    fr = quadro(0, 0, 0.12, 0.13, 0.17, 0, os.path.join(TEXVO, "q3.png"), torto=0); fr.parent = q; q.rotation_euler[0] = rad(-9)
    r = vazio(0.16, 0.0, 0.605, -8, "relogio", g)                                       # reloginho parado às 03:33
    torno([(0.075, 0), (0.078, 0.05), (0.07, 0.055)], 0, 0.02, 0.09, m, 24, r, rx=90); caixa(0.2, 0.08, 0.025, 0, 0, 0, m, 0.006, pai=r)
    torno([(0.06, 0), (0.06, 0.002)], 0, -0.034, 0.09, M("louca"), 24, r, rx=90)
    for ang, c in ((106.5, 0.03), (198, 0.045)):
        caixa(0.006, 0.003, c, 0, -0.038, 0.09, M("breu"), 0, ry=ang, pai=r)
    v = modelo("antique_ceramic_vase_01", -0.05, 0.0, 0.98, 0, alt=0.2, pai=g)
    caixa(0.5, 0.26, 0.004, 0, -0.02, 0.98, M("lencol"), 0, pai=g)
    s = flor_seca(-0.05, 0, 1.16, False, 10, 11, g, 1.0); vv = flor_seca(-0.05, 0, 1.16, True, 10, 5, g, 1.05)
    pet = vazio(nome="petalas", pai=g); rnd = random.Random(4); mm = liso("petala_s", (0.16, 0.1, 0.06), 0.95)
    for k in range(12): plano(0.022, 0.015, rnd.uniform(-0.32, 0.3), rnd.uniform(-0.17, 0.12), 0.987, mm, rnd.uniform(-12, 12), rnd.uniform(0, 360), pet)
    return dict(g=g, secas=s, vivas=vv, petalas=pet, vaso=v)


def cadeira_balanco(x, y, rz, xale=True):
    """A cadeira da foto: pesada, escura, encosto cheio. Pivô no ponto de contato com o chão: girar em X balança como uma cadeira de verdade."""
    base = vazio(x, y, 0, rz, "cadeira_base"); piv = vazio(0, 0, 0, 0, "cadeira", base)
    m = madeira("cadeira_m", (0.040, 0.023, 0.014), (0.016, 0.010, 0.007), 2, 0.36); mx_ = madeira("cadeira_mx", (0.036, 0.021, 0.013), (0.015, 0.009, 0.006), 0, 0.34)
    enc = lambda z: 0.205 + (z - 0.559) * 0.147                                       # frente do encosto, inclinado para trás
    grade("assento", 16, 14, lambda u, v: ((u - 0.5) * 0.58, -0.315 + 0.53 * v, 0.559 - 0.016 * math.sin(math.pi * u) * math.sin(math.pi * v)), mx_, piv, 0.05)
    for s in (-1, 1):
        tubo([(s * 0.29, enc(z) + 0.03, z) for z in (0.12, 0.35, 0.56, 0.8, 1.05, 1.24)], 0.028, m, piv); bola(0.036, s * 0.29, enc(1.27) + 0.03, 1.27, m, sz=1.25, pai=piv)
        torno([(0.026, 0), (0.034, 0.05), (0.024, 0.09), (0.03, 0.26), (0.036, 0.42), (0.024, 0.46), (0.032, 0.52), (0.022, 0.56), (0.034, 0.70), (0.024, 0.80), (0.03, 0.835)], s * 0.30, -0.275, 0.055, m, 18, piv)
        grade("braco", 6, 18, lambda u, v, s=s: (s * 0.31 + (u - 0.5) * (0.085 + 0.02 * math.sin(math.pi * v)), -0.36 + 0.62 * v, 0.914 - 0.03 * max(0, 0.18 - v) ** 1.2 * 8), mx_, piv, 0.034)
        tubo([(s * 0.30, yy, 0.022 + (0.075 * (abs(yy - 0.02) / 0.54) ** 2)) for yy in [-0.54 + 0.09 * k for k in range(13)]], 0.024, m, piv)
        caixa(0.03, 0.46, 0.035, s * 0.295, -0.03, 0.30, m, 0.008, pai=piv)
    caixa(0.56, 0.03, 0.05, 0, -0.275, 0.25, mx_, 0.01, pai=piv); caixa(0.58, 0.035, 0.07, 0, -0.29, 0.47, mx_, 0.01, pai=piv); caixa(0.56, 0.03, 0.04, 0, 0.17, 0.27, mx_, 0.01, pai=piv)
    grade("painel", 10, 14, lambda u, v: ((u - 0.5) * 0.54, enc(0.60 + 0.52 * v) + 0.022 + 0.012 * (1 - (2 * u - 1) ** 2), 0.60 + 0.52 * v), m, piv, 0.018)
    for k in range(5): xx = -0.2 + 0.1 * k; tubo([(xx, enc(z) + 0.018 + 0.012 * (1 - (xx / 0.27) ** 2), z) for z in (0.61, 0.85, 1.11)], 0.012, mx_, piv, res=3)

    def crista(u, v):                                                                 # travessa de cima, em arco
        px = (u - 0.5) * 0.62; z = 1.09 + v * (0.12 + 0.075 * math.cos(px * 4.6) ** 2); return (px, enc(z) + 0.012, z)
    grade("crista", 28, 6, crista, mx_, piv, 0.045)
    xl = None
    if xale:                                                                          # manta de crochê caindo do braço, como na foto
        mx = foto_mat("xale", "colcha.png", (0.3, 0.3), "UV", "FLAT", 0.9, rel=0.6); mx.node_tree.nodes["Mapping"].inputs["Scale"].default_value = (1.6, 3.0, 1)

        def f(u, v):
            s = (v - 0.34) * 0.92; py = -0.13 + (u - 0.5) * (0.34 + 0.12 * abs(s)); dob = 0.014 * math.sin(u * 21 + v * 4) * min(1, abs(s) * 5)
            if abs(s) < 0.055: return (-0.31 + s * 1.0, py, 0.921 + 0.004 * math.sin(u * 30))
            lado = 1 if s > 0 else -1; q = abs(s) - 0.055; return (-0.31 - lado * (0.058 + 0.05 * q) * (1 if lado > 0 else -1) * (1 if lado > 0 else -1) + dob, py, 0.915 - q)
        xl = vazio(nome="xale", pai=piv); grade("xale_m", 30, 50, f, mx, xl, 0.007); rnd = random.Random(2)
        for k in range(16):
            q = f(k / 15, 1.0); tubo([q, (q[0] + rnd.uniform(-0.01, 0.01), q[1], q[2] - 0.05), (q[0] + rnd.uniform(-0.014, 0.014), q[1], q[2] - 0.1)], 0.003, M("lencol"), xl, res=2)
    return dict(base=base, piv=piv, xale=xl)


def chinelo(x, y, rz, z=0.012):
    g = vazio(x, y, z, rz, "chinelo"); p = pano("feltro", (0.5, 0.46, 0.42), 0.4, 90, 0.4)

    def sola(u, v):
        t = v; w = 0.042 + 0.012 * math.sin(math.pi * min(1, t * 1.15)) + 0.006 * (t > 0.6); w *= math.sqrt(max(0.0, 1 - abs(2 * t - 1) ** 7)) + 0.02
        return ((u - 0.5) * 2 * w, (0.5 - t) * 0.26, 0.018)
    grade("sola", 8, 24, sola, p, g, 0.02)

    def peito(u, v):
        t = 0.5 + 0.44 * v; a = math.pi * u; w = 0.056 * math.sqrt(max(0.02, 1 - abs(2 * t - 1) ** 5))
        return (-math.cos(a) * w, (0.5 - t) * 0.26, 0.02 + math.sin(a) * 0.055 * (1 - 0.55 * v))
    grade("peito", 14, 10, peito, p, g, 0.006)
    return g


def alcapao_tampa(x, y, pai=None):
    """Tampa de tábuas com argola e dobradiças. Pivô no lado do fundo (a tampa abre para trás)."""
    piv = vazio(x, y + 0.4, 0.0, 0, "alcapao", pai); m = madeira("tabua_alcapao", (0.1, 0.06, 0.036), (0.045, 0.026, 0.016), 1, 0.7)
    for k in range(5): caixa(0.155, 0.8, 0.022, -0.32 + 0.16 * k, -0.4, 0, m, 0.003, pai=piv)
    for yy in (-0.12, -0.68): caixa(0.78, 0.07, 0.014, 0, yy, 0.022, M("ferro"), 0.002, pai=piv)
    for k in range(10): bola(0.011, -0.35 + 0.078 * k, -0.12 if k % 2 else -0.68, 0.037, M("ferro"), sz=0.5, pai=piv, seg=8)
    t = tubo([(math.cos(a) * 0.05, -0.74 + 0.0, 0.03 + math.sin(a) * 0.05) for a in [i * math.pi / 5 for i in range(6)]], 0.008, M("ferro"), piv)
    return piv


def pano_luto(x, y, z, mat, larg=0.66, alt=0.98):
    """Crepe preto preso em cima do retrato grande, na parede da direita."""
    g = vazio(x, y, z, -90, "pano_luto")

    def f(u, v):
        px = (u - 0.5) * larg * (1 + 0.05 * v); pr = 0.022 * math.sin(u * 26 + 0.7 * math.sin(v * 5)) * (0.25 + 0.75 * v)
        barriga = 0.05 + 0.012 * math.sin(v * 4)
        pontas = 0.045 * abs(u - 0.5) * 2 * (1 - v) ** 2
        return (px, -barriga - pr, -v * alt - pontas + 0.02 * math.sin(u * 9) * v)
    grade("luto", 60, 40, f, mat, g, 0.004)
    return g


def papel_solto(lado, x, y, z, larg, comp, curva, mat, pai=None):
    """Tira de papel de parede descolando de cima para baixo."""
    g = vazio(x, y, z, {"N": 0, "E": -90, "W": 90}[lado], "tira", pai)

    def f(u, v):
        a = curva * v; r = comp / max(curva, 0.01)
        return ((u - 0.5) * larg * (1 - 0.25 * v * math.sin(u * 5)), -r * (1 - math.cos(a)) - 0.004, -r * math.sin(a))
    grade("tira_m", 8, 20, f, mat, g, 0.002)
    return g


def monta(ano=1998):
    """ano=1979: o quarto exatamente como na foto."""
    N = {}; novo = ano == 1979
    papel = foto_mat("papel_damasco", "parede.png", (0.62, 0.55), "Object", "BOX", 1.05, mundo=True, mofo=0.0 if novo else 0.75, rel=0.15)
    piso = textura("piso_vo", "brown_planks_03", 1.75, (0.62, 0.42, 0.27) if not novo else (0.75, 0.5, 0.32), giro=90, rel=1.2, sujeira=0.0 if novo else 0.55, suj_esc=1.1)
    N["casca"] = casca(L, P, H, papel, piso, buracos=[("N", 0.28, 1.08, 0.85, 2.3), ("E", 1.3 - 0.425, 1.3 + 0.425, 0, 2.67)])
    # janela e cortinas
    N["janela"] = janela("N", 0.68, L, P, 0.8, 1.45, 0.85, 0.5, fora=(0.05, 0.08, 0.42, 0.80))
    renda = foto_mat("renda", "renda.png", None, "UV", "FLAT", 1.1, alfa=True)
    for i, xx in enumerate((0.44, 0.92)):
        grade("renda", 50, 30, lambda u, v, xx=xx, i=i: (xx + (u - 0.5) * 0.52, P - 0.085 + 0.022 * math.sin(u * 31 + i * 2 + v), 0.55 + 1.95 * v), renda)
    N["luar"] = area(0.68, P + 0.55, 1.75, 60 if not novo else 40, (0.35, -1, -0.45), 0.8, "out", (0.72, 0.8, 1.0), 1.3)
    cil(0.016, 2.75, 1.42, P - 0.13, 2.79, M("ferro"), "X", 12)
    for xx in (0.03, 2.8): bola(0.03, xx, P - 0.13, 2.79, M("ferro"), seg=12)
    pesada = pano("cortina_pesada", (0.50, 0.465, 0.40) if not novo else (0.58, 0.55, 0.47), 0.3, 120, 0.7 if not novo else 0.15)
    N["cortina"] = cortina(1.1, 2.66, P - 0.17, 2.77, 2.74, pesada, 0.135, 0.12, semente=4)
    N["cortina_aberta"] = cortina(1.1, 1.52, P - 0.17, 2.77, 2.74, pesada, 0.05, 0.15, semente=6); esconde(N["cortina_aberta"])
    cortina(0.02, 0.24, P - 0.17, 2.77, 2.74, pesada, 0.1, 0.1, semente=8)
    jo = janela("N", 1.95, L, P, 0.9, 1.45, 0.85, 0.004); jo.location.y = P - 0.075; N["janela_oculta"] = jo; esconde(jo)       # atrás da cortina pesada: só aparece quando ela abre
    # abajur
    N["cup_on"], N["cup_off"] = cupula_mat("cup_on"), cupula_mat("cup_off", False)
    N["abajur"], N["cupula"] = abajur_pe(1.36, P - 0.44, N["cup_on"])
    N["luz_abajur"] = ponto(1.36, P - 0.44, 1.62, 62 if not novo else 90, "lamp", 0.07, (1.0, 0.76, 0.46))
    # cama, baú, crucifixo
    col = foto_mat("colcha", os.path.join(TEX, "colcha_croche.png"), None, "UV", "FLAT", 0.80 if not novo else 1.0, mofo=0 if novo else 0.22, rel=0.8); col.node_tree.nodes["Mapping"].inputs["Scale"].default_value = (6.5, 7.6, 1)
    N["colchao"] = caixa(1.38, 2.0, 0.40, 0.86, 1.33, 0.17, pano("colchao_vo", (0.30, 0.285, 0.25), 0.5, 60, 0.7), 0.06); caixa(1.40, 2.02, 0.13, 0.86, 1.33, 0.04, M("escura_y"), 0.01)
    N["colcha"] = colcha_cama(col); cv = foto_mat("colcha_v", os.path.join(TEX, "colcha_croche.png"), None, "UV", "FLAT", 0.95, rel=0.6); cv.node_tree.nodes["Mapping"].inputs["Scale"].default_value = (9, 6, 1); N["colcha_mat_v"] = cv; N["colcha_forma"] = colcha_cama(col, True, "colcha_f"); esconde(N["colcha_forma"])
    cab = vazio(0.86, 0.17, 0, 0, "cabeceira"); caixa(1.56, 0.07, 1.05, 0, 0, 0, M("escura_x"), 0.03, pai=cab)
    for s in (-1, 1): torno([(0.045, 0), (0.045, 1.05), (0.03, 1.1), (0.05, 1.16), (0.03, 1.22), (0.0, 1.25)], s * 0.77, 0, 0, M("escura"), 16, cab)
    N["bau"] = modelo("treasure_chest", 0.86, 2.80, 0, 0, larg=1.0, tom=0.75)
    N["cruz"] = crucifixo(L - 0.001, 2.18, 1.98, -90, 0.62); N["cobertor"] = cobertor(N) if not novo else None
    # três santinhos em moldura oval, com vidro abaulado, na parede da esquerda: os mesmos na foto de 1979 (rodada 7). Esta câmera vê a parede quase de lado: o vidro estufado vira a imagem para ela, e a imagem fica puxada para o lado que aparece
    N["santinhos"] = []; ouro_s = liso("ouro_santo", (0.62, 0.47, 0.24), 0.42, 0.20, brilho=0.5); ax, az, aw, es = 0.128, 0.176, 0.036, 0.050
    for i, yy in enumerate((1.28, 1.70, 2.14)):
        s = vazio(0.0, yy, 1.98, 90, "santinho"); N["santinhos"].append(s); sm = foto_mat("santo_%d" % i, os.path.join(TEX, "r7_vo_santo_%d.png" % i), None, "UV", "FLAT", 1.3, 0.30); vis = 1.08 + 0.32 * ax * ax / (2 * es * (yy - 0.3)) / ax
        o = grade("santo", 56, 16, lambda u, v: (ax * v * math.cos(2 * math.pi * u), -0.016 - es * (1 - v * v), az * v * math.sin(2 * math.pi * u)), sm, s); uv = o.data.uv_layers[0].data
        for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; uv[l.index].uv = (min(0.995, (c.x / ax + 1) / vis), 0.5 + 0.5 * c.z / az)
        grade("aro", 72, 10, lambda u, v: ((ax - 0.002 + aw * v) * math.cos(2 * math.pi * u), -0.024 * (1 - v ** 2.2) - 0.002, (az - 0.002 + aw * v) * math.sin(2 * math.pi * u)), ouro_s, s); bola(0.016, 0, -0.014, az + aw + 0.010, ouro_s, sy=0.7, pai=s, seg=14)
        for o in s.children: o.lightgroup = "amb"
        for mt, k in ((sm, 0.060), (ouro_s, 0.030)):                                    # uma claridade fraca, já na cor de cada um (não conta como lâmpada: não muda o grão do resto)
            b = mt.node_tree.nodes["Principled BSDF"]; e = b.inputs["Base Color"]; mt.cycles.emission_sampling = "NONE"; b.inputs["Emission Strength"].default_value = k
            if e.is_linked: mt.node_tree.links.new(e.links[0].from_socket, b.inputs["Emission Color"])
            else: b.inputs["Emission Color"].default_value = e.default_value[:]
    # o que ela juntou depois da foto: a costura embaixo da janela, o criado-mudo, a cadeira com a roupa do dia
    if not novo:
        N["costura"] = maquina_costura(0.67, P - 0.49); N["banquinho"] = banquinho(0.70, P - 0.93, 18)
        N["criado"] = criado_vo(1.85, 0.80, 90); N["cad_roupa"] = cadeira_roupa(4.24, 0.46, -128)
    # tapete, alçapão, mancha
    tm = foto_mat("tapete_vo", os.path.join(TEX, "tapete_vo.png"), None, "UV", "FLAT", 1.15 if not novo else 1.5, rugos=0.98, rel=0.3, mofo=0 if novo else 0.15)

    def relevo(u, v, px, py, h):                                                     # o contorno do alçapão marca o tapete
        dx, dy = abs(px - (2.75 - 2.9)) - 0.41, abs(py - (2.8 - 2.9)) - 0.41; d = max(dx, dy)
        return px, py, h + (0.016 / (1 + math.exp(d * 90)) if not novo else 0)
    N["tapete"] = tapete(2.9, 2.9, 2.6, 2.2, tm, dobra=relevo)
    fr = pano("franja", (0.45, 0.42, 0.36), 0.2, 100, 0.5); rnd = random.Random(8); N["franjas"] = vazio(nome="franjas", pai=N["tapete"])
    for s in (-1, 1):
        for k in range(70):
            yy = -1.08 + 2.16 * k / 69; tubo([(s * 1.3, yy, 0.006), (s * 1.345, yy + rnd.uniform(-0.01, 0.01), 0.004), (s * 1.39, yy + rnd.uniform(-0.02, 0.02), 0.003)], 0.004, fr, N["franjas"], res=2)
    N["alcapao"] = alcapao_tampa(2.75, 2.8); esconde(N["alcapao"])
    N["buraco"] = caixa(0.8, 0.8, 0.004, 2.75, 2.8, -0.001, M("breu"), 0); esconde(N["buraco"])
    N["mancha_chao"] = vazio(2.35, 3.05, 0, 0, "sem_mancha")
    # a cadeira e os chinelos
    N["cadeira"] = cadeira_balanco(2.25, 3.75, 14, xale=not novo)
    N["chinelos"] = [chinelo(1.70, 3.30, 194), chinelo(1.86, 3.27, 190)]
    if novo: esconde(*N["chinelos"])
    # quadros, mesinha, retrato, arandela
    N["q"] = [quadro(3.02, P - 0.03, 2.22, 0.34, 0.42, 0, os.path.join(TEXVO, "q1.png")), quadro(3.48, P - 0.03, 2.16, 0.28, 0.36, 0, os.path.join(TEXVO, "q2.png"), torto=0 if novo else 7),
              quadro(3.94, P - 0.05, 1.62, 0.4, 0.5, 0, os.path.join(TEXVO, "q3.png"))]
    N["etagere"] = etagere(3.94, P - 0.275); esconde(N["etagere"]["vivas"] if not novo else N["etagere"]["secas"])
    if novo: esconde(N["etagere"]["petalas"])
    N["retrato"] = quadro(L - 0.03, 3.75, 2.12, 0.58, 0.76, -90, os.path.join(TEX, "retrato_rosa.png"))
    N["luto"] = pano_luto(L - 0.03, 3.75, 2.6, pano("crepe", (0.03, 0.029, 0.028), 0.2, 80, 0.2), 0.70, 0.80)
    if novo: esconde(N["luto"])
    N["arandela"], N["luz_arandela"] = arandela(L - 0.01, 2.75, 1.62, -90, 17.0 if not novo else 26)
    N["porta"] = porta("E", 1.3, L, P, 0.85, 2.25, luz=0.16)
    for o in N["porta"]["folha"].children:                                             # a dobradiça desta porta, vista do Corredor, é a da beira do lado do crucifixo: a maçaneta fica na outra
        if o.data.materials[0] == M("latao"): o.location.x += 0.85 - 0.12
    # lâmpada do teto, queimada
    lg = N["pend"] = vazio(2.5, 2.6, H, 0, "pendente"); cil(0.045, 0.03, 0, 0, -0.015, M("breu"), pai=lg); cil(0.004, 0.5, 0, 0, -0.25, M("breu"), lados=8, pai=lg); cil(0.02, 0.07, 0, 0, -0.52, M("breu"), lados=12, pai=lg); bola(0.033, 0, 0, -0.585, liso("bulbo_off", (0.35, 0.33, 0.3), 0.15), sz=1.25, pai=lg)
    N["tapete_mat"] = tm; N["luto_mat"] = pano("crepe", (0.03, 0.029, 0.028), 0.2, 80, 0.2); N["ano"] = ano
    mundo(0.34 if not novo else 0.6, (0.62, 0.62, 0.62))
    camera(**CAM)
    return N


# ── noites ─────────────────────────────────────────────────────────
CADEIRA_CAMERA = -29


def estado2(N):
    """Depois do Dia 1: sal na soleira, arruda na porta, a cadeira virada para a parede."""
    b = N["cadeira"]["base"]; b.location = (2.3, 4.02, 0); b.rotation_euler[2] = rad(186)
    N["sal"] = linha_sal(L - 0.07, 0.86, L - 0.07, 1.74, 0.055); N["arruda"] = arruda(L - 0.008, 1.3, 1.95, -90, esc=1.2); N["saco"] = saco_sal(4.36, 2.02, olha_camera(CAM, 4.36, 2.02))


def estado3(N):
    """Depois do Dia 2: tapete enrolado no canto, alçapão à vista, a cadeira no lugar da foto dentro de um círculo de sal, velas apagadas."""
    b = N["cadeira"]["base"]; b.location = (2.25, 3.75, 0); b.rotation_euler[2] = rad(14); esconde(N["sal"], N["arruda"])
    esconde(N["tapete"], N["mancha_chao"]); mostra(N["alcapao"], N["buraco"]); rl = vazio(4.27, 3.0, 0, 4, "rolo"); m = N["tapete_mat"]
    grade("rolo_m", 60, 40, lambda u, v: ((0.075 + 0.075 * u) * math.cos(u * 6 * math.pi), (v - 0.5) * 2.2, 0.15 + (0.075 + 0.075 * u) * math.sin(u * 6 * math.pi)), m, rl, 0.012)
    linha_sal(L - 0.07, 0.86, L - 0.07, 1.74, 0.06, 0.9, 3); N["arruda"] = arruda(L - 0.008, 1.3, 1.95, -90, True, esc=1.2); N["circulo"] = circulo_sal(2.25, 3.78, 0.72); esconde(N["saco"]); N["saco"] = saco_sal(3.40, 3.34, olha_camera(CAM, 3.40, 3.34), cheio=0.25)
    for i, (x, y, h) in enumerate(((3.30, 4.62, 0.10), (3.36, 4.77, 0.06), (0.24, 3.52, 0.08), (0.32, 3.43, 0.05), (3.46, 4.70, 0.09))): toco(x, y, h, semente=i)
    esconde(*N["chinelos"])


ESTADOS = {2: estado2, 3: estado3}


# ── anomalias: func(N, m, q) ───────────────────────────────────────
def _balanca(N, m, q=0.0): m.mover(N["cadeira"]["piv"], (0, 0, 0.024 * abs(q) / 9), (q, 0, 0))


def _cortina(N, m, q=0): m.esconder(N["cortina"]); m.mostrar(N["cortina_aberta"], N["janela_oculta"])


def _flores(N, m, q=0):
    """As flores secas voltaram viçosas, e são muitas: transbordam do vaso e descem pela mesinha."""
    e = N["etagere"]; m.esconder(e["secas"], e["petalas"]); g = m.novo(vazio(-0.05, -0.02, 0, 0, "buque", e["g"])); rnd = random.Random(21)
    pet = liso("petala_viva", (0.94, 0.92, 0.88), 0.55); folha = liso("folha_viva", (0.07, 0.13, 0.05), 0.45)

    def flor(x, y, z, r):
        incl = (rnd.uniform(-35, 35), rnd.uniform(-35, 35)); f = vazio(x, y, z, rnd.uniform(0, 360), "flor", g); f.rotation_euler[0], f.rotation_euler[1] = rad(incl[0]), rad(incl[1])
        for j in range(6): b = 2 * math.pi * j / 6; bola(r * 0.56, math.cos(b) * r * 0.62, math.sin(b) * r * 0.62, 0, pet, sz=0.45, pai=f, seg=10)
        bola(r * 0.42, 0, 0, r * 0.2, pet, pai=f, seg=10)

    def ramo(x, y, z, c): plano(c, c * 0.34, x, y, z, folha, rnd.uniform(-70, 70), rnd.uniform(0, 360), g, ry=rnd.uniform(-40, 40))
    for k in range(34):                                                              # a copa: meia bola cheia, mais larga que a mesa
        a = k * 2.39996; t = math.sqrt((k + 0.5) / 34); flor(0.36 * t * math.cos(a), 0.20 * t * math.sin(a) - 0.02, 1.22 + 0.30 * math.sqrt(max(0, 1 - t * t)) + rnd.uniform(-0.02, 0.02), rnd.uniform(0.045, 0.06))
    for k in range(40): a = rnd.uniform(0, 6.283); t = rnd.uniform(0.5, 1.08); ramo(0.37 * t * math.cos(a), 0.21 * t * math.sin(a), 1.17 + 0.28 * math.sqrt(max(0, 1 - min(1, t) ** 2)), rnd.uniform(0.09, 0.15))
    for xx, fim in ((-0.30, 0.62), (-0.14, 0.86), (0.10, 0.70), (0.27, 0.44)):       # os galhos que caem na frente
        z = 1.12
        while z > fim: flor(xx + rnd.uniform(-0.03, 0.03), -0.20 + rnd.uniform(-0.015, 0.015), z, rnd.uniform(0.034, 0.05)); ramo(xx + rnd.uniform(-0.05, 0.05), -0.19, z - 0.03, 0.09); z -= 0.085
    for k in range(16): bola(0.022, rnd.uniform(-0.55, 0.45), rnd.uniform(-0.62, -0.22), 0.012, pet, sx=1.2, sy=0.8, sz=0.3, pai=g, seg=8)


def _agua(): return liso("agua_vo", (0.010, 0.010, 0.010), 0.05, brilho=1.0)


def _chinelos(N, m, q=0):
    """Sumiram; do tapete até a porta ficou o rastro de barro de quem saiu descalço. O barro vai acabando no caminho."""
    m.esconder(*N["chinelos"]); pegadas(m, [(2.26, 1.63), (4.34, 1.36)], 0.0045, 0.130, ("pegada_barro_0.png", "pegada_barro_0.png", "pegada_barro_1.png"), 0.95)


def _chinelos_porta(N, m, q=0):
    """Os dois na porta, apontando para fora, no meio de uma poça."""
    m.esconder(*N["chinelos"]); rnd = random.Random(9); v = [(0.0, 0.0, 0.005)]; n = 40
    for k in range(n): a = 2 * math.pi * k / n; r = 1 + 0.16 * math.sin(a * 3 + 0.6) + 0.10 * math.sin(a * 5 + 2.0) + rnd.uniform(-0.03, 0.03); v.append((0.36 * r * math.cos(a), 0.50 * r * math.sin(a), 0.0045))
    p = m.novo(malha("poca", v, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], _agua())); p.location = (4.04, 1.30, 0)
    for dy in (-0.085, 0.085): m.novo(chinelo(4.08, 1.32 + dy, 90 + dy * 60))


def _tapete(N, m, q=0):
    m.esconder(N["tapete"], N["mancha_chao"]); m.mostrar(N["alcapao"], N["buraco"])

    def sanfona(u, v, px, py, h):
        c = 0.5 - 0.5 * math.cos(math.pi * min(1, u * 1.15)); return px * 0.52, py + 0.05 * math.sin(u * 9), h + 0.085 * (0.5 + 0.5 * math.sin(u * 21 + 0.8 * math.sin(v * 5))) * (0.35 + 0.65 * c) * (1 - 0.5 * u)
    m.novo(tapete(3.78, 2.86, 2.6, 2.2, N["tapete_mat"], 5, dobra=sanfona))


def _luto(N, m, q=0):
    """O crepe escorregou: desce pela parede preso por uma ponta e se amontoa no chão. O rosto do retrato está riscado."""
    m.esconder(N["luto"], N["retrato"]); m.novo(quadro(L - 0.03, 3.75, 2.12, 0.58, 0.76, -90, os.path.join(TEX, "retrato_riscado.png"), torto=-4))

    def tira(u, v):                                                                  # u: largura; v: do prego (0) ao chão (1)
        w = 0.05 + 0.40 * min(1, v * 1.9) ** 0.7; y = 3.36 + 0.16 * v + (u - 0.5) * w; return L - 0.05 - 0.03 * math.sin(u * 22 + v * 4) * min(1, v * 3) - 0.10 * v ** 3, y, 1.80 * (1 - v) + 0.06

    def monte(u, v):
        x, y = (u - 0.5) * 0.86, (v - 0.5) * 0.92; r = math.hypot(x / 0.43, y / 0.46); return 4.10 + x * 0.9, 3.58 + y, 0.035 + 0.19 * max(0, 1 - r) * (0.6 + 0.4 * math.sin(x * 29 + y * 17)) + 0.022 * math.sin(x * 41) * math.sin(y * 33)
    m.novo(grade("luto_tira", 40, 70, tira, N["luto_mat"], None, 0.004), grade("luto_chao", 60, 60, monte, N["luto_mat"], None, 0.004))


def _dela(m, g, alvo, w, cab=1.9):
    """Claridade só dela, vinda do lado da câmera: o abajur e a arandela ficam atrás e deixavam a frente preta. Cabelo grisalho de verdade."""
    col = bpy.data.collections.new("dela"); vistos = set()
    for o in filhos(g):
        if o.type not in CORPO: continue
        col.objects.link(o)
        for sl in o.material_slots:
            mt = sl.material
            if mt and mt.name.startswith("grisalho") and mt.name not in vistos:
                vistos.add(mt.name)
                for no in mt.node_tree.nodes:
                    if no.type in ("MIX", "MIX_RGB"):
                        for e in no.inputs:
                            if e.type == "RGBA" and not e.is_linked: e.default_value = [min(1, c * cab) for c in e.default_value[:3]] + [1]
    c = (0.75, 0.75, 2.40); l = area(*c, w, Vector(alvo) - Vector(c), 0.5, "amb", (1, 1, 1)); l.light_linking.receiver_collection = col; m.novo(l)


VIRADA = 0                                                                             # graus da cadeira quando ela está sentada: três quartos para a câmera, como na foto


def _ela_sentada(N, m, q=0):
    c = N["cadeira"]; m.mover(c["base"], (2.25, 3.62, 0), abs_=True); c["base"].rotation_euler[2] = rad(VIRADA)
    if c["xale"]: m.esconder(c["xale"])
    g = figura("ela_sentada", 2.25, 3.64, 0.022, VIRADA, int(q)); m.novo(g); _dela(m, g, (2.25, 3.4, 0.9), 8.0)


def _ela_pe(N, m, q=0):
    """Em pé ao lado da cama, parada, de rosto levantado para a câmera."""
    x, y = 2.56, 2.02; g = figura("ela_olha", x, y, 0.02, olha_camera(CAM, x, y)); m.novo(g); clareia(m, g, CAM, 0.16, 1.2)


def _ela_relance(N, m, q=0): m.novo(figura("ela_pe", 3.95, 1.28, 0.0, -88, 0))


def _ela_cama(N, m, q=0): m.esconder(N["colcha"], N["cobertor"]); m.mostrar(N["colcha_forma"])


def _rosto(N, m, q=0): marca(m, "rosto_parede.png", L - 0.008, 3.62, 0.93, 1.22, 1.62, 90, -90, 0.8)


def _escrito(N, m, q=0): m.novo(papel_plano("escrito.png", L - 0.010, 2.96, 0.93, 2.14, 1.66, 90, -90))


def _volta(N, m, q=0):
    b = N["cadeira"]["base"]; m.mover(b, (2.25, 3.75, 0), abs_=True); b.rotation_euler[2] = rad(14)
    m.novo(livro_aberto("diario.png", 2.232, 3.800, 0.735, 0.40, 14, rx=62))


def _cadeira_camera(N, m, q=0):
    b = N["cadeira"]["base"]; m.mover(b, (2.12, 3.62, 0), abs_=True); b.rotation_euler[2] = rad(CADEIRA_CAMERA); m.esconder(N["circulo"]); m.novo(circulo_sal(2.25, 3.78, 0.72, 238))


def _arrasto(x0, y0, x1, y1, g, sem):
    """Uma mão molhada que se arrastou pelo assoalho: a palma e quatro dedos, falhando no fim."""
    rnd = random.Random(sem); ag = _agua(); L_ = math.hypot(x1 - x0, y1 - y0); dx, dy = (x1 - x0) / L_, (y1 - y0) / L_; curva = rnd.uniform(-0.09, 0.09)

    def faixa(off, larg, s0, s1, n=30):
        v, f = [], []
        for k in range(n + 1):
            s = s0 + (s1 - s0) * k / n; w = larg * (0.75 + 0.25 * math.sin(k * 0.9 + off * 90)) * (1 - 0.55 * (k / n) ** 2) + rnd.uniform(-0.002, 0.002); o = off * (1 + 0.5 * s) + curva * math.sin(s * 2.6)
            for lado in (-1, 1): v.append((x0 + dx * L_ * s - dy * (o + lado * w), y0 + dy * L_ * s + dx * (o + lado * w), 0.0040 if lado else 0))
            if k: i = 2 * k; f.append((i - 2, i - 1, i + 1, i))
        malha("arrasto", v, f, ag, True, g)
    faixa(0.0, 0.062, 0.0, 0.42); [faixa((d - 1.5) * 0.036, 0.0135, rnd.uniform(0.0, 0.06), rnd.uniform(0.74, 1.0)) for d in range(4)]


def _alcapao(N, m, q=0):
    """A tampa se abre; aberta de todo, dá para ver que alguma coisa saiu se arrastando."""
    m.mover(N["alcapao"], giro=(-104 * q if q else -104, 0, 0))
    if q >= 1: g = m.novo(vazio(nome="arrastos")); _arrasto(2.60, 2.46, 1.98, 1.62, g, 4); _arrasto(2.92, 2.44, 2.46, 1.36, g, 9); _arrasto(3.10, 2.52, 3.02, 1.92, g, 2)


def cobertor(N):
    """Cobertor de lã dobrado no pé da cama."""
    m = foto_mat("cobertor", os.path.join(TEX, "cobertor.png"), None, "UV", "FLAT", 1.0, rugos=0.98, rel=0.35)

    def f(u, v):
        a = (u - 0.5) * 2 * 0.92; ex = max(0, abs(a) - 0.735); px = math.copysign(min(abs(a), 0.735 + 0.045), a); b = (v - 0.5) * 0.50 + 0.012 * math.sin(a * 6); return (0.86 + px, 2.03 + b, 0.672 + 0.010 * math.sin(a * 8 + v * 3) + 0.022 * math.sin(math.pi * v) ** 0.5 - ex * 1.0)
    return grade("cobertor", 60, 26, f, m, None, 0.030)


def olha(x, y, tx, ty): return math.degrees(math.atan2(tx - x, y - ty))


def _cadeira_voa(N, m, q=0): voa(m, N["cadeira"]["base"], q, 0.62, -0.72, 0.60, 11, -9, 16, 0.2)


def _sangue(N, m, q=0): marca(m, "sangue_quadro.png", L - 0.008, 3.75, 1.10, 1.28, 1.60, 90, -90, 0.25); marca(m, "sangue_poca.png", L - 0.34, 3.72, 0.004, 1.05, 0.62, 0, 90, 0.12)


def _treze(N, m, q=0): marca(m, "treze_grande.png", L - 0.008, 3.16, 0.86, 1.86, 1.52, 90, -90, 0.3)


def _velas(N, m, q=0):
    """Doze velas acesas em volta da cadeira."""
    b = N["cadeira"]["base"].location; P_ = [(b.x + 0.80 * math.cos(math.radians(30 * k + 8)), b.y + 0.78 * math.sin(math.radians(30 * k + 8))) for k in range(12)]; velas_fila(m, P_, [(b.x + 0.55, b.y - 0.55), (b.x - 0.45, b.y - 0.5), (b.x + 0.2, b.y + 0.5)], 0.15, 9, 0.020)


def _maos(N, m, q=0):
    """Duas mãos compridas demais saem de baixo da colcha e seguram o assoalho."""
    for x, y, rz, e in ((1.72, 1.28, 84, 1.0), (1.74, 1.72, 62, -1.0)): o = figura("mao", x + 0.42, y, 0.004, rz, 0); o.scale = (2.0 * e, 1.9, 1.9); m.novo(o)


def _bau(N, m, q=0): m.mover(N["bau"], (3.98, 1.30, 0), (0, 0, 96), abs_=True)


def _porta_aberta(N, m, q=1.0):
    """A porta aberta para dentro do quarto, como a câmera do Corredor mostra (cor_porta_vo). A dobradiça é a da beira do lado do crucifixo, que é a de lá; pelo vão se vê
    o Corredor com a lâmpada acesa, e na face da folha que estava virada para ele está o ramo de arruda dele."""
    p = N["porta"]; f = p["folha"]; w = 0.85; a = rad(86 * q); m.esconder(*p["fundo"], *([N["arruda"]] if "arruda" in N else []))
    m.mover(f, (w * (math.cos(a) - 1), -w * math.sin(a), 0), (0, 0, -86 * q)); m.novo(corredor_atras(L + 0.12, 1, 3.7, -0.35, 3.0, 60))
    if "arruda" in N: m.novo(arruda(-w / 2, 0.028, 1.98, 180, "circulo" in N, f, 1.25))


def _lampada(N, m, q=0):
    """A lâmpada queimada do teto acendeu, e está balançando."""
    m.mover(N["pend"], giro=(0.4 * q, q, 0)); a = math.radians(q); x, z = 2.5 - 0.585 * math.sin(a), H - 0.585 * math.cos(a); b = bola(0.036, x, 2.6, z, luz_mat("bulbo_teto", 26), sz=1.25); b.lightgroup = "out"; b.visible_shadow = False; m.novo(b, ponto(x, 2.6, z - 0.02, 46, "out", 0.05, (1.0, 0.86, 0.66)))


def _quadros(N, m, q=0): [m.mover(g.children[0], giro=(0, a, 0)) for g, a in zip(N["q"], (-41, 57, -28))]


def _tres(N, m, q=0):
    """Três mulheres de luto em volta da cadeira vazia."""
    m.esconder(*N["chinelos"]); b = N["cadeira"]["base"].location
    for x, y, v in ((3.06, 3.72, 0), (2.62, 2.94, 1), (1.72, 3.02, 2)): m.novo(figura("enlutada", x, y, 0.012 if x > 1.8 else 0.0, olha(x, y, b.x, b.y), v))


def _cabelo(N, m, q=0):
    """Cabelo grisalho, metros dele, saindo de baixo da cama e atravessando o tapete."""
    c = liso("cabelo_chao", (0.50, 0.49, 0.46), 0.45, brilho=0.5); rnd = random.Random(12); g = vazio(nome="cabelo_c")
    for k in range(210):
        t = rnd.random(); y0 = 1.10 + 0.85 * t; e = rnd.gauss(0, 1); L_ = 0.9 + 1.7 * rnd.random() ** 1.6; d = [(1.60, y0, 0.03)]
        for i in range(1, 8): s = i / 7; q = L_ * s; d.append((1.60 + q, y0 + (1.52 - y0) * (1 - math.exp(-q * 1.1)) + 0.26 * math.sin(q * 2.3 + 0.3) + 0.075 * e * math.exp(-q * 0.5) + rnd.uniform(-0.02, 0.02), 0.026 + 0.014 * rnd.random()))
        tubo(d, 0.0036, c, g, res=4)
    m.novo(g)


def _cruz(N, m, q=0): m.mover(N["cruz"]["gira"], giro=(0, 180, 0))


def _colcha_de_pe(N, m, q=0):
    """A colcha saiu da cama e está de pé no meio do quarto, com alguém embaixo."""
    m.esconder(N["colcha"], N["cobertor"]); m.novo(alguem_no_lencol(2.72, 2.06, olha_camera(CAM, 2.72, 2.06), 1.78, N["colcha_mat_v"]))


def _pegadas_parede(N, m, q=0):
    """Pegadas de sola suja subindo a parede até o teto."""
    for k in range(8): z = 0.20 + 0.37 * k; s = 1 if k % 2 else -1; o = marca(m, "pegada.png", L - 0.006, 3.14 + s * 0.11, z, 0.185, 0.39, 90, -90, 0.6); o.scale.x = s


# ── rodada 5: ficam paradas até alguém limpar ──────────────────────
def _abre_bau(N, m, graus=104):
    """Só a tampa gira, na dobradiça de trás."""
    b = N["bau"]; bpy.context.view_layer.update(); t = [o for o in filhos(b) if o.name.startswith("treasure_chest_lid")][0]; w = t.matrix_world.copy(); m._g(lambda: setattr(t, "matrix_world", w)); h = b.matrix_world @ Vector((0, 0.272, 0.440)); ex = (b.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized(); t.matrix_world = Matrix.Translation(h) @ Matrix.Rotation(rad(-graus), 4, ex) @ Matrix.Translation(-h) @ w; bpy.context.view_layer.update()


def _pendente(N, m, q=0):
    """Uma mulher saindo do teto na frente da porta, de cabeça para baixo, os braços e o cabelo pendurados: contra a madeira escura ela se destaca."""
    x, y = 3.25, 1.10; g = figura("pendente", x, y, H - 0.20, olha_camera(CAM, x, y)); m.novo(g); clareia(m, g, CAM, 0.30, 1.2, alvo=(x, y, 1.9))


def _no_canto(N, m, q=0):
    """Um velho de pijama listrado parado de cara para a parede, a testa encostada no papel."""
    m.novo(figura("no_canto", 3.24, P - 0.31, 0.0, 180, 0))


def _encapuzados(N, m, q=0):
    """Quatro pessoas com um saco de pano na cabeça em volta da cama, olhando para quem estaria deitado."""
    for x, y, v in ((2.20, 1.52, 0), (2.02, 2.34, 2), (2.72, 1.98, 1), (2.66, 2.86, 3)): m.novo(figura("encapuzado", x, y, 0.018 if x > 1.62 else 0, olha(x, y, 0.95, 1.35), v))


def _ladrao(N, m, q=0):
    """O baú aberto e as roupas dela jogadas pelo chão. Quem as jogou anda no jogo (core/ladroes.gd)."""
    from roupas import largada
    _abre_bau(N, m, 78); m.esconder(*N["chinelos"]); ch = foto_mat("chita", os.path.join(TEX, "chita.png"), (0.40, 0.40), "UV", "FLAT", 1.0, 0.92)
    for nome, x, y, rz, mat in (("vestido", 2.86, 2.50, 25, ch), ("camisola", 4.05, 3.05, 30, pano("roupa_a", (0.56, 0.53, 0.47), 0.4, 70, 0.3)), ("blusa", 3.10, 1.62, -12, pano("roupa_c", (0.62, 0.60, 0.55), 0.4, 70, 0.3)), ("saia", 2.32, 1.90, 65, pano("roupa_b", (0.15, 0.13, 0.12), 0.4, 70, 0.3))): largada(m, nome, x, y, rz, mat, (N["tapete"],))


def _ladrao_bau(N, m, q=0):
    """O ladrão morto, enfiado de cabeça no baú aberto: só as pernas para fora."""
    _abre_bau(N, m); b = N["bau"]; g = figura("ladrao_pernas", b.location.x, b.location.y - 0.02, 0.45, b.rotation_euler[2] * 57.2958 + 18); m.novo(g); clareia(m, g, CAM, 0.24, 1.0, alvo=(b.location.x, b.location.y, 0.8)); lanterna(m, 2.10, 2.40, 0.016, -110, (1.2, 2.75, 0.3), 14)


def _bau_fundo(N, m, q=0):
    """O baú aberto não tem fundo, e tem mãos agarradas na beira, do lado de dentro."""
    _abre_bau(N, m); b = N["bau"]; g = vazio(b.location.x, b.location.y, 0, b.rotation_euler[2] * 57.2958, "bau_f"); m.novo(g); caixa(0.90, 0.48, 0.006, 0, 0, 0.395, liso("fundo_buraco", (0.0012, 0.0011, 0.001), 1.0, brilho=0.0), 0, pai=g); ms = maos_beira(m, [(-0.27, -0.31, 0.470, 4, -4), (0.16, -0.32, 0.470, -8, -4), (0.50, -0.05, 0.470, 74, -4), (-0.03, -0.30, 0.475, 14, -2)], 1.15, 0.92)
    for c in list(ms.children): c.parent = g
    clareia(m, g, CAM, 0.10, 1.0, alvo=(b.location.x, b.location.y, 0.45))


def _sombra(N, m, q=0): sombra(m, "sombra_cadeira.png", L - 0.0085, 3.02, 0.90, 1.70, 1.70, 90, -90)


def _costura(N, m, q=0):
    """A máquina costurou sozinha: uma tira de pano branco sai dela, desce e atravessa o quarto."""
    P_ = [(0.86, P - 0.62, 0.80), (0.98, P - 0.80, 0.72), (1.06, P - 0.95, 0.36), (1.12, P - 1.08, 0.06), (1.24, P - 1.30, 0.020), (1.42, P - 1.62, 0.018), (1.50, 3.02, 0.020), (1.78, 2.62, 0.026), (2.30, 2.32, 0.026), (2.95, 2.36, 0.026), (3.52, 2.18, 0.026), (3.86, 1.72, 0.024)]; ac = [0.0]
    for a, b in zip(P_, P_[1:]): ac.append(ac[-1] + math.dist(a, b))

    def pt(s):
        s = max(0, min(ac[-1], s)); k = max(i for i in range(len(P_) - 1) if ac[i] <= s + 1e-9); t = (s - ac[k]) / (ac[k + 1] - ac[k]); g = lambda i: Vector(P_[max(0, min(len(P_) - 1, i))]); p0, p1, p2, p3 = g(k - 1), g(k), g(k + 1), g(k + 2); return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)

    def f(u, v):
        s = v * ac[-1]; p = pt(s); d = pt(s + 0.03) - pt(s - 0.03); l = Vector((d.y, -d.x, 0)).normalized() if abs(d.x) + abs(d.y) > 1e-6 else Vector((1, 0, 0)); w = (u - 0.5) * 0.36; q = p + l * w; return (q.x, q.y, max(0.020, q.z + 0.010 * math.sin(s * 21 + u * 3) * (1 if s > 1.2 else 0.3) + 0.012))
    m.novo(grade("tira_pano", 14, 260, f, pano("pano_branco", (0.66, 0.64, 0.59), 0.4, 90, 0.15), None, 0.003)); ln = liso("linha_c", (0.02, 0.018, 0.016), 0.8)
    for u in (0.12, 0.88): m.novo(tubo([tuple(Vector(f(u, k / 160)) + Vector((0, 0, 0.004))) for k in range(161)], 0.0028, ln, res=2))


PODE = [("janela", "parede_N"), ("cabeceira", "colcha"), ("cadeira_base", "tapete"), ("renda", "renda"), ("bola", "cil"), ("cobertor", "colcha"), ("cabeceira", "colcha_f"), ("cadeira_base", "ela_sentada"), ("ela_sentada", "tapete"), ("vela", "tapete"), ("chama", "tapete"), ("mao", "tapete"), ("mao", "colcha"), ("cabelo_c", "tapete"), ("cabelo_c", "colcha"), ("enlutada", "tapete"), ("lencol_vivo", "tapete"), ("lencol_vivo", "franjas")]
ANOM = {"vo_cadeira_balanca": _balanca, "vo_cortina": _cortina, "vo_flores": _flores, "vo_chinelos": _chinelos, "vo_chinelos_porta": _chinelos_porta, "vo_tapete": _tapete, "vo_pano_luto": _luto,
        "vo_ela_sentada": _ela_sentada, "vo_ela_em_pe": _ela_pe, "vo_ela_cama": _ela_cama, "vo_mancha_rosto": _rosto, "vo_escrito": _escrito, "vo_cadeira_volta": _volta, "vo_cadeira_camera": _cadeira_camera,
        "vo_alcapao_aberto": _alcapao, "davi_coelho_fora": lambda N, m, q=0: coelho_em(m, CAM, 1.12, 1.42, 0.632, 1.6), "ela_relance_vo": _ela_relance,
        "vo_cadeira_voa": _cadeira_voa, "vo_sangue_retrato": _sangue, "vo_treze": _treze, "vo_velas": _velas, "vo_maos": _maos, "vo_bau": _bau, "vo_lampada": _lampada, "vo_quadros": _quadros, "vo_tres": _tres, "vo_cabelo": _cabelo, "vo_cruz": _cruz, "vo_colcha_de_pe": _colcha_de_pe, "vo_pegadas_parede": _pegadas_parede,
        "vo_pendente": _pendente, "vo_no_canto": _no_canto, "vo_encapuzados": _encapuzados, "vo_ladrao": _ladrao, "vo_ladrao_bau": _ladrao_bau, "vo_bau_fundo": _bau_fundo, "vo_sombra": _sombra, "vo_costura": _costura}
# quadros: valores de q. Sem entrada = uma imagem só. Noites: as do catálogo, mais as daqui.
QUADROS = {"vo_porta": [round((k + 1) / 7, 3) for k in range(7)], "vo_cadeira_balanca": [-9, -6.6, -4.4, -2.2, 2.2, 4.4, 6.6, 9], "vo_ela_sentada": [0, 1, 2, 3, 4], "vo_alcapao_aberto": [0.08, 1], "vo_cadeira_voa": [0, 1, 2], "vo_lampada": [-7, 0, 7]}
NOITES = {"ela_relance_vo": [1], "vo_ela_sentada": [2, 3], "vo_ela_em_pe": [2, 3], "vo_ela_cama": [2, 3], "davi_coelho_fora": [3],
          "vo_pendente": [2, 3], "vo_no_canto": [1, 2, 3], "vo_encapuzados": [2, 3], "vo_ladrao": [1, 2, 3], "vo_ladrao_bau": [2, 3], "vo_bau_fundo": [3], "vo_sombra": [1, 2, 3], "vo_costura": [1, 2, 3]}
ANOM["vo_porta"] = _porta_aberta; NOITES["vo_porta"] = [1, 2, 3]                           # do outro lado de uma mudança do Corredor, e quando a equipe passa
SO_LUZ = {"vo_abajur": {"lamp": 0.0}}


def cena_1979():
    N = monta(ano=1979); N["albertina"] = figura("albertina", 2.25, 3.77, 0.0, 14, 0); return N


# imagens da câmera inteira feitas em outra cena: id → (monta, muda(N, q), quadros, noite)
EXTRA = {"vo_1979": (cena_1979, lambda N, q: variante(N["albertina"], int(q)), [0, 2, 4], 3)}
historia(globals())
