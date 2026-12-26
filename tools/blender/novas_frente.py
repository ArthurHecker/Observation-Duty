"""CAM 1 · Frente da casa: as aparições da rodada 7 (noites 1 a 3). As figuras próprias estão em gente7_frente.py; as imagens, em tools/arte/r7_frente.py; as fichas, em tools/dados/novas/frente.txt."""
from comodo_frente import *
import base
from lore_frente import _limpa
from medo import maos_beira
from mathutils import Matrix, Vector, noise

PI2 = 2 * math.pi
OLHO = Vector(CAM["pos"])
FRENTE = Vector((-math.cos(rad(GIRA)) * math.cos(rad(CAM["inclina"])), math.sin(rad(GIRA)) * math.cos(rad(CAM["inclina"])), -math.sin(rad(CAM["inclina"]))))      # para onde a câmera olha


# ── ajudantes ──────────────────────────────────────────────────────
def r7(n): return os.path.join(TEX, "r7_frente_%s.png" % n)
def suave(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def trecho(q, a, b): return suave((q - a) / (b - a))


def _so_para(l, *gs):
    """Esta luz só alcança estas peças: o resto do quintal fica como estava."""
    c = bpy.data.collections.new("so_para"); [c.objects.link(o) for g in gs for o in [g] + filhos(g) if o.type in CORPO]; l.light_linking.receiver_collection = c; return l


def _fios(nome, fios, r, mat, pai=None, fecha=False, res=1):
    """Muitos fios (ou elos) num objeto só: cada um é uma lista de pontos."""
    cu = bpy.data.curves.new(nome, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = res; cu.materials.append(mat)
    for pts in fios:
        s = cu.splines.new("POLY"); s.points.add(len(pts) - 1); s.use_cyclic_u = fecha; s.use_smooth = True
        for p, c in zip(s.points, pts): p.co = (c[0], c[1], c[2], 1.0)
    o = bpy.data.objects.new(nome, cu); bpy.context.scene.collection.objects.link(o)
    if pai is not None: o.parent = pai
    return o


def _farelo(nome, pts, mat, pai=None):
    """Grãos, pingos e lascas miúdas: pts = [(x, y, z, raio)]."""
    v, f = [], []
    for x, y, z, r in pts: k = len(v); v += [(x + r, y, z), (x, y + r, z), (x - r, y, z), (x, y - r, z), (x, y, z + r), (x, y, z - r)]; f += [(k + a, k + b, k + c) for a, b, c in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5))]
    return malha(nome, v, f, mat, True, pai)


def _beira(a, f): return 1 + 0.12 * math.sin(3 * a + f) + 0.08 * math.sin(5 * a + 2 * f) + 0.05 * math.sin(9 * a + f)


def _deitada(x, y, rx, ry, mat, sem=1, dz=0.008, rz=0.0):
    """Mancha de beira torta que acompanha a onda do gramado."""
    c, s, f = math.cos(rad(rz)), math.sin(rad(rz)), sem * 1.7

    def P(u, v): a = PI2 * u; r = v * _beira(a, f); X, Y = rx * r * math.cos(a), ry * r * math.sin(a); X, Y = x + X * c - Y * s, y + X * s + Y * c; return (X, Y, altura(X, Y) + dz)
    o = grade("mancha_nova", 48, 8, P, mat); o.visible_shadow = False; return o


def _monte(x, y, z0, rx, ry, h, mat, sem=1, rz=0.0):
    """Terra solta amontoada. z0 = altura do piso (None: o gramado)."""
    c, s, f = math.cos(rad(rz)), math.sin(rad(rz)), sem * 1.73

    def P(u, v):
        a = PI2 * u; r = v * _beira(a, f); X, Y = rx * r * math.cos(a), ry * r * math.sin(a); k = max(0.0, 1 - v * v) ** 0.8; q = h * k + (0.28 * h + 0.008) * noise.noise((X * 9, Y * 9, f)) * (1 - v) + 0.006 * noise.noise((X * 30, Y * 30, f)); x_, y_ = x + X * c - Y * s, y + X * s + Y * c; return (x_, y_, (altura(x_, y_) if z0 is None else z0) + q - 0.012 * (v > 0.98))
    return grade("monte_terra", 52, 14, P, mat, None, 0.0, False)


def _brilha(nome, arq, forca, tom_=(1, 1, 1)):
    """Folha que só emite luz, recortada pela transparência da imagem."""
    if nome in base._mats: return base._mats[nome]
    t = bpy.data.materials.new(nome); t.use_nodes = True; nt = t.node_tree; n = nt.nodes; n.clear(); o = n.new("ShaderNodeOutputMaterial"); i = n.new("ShaderNodeTexImage"); i.image = imagem(arq); i.extension = "CLIP"; e = n.new("ShaderNodeEmission"); e.inputs["Strength"].default_value = forca; tr = n.new("ShaderNodeBsdfTransparent"); mx = n.new("ShaderNodeMixShader")
    nt.links.new(mistura(nt, i.outputs["Color"], tom_, 1.0), e.inputs["Color"]); nt.links.new(i.outputs["Alpha"], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); base._mats[nome] = t; return t


# ── força 1 ────────────────────────────────────────────────────────
def _regador(N, m, q=0):
    """O regador está no ar, no meio do gramado: inclina devagar, a água cai em fios e a terra embaixo já está molhada."""
    q = int(q); e = 1.25; x, y = 2.32, 3.06; z = 0.90 + 0.035 * math.sin(q * 0.9); g = N["regador"]; ang = 5 + 46 * suave(q / 7); m.mover(g, (x, y, z), (ang, 0, 0), abs_=True); m.escala(g, (e, e, e))

    def bico(a, zz): R = Matrix.Rotation(rad(150), 3, "Z") @ Matrix.Rotation(rad(a), 3, "X"); return Vector((x, y, zz)) + R @ Vector((0, -0.305, 0.204)) * e, (R @ Vector((0, -0.86, 0.50))).normalized(), R

    def cai(o, v, s): return o + v * s + Vector((0, 0, -4.9)) * s * s

    def chega(o, v):
        s = 0.0
        while s < 1.5 and cai(o, v, s).z > altura(*cai(o, v, s)[:2]): s += 0.01
        return s
    p, d, _ = bico(51, 0.90); w = cai(p, d, chega(p, d)); m.novo(_deitada(w.x, w.y, 0.38, 0.28, liso("terra_molhada7", (0.016, 0.014, 0.012), 0.22, brilho=0.6), 3, 0.010)); k = trecho(q, 3.0, 5.0)
    if k <= 0: return
    p, d, R = bico(ang, z); fix, rnd = random.Random(4), random.Random(40 + q); lat, alto = R @ Vector((1, 0, 0)), R @ Vector((0, 0.50, 0.86)); fios, pg = [], []
    for _ in range(16):
        a, r = fix.uniform(0, PI2), 0.034 * math.sqrt(fix.random()); o = p + lat * (r * math.cos(a)) + alto * (r * math.sin(a)); v = (d + lat * fix.gauss(0, 0.07) + alto * fix.gauss(0, 0.06)) * fix.uniform(0.85, 1.10); f = chega(o, v); c = cai(o, v, f); t = rnd.uniform(0, 0.02)
        while t < f * k - 0.012: u = min(t + rnd.uniform(0.030, 0.060), f * k); fios.append([tuple(cai(o, v, t + (u - t) * i / 3)) for i in range(4)]); t = u + rnd.uniform(0.006, 0.016)
        if k > 0.9: pg += [(c.x + rnd.gauss(0, 0.05), c.y + rnd.gauss(0, 0.05), altura(c.x, c.y) + rnd.uniform(0.01, 0.11), rnd.uniform(0.004, 0.009)) for _ in range(3)]
    ag = liso("agua_fio7", (0.80, 0.83, 0.86), 0.15, emite=0.12, brilho=0.9); o = _fios("agua", fios, 0.0058, ag); o.lightgroup = "out"; m.novo(o)
    if pg: o = _farelo("pingos", pg, ag); o.lightgroup = "out"; m.novo(o)


def _caco(pai, x, y, z, rz, da, z0, z1, mat, sem, rx=0.0, ry=0.0):
    """Pedaço de vaso de barro caído com o lado de fora para cima."""
    raio = lambda h: 0.084 + 0.044 * h / 0.21; hm = (z0 + z1) / 2; r0 = raio(hm) * math.cos(rad(da) / 2); f = sem * 2.1

    def P(u, v): h = z0 + (z1 - z0) * v + (0.020 * math.sin(u * 8 + f) + 0.010 * math.sin(u * 19 + f)) * (1 - v if z1 > 0.20 else 1); a = rad(da) * (u - 0.5) * (1 + 0.13 * math.sin(v * 7 + f)); r = raio(h) + (0.010 if h > 0.175 else 0); return (r * math.sin(a), h - hm, r * math.cos(a) - r0)
    e = vazio(x, y, z, rz, "caco", pai); e.rotation_euler[0] = rad(rx); e.rotation_euler[1] = rad(ry); grade("caco", 14, 9, P, mat, e, 0.014); return e


def _vaso(N, m, q=0):
    """O vaso alto da varanda tomba da coluna, bate no piso e se abre: cacos, terra e as folhas deitadas."""
    q = int(q); bx, by = 1.30, 0.30; m.esconder(N["planta2"]); p = espada_alta(bx, by, 9); p.location.z = PISO; m.novo(p); fi = rad(40); d = Vector((math.cos(fi), math.sin(fi), 0)); n = Vector((-d.y, d.x, 0)); eixo = Vector((-d.y, d.x, 0)); solto = [c for c in p.children if not (c.type == "EMPTY" and c.location.z < 0.3)]; topo = Vector((bx, by, PISO + 0.621))
    pote = next(c for c in solto if c.type == "EMPTY"); h1 = vazio(nome="vaso_cai"); h2 = vazio(nome="vaso_dentro", pai=h1); m.novo(h1)
    if q <= 4:
        ang, anda, cai = ((9, 0, 0), (19, 0, 0), (33, 0.02, 0), (54, 0.09, -0.03), (97, 0.27, -0.26))[q]; h1.matrix_world = Matrix.Translation(topo + d * (0.085 + anda) + Vector((0, 0, cai))) @ Matrix.Rotation(rad(ang), 4, eixo) @ Matrix.Translation(-d * 0.085)
    else:
        c0 = Vector((bx, by, PISO + 0.092)) + d * 0.30; h1.matrix_world = Matrix.Translation(c0) @ Matrix.Rotation(rad(84), 4, eixo) @ Matrix.Rotation(fi, 4, "Z"); h1.scale = (0.42, 1, 1); h2.rotation_euler[2] = -fi
    for c in solto: c.parent = h2; c.location = c.location - Vector((0, 0, 0.621))
    if q <= 4: return
    [setattr(o, "hide_render", True) for o in [pote] + filhos(pote)]; ba = textura("barro_f7", "worn_plaster_wall", 0.5, (1.30, 0.94, 0.74), rel=0.8, sujeira=0.2, mundo=False); te = textura("terra_vaso7", "dirt_floor", 0.5, (0.30, 0.235, 0.18), rel=2.4, mundo=False, rugos=1.0); c = Vector((bx, by, PISO)) + d * 0.40; k = (0.50, 0.92, 1.0)[q - 5]; no_ar = (1.0, 0.12, 0.0)[q - 5]; g = vazio(nome="cacos"); m.novo(g); rnd = random.Random(6)
    for i, (a, b, rz, da, z0, z1) in enumerate(((0.22, 0.20, 30, 165, 0.0, 0.21), (0.31, -0.06, 100, 86, 0.0, 0.15), (-0.06, 0.25, 200, 74, 0.05, 0.21), (0.40, 0.21, 310, 64, 0.08, 0.21), (0.05, -0.23, 150, 98, 0.0, 0.13), (0.54, 0.03, 20, 50, 0.10, 0.21), (-0.20, 0.09, 260, 54, 0.02, 0.14), (0.24, -0.30, 60, 60, 0.12, 0.21))):
        w = c + (d * a + n * b) * 1.25 * k; o = _caco(g, w.x, w.y, PISO + 0.016 + no_ar * (0.05 + 0.13 * rnd.random()), rz + (rnd.uniform(-60, 60) if q == 5 else 0), da, z0, z1, ba, i + 1, no_ar * rnd.uniform(-70, 70), no_ar * rnd.uniform(-50, 50)); o.scale = (1.3, 1.3, 1.3)
    clareia(m, g, CAM, 0.34, 1.1, alvo=(c.x, c.y, PISO + 0.1))
    m.novo(_monte(c.x - d.x * 0.03, c.y - d.y * 0.03, PISO + 0.002, 0.23 * (0.75 + 0.25 * k), 0.17 * (0.75 + 0.25 * k), 0.062, te, 2, 40)); pt = []
    for _ in range(150): a, r = rnd.uniform(0, PI2), 0.20 + abs(rnd.gauss(0, 0.17)) * k; s = rnd.uniform(0.004, 0.011); pt.append((c.x + r * math.cos(a), c.y + 0.8 * r * math.sin(a), PISO + s * 0.7 + no_ar * rnd.random() * 0.16, s))
    m.novo(_farelo("terra_solta", pt[:105], te)); m.novo(_farelo("cacos_miudos", pt[105:], ba))


CURVA = [(-0.60, 6.86), (-0.22, 6.22), (0.40, 5.50), (0.45, 4.66), (-0.28, 4.06), (-1.28, 3.92), (-2.22, 4.20), (-2.95, 4.55), (-3.42, 4.74)]          # do portão até o tronco


def _trilha(P, n=30):
    """Curva macia pelos pontos: (ponto, direção) a cada passo e o comprimento acumulado."""
    Q = [Vector(p) for p in P]; Q = [Q[0] * 2 - Q[1]] + Q + [Q[-1] * 2 - Q[-2]]; o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n): t = k / n; o.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    o.append(Q[-2]); s = [0.0]
    for a, b in zip(o, o[1:]): s.append(s[-1] + (b - a).length)

    def em(x):
        x = max(0.0, min(s[-1] - 1e-4, x)); i = next(k for k in range(len(s) - 1) if s[k + 1] > x); t = (x - s[i]) / (s[i + 1] - s[i]); a, b = o[max(0, i - 2)], o[min(len(o) - 1, i + 3)]; return o[i].lerp(o[i + 1], t), (b - a).normalized()
    return em, s[-1], o


def _caminho(N, m, q=0):
    """As lajes saem do portão, dão a volta no gramado e param no tronco da árvore. Onde era o caminho só há mato."""
    em, L, pts = _trilha(CURVA); lj = N["laje"]; m.esconder(*[o for o in bpy.data.objects if o.type == "MESH" and o.data.materials and o.data.materials[0] == lj]); g = vazio(nome="caminho_novo"); m.novo(g); rnd = random.Random(5); s = 0.03
    perto = lambda x, y, r: any((p.x - x) ** 2 + (p.y - y) ** 2 < r * r for p in pts[::4]); _limpa(N, m, *[(p.x, p.y, 0.76) for p in pts[::12]])
    while s < L - 0.25:
        h = rnd.uniform(0.44, 0.60); w = rnd.uniform(0.46, 0.68)
        for a, b in ((-0.60, -0.60 + w), (-0.60 + w, 0.60)):
            C_ = []
            for ss, off in ((s + 0.02, a + 0.018), (s + 0.02, b - 0.018), (s + h - 0.02, b - 0.018), (s + h - 0.02, a + 0.018)): p, t = em(ss); C_.append((p.x + t.y * off, p.y - t.x * off))
            z = max(altura(*c) for c in C_) + 0.040 + rnd.uniform(0, 0.012); v = [(x, y, z - 0.09) for x, y in C_] + [(x, y, z) for x, y in C_]; o = malha("laje_nova", v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], lj, False, g); bi = o.modifiers.new("bisel", "BEVEL"); bi.width = 0.016; bi.segments = 2
        s += h
    mt = vazio(nome="mato_novo"); m.novo(mt)
    for o in list(N["mato"].children):                                                   # o mato da beira se espalha por cima do caminho antigo
        a = o.location.x + 0.6; y = o.location.y
        if not (1.04 < abs(a) < 2.10 and 2.9 < y < 6.75): continue
        x = -0.6 + math.copysign(abs(a) - 1.04, a)
        if perto(x, y, 0.74): continue
        c = o.copy(); bpy.context.scene.collection.objects.link(c); c.parent = mt; c.matrix_local = Matrix.Translation((x - o.location.x, 0, 0)) @ o.matrix_local; c.hide_render = False


def _sem_machado(N, m, q=0):
    """O machado não está mais no toco: ficou o talho fundo, que desce pela casca, e as lascas no chão."""
    m.esconder(N["machado"]); x, y = 3.15, 4.95; g = vazio(x, y, 0, 0, "talho"); m.novo(g); a = rad(-36); d, n = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); fu = liso("talho_f7", (0.006, 0.005, 0.004), 1.0, brilho=0.0); cl = liso("lasca7", (0.70, 0.55, 0.37), 0.9); raio = lambda z: 0.195 + 0.010 * (0.40 - z) / 0.35
    L = [(-0.135, 0.0), (-0.05, 0.016), (0.06, 0.025), (0.198, 0.032)]; C_ = [d * s + n * w for s, w in L] + [d * s - n * w for s, w in L[:0:-1]]; malha("talho", [(p.x, p.y, 0.4085) for p in C_], [tuple(range(len(C_)))[::-1]], fu, False, g)
    for sg in (-1, 1): grade("borda_t", 12, 3, lambda u, v: tuple(d * (-0.13 + 0.326 * u) + n * sg * ((0.002 + 0.031 * u ** 0.6) + 0.020 * v) + Vector((0, 0, 0.405 + 0.013 * math.sin(math.pi * min(1, v * 1.02)) * (0.5 + 0.5 * math.sin(u * 23 + sg)) + 0.003))), cl, g, 0.002)
    F = [(0.405, 0.034), (0.33, 0.026), (0.24, 0.019), (0.16, 0.010), (0.09, 0.0)]; V = [d * (raio(z) + 0.005) + n * w + Vector((0, 0, z)) for z, w in F] + [d * (raio(z) + 0.005) - n * w + Vector((0, 0, z)) for z, w in F[-2::-1]]; malha("racha_t", [tuple(p) for p in V], [tuple(range(len(V)))], fu, False, g); rnd = random.Random(9)
    for _ in range(16): b, r = rad(rnd.uniform(-120, 25)), rnd.uniform(0.30, 0.66); X, Y = x + r * math.cos(b), y + r * math.sin(b); caixa(rnd.uniform(0.06, 0.13), rnd.uniform(0.020, 0.034), 0.010, X - x, Y - y, altura(X, Y) + 0.012, cl, 0.002, rz=rnd.uniform(0, 180), rx=rnd.uniform(-14, 14), ry=rnd.uniform(-10, 10), pai=g)


def _rolo(x, y, rz, k, g):
    """Jornal enrolado: a folha dá três voltas, com um elástico no meio."""
    mt = foto_mat("jornal_%d" % (k % 3), r7("jornal"), None, "UV", "FLAT", (1.50, 1.32, 1.18)[k % 3], 0.95); e = vazio(x, y, PISO + 0.073, rz, "rolo", g); e.scale = (1.22, 1.22, 1.22); f = 0.7 * k

    def P(u, v): a = f + PI2 * 3.1 * u; r = 0.020 + 0.036 * u; return ((v - 0.5) * (0.41 - 0.012 * math.sin(a)), r * math.cos(a), r * math.sin(a) * 0.96)
    grade("jornal", 110, 5, P, mt, e, 0.0016); torno([(0.0575, -0.006), (0.0605, 0), (0.0575, 0.006)], -0.02, 0, 0, liso("elastico7", (0.030, 0.026, 0.022), 0.7), 26, pai=e, ry=90)


def _jornais(N, m, q=0):
    """Doze jornais enrolados na frente da porta: ninguém pegou nenhum."""
    g = vazio(nome="jornais"); m.novo(g)
    for k, (x, y, rz) in enumerate(((-0.80, 0.80, 12), (-0.40, 0.92, -24), (-1.02, 1.12, 66), (-0.12, 0.70, 38), (-0.62, 1.22, -8), (0.10, 1.12, -52), (0.52, 0.62, 18), (0.46, 1.36, 4), (0.86, 0.98, -34), (1.22, 1.24, 42), (0.92, 1.50, -12), (1.62, 0.86, 72))): _rolo(x, y, rz, k, g)
    clareia(m, g, CAM, 0.34, 1.1, alvo=(0.2, 1.0, 0.5))


def _corrente(a, b, barriga, mat, pai, passo=0.194, fase=0.0):
    """Elos grandes, um deitado e um em pé, de a até b."""
    a, b = Vector(a), Vector(b); n = max(2, round((b - a).length / passo)); P = lambda t: a.lerp(b, t) - Vector((0, 0, barriga * 4 * t * (1 - t))); fios = []
    for k in range(n):
        t = (k + 0.5) / n; c = P(t); d = (P(t + 0.01) - P(t - 0.01)).normalized(); e = d.cross(Vector((0, 1, 0))).normalized(); w = d.cross(e); j = rad(90 * (k % 2) + 24 + fase); l = e * math.cos(j) + w * math.sin(j); s = lambda v: math.copysign(abs(v) ** 0.75, v); fios.append([tuple(c + d * 0.118 * s(math.cos(PI2 * i / 18)) + l * 0.066 * s(math.sin(PI2 * i / 18))) for i in range(18)])
    return _fios("corrente7", fios, 0.0215, mat, pai, True, 2)


def _cadeado(N, m, q=0):
    """O portão preso por duas correntes cruzadas, de pilar a pilar, e no meio um cadeado do tamanho de uma criança."""
    g = vazio(nome="correntes"); m.novo(g); fe = liso("elo7", (0.42, 0.42, 0.42), 0.38, 0.15, brilho=0.7); y = 6.74; _corrente((-2.10, y, 1.62), (0.92, y, 0.52), 0.05, fe, g); _corrente((-2.10, y + 0.05, 0.50), (0.92, y - 0.02, 1.64), 0.05, fe, g, fase=30)
    x, y = -0.56, 6.52; c = vazio(x, y, 0.10, olha_camera(CAM, x, y), "cadeado7", g); c.scale = (0.94,) * 3; co = liso("cad_corpo7", (0.50, 0.485, 0.45), 0.42, 0.0, brilho=0.6); ar = liso("cad_arco7", (0.70, 0.70, 0.70), 0.25, 0.1, brilho=0.9); pr = liso("cad_furo7", (0.004, 0.004, 0.004), 0.9, brilho=0.0)
    caixa(0.68, 0.24, 0.60, 0, 0, 0, co, 0.07, pai=c); caixa(0.54, 0.02, 0.46, 0, -0.118, 0.07, liso("cad_chapa7", (0.36, 0.35, 0.33), 0.5, brilho=0.5), 0.012, pai=c); torno([(0.001, 0), (0.060, 0), (0.060, 0.006), (0.001, 0.006)], 0, -0.130, 0.345, pr, 26, pai=c, rx=90); caixa(0.048, 0.008, 0.17, 0, -0.133, 0.16, pr, 0.004, pai=c)
    [torno([(0.001, 0.010), (0.020, 0.008), (0.026, 0)], sx * 0.225, -0.128, z, ar, 16, pai=c, rx=90) for sx in (-1, 1) for z in (0.12, 0.48)]; tubo([(-0.215, 0, 0.52), (-0.215, 0, 0.74), (-0.205, 0, 0.93), (-0.11, 0, 1.055), (0.11, 0, 1.055), (0.205, 0, 0.93), (0.215, 0, 0.74), (0.215, 0, 0.52)], 0.052, ar, c, "arco", res=8); clareia(m, c, CAM, 0.35, 1.2, alvo=(x, y, 0.6))


def _vizinho(N, m, q=0):
    """A janela da casa em frente: a luz acende atrás da veneziana, as folhas abrem para dentro e um velho de chapéu vem até o parapeito e fica."""
    q = int(q); ab = trecho(q, 0, 3.2); par = next(o for o in bpy.data.objects if o.type == "MESH" and abs(o.location.x + 4.2) < 0.01 and abs(o.location.y - 17.6) < 0.01 and o.data.materials and o.data.materials[0].name.startswith("viz")); po = [o for o in bpy.data.objects if o.type == "MESH" and abs(o.location.x + 4.2) < 0.01 and abs(o.location.y - 17.44) < 0.005]; [m.mover(o, (1.78, 0, 0)) for o in po]; m.esconder(par)
    x0, x1, z0, z1 = -4.85, -3.15, 0.95, 2.55; g = vazio(nome="casa_viz"); m.novo(g); parede_vao(-8.7, 17.6, 0.3, 17.6, 0, 3.3, par.data.materials[0], [(x0 + 8.7, x1 + 8.7, z0, z1)], 0.3, g); pa = liso("quarto_viz7", (0.62, 0.57, 0.47), 0.9); md = madeira("ven_viz7", (0.34, 0.24, 0.155), (0.20, 0.135, 0.085)); cx = (x0 + x1) / 2
    caixa(3.4, 0.05, 2.6, cx, 19.45, 0.30, pa, 0, pai=g); [caixa(0.05, 1.8, 2.6, cx + s * 1.7, 18.6, 0.30, pa, 0, pai=g) for s in (-1, 1)]; caixa(3.4, 1.8, 0.05, cx, 18.6, 2.88, pa, 0, pai=g); caixa(3.4, 1.8, 0.02, cx, 18.6, 0.28, md, 0, pai=g)
    caixa(0.50, 0.03, 0.62, cx - 0.86, 19.40, 1.62, M("escura"), 0.004, pai=g); caixa(0.40, 0.012, 0.52, cx - 0.86, 19.38, 1.67, liso("quadro_viz7", (0.20, 0.18, 0.15), 0.8), 0, pai=g)                                         # um retrato na parede do fundo
    [caixa(0.10, 0.05, z1 - z0 + 0.20, x, 17.435, z0 - 0.10, md, 0.004, pai=g) for x in (x0 - 0.05, x1 + 0.05)]; [caixa(x1 - x0 + 0.20, 0.07, 0.10, cx, 17.43, z, md, 0.004, pai=g) for z in (z0 - 0.10, z1)]; w = (x1 - x0) / 2 - 0.012
    for s, x in ((1, x0), (-1, x1)):
        f = vazio(x, 17.60, z0 + 0.01, s * 104 * ab, "folha_viz", g); H = z1 - z0 - 0.02; [caixa(0.075, 0.035, H, s * a, 0, 0, md, 0.003, pai=f) for a in (0.040, w - 0.040)]; [caixa(w, 0.035, 0.075, s * w / 2, 0, z, md, 0.003, pai=f) for z in (0, H / 2 - 0.037, H - 0.075)]
        [caixa(w - 0.12, 0.012, 0.110, s * w / 2, 0, 0.095 + 0.143 * k, md, 0, rx=34, pai=f) for k in range(10)]
    b = bola(0.055, cx + 0.40, 18.70, 2.36, luz_mat("bulbo_viz7", 12, (1.0, 0.82, 0.55)), pai=g, seg=14); b.lightgroup = "out"; b.visible_shadow = False; cil(0.006, 0.50, cx + 0.40, 18.70, 2.63, M("breu"), pai=g); l = ponto(cx + 0.40, 18.62, 2.28, 62, "out", 0.09, (1.0, 0.80, 0.52)); l.visible_camera = False; f = None
    if q >= 5: x = (-4.86, -4.42, -4.06)[q - 5]; f = figura("nelson", x, 18.05, 0.30, olha_camera(CAM, x, 18.05) + (52, 24, 0)[q - 5]); f.scale = (1.16, 1.16, 1.16); m.novo(f); clareia(m, f, CAM, 0.30, 1.0, alvo=(x, 18.05, 1.9))
    _so_para(l, g, *([f] if f else [])); m.novo(l)


def _fio_festa(g, a, b, barriga, fase, mat, corda):
    """Um barbante com bandeirinhas de rabo de andorinha."""
    a, b = Vector(a), Vector(b); L = (b - a).length; n = round(L / 0.43); P = lambda t: a.lerp(b, t) - Vector((0, 0, barriga * 4 * t * (1 - t))); _fios("barbante", [[tuple(P(k / 60)) for k in range(61)]], 0.006, corda, g); v, f = [], []; rnd = random.Random(fase)
    for k in range(n):
        t = (k + 0.5) / n; c = P(t); d = (P(t + 0.004) - P(t - 0.004)).normalized(); s = Vector((d.y, -d.x, 0)).normalized(); j = rad(rnd.uniform(-26, 26)); e = Vector((0, 0, -math.cos(j))) + s * math.sin(j); w, h, i = 0.155, 0.40, len(v); v += [tuple(p) for p in (c - d * w, c + d * w, c + d * w + e * h, c + e * (h - 0.13), c - d * w + e * h)]; f += [(i, i + 1, i + 3), (i + 1, i + 2, i + 3), (i, i + 3, i + 4)]
    malha("bandeirinhas", v, f, mat, False, g)


def _bandeirinhas(N, m, q=0):
    """Três fios de bandeirinhas de festa junina atravessam o jardim, todas pretas."""
    g = vazio(nome="festa_preta"); m.novo(g); mt = pano("band_preta7", (0.0105, 0.0105, 0.011), 0.3, 120, 0.1); co = liso("barbante7", (0.30, 0.28, 0.24), 0.9); _fio_festa(g, (-0.55, 0.84, 4.02), (2.70, 6.25, 1.76), 0.34, 1, mt, co); _fio_festa(g, (-2.70, 0.84, 4.02), (0.98, 8.05, 2.62), 0.42, 2, mt, co); _fio_festa(g, (-3.45, 4.72, 2.80), (2.70, 6.25, 1.76), 0.20, 3, mt, co)


# ── força 2 ────────────────────────────────────────────────────────
def _lua(N, m, q=0):
    """Uma lua cheia vinte vezes maior que a de verdade sobe devagar por trás do muro e do telhado da casa em frente."""
    t = q / 7; F = CAM["lente"] / 36 * 1280; r = FRENTE.cross(Vector((0, 0, 1))).normalized(); u = r.cross(FRENTE); X, Y, R = 966, 200 - 104 * t, 92; d = (FRENTE + r * (X - 640) / F - u * (Y - 360) / F); p = OLHO + d * 60; a = 2 * R * 60 / F / 0.97; o = plano(a, a, *p, _brilha("lua7", r7("lua"), 0.52), nome="lua7"); o.rotation_euler = (-FRENTE).to_track_quat("Z", "Y").to_euler(); o.lightgroup = "out"; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; m.novo(o)


def _cama(N, m, q=0):
    """A cama da Vó, arrumada, no meio do gramado, e o abajur dela aceso do lado."""
    from comodo_vo import colcha_cama, abajur_pe, cupula_mat
    x, y = 1.91, 4.25; g = vazio(x, y, 0.025, 250, "cama_fora"); m.novo(g); b = vazio(-0.86, -1.33, 0, 0, "cama_dentro", g); mt = foto_mat("colcha7", os.path.join(TEX, "colcha_croche.png"), None, "UV", "FLAT", 0.80, mofo=0.22, rel=0.8); im = next(n for n in mt.node_tree.nodes if n.type == "TEX_IMAGE"); im.inputs["Vector"].links[0].from_node.inputs["Scale"].default_value = (6.5, 7.6, 1)
    antes = set(bpy.data.objects); colcha_cama(mt); [setattr(o, "parent", b) for o in bpy.data.objects if o not in antes and o.parent is None]; md = M("escura"); caixa(1.56, 0.07, 0.80, 0.86, 0.17, 0.20, md, 0.02, pai=b); torno([(0.0, 0), (0.62, 0.0), (0.62, 0.05), (0.0, 0.05)], 0.86, 0.195, 0.98, md, 44, pai=b, rx=90).scale = (1.12, 0.42, 1.0)
    [torno([(0.045, 0), (0.045, 1.05), (0.030, 1.10), (0.052, 1.16), (0.030, 1.22), (0.001, 1.25)], 0.86 + s * 0.77, 0.17, 0, md, 24, pai=b) for s in (-1, 1)]; caixa(1.36, 1.98, 0.42, 0.86, 1.33, 0.16, pano("colchao7", (0.30, 0.285, 0.25), 0.5, 60, 0.7), 0.06, pai=b); fr = pano("fronha7", (0.74, 0.72, 0.67), 0.35, 130, 0.20)
    for s in (-1, 1): p = grade("travesseiro", 26, 18, lambda a, c: ((a - 0.5) * 0.66, (c - 0.5) * 0.44, 0.085 * (1 - abs(2 * a - 1) ** 3.4) ** 0.6 * (1 - abs(2 * c - 1) ** 3.0) ** 0.6 + 0.008 * math.sin(a * 17 + s) * math.sin(c * 11)), fr, b, 0.012); p.location = (0.86 + s * 0.37, 0.56, 0.745); p.rotation_euler = (rad(17), 0, rad(3 * s))
    ax, ay = 1.33, 5.67; ga, cu = abajur_pe(ax, ay, cupula_mat("cup7")); ga.location.z = altura(ax, ay); [setattr(o, "lightgroup", "out") for o in filhos(ga)]; m.novo(ga); l = ponto(ax, ay, 1.62, 44, "out", 0.07, (1.0, 0.76, 0.46)); l.visible_camera = False; m.novo(l); _limpa(N, m, (x, y, 1.40), (ax, ay, 0.40)); clareia(m, g, CAM, 0.16, 1.0, alvo=(x, y, 0.6))


def _alt_peixe(u): s = min(1.0, max(0.0, u / 0.84)); return 0.386 * s ** 0.55 * (1 - s) ** 0.62 + 0.026 * s


def _peixe(g, x, y, rz, L, fi, espelho):
    """Um peixe deitado de lado, dobrando o corpo. fi = em que ponto da batida ele está."""
    s, c = math.sin(fi), math.cos(fi); eixo = lambda u: L * (0.30 * s * ((2 * u - 0.94) ** 2 - 0.30) + 0.20 * c * max(0.0, u - 0.45) ** 1.6); gr = lambda u: L * 0.44 * _alt_peixe(u) * (1 - 0.25 * u); baixo = min(eixo(k / 30 * 0.95) - gr(k / 30 * 0.95) for k in range(31)); pulo = 0.10 * max(0.0, math.sin(fi + 0.8)) ** 2; z0 = pulo - baixo + 0.004
    e = vazio(x, y, altura(x, y), rz + 9 * c, "peixe", g); e.rotation_euler[1] = rad(7 * s * (1 if espelho > 0 else -1)); v, f, uv = [], [], []; nu, nv = 34, 20
    for i in range(nu + 1):
        u = 0.002 + 0.842 * i / nu; h, t = L * _alt_peixe(u) * 0.985, gr(u)
        for j in range(nv): a = PI2 * j / nv; Y = h * math.cos(a); v.append(((u - 0.45) * L, Y * espelho, z0 + eixo(u) + t * math.sin(a))); uv.append((u, 0.5 + Y / L / 0.625))
    for i in range(nu):
        for j in range(nv): k = (j + 1) % nv; f.append((i * nv + j, (i + 1) * nv + j, (i + 1) * nv + k, i * nv + k)[::1 if espelho > 0 else -1])
    malha("peixe_c", v, f, foto_mat("peixe_c7", r7("peixe"), None, "UV", "FLAT", 0.98, 0.26), True, e, uv); grade("peixe_n", 40, 4, lambda u, w: ((u - 0.45) * L, (w - 0.5) * 0.625 * L * espelho, z0 + eixo(u) - 0.001), foto_mat("peixe_n7", r7("peixe"), None, "UV", "FLAT", 0.98, 0.40, alfa="canal"), e)


def _peixes(N, m, q=0):
    """Sete peixes de palmo e meio se debatem no gramado seco."""
    g = vazio(nome="peixes"); m.novo(g)
    for k, (x, y, rz, L, e) in enumerate(((1.10, 3.32, 62, 0.62, 1), (1.72, 3.55, 12, 0.72, -1), (2.52, 3.42, 98, 0.60, 1), (1.32, 4.28, 128, 0.66, -1), (2.12, 4.22, 48, 0.74, 1), (2.82, 4.12, -8, 0.64, -1), (1.86, 5.00, 84, 0.70, 1))): _peixe(g, x, y, rz, L, PI2 * (q / 6 + (0.0, 0.42, 0.75, 0.2, 0.58, 0.9, 0.33)[k]), e)
    _limpa(N, m, *[(x, y, 0.45) for x, y in ((1.10, 3.32), (1.72, 3.55), (2.52, 3.42), (2.82, 4.12))]); clareia(m, g, CAM, 0.22, 1.1, alvo=(1.9, 4.0, 0.1))


def _lavadores(N, m, q=0):
    """Os quatro desceram da van: lado a lado na calçada, encostados na grade, as máscaras viradas para a casa. O banco ficou vazio, com a luz acesa."""
    m.esconder(*N["ocup"], N["lixo"]); m.luz(N["l_van"], 46); g = vazio(nome="lavadores"); m.novo(g)
    for x, y, e, a in ((1.07, 7.60, 1.08, -5), (1.53, 7.66, 1.00, 4), (2.00, 7.58, 1.12, -3), (2.47, 7.64, 1.03, 6)): f = figura("capa_manequim", x, y, 0.12, olha_camera(CAM, x, y) - 6 + a, 0, g); f.scale = (e, e, e)
    clareia(m, g, CAM, 0.62, 1.3, alvo=(1.75, 7.6, 1.5))


def _varre(N, m, q=0):
    """Uma velha varre o alpendre, de costas para a câmera, com a vassoura da casa."""
    q = int(q); x, y = 1.78, 0.92; rz = olha_camera(CAM, x, y) + 180; g = figura("fr_varre", x, y, PISO + 0.012, rz, q); m.novo(g); m.esconder(N["vassoura"]); vas = list(next(o for o in filhos(g) if o.get("vas") is not None and o.name.split(".")[0] == "v%d" % q)["vas"]); R = Matrix.Rotation(rad(rz), 3, "Z"); A, B = [Vector((x, y, PISO)) + R @ Vector(vas[i:i + 3]) for i in (0, 3)]
    c = (A - B).normalized(); X = c.cross(Vector((0, 0, 1))).normalized(); Y = c.cross(X); b = vazio(nome="vassoura7"); b.matrix_world = Matrix.Translation(B + Vector((0, 0, 0.012))) @ Matrix((X, Y, c)).transposed().to_4x4(); modelo("wooden_broom", 0, 0, 0, 0, pai=b, tom=1.3); m.novo(b); rnd = random.Random(3); p = Vector((x, y, PISO)) + R @ Vector((-0.92, -0.50, 0)); v, f = [], []
    for _ in range(130): a, r = rnd.uniform(0, PI2), abs(rnd.gauss(0, 0.13)); s = rnd.uniform(0.018, 0.034); o = Vector((p.x + r * math.cos(a), p.y + r * math.sin(a), PISO + 0.008 + max(0.0, 0.075 - 0.45 * r) * rnd.random())); E = Matrix.Rotation(rnd.uniform(0, PI2), 3, "Z") @ Matrix.Rotation(rnd.gauss(0, 0.45), 3, "X"); k = len(v); v += [tuple(o + E @ Vector(w) * s) for w in ((-1.2, 0, 0), (0, -0.55, 0.12), (1.2, 0, 0), (0, 0.55, 0.12))]; f.append((k, k + 1, k + 2, k + 3))
    m.novo(malha("folhas_secas", v, f, liso("folha_seca7", (0.27, 0.20, 0.125), 0.9), False)); clareia(m, g, CAM, 0.30, 1.2, alvo=(x, y, 1.3))


def _espiam(N, m, q=0):
    """Três cabeças enormes na calçada, coladas na grade: os olhos e a testa passam por cima das pontas, a boca fica entre os ferros."""
    g = vazio(nome="espiam"); m.novo(g); meio = lambda o: o.matrix_world @ (sum((Vector(p) for p in o.bound_box), Vector()) / 8); esc = pano("gola_espia", (0.030, 0.030, 0.034), 0.6, 90, 0.2)
    for x, y, z, v, a, t in ((1.30, 7.56, 1.36, 0, -6, 3), (1.83, 7.62, 1.46, 3, 2, -9), (2.35, 7.56, 1.34, 2, 5, 4)):
        f = figura("cabecas_chao", x, y, 0.0, olha_camera(CAM, x, y) + a, v, g); f.scale = (3.0, 3.0, 3.0); f.rotation_euler[0] = rad(5); f.rotation_euler[1] = rad(t); bpy.context.view_layer.update(); ol = [meio(o) for o in filhos(f) if o.type == "MESH" and o.name.startswith("olhos") and not o.hide_render]; f.location += Vector((x, y, z)) - sum(ol, Vector()) / len(ol)                        # o meio dos olhos fica um palmo acima das pontas da grade
        tubo([(x, y + 0.10, z - 0.40), (x, y + 0.13, z - 0.62), (x, y + 0.16, 0.14)], 0.165, esc, g, "gola")
    clareia(m, g, CAM, 0.42, 1.2, alvo=(1.83, 7.4, 1.3))


def _casca():
    """Casca de árvore: sulcos fundos em pé."""
    if "casca_r7" in base._mats: return base._mats["casca_r7"]
    m, nt, n, L, b = novo_mat("casca_r7"); a = ruido(nt, coord(nt, "Mundo", (1, 1, 0.17)), 8.5, 8, 0.62, 0.7); c = rampa(nt, a, 0.36, 0.62, (0.045, 0.038, 0.030), (0.34, 0.295, 0.245)); c = mistura(nt, c, rampa(nt, ruido(nt, coord(nt, "Mundo"), 2.0, 5), 0.3, 0.7, (0.62, 0.62, 0.62), (1.1, 1.1, 1.1)), 1.0); L.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.95; b.inputs["Specular IOR Level"].default_value = 0.15
    w = n.new("ShaderNodeBump"); w.inputs["Strength"].default_value = 0.9; w.inputs["Distance"].default_value = 0.035; L.new(a, w.inputs["Height"]); L.new(w.outputs["Normal"], b.inputs["Normal"]); base._mats["casca_r7"] = m; return m


def _rosto_arvore(N, m, q=0):
    """O tronco engrossou e tem um rosto de velha feito de casca, do tamanho de uma pessoa. Os olhos abrem devagar e olham para a câmera."""
    ax, ay = -3.84, 4.62; d = Vector((OLHO.x - ax, OLHO.y - ay, 0)).normalized(); g = vazio(nome="rosto_arvore"); m.novo(g); mt = _casca()

    def T(u, v):
        z = -0.06 + 3.35 * v; a = PI2 * u; c, s = math.cos(a), math.sin(a); r = (0.80 + 0.34 * math.exp(-max(0.0, z) / 0.26) * (1 + 0.45 * math.sin(5 * a + 1))) * (1 - 0.62 * suave((z - 2.35) / 1.0)) + 0.055 * noise.noise((c * 5.5, s * 5.5, z * 0.8)) + 0.030 * noise.noise((c * 14, s * 14, z * 1.5)); return (ax + r * c, ay + r * s, z)
    grade("tronco_grosso", 130, 64, T, mt, g); c = Vector((ax, ay, 0)) + d * 0.90; f = figura("sala_rosto", c.x, c.y, 1.80, olha_camera(CAM, c.x, c.y), int(q), g); f.scale = (7.0, 5.2, 7.0)
    for o in filhos(f):
        if o.type != "MESH": continue
        if o.name.startswith(("olhos", "pupila")):
            pu = o.name.startswith("pupila"); mo = liso("pupila_casca7", (0.004, 0.004, 0.004), 0.3) if pu else liso("olho_casca7", (0.86, 0.85, 0.80), 0.3, emite=0.30, brilho=0.8); o.lightgroup = "out"
            for k in range(len(o.data.materials)): o.data.materials[k] = mo
            if pu: w = o.matrix_local @ (sum((Vector(p) for p in o.bound_box), Vector()) / 8); o.matrix_local = Matrix.Translation(w) @ Matrix.Scale(2.3, 4) @ Matrix.Translation(-w) @ o.matrix_local
            continue
        for k in range(len(o.data.materials)): o.data.materials[k] = mt if o.name.startswith("corpo") else liso("dente_casca7", (0.10, 0.085, 0.068), 0.9)
    _limpa(N, m, (ax, ay, 1.15), (-2.75, 4.15, 0.75), (-2.10, 3.75, 0.70), (-2.6, 3.4, 0.6)); clareia(m, g, CAM, 0.42, 1.2, alvo=(c.x, c.y, 1.7))


# ── força 3 ────────────────────────────────────────────────────────
def _mula(N, m, q=0):
    """A mula sem cabeça na rua, atrás do muro: no lugar da cabeça sobe fogo. Só o fogo se mexe."""
    from gente import segmento, volume
    k = int(q) % 6; e = 1.12; x, y, rz = 0.52, 9.10, -10; g = vazio(x, y, 0.12, rz, "mula"); m.novo(g); V = Vector; P = [((-0.50, 0, 1.10), (0.10, 0, 1.06), 0.255, 0.275), ((0.10, 0, 1.06), (0.46, 0, 1.10), 0.275, 0.245), ((-0.50, 0, 1.13), (-0.70, 0, 1.06), 0.250, 0.165), ((0.46, 0, 1.08), (0.60, 0, 1.02), 0.235, 0.165), ((0.22, 0, 1.28), (0.48, 0, 1.30), 0.10, 0.11), ((0.50, 0, 1.18), (0.80, 0, 1.48), 0.190, 0.138), ((0.80, 0, 1.48), (0.93, 0, 1.66), 0.138, 0.112)]
    PE = []
    for s, jo, bo, ca in ((1, (0.70, 0.60), (0.62, 0.33), (0.66, 0.22)), (-1, (0.43, 0.47), (0.36, 0.14), (0.40, 0.05))): P += [((0.42, s * 0.12, 1.00), (0.47, s * 0.135, 0.80), 0.125, 0.088), ((0.47, s * 0.135, 0.80), (jo[0], s * 0.13, jo[1]), 0.078, 0.052), ((jo[0], s * 0.13, jo[1]), (bo[0], s * 0.13, bo[1]), 0.047, 0.036), ((bo[0], s * 0.13, bo[1]), (ca[0], s * 0.13, ca[1] + 0.03), 0.040, 0.046)]; PE.append((ca[0] + 0.01, s * 0.13, ca[1]))
    for s, co, jr, bo, ca in ((1, (-0.40, 0.82), (-0.60, 0.52), (-0.50, 0.15), (-0.44, 0.05)), (-1, (-0.52, 0.80), (-0.84, 0.54), (-0.86, 0.17), (-0.81, 0.06))): P += [((-0.54, s * 0.12, 1.04), (co[0], s * 0.145, co[1]), 0.175, 0.108), ((co[0], s * 0.145, co[1]), (jr[0], s * 0.14, jr[1]), 0.090, 0.056), ((jr[0], s * 0.14, jr[1]), (bo[0], s * 0.14, bo[1]), 0.050, 0.038), ((bo[0], s * 0.14, bo[1]), (ca[0], s * 0.14, ca[1] + 0.03), 0.041, 0.046)]; PE.append((ca[0] + 0.01, s * 0.14, ca[1]))
    c = volume([segmento(V(a), V(b), ra, rb) for a, b, ra, rb in P], 0.021, "mula_c", 5); c.data.materials.clear(); c.data.materials.append(pano("pelo_mula7", (0.40, 0.31, 0.24), 0.35, 95, 0.35)); [setattr(p, "use_smooth", True) for p in c.data.polygons]; c.parent = g; ca = liso("casco7", (0.030, 0.026, 0.022), 0.5); [cil(0.062, 0.085, a, b, z + 0.0425 - 0.03, ca, r2=0.047, lados=18, pai=g) for a, b, z in PE]
    rnd = random.Random(2); rabo = []
    for _ in range(90): a, b, l = rnd.gauss(0, 0.028), rnd.gauss(0, 0.030), rnd.uniform(0.55, 0.82); rabo.append([(-0.84 - 0.13 * math.sin(min(1, t * 1.5) * 1.7) + a * (1 + t), b * (1 + 1.6 * t), 1.17 + 0.05 * math.sin(t * 3) - l * t ** 1.15) for t in (0, 0.12, 0.25, 0.4, 0.55, 0.7, 0.85, 1.0)])
    _fios("rabo", rabo, 0.0055, liso("crina7", (0.030, 0.025, 0.021), 0.65), g); bola(0.120, 0.945, 0, 1.655, liso("carvao7", (0.010, 0.009, 0.008), 1.0, brilho=0.0), sx=0.7, pai=g); g.scale = (e, e, e); bpy.context.view_layer.update(); t = g.matrix_world @ V((0.93, 0, 1.62)); f = vazio(t.x, t.y, t.z, olha_camera(CAM, t.x, t.y), "fogo_mula"); f.rotation_euler[1] = rad(-9); m.novo(f)
    for j, (dx, dy, w, h, z) in enumerate(((-0.05, 0.02, 0.98, 1.36, -0.34), (-0.16, -0.10, 0.70, 1.02, -0.26), (0.07, -0.18, 0.46, 0.66, -0.20))): o = grade("chama", 1, 1, lambda u, v: (dx + (u - 0.5) * w * (-1 if j % 2 else 1), dy, z + h * v), _brilha("chama_m%d" % ((k + 2 * j) % 6), os.path.join(TEX, "r7_jardim_fogo_%d.png" % ((k + 2 * j) % 6)), 1.35), f); o.lightgroup = "out"; o.visible_shadow = False
    l = ponto(t.x + 0.06, t.y - 0.22, t.z + 0.30, (84, 104, 78, 96, 110, 82)[k] * 0.42, "out", 0.16, (1.0, 0.62, 0.30)); l.visible_camera = False; _so_para(l, g); m.novo(l); l = ponto(t.x, t.y, t.z + 0.45, 44, "out", 0.22, (1.0, 0.62, 0.30)); l.visible_camera = False; m.novo(l); clareia(m, g, CAM, 0.66, 1.2, alvo=(x, y, 1.1))


QUATRO = ((0.02, 5.42), (0.98, 4.48), (1.98, 3.66))


def _quatro(N, m, q=0):
    """Um homem de quatro no gramado, de braços e pernas compridos demais, o rosto virado para a câmera. A cada olhada, mais perto."""
    k = int(q); x, y = QUATRO[k]; g = figura("fr_homem", x, y, altura(x, y) + 0.012, olha_camera(CAM, x, y) + (-38, 38, -38)[k], k); m.novo(g); _limpa(N, m, (x, y, 0.75), (x + 0.6, y - 0.3, 0.75), (x + 1.0, y - 0.5, 0.5)); clareia(m, g, CAM, 0.42, 1.3, alvo=(x + 0.4, y - 0.2, 0.5))


def _no_poste(N, m, q=0):
    """O mesmo homem abraçado ao alto do poste, com braços e pernas, logo abaixo da lâmpada. O rosto passa pelo lado e olha para o jardim."""
    x, y = 0.98, 8.05; g = figura("fr_homem", x, y, 0.0, olha_camera(CAM, x, y) - 52, 3); m.novo(g); clareia(m, g, CAM, 0.95, 1.2, alvo=(x, y, 2.0))


def _moca_pneu(N, m, q=0):
    """Uma moça de vestido comprido e cabelo no rosto, sentada no pneu, as mãos na corda. O balanço vai e vem."""
    f = figura("fr_moca", 0, 0, -1.83, 90, 0, N["balanco"]); f.scale = (1.10, 1.10, 1.10); m.novo(f); m.mover(N["balanco"], giro=(q, 0, 0)); clareia(m, f, CAM, 0.60, 1.4, alvo=(-1.45, 4.63, 1.3))


def _roda(N, m, q=0):
    """Quatro crianças de mãos dadas rodam no escuro, de costas para o meio da roda, a cabeça baixa."""
    x, y = 1.75, 4.20; q = int(q); g = vazio(x, y, 0.035, 14 + 11.25 * q, "roda7"); m.novo(g)
    for i in range(4): a = rad(90 * i); figura("fr_crianca", 0.50 * math.cos(a), 0.50 * math.sin(a), 0, 90 * i + 90, q % 4, g)
    _limpa(N, m, (x, y, 1.05)); clareia(m, g, CAM, 0.78, 1.3, alvo=(x, y, 0.8))


OITO = list(range(8))
ANOM = {"frente_regador": _regador, "frente_vaso": _vaso, "frente_caminho": _caminho, "frente_sem_machado": _sem_machado, "frente_jornais": _jornais, "frente_cadeado": _cadeado, "frente_vizinho": _vizinho, "frente_bandeirinhas": _bandeirinhas,
        "frente_lua": _lua, "frente_cama": _cama, "frente_peixes": _peixes, "frente_lavadores": _lavadores, "frente_varre": _varre, "frente_espiam": _espiam, "frente_rosto_arvore": _rosto_arvore,
        "frente_mula": _mula, "frente_quatro": _quatro, "frente_no_poste": _no_poste, "frente_moca_pneu": _moca_pneu, "frente_roda": _roda}
NOITES = {k: [1, 2] for k in ("frente_regador", "frente_vaso", "frente_caminho", "frente_sem_machado", "frente_jornais", "frente_bandeirinhas")}
NOITES.update({k: [1, 2, 3] for k in ("frente_cadeado", "frente_vizinho", "frente_lua", "frente_peixes", "frente_varre")}); NOITES.update({k: [2, 3] for k in ("frente_cama", "frente_lavadores", "frente_espiam", "frente_rosto_arvore", "frente_mula", "frente_quatro", "frente_no_poste", "frente_moca_pneu", "frente_roda")})
QUADROS = {"frente_regador": OITO, "frente_vaso": OITO, "frente_vizinho": OITO, "frente_lua": OITO, "frente_peixes": list(range(6)), "frente_varre": list(range(5)), "frente_rosto_arvore": list(range(6)), "frente_mula": list(range(6)), "frente_quatro": [0, 1, 2], "frente_moca_pneu": [round(-11.5 * math.cos(math.pi * k / 7), 1) for k in range(8)], "frente_roda": OITO}
PODE = [("fr_moca", "balanco"), ("fr_homem", "poste"), ("fr_homem", "cam0"), ("rosto_arvore", "arvore"), ("rosto_arvore", "jardim"), ("espiam", "caixa"), ("espiam", "grade"), ("maos_beira", "caixa"), ("maos_beira", "grade"), ("correntes", "folha_portao"), ("correntes", "caixa"), ("casa_viz", "nelson"), ("festa_preta", "arvore"), ("festa_preta", "barbas"), ("vassoura7", "fr_varre"), ("mula", "caixa"), ("roda7", "jardim")]
