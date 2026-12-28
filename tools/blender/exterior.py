"""O lado de fora: fachada, alpendre, jardim, muro e portão, rua, van, árvore e a guarita por fora e por dentro.
Uma cena só serve à CAM 1, à CAM 0 e às duas vistas coloridas da guarita. X = ao longo da rua, Y = da casa para a rua."""
from comum import *
from mobilia import camera_vigia, vara

PISO = 0.42                                                                            # altura do alpendre
GX0, GX1, GY0, GY1, GZ = -7.70, -5.50, 7.25, 9.45, 0.12                                # guarita
GRUPOS_EXT = dict(poste="lamp", janela="out", guarita="out", van="out")
LIVRES = [(1.75, 4.20, 1.18), (0.55, 5.15, 0.42), (0.66, 3.72, 0.52), (3.15, 4.95, 0.62), (0.95, 2.36, 0.52), (3.5, 6.25, 0.60), (2.6, 6.25, 0.45), (-1.45, 4.63, 0.50)]          # (x, y, raio): onde o capim não nasce, para nada brotar por dentro de um objeto
CAM0 = (0.70, 8.12, 2.90)                                                               # a câmera que filma a guarita, presa no poste da rua
TELAS = ["guarita", "frente", "sala", "cozinha", "corredor", "davi", "vo", "porao", "banheiro", "jardim", "sotao"]     # as telinhas do posto: CAM 0 a 5 na coluna da esquerda, 6 a 10 na da direita; a 12ª é a de reserva


def luz_img(nome, arq, forca, tom_=(1, 0.86, 0.62)):
    """Superfície que brilha com uma imagem (cortina iluminada por dentro, tela de tubo)."""
    if nome in _mats_(): return _mats_()[nome]
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; N.clear(); o = N.new("ShaderNodeOutputMaterial"); e = N.new("ShaderNodeEmission"); t = N.new("ShaderNodeTexImage"); t.image = imagem(os.path.join(TEX, arq)); t.extension = "EXTEND"
    c = mistura(nt, t.outputs["Color"], tom_, 1.0); nt.links.new(c, e.inputs["Color"]); e.inputs["Strength"].default_value = forca; nt.links.new(e.outputs[0], o.inputs["Surface"]); _mats_()[nome] = m; return m


def _mats_():
    import base
    return base._mats


def parede_vao(x0, y0, x1, y1, z0, z1, mat, furos=(), esp=0.18, pai=None):
    """Parede reta com vãos: furos = [(início, fim, z0, z1)] em metros ao longo dela. Sem girar a peça: a textura projetada pelo mundo depende disso."""
    dx, dy = x1 - x0, y1 - y0; L = abs(dx) + abs(dy); em_x = abs(dx) > abs(dy); s = 1 if dx + dy > 0 else -1; g = vazio(nome="parede", pai=pai); x = 0

    def bl(a, b, h0, h1):
        m = (a + b) / 2 * s
        if em_x: caixa(b - a, esp, h1 - h0, x0 + m, y0, h0, mat, 0, pai=g)
        else: caixa(esp, b - a, h1 - h0, x0, y0 + m, h0, mat, 0, pai=g)
    for a, b, h0, h1 in sorted(furos):
        if a > x: bl(x, a, z0, z1)
        if h0 > z0: bl(a, b, z0, h0)
        if h1 < z1: bl(a, b, h1, z1)
        x = b
    if x < L: bl(x, L, z0, z1)
    return g


def espalha(nome, pts, pai, filtro=None, tom=None):
    """Planta muitas cópias leves de um modelo: pts = [(x, y, z, giro, escala)]. Cada ponto recebe uma das variantes."""
    import base
    if nome not in base._modelos: g = modelo(nome, 0, 0, -50); [bpy.data.objects.remove(o, do_unlink=True) for o in filhos(g) + [g]]
    pc = [p for p in base._modelos[nome][0] if filtro is None or any(f in p[0] for f in filtro)]; rnd = random.Random(len(pts))
    for x, y, z, r, s in pts:
        n, me, mw = rnd.choice(pc); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); o.parent = pai; k = mw.to_3x3().to_4x4(); o.matrix_local = Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, "Z") @ Matrix.Diagonal((s, s, s * rnd.uniform(0.85, 1.2), 1)) @ k
    if tom is not None:
        for m in {m for _, me, _ in pc for m in me.materials if m}:
            nt = m.node_tree; b = next((q for q in nt.nodes if q.type == "BSDF_PRINCIPLED"), None)
            if b and b.inputs["Base Color"].is_linked and "tinto" not in m: nt.links.new(mistura(nt, b.inputs["Base Color"].links[0].from_socket, tom, 1.0), b.inputs["Base Color"]); m["tinto"] = 1


# ── chão, jardim, rua ─────────────────────────────────────────────
def altura(x, y):
    if y > 6.9 or abs(x + 0.6) < 0.7: return 0.0
    return 0.05 * (math.sin(x * 1.7 + 0.6) * math.sin(y * 1.3 + 1) + 0.5 * math.sin(x * 4.1) * math.sin(y * 3.7)) * min(1, (6.9 - y) / 0.8) * min(1, (abs(x + 0.6) - 0.7) / 0.7)


def terreno(N):
    mato = textura("mato", "withered_grass", 3.6, (0.34, 0.35, 0.28), rel=0.7, sujeira=0.6, suj_esc=0.5, rugos=1.0); pedra = textura("laje", "cobblestone_05", 2.0, (0.80, 0.78, 0.74), rel=1.6, sujeira=0.4, mundo=True); cal = textura("calcada", "plastered_wall_04", 1.6, (0.74, 0.72, 0.68), rel=1.4, sujeira=0.6, suj_esc=1.1); rua = textura("rua", "cobblestone_floor_04", 2.6, (0.62, 0.61, 0.60), rel=2.4, sujeira=0.4, suj_esc=0.5, rugos=0.55)
    N["jardim"] = grade("jardim", 130, 74, lambda u, v: (-11 + 19.5 * u, 6.95 * v, altura(-11 + 19.5 * u, 6.95 * v)), mato, None)
    caixa(34, 2.5, 0.12, -6, 8.3, 0.0, cal, 0.02); [caixa(34, 0.012, 0.004, -6, y, 0.119, M("breu"), 0) for y in (7.9, 8.75)]; [caixa(0.012, 2.5, 0.004, -20 + k * 1.25, 8.3, 0.119, M("breu"), 0) for k in range(24)]; caixa(34, 0.14, 0.15, -6, 9.60, -0.02, pedra, 0.02)
    caixa(40, 5.6, 0.06, -6, 12.3, -0.06, rua, 0); caixa(40, 1.6, 0.14, -6, 15.8, -0.02, cal, 0.02)
    # caminho de lajes: dos degraus ao portão
    rnd = random.Random(5); y = 3.0; laj = textura("lajes", "stone_wall_04", 1.3, (1.0, 0.97, 0.92), rel=0.8, sujeira=0.45, suj_esc=1.4, mundo=False)
    while y < 6.85:
        h = rnd.uniform(0.44, 0.62); w = rnd.uniform(0.46, 0.68); [caixa(b - a - 0.035, h - 0.04, 0.07, -0.6 + (a + b) / 2, y + h / 2, -0.018 + rnd.uniform(0, 0.012), laj, 0.018, rz=rnd.uniform(-2.5, 2.5)) for a, b in ((-0.62, -0.62 + w), (-0.62 + w, 0.62))]; y += h
    N["laje"] = laj


def jardim(N, denso=1.0):
    rnd = random.Random(21); g = vazio(nome="mato"); alto, baixo, erva, urt = [], [], [], []

    def livre(x, y): return abs(x + 0.6) > 1.04 and y > (2.55 if x < 0.3 else 2.25) and not (x < -3.9 and y < 3.45) and y < 6.72 and x > -10.5 and all((x - a) ** 2 + (y - b) ** 2 > r * r for a, b, r in LIVRES)
    for _ in range(int(2300 * denso)):
        x, y = rnd.uniform(-10.5, 7.2), rnd.uniform(2.3, 6.8)
        if not livre(x, y): continue
        den = 0.5 + 0.5 * math.sin(x * 1.1 + 2) * math.sin(y * 1.4 + x * 0.3); perto = min(1, (abs(x + 0.6) - 0.7) / 1.6); q = rnd.random()
        if q > (0.32 + 0.6 * den * (0.35 + 0.65 * perto)) * (0.45 if x > 1.6 and y < 5.4 else 1.0): continue
        p = (x, y, altura(x, y) - 0.01, rnd.uniform(0, 6.28)); cerca = y > 6.0 or x < -4 or den > 0.72
        (alto if cerca and rnd.random() < 0.75 else baixo).append((*p, rnd.uniform(1.3, 2.3) if cerca else rnd.uniform(1.0, 1.6)))
        if rnd.random() < 0.05: erva.append((*p, rnd.uniform(1.2, 2.2)))
        if rnd.random() < 0.05 and cerca: urt.append((*p, rnd.uniform(2.2, 4.0)))
    seco = (1.05, 1.02, 0.84); espalha("grass_medium_01", baixo, g, ("mid", "large", "small"), seco); espalha("grass_medium_02", alto, g, None, seco); espalha("weed_plant_02", erva, g, None, (0.7, 0.72, 0.6)); espalha("nettle_plant", urt, g, None, (0.6, 0.62, 0.5))
    espalha("shrub_02", [(-9.2, 5.4, -0.05, 0.4, 0.95), (-5.1, 4.2, -0.05, 2.0, 0.62), (5.9, 5.6, -0.05, 3.1, 0.7), (-9.9, 3.4, -0.05, 5.0, 1.1), (-3.6, 6.3, -0.03, 4.0, 0.42)], g, None, (0.62, 0.64, 0.52)); N["mato"] = g


def arvore(N, x=-3.75, y=4.85):
    """Árvore velha e pelada, com barba-de-velho nos galhos. Um galho baixo segura o balanço."""
    cu = bpy.data.curves.new("arvore", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1.0; cu.bevel_resolution = 4; cu.resolution_u = 3; rnd = random.Random(16); barbas = []; m = textura("casca_arv", "dirt_floor", 0.8, (0.62, 0.54, 0.45), rel=3.0, mundo=False, rugos=1.0)

    def ramo(p, d, r, comp, niv, seg=6):
        pts = [(p.copy(), r)]
        for i in range(seg):
            d = (d + Vector((rnd.gauss(0, 0.16), rnd.gauss(0, 0.16), rnd.gauss(0.02, 0.12)))).normalized(); p = p + d * comp / seg; r2 = r * (1 - 0.62 * (i + 1) / seg); pts.append((p.copy(), max(r2, 0.004)))
            if niv < 4 and i >= 1 and rnd.random() < (0.85 if niv < 2 else 0.6):
                e = (d + Vector((rnd.gauss(0, 0.75), rnd.gauss(0, 0.75), rnd.gauss(0.15, 0.45)))).normalized(); ramo(p.copy(), e, r2 * rnd.uniform(0.45, 0.72), comp * rnd.uniform(0.45, 0.72), niv + 1, 5)
            if niv >= 1 and p.z > 2.4 and rnd.random() < 0.17: barbas.append(p.copy())
        s = cu.splines.new("NURBS"); s.points.add(len(pts) - 1)
        for q, (c, ra) in zip(s.points, pts): q.co = (*c, 1); q.radius = ra
        s.use_endpoint_u = True; s.order_u = 3
    o = Vector((x, y, -0.1)); ramo(o, Vector((0.06, -0.03, 1)), 0.27, 2.6, 0, 6)
    for a, c, h in ((200, 2.6, 2.1), (95, 2.3, 2.3), (330, 2.4, 2.45), (150, 2.2, 2.2)): ramo(o + Vector((0.1, -0.02, h)), Vector((math.cos(rad(a)) * 0.75, math.sin(rad(a)) * 0.75, 0.75)).normalized(), 0.13, c, 1, 7)
    s = cu.splines.new("NURBS"); gal = [(0.02, 0, 2.05, 0.15), (0.35, 0.02, 2.62, 0.125), (0.9, 0.02, 2.95, 0.105), (1.5, -0.06, 3.08, 0.09), (2.15, -0.18, 3.14, 0.072), (2.75, -0.36, 3.26, 0.045), (3.2, -0.5, 3.5, 0.01)]; s.points.add(len(gal) - 1)
    for q, (dx, dy, z, r) in zip(s.points, gal): q.co = (x + dx, y + dy, z, 1); q.radius = r
    s.use_endpoint_u = True; s.order_u = 3; ramo(Vector((x + 2.1, y - 0.17, 3.14)), Vector((0.5, 0.4, 0.8)).normalized(), 0.045, 1.2, 2, 5); [ramo(o + Vector((0, 0, 0.12)), Vector((math.cos(a), math.sin(a), -0.16)), 0.12, 0.9, 5, 4) for a in (0.3, 1.7, 2.9, 4.2, 5.3)]
    for s in cu.splines:                                                                 # galho que entraria no telhado para antes dele
        ult = None
        for q in s.points:
            if ult is not None or (q.co.x < -2.75 and q.co.y < 3.75 and q.co.z > 3.55): ult = ult or q.co.copy(); q.co = ult; q.radius = 0.0
    barbas = [b for b in barbas if not (b.x < -2.65 and b.y < 3.85)]
    ob = bpy.data.objects.new("arvore", cu); bpy.context.scene.collection.objects.link(ob); cu.materials.append(m); N["arvore"] = ob; bm = pano("barba", (0.20, 0.205, 0.18), 1.0, 30, 0.3); gb = vazio(nome="barbas"); fio = bpy.data.curves.new("barbas", "CURVE"); fio.dimensions = "3D"; fio.bevel_depth = 0.009; fio.bevel_resolution = 1
    for p in barbas + [Vector((x + t, y + d, 3.06)) for t, d in ((0.7, 0.02), (1.15, 0.0), (2.62, -0.32), (2.85, -0.38))]:
        for _ in range(6):
            c = rnd.uniform(0.18, 0.75); q = p + Vector((rnd.gauss(0, 0.06), rnd.gauss(0, 0.06), 0)); s = fio.splines.new("POLY"); s.points.add(4)
            for k in range(5): s.points[k].co = (q.x + rnd.gauss(0, 0.012) * k, q.y + rnd.gauss(0, 0.012) * k, q.z - c * k / 4, 1); s.points[k].radius = 1 - 0.18 * k
    fb = bpy.data.objects.new("barbas", fio); bpy.context.scene.collection.objects.link(fb); fio.materials.append(bm); fb.parent = gb; N["barbas"] = gb
    # balanço: um pneu velho pintado de branco, como em todo quintal; eixo no galho, vai e vem ao longo de Y
    b = vazio(x + 2.30, y - 0.22, 3.10, 0, "balanco"); co = pano("corda", (0.42, 0.35, 0.24), 1.0, 200, 0.4); tubo([(0, 0, 0.09), (0.01, 0, -0.9), (0, 0, -1.84)], 0.021, co, b); torno([(0.03, 0), (0.042, 0.02), (0.042, 0.06), (0.03, 0.08)], 0, 0, -1.92, co, 10, b)
    def pneu(u, v):
        a, c = 2 * math.pi * u, 2 * math.pi * v; r = 0.305 + 0.105 * math.copysign(abs(math.cos(c)) ** 0.75, math.cos(c)); return (0.092 * math.copysign(abs(math.sin(c)) ** 0.8, math.sin(c)), r * math.sin(a), -2.24 + r * math.cos(a))
    grade("pneu", 44, 16, pneu, textura("pneu_branco", "worn_plaster_wall", 0.8, (0.92, 0.90, 0.84), rel=0.4, sujeira=0.55, suj_esc=3.0, mundo=False), b); N["balanco"] = b


# ── casa ──────────────────────────────────────────────────────────
def casa(N, gr):
    reb = textura("reboco", "damaged_plaster", 3.4, (0.96, 0.93, 0.86), rel=1.2, sujeira=0.6, suj_esc=0.45); bar = textura("barrado", "worn_plaster_wall", 2.2, (0.42, 0.40, 0.38), rel=1.0, sujeira=0.5); mad = madeira("mad_ext", (0.20, 0.125, 0.075), (0.10, 0.06, 0.036), rugos=0.7); lad = textura("ladrilho", "interior_tiles", 1.5, (0.66, 0.62, 0.58), rel=0.6, sujeira=0.6, suj_esc=1.2); cm = textura("mureta", "plastered_wall_04", 1.8, (0.80, 0.77, 0.71), rel=1.2, sujeira=0.6)
    parede_vao(-4.0, 0, 8.0, 0, 0, 4.1, reb, [(3.4 - 0.52, 3.4 + 0.52, PISO, PISO + 2.74), (6.6, 7.7, PISO + 0.9, PISO + 2.35)]); parede_vao(-4.0, -0.09, -4.0, 3.2, 0, 4.1, reb, [(1.10, 2.36, PISO + 0.82, PISO + 2.42)]); parede_vao(-9.5, 3.2, -3.91, 3.2, 0, 4.1, reb, [(2.0, 3.1, PISO + 0.9, PISO + 2.35)])
    caixa(12.1, 0.03, 0.82, 2.0, 0.10, 0, bar, 0.004); caixa(0.03, 3.3, 0.82, -3.90, 1.66, 0, bar, 0.004); caixa(5.6, 0.03, 0.82, -6.7, 3.305, 0, bar, 0.004)
    for (dx, dy, x, y) in ((12.1, 0.16, 2.0, 0.14), (0.16, 3.4, -3.86, 1.7), (5.7, 0.16, -6.7, 3.35)): caixa(dx, dy, 0.14, x, y, 3.82, cm, 0.03); caixa(dx * 1.0, dy * 1.6, 0.10, x, y, 4.0, cm, 0.03)
    for z in range(9): caixa(0.20 if z % 2 else 0.28, 0.02, 0.36, -4.02, 3.31, 0.84 + z * 0.335, cm, 0.01); caixa(0.02, 0.28 if z % 2 else 0.20, 0.36, -3.90, 3.18, 0.84 + z * 0.335, cm, 0.01)
    tel = textura("telhado", "roof_tiles_14", 2.0, (0.60, 0.55, 0.50), rel=2.0, sujeira=0.5, mundo=False)
    for (w, h, x, y, z, rx, rz) in ((13.2, 3.4, 2.4, -0.95, 4.72, -24, 0), (4.4, 2.6, -3.15, 1.3, 4.60, -24, -90), (6.8, 3.0, -7.0, 2.3, 4.72, -24, 0)): plano(w, h, x, y, z, tel, rx, rz)
    [caixa(0.07, 0.75, 0.10, x, 0.45, 4.06, mad, 0.004) for x in [-3.4 + 0.6 * k for k in range(19)]]; [caixa(0.75, 0.07, 0.10, -3.55, y, 4.06, mad, 0.004) for y in (0.3, 0.9, 1.5, 2.1, 2.7, 3.3)]; caixa(12.2, 0.05, 0.16, 2.0, 0.80, 4.05, mad, 0.004); caixa(0.05, 3.9, 0.16, -3.20, 1.9, 4.05, mad, 0.004)
    # alpendre
    caixa(10.4, 2.0, PISO, 1.2, 1.0, 0, lad, 0.01); caixa(10.4, 0.05, PISO - 0.02, 1.2, 2.02, 0, cm, 0.006); [caixa(1.5 + 0.0 * k, 0.31, PISO - 0.14 * (k + 1), -0.6, 2.16 + 0.31 * k, 0, lad, 0.012) for k in range(2)]
    for a, b in ((0.35, 6.3), (-4.0, -1.55)): caixa(b - a, 0.16, 0.50, (a + b) / 2, 1.92, PISO, cm, 0.01); caixa(b - a + 0.06, 0.24, 0.07, (a + b) / 2, 1.92, PISO + 0.50, cm, 0.015)
    for x in (0.30, -1.50): caixa(0.26, 0.26, 0.74, x, 1.92, PISO, cm, 0.015); caixa(0.32, 0.32, 0.07, x, 1.92, PISO + 0.74, cm, 0.02)
    modelo("planter_pot_clay", 0.30, 1.92, PISO + 0.81, 0, alt=0.26, tom=0.8); flor_seca(0.30, 1.92, PISO + 1.03, False, 11, 4, None, 1.5); modelo("planter_pot_clay", -1.50, 1.92, PISO + 0.81, 40, alt=0.26, tom=0.7); flor_seca(-1.50, 1.92, PISO + 1.03, False, 9, 7, None, 1.4)
    pf = porta("S", -0.6, 0, 0, 1.02, 2.30, mat=madeira("porta_ext", (0.17, 0.10, 0.06), (0.08, 0.048, 0.03), rugos=0.6), dobra=-1, luz=0.35); pf["g"].location = (-0.6, 0.02, PISO); N["porta"] = pf; caixa(1.25, 0.42, 0.03, -0.6, 0.42, PISO, pano("capacho", (0.16, 0.12, 0.08), 1.0, 60, 0.4), 0.004)
    # janela da Sala, no corpo que avança: cortina acesa por trás do vidro
    jz = PISO + 0.82; g = janela("W", 0, 0, 0, 1.24, 1.58, 0, 0.004, vidros=(2, 3), mat=madeira("esq_ext", (0.36, 0.34, 0.30), (0.26, 0.24, 0.21), rugos=0.7), grupo=gr["janela"]); g.location = (-3.93, 1.64, jz); vid = [o for o in g.children if o.name.startswith("vidraca")][0]; vid.data.materials[0] = luz_img("cortina_acesa", "janela_sala.png", 0.42); vid.lightgroup = gr["janela"]; N["vidraca"] = vid
    for s in (-1, 1):
        v = vazio(-3.86, 1.64 + s * 0.66, jz, 90 + s * 74, "veneziana"); [caixa(0.05, 0.03, 1.58, x, 0, 0, mad, 0.003, pai=v) for x in (0.03, 0.58)]; [caixa(0.6, 0.012, 0.05, 0.305, 0, 0.05 + k * 0.066, mad, 0, pai=v, rx=38) for k in range(23)]
    N["l_janela"] = area(-3.80, 1.64, jz + 0.85, 16, (1.0, 0.10, -0.42), 1.1, gr["janela"], (1.0, 0.80, 0.52), 1.4)


def muro(N):
    cm = textura("muro", "damaged_plaster", 2.6, (0.90, 0.87, 0.80), rel=1.6, sujeira=0.7, suj_esc=0.8); fe = liso("ferro_g", (0.030, 0.030, 0.032), 0.55, 0.3); my = 7.0
    for a, b in ((-5.45, -2.14), (0.94, 8.0)):
        caixa(b - a, 0.20, 0.82, (a + b) / 2, my, 0, cm, 0.01); caixa(b - a, 0.28, 0.07, (a + b) / 2, my, 0.82, cm, 0.02); n = int((b - a) / 0.135); cu = bpy.data.curves.new("grade", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.010; cu.bevel_resolution = 2
        for k in range(n + 1):
            x = a + (b - a) * k / n; s = cu.splines.new("POLY"); s.points.add(2)
            for q, (z, r) in zip(s.points, ((0.88, 1), (1.27, 1), (1.36, 0.05))): q.co = (x, my, z, 1); q.radius = r
        for z in (0.96, 1.20): s = cu.splines.new("POLY"); s.points.add(1); s.points[0].co = (a, my, z, 1); s.points[1].co = (b, my, z, 1)
        o = bpy.data.objects.new("grade", cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(fe)
    for x in (-1.97, 0.77, 3.3, 5.8, -5.35): alto = 1.72 if x in (-1.97, 0.77) else 1.42; caixa(0.36, 0.36, alto, x, my, 0, cm, 0.02); caixa(0.46, 0.46, 0.09, x, my, alto, cm, 0.03); torno([(0.15, 0), (0.17, 0.05), (0.10, 0.13), (0.02, 0.17)], x, my, alto + 0.09, cm, 20)
    # portão: duas folhas com o eixo na dobradiça
    N["folhas"] = []; g = modelo("large_iron_gate", -0.6, my, 0.06, 0, esc=(2.36 / 2.95, 1.0, 1.42 / 2.93)); bpy.context.view_layer.update()
    for o in [o for o in filhos(g) if o.type == "MESH" and o.get("peca", "") == "large_iron_gate"]: bpy.data.objects.remove(o, do_unlink=True)                 # o batente do modelo: já temos pilares
    for lado, s in (("left", -1), ("right", 1)):
        ps = [o for o in filhos(g) if lado in o.get("peca", "")]; cx = sum((o.matrix_world @ Vector(c)).x for o in ps for c in o.bound_box) / (8 * max(1, len(ps))); s = 1 if cx > -0.6 else -1; pv = vazio(-0.6 + s * 1.18, my, 0, 0, "folha_portao"); bpy.context.view_layer.update()
        for o in ps: mw = o.matrix_world.copy(); o.parent = pv; o.matrix_parent_inverse = Matrix(); o.matrix_basis = pv.matrix_world.inverted() @ mw
        pv["s"] = s; N["folhas"].append(pv)
    N["tranca"] = [o for o in filhos(g) if "bolt" in o.get("peca", "")]; tubo([(-0.68, my - 0.05, 0.98), (-0.52, my - 0.07, 0.93), (-0.50, my + 0.05, 0.99), (-0.70, my + 0.06, 0.92)], 0.011, liso("corrente", (0.16, 0.16, 0.16), 0.4, 0.6), None, "corrente", True); caixa(0.05, 0.025, 0.065, -0.60, my - 0.075, 0.86, M("latao"), 0.006, nome="cadeado")
    num = vazio(0.77, my - 0.19, 1.30, 0, "numero"); caixa(0.20, 0.012, 0.14, 0, 0, 0, liso("placa_n", (0.10, 0.13, 0.30), 0.3), 0.01, pai=num); papel_plano("numero14.png", 0, -0.008, 0.07, 0.18, 0.12, 90, 0, num) if os.path.isfile(os.path.join(TEX, "numero14.png")) else None
    caixa(0.14, 0.05, 0.24, 0.77, my + 0.20, 1.12, liso("interf", (0.30, 0.30, 0.30), 0.4), 0.008); torno([(0.022, 0), (0.022, 0.012)], 0.77, my + 0.228, 1.28, M("breu"), 14, rx=-90)


def camera_do_poste(N):
    """A câmera que filma você: presa com uma braçadeira no poste, apontada para a janela da guarita."""
    x, y, z = CAM0; g = vazio(nome="cam0"); c = camera_vigia(x, y, z, (GX1, 8.55, GZ + 1.28), esc=1.75); c.parent = g; fe = M("ferro"); vara((0.98, 8.05, z + 0.14), (x + 0.03, y, z + 0.14), 0.020, fe, g); vara((x + 0.03, y, z + 0.15), (x + 0.03, y, z + 0.06), 0.016, fe, g); torno([(0.050, 0), (0.078, 0.004), (0.078, 0.056), (0.050, 0.060)], 0.98, 8.05, z + 0.11, fe, 20, g)
    tubo([(x + 0.10, y, z), (x + 0.20, y - 0.02, z - 0.10), (0.93, 7.985, z - 0.42), (0.925, 7.98, 1.9), (0.92, 7.98, 0.75)], 0.009, M("breu"), g, "cabo"); [torno([(0.050, 0), (0.066, 0.002), (0.066, 0.026), (0.050, 0.028)], 0.98, 8.05, h, M("breu"), 16, g) for h in (1.0, 1.75, 2.35)]; N["cam0"] = g; return g


def rua(N, gr):
    """Poste, casas do outro lado, fios."""
    pl = modelo("street_lamp_01", 0.98, 8.05, 0.12, 0, alt=4.05, tom=0.6)
    vp, bp = luz_mat("vidro_poste", 2.6, (1.0, 0.84, 0.60)), luz_mat("bulbo_poste", 34, (1.0, 0.82, 0.55))
    for o in filhos(pl):
        o.visible_shadow = False; o.lightgroup = gr["poste"]
        for sl in o.material_slots:
            n = sl.material.name if sl.material else ""; troca = vp if "_glass" in n else (bp if "_bulb" in n else None)
            if troca: sl.link = "OBJECT"; sl.material = troca
    N["poste"] = pl; b = bola(0.10, 0.98, 8.05, 3.62, luz_mat("bulbo_poste", 34, (1.0, 0.82, 0.55)), seg=16); b.lightgroup = gr["poste"]; b.visible_shadow = False; N["bulbo"] = b; N["l_poste"] = ponto(0.98, 8.05, 3.55, 760, gr["poste"], 0.11, (1.0, 0.80, 0.52), "poste"); camera_do_poste(N); li = vazio(2.95, 7.44, 0.12, 200, "lixo"); modelo("metal_trash_can", 0, 0, 0, 0, pai=li, so="_rust"); N["lixo"] = li
    mu = textura("muro2", "worn_plaster_wall", 3.0, (0.62, 0.60, 0.56), rel=1.0, sujeira=0.6); esc = madeira("mad_viz", (0.13, 0.08, 0.05), (0.07, 0.045, 0.03)); caixa(15, 0.2, 1.9, -17.5, 16.7, 0, mu, 0.02); caixa(9.0, 0.3, 3.3, -4.2, 17.6, 0, textura("viz", "damaged_plaster", 3.0, (0.70, 0.67, 0.60), rel=1.0, sujeira=0.5), 0); caixa(12, 0.2, 1.9, 6.5, 16.7, 0, mu, 0.02)
    plano(9.8, 3.2, -4.2, 18.9, 4.0, M("breu"), 26, 0); caixa(9.6, 0.5, 0.12, -4.2, 17.4, 3.3, esc, 0.01); [caixa(1.0, 0.06, 1.3, x, 17.44, 1.0, esc, 0.01) for x in (-7.2, -1.2)]; caixa(0.95, 0.06, 2.2, -4.2, 17.44, 0.1, esc, 0.01); gz = vazio(nome="arvores_fundo"); espalha("shrub_02", [(-13.5, 18.0, 0.8, 1.0, 1.9), (-18, 18.2, 0.7, 2.6, 2.2), (-22, 17.8, 0.6, 4.0, 2.0), (4.2, 18.2, 0.8, 3.0, 2.0), (-10.4, 18.6, 1.0, 5.0, 1.8), (8.5, 18.4, 0.8, 0.2, 2.2)], gz, None, (0.62, 0.64, 0.52))
    cil(0.12, 7.5, -10.2, 15.4, 3.7, textura("poste_m", "worn_planks", 1.0, (0.5, 0.45, 0.4)), lados=12); caixa(0.10, 1.7, 0.12, -10.2, 15.4, 6.9, esc, 0.01); [tubo([(-10.2, 15.4 + d, 7.0), (0, 15.4 + d, 6.3), (12, 15.4 + d, 7.0)], 0.012, M("breu"), None, res=10) for d in (-0.7, 0, 0.7)]
    caixa(0.3, 0.2, 3.4, -13.8, 8.0, 0, mu, 0); caixa(0.25, 9.0, 2.1, -11.2, 3.0, 0, mu, 0.02)


# ── van ───────────────────────────────────────────────────────────
def van(N, gr, x0=-5.05, y0=9.62):
    """Furgão branco dos anos 80, frente para +X, portas laterais abertas para a casa."""
    g = vazio(x0, y0, 0, 0, "van"); N["van"] = g; C, La, Al = 4.45, 1.72, 1.98; br = textura("lataria", "worn_plaster_wall", 5.0, (0.98, 0.97, 0.95), rel=0.0, sujeira=0.35, suj_esc=1.0, rugos=0.32, mundo=False); vi = liso("vidro_van", (0.012, 0.014, 0.017), 0.06, brilho=0.8); bo = liso("borracha", (0.016, 0.016, 0.016), 0.8); cr = liso("cromo", (0.45, 0.45, 0.45), 0.25, 0.8); es = liso("van_dentro", (0.055, 0.052, 0.050), 0.8); px0, px1 = 1.26, 3.02
    caixa(C, La, 0.10, C / 2, La / 2, 0.32, es, 0.02, pai=g)
    for a, b in ((0.0, px0), (px1, C)): caixa(b - a, 0.05, 0.72, (a + b) / 2, 0.025, 0.36, br, 0.018, pai=g); caixa(b - a, 0.05, 0.14, (a + b) / 2, 0.05, 1.72, br, 0.02, pai=g)
    for a, b in ((0.0, 0.12), (1.12, px0), (px1, 3.12), (4.22, C)): caixa(b - a, 0.05, 0.72, (a + b) / 2, 0.035, 1.04, br, 0.012, pai=g)
    for a, b in ((0.12, 1.12), (3.12, 4.22)): caixa(b - a, 0.02, 0.62, (a + b) / 2, 0.045, 1.10, vi, 0.004, pai=g)
    caixa(px1 - px0, 0.05, 0.12, (px0 + px1) / 2, 0.05, 1.74, br, 0.01, pai=g); caixa(C, 0.05, 1.50, C / 2, La - 0.025, 0.36, br, 0.02, pai=g); [caixa(0.05, La - 0.06, h, x, La / 2, z, m, 0.02, pai=g) for x, z, h, m in ((0.025, 0.36, 0.76, br), (0.03, 1.12, 0.60, vi), (0.03, 1.70, 0.18, br), (C - 0.02, 0.36, 0.70, br))]
    fv = caixa(0.04, La - 0.10, 0.80, C - 0.10, La / 2, 1.04, vi, 0.01, ry=-14, pai=g); grade("teto_van", 30, 18, lambda u, v: (C * u - 0.02 - 0.16 * max(0, u - 0.93) / 0.07, La * v, 1.84 + 0.13 * (1 - abs(2 * v - 1) ** 3.2) * (1 - abs(2 * u - 1) ** 9)), br, g, 0.02)
    caixa(C + 0.02, 0.012, 0.035, C / 2, -0.004, 1.00, liso("friso", (0.12, 0.12, 0.13), 0.4), 0.003, pai=g); [caixa(0.12, La + 0.06, 0.16, x, La / 2, 0.36, cr, 0.03, pai=g) for x in (-0.05, C + 0.04)]; [torno([(0.10, 0), (0.09, 0.03)], C + 0.0, y, 0.78, liso("farol", (0.62, 0.62, 0.60), 0.15), 20, g, ry=90) for y in (0.24, La - 0.24)]
    for x in (0.82, C - 0.80):
        for y in (0.07, La - 0.09): torno([(0.17, -0.09), (0.31, -0.10), (0.335, -0.06), (0.335, 0.06), (0.31, 0.10), (0.17, 0.09)], x, y, 0.33, bo, 28, g, rx=90); torno([(0.17, 0), (0.13, 0.03), (0.02, 0.05)], x, y - 0.085 if y < 1 else y + 0.085, 0.33, cr, 22, g, rx=90)
        torno([(0.41, -0.02), (0.41, 0.02)], x, 0.004, 0.36, M("breu"), 26, g, rx=90)
    for x, s, d in ((px0, -1, 158), (px1, 1, 22)):                                      # as duas folhas abertas contra a lataria
        p = vazio(x, -0.01, 0.36, d, "porta_van", g); w = (px1 - px0) / 2 - 0.01; caixa(w, 0.045, 0.72, w / 2, 0, 0, br, 0.015, pai=p); caixa(w, 0.045, 0.12, w / 2, 0, 1.34, br, 0.015, pai=p); [caixa(0.09, 0.045, 0.66, q, 0, 0.70, br, 0.01, pai=p) for q in (0.045, w - 0.045)]; caixa(w - 0.16, 0.012, 0.62, w / 2, 0, 0.72, vi, 0, pai=p)
    papel_plano("veu_van.png", 0.62, -0.006, 0.73, 1.02, 0.30, 90, 0, g) if os.path.isfile(os.path.join(TEX, "veu_van.png")) else None
    caixa(px1 - px0 + 0.3, 0.42, 0.10, (px0 + px1) / 2, 0.77, 0.74, es, 0.02, pai=g); caixa(px1 - px0 + 0.3, 0.06, 0.6, (px0 + px1) / 2, 1.04, 0.86, es, 0.02, pai=g); caixa(px1 - px0 + 0.3, 0.34, 0.31, (px0 + px1) / 2, 0.80, 0.42, es, 0.01, pai=g); N["l_van"] = ponto(x0 + 2.15, y0 + 0.30, 1.72, 3.2, gr["van"], 0.05, (0.95, 0.97, 1.0)); N["ocup"] = []; ys = 0.80
    # da janela da guarita só se vê o terceiro do banco: é esse que virou a cabeça para você (v0)
    for k in range(4): f = figura("lavador_fila", x0 + (px0 + px1) / 2 + (k - 1.5) * 0.47, y0 + ys + (0, 0.02, -0.01, 0.015)[k], 0.42, (2, -2, 1, -3)[k], int(k != 2)); f.scale = ((0.88, 0.88, 0.88), (0.86, 0.86, 0.855), (0.885, 0.885, 0.885), (0.87, 0.87, 0.862))[k]; N["ocup"].append(f)      # os pés no assoalho, os joelhos juntos: cabem os quatro
    N["van_x"] = (x0 + px0, x0 + px1, y0); return g


# ── guarita ───────────────────────────────────────────────────────
def guarita(N, gr, dentro=True, energia=9.0):
    """Cabine de alvenaria: janela grande e porta viradas para o portão (+X); a mesa fica no fundo (−X)."""
    ex = textura("gua_fora", "damaged_plaster", 2.2, (0.86, 0.85, 0.80), rel=1.4, sujeira=0.6, suj_esc=0.8); den = textura("gua_dentro", "worn_plaster_wall", 1.9, (0.72, 0.72, 0.60), rel=0.8, sujeira=0.55, suj_esc=0.9); md = madeira("mad_gua", (0.24, 0.15, 0.09), (0.13, 0.08, 0.05), rugos=0.6); A = 2.55; w = GY1 - GY0; jy0, jy1, jz0, jz1, py0, py1, pz1 = 8.06, 9.34, GZ + 0.62, GZ + 1.92, 7.36, 7.94, GZ + 1.98
    N["gua"] = dict(jy0=jy0, jy1=jy1, jz0=jz0, jz1=jz1, py0=py0, py1=py1, pz1=pz1); caixa(2.36, 2.36, GZ + 0.02, (GX0 + GX1) / 2, (GY0 + GY1) / 2, 0, textura("gua_piso", "old_linoleum_flooring_01", 1.2, (0.55, 0.52, 0.48), rel=0.4, sujeira=0.6, suj_esc=1.5), 0)
    fur = [(py0 - GY0, py1 - GY0, 0, pz1), (jy0 - GY0, jy1 - GY0, jz0, jz1)]
    for m, d in ((ex, 0.035), (den, -0.035)): parede_vao(GX1 + d, GY0, GX1 + d, GY1, 0, A, m, fur, 0.07)
    for (a, b, c, e, fu) in ((GX0, GY0, GX1, GY0, [(0.95, 1.55, GZ + 1.15, GZ + 1.80)]), (GX0, GY1, GX1, GY1, []), (GX0, GY0, GX0, GY1, [])):
        n = Vector((e - b, -(c - a), 0)).normalized() * 0.035; s = -1 if (b == GY1 and e == GY1) or (a == GX0 and c == GX0) else 1
        for m, d in ((ex, s), (den, -s)): parede_vao(a + n.x * d, b + n.y * d, c + n.x * d, e + n.y * d, 0, A, m, fu, 0.07)
    lj = caixa(2.86, 2.86, 0.13, (GX0 + GX1) / 2 + 0.05, (GY0 + GY1) / 2, A, ex, 0.02); caixa(2.10, 2.10, 0.02, (GX0 + GX1) / 2, (GY0 + GY1) / 2, A - 0.022, den, 0); N["laje_gua"] = lj
    # janela: caixilho e vidro
    cx = GX1; jm = (jy0 + jy1) / 2; [caixa(0.17, 0.06, jz1 - jz0 + 0.12, cx, y, jz0 - 0.06, md, 0.006) for y in (jy0, jy1)]; [caixa(0.19, jy1 - jy0 + 0.12, 0.06, cx, jm, z, md, 0.006) for z in (jz0 - 0.06, jz1)]; caixa(0.05, 0.035, jz1 - jz0, cx, jm + 0.02, jz0, md, 0.004); vd = plano(jy1 - jy0, jz1 - jz0, cx + 0.01, jm, (jz0 + jz1) / 2, vidro(), 90, 90); vd.visible_shadow = False; N["vidro_gua"] = vd; caixa(0.26, jy1 - jy0 + 0.2, 0.035, cx - 0.10, jm, jz0 - 0.065, md, 0.008)
    # porta com postigo e maçaneta
    pc = (py0 + py1) / 2; [caixa(0.16, 0.05, pz1 - GZ + 0.05, cx, y, GZ, md, 0.006) for y in (py0 - 0.02, py1 + 0.02)]; caixa(0.16, py1 - py0 + 0.09, 0.06, cx, pc, pz1, md, 0.006); po = vazio(cx - 0.02, py0, GZ, 0, "porta_gua"); N["porta_gua"] = po; pm = textura("porta_gua_m", "worn_planks", 1.3, (0.60, 0.62, 0.55), rel=0.8, sujeira=0.5, mundo=False); lp = py1 - py0
    for z0, z1, a, b in ((0.01, 1.18, 0, lp), (1.62, pz1 - GZ - 0.01, 0, lp), (1.18, 1.62, 0, 0.13), (1.18, 1.62, lp - 0.13, lp)): caixa(0.038, b - a, z1 - z0, 0, (a + b) / 2, z0, pm, 0.004, pai=po)
    vp = plano(lp - 0.26, 0.44, 0, lp / 2, 1.40, vidro(), 90, 90, po); vp.visible_shadow = False; N["vidro_porta"] = vp
    for s in (-1, 1): mc = vazio(s * 0.035, lp - 0.075, 0.98, 0, "macaneta", po); torno([(0.026, 0), (0.024, 0.010), (0.010, 0.014), (0.010, 0.040)], 0, 0, 0, M("latao"), 18, mc, ry=90 * s); tubo([(s * 0.036, 0, 0), (s * 0.044, -0.02, 0), (s * 0.044, -0.115, -0.004)], 0.0095, M("latao"), mc); caixa(0.006, 0.045, 0.19, s * 0.035, lp - 0.075, 0.88, M("latao"), 0.003, pai=po); N["macaneta" if s < 0 else "macaneta_f"] = mc                          # a chapa é da porta: só a alavanca gira
    if dentro: interior(N, gr, energia)


def monitor_tubo(x, y, z, rz, pai=None):
    """Monitor de vigilância de tubo, 14 polegadas. A tela é a peça 'tela'."""
    g = vazio(x, y, z, rz, "monitor", pai); pl = liso("plast_m", (0.10, 0.10, 0.098), 0.55); caixa(0.40, 0.24, 0.345, 0, 0, 0.02, pl, 0.016, pai=g); caixa(0.30, 0.20, 0.27, 0, 0.21, 0.05, pl, 0.03, pai=g); [caixa(0.05, 0.05, 0.02, sx * 0.14, sy * 0.08, 0, M("breu"), 0.003, pai=g) for sx in (-1, 1) for sy in (-1, 1)]
    caixa(0.345, 0.012, 0.268, -0.0, -0.122, 0.075, M("breu"), 0.012, pai=g); t = grade("tela", 16, 12, lambda u, v: ((u - 0.5) * 0.315, -0.126 - 0.014 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2), 0.09 + v * 0.237), luz_mat("tela_acesa", 0.9, (0.80, 0.88, 0.92)), g, 0); [torno([(0.011, 0), (0.010, 0.012)], 0.06 + k * 0.034, -0.120, 0.045, M("ferro"), 14, g, rx=90) for k in range(4)]; b = bola(0.004, -0.165, -0.122, 0.045, luz_mat("led", 18, (1, 0.12, 0.08)), pai=g, seg=8); return g, t


def moldura_tubo(a, b, A, B, y0, fundo, mat, pai, x=0.0, z=0.0):
    """Moldura de tubo de imagem: retângulo por fora, cantos redondos por dentro, descendo até o vidro. a, b = meia largura e meia altura da imagem; A, B = as de fora."""
    def se(p, q, n, t): c, s = math.cos(t), math.sin(t); k = (abs(c / p) ** n + abs(s / q) ** n) ** (-1.0 / n); return k * c, k * s
    eta = lambda t: math.atan2(b * math.sin(t), a * math.cos(t)); perf = ((A, B, 40, 0.0), (A - 0.003, B - 0.003, 34, -0.003), (a + 0.016 * A / 0.33, b + 0.016 * A / 0.33, 9, -0.003), (a + 0.010 * A / 0.33, b + 0.010 * A / 0.33, 8, 0.0), (a, b, 7, fundo))

    def f(u, v): p = perf[min(len(perf) - 1, int(round(v * (len(perf) - 1))))]; X, Z = se(p[0], p[1], p[2], eta(2 * math.pi * u)); return (x + X, y0 + p[3], z + Z)
    return grade("moldura_tubo", 200, len(perf) - 1, f, mat, pai, 0, False)


def tubo_imagem(larg, alt, L, H, prof, sobe, pai, x, z, nome, bojo, pl, mat):
    """Um monitor: caixa, moldura funda e o vidro abaulado (a peça `nome`). (x, z) = o meio da imagem; `sobe` = quanto a imagem fica acima do meio da caixa. A frente é −Y, em y = 0."""
    zc = z - sobe; f = 0.030 * L / 0.66 + 0.004; moldura_tubo(larg / 2, alt / 2, L / 2, min(H / 2 - sobe, H / 2 + sobe), 0.0, f, pl, pai, x, z)
    if sobe: caixa(L, 0.02, 2 * sobe, x, 0.010, z - H / 2 + sobe - sobe - 0.0, pl, 0.002, pai=pai)
    [caixa(L, 0.10 * prof / 0.34, 0.008, x, 0.05 * prof / 0.34, h, pl, 0.002, pai=pai) for h in (zc - H / 2, zc + H / 2 - 0.008)]; [caixa(0.008, 0.10 * prof / 0.34, H, x + s * (L / 2 - 0.004), 0.05 * prof / 0.34, zc - H / 2, pl, 0.002, pai=pai) for s in (-1, 1)]; caixa(L - 0.006, prof * 0.86, H - 0.006, x, prof * 0.14 + prof * 0.43, zc - H / 2 + 0.003, pl, 0.006, pai=pai)
    return grade(nome, 28, 16, lambda u, v: (x + (u - 0.5) * (larg + 0.012), f - bojo * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2), z + (v - 0.5) * (alt + 0.012)), mat, pai, 0)


def posto(N, gr, x, y, z, rz, pai, tela=None, minis=None):
    """O posto de vigia: a tela grande no meio e doze telinhas em duas colunas, numa estante de cantoneira; a etiqueta e os botões de cada uma ficam do lado de fora. Com a grande, são treze telas.
    tela e minis = os materiais acesos; a última telinha é a de reserva e fica apagada."""
    g = vazio(x, y, z, rz, "posto", pai); pl = liso("plast_m", (0.105, 0.105, 0.102), 0.50, brilho=0.4); cz = liso("plast_c", (0.052, 0.054, 0.055), 0.42, brilho=0.4); pa = liso("painel_m", (0.040, 0.041, 0.042), 0.6); fe = liso("metal_cz", (0.20, 0.21, 0.20), 0.5, 0.2); L, H, w, h = 0.62, 0.44, 0.56, 0.315; zc = 0.1035 + h / 2
    ac = luz_mat("tela_acesa", 0.9, (0.80, 0.88, 0.92)); re = liso("tela_reserva", (0.012, 0.014, 0.016), 0.12, brilho=0.6); base_ = 0.018; caixa(L + 0.333, 0.36, base_, 0, 0.18, 0, fe, 0.003, pai=g)
    N["quadros_tela"] = [(0.0, zc, w / 2, h / 2, 0.022)]; N["tela"] = _tela_grande(g, w, h, L, H, zc, pl, tela or ac); N["tela"].lightgroup = gr["guarita"]; caixa(0.575, 0.006, 0.060, 0, -0.001, 0.0265, pa, 0.003, pai=g)
    [torno([(0.0045, 0), (0.004, 0.0015), (0.001, 0.002)], sx * 0.2985, -0.001, 0.0565 + sz * 0.022, M("ferro"), 10, g, rx=90) for sx in (-1, 1) for sz in (-1, 1)]; b = bola(0.0035, 0.2985, -0.002, 0.0565, luz_mat("led", 18, (1, 0.12, 0.08)), pai=g, seg=8); b.lightgroup = gr["guarita"]
    N["minis"] = []; cx = L / 2 + 0.010 + 0.075; [caixa(0.008, 0.012, 0.462, s * (cx + t * 0.0785), 0.007, 0, fe, 0.001, pai=g) for s in (-1, 1) for t in (-1, 1)]; PASSO = 0.0737; mw, mh = 0.1000, 0.0563; et_x = 0.4538
    for k in range(12):
        s = -1 if k < 6 else 1; i = k % 6; z0 = base_ + 0.003 + (5 - i) * PASSO; xm = s * 0.3798; zm = z0 + 0.0365; caixa(0.152, 0.16, 0.0022, s * cx, 0.085, z0 - 0.0022, fe, 0, pai=g)
        t = tubo_imagem(mw, mh, 0.1165, 0.0705, 0.150, 0.0, g, xm, zm, "mini", 0.0030, cz, (minis or {}).get(TELAS[k], ac) if k < len(TELAS) else re); t.lightgroup = gr["guarita"]; N["minis"].append(t); N["quadros_tela"].append((xm, zm, mw / 2, mh / 2, 0.030 * 0.1165 / 0.66 + 0.004))
        caixa(0.0310, 0.120, 0.0700, s * et_x, 0.0625, z0 + 0.0002, cz, 0.0015, pai=g); et = os.path.join(TEX, f"etiq_{k}.png")
        if os.path.isfile(et): papel_plano(f"etiq_{k}.png", s * et_x, 0.0018, zm + 0.0125, 0.0280, 0.0210, 90, 0, g)
        [torno([(0.0042, 0), (0.0038, 0.005)], s * et_x + (q - 0.5) * 0.0145, 0.0025, zm - 0.0150, M("ferro"), 12, g, rx=90) for q in range(2)]; [torno([(0.0014, 0), (0.0010, 0.0008)], s * et_x + (q - 0.5) * 0.0250, 0.0025, zm + (r_ - 0.5) * 0.0630, M("ferro"), 8, g, rx=90) for q in range(2) for r_ in range(2)]
    [tubo([(s * 0.30, 0.36, 0.30 - 0.05 * j), (s * (0.36 + 0.03 * j), 0.40, 0.14 - 0.02 * j), (s * (0.44 + 0.04 * j), 0.37, 0.012)], 0.0045, M("breu"), g) for s in (-1, 1) for j in range(3)]; N["monitor"] = g; return g


def _tela_grande(g, w, h, L, H, zc, pl, mat):
    """A tela principal: imagem larga, faixa de comandos embaixo."""
    f = 0.022; bo = 0.028; zb = 0.020; moldura_tubo(w / 2, h / 2, L / 2, h / 2 + bo, 0.0, f, pl, g, 0, zc); caixa(L, 0.02, zc - h / 2 - bo - zb + 0.012, 0, 0.0105, zb, pl, 0.002, pai=g); z1 = zc + h / 2 + bo
    [caixa(L, 0.10, 0.010, 0, 0.05, q, pl, 0.003, pai=g) for q in (zb, z1 - 0.010)]; [caixa(0.010, 0.10, z1 - zb, s * (L / 2 - 0.005), 0.05, zb, pl, 0.003, pai=g) for s in (-1, 1)]; caixa(L - 0.008, 0.24, z1 - zb - 0.008, 0, 0.17, zb + 0.004, pl, 0.010, pai=g)
    return grade("tela", 40, 24, lambda u, v: ((u - 0.5) * (w + 0.016), f - 0.012 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2), zc + (v - 0.5) * (h + 0.016)), mat, g, 0)


def interior(N, gr, energia):
    """Mesa de trabalho do vigia: tudo que se toca está aqui."""
    md = textura("mesa_gua", "brown_planks_03", 1.6, (0.62, 0.50, 0.40), rel=0.5, sujeira=0.35, giro=90); fe = liso("metal_cz", (0.20, 0.21, 0.20), 0.5, 0.2); mz = GZ + 0.74; cx = GX0 + 0.37; g = vazio(nome="interior"); caixa(0.66, 2.10, 0.035, cx, 8.35, mz - 0.035, md, 0.004, pai=g); caixa(0.02, 2.10, 0.10, cx + 0.31, 8.35, mz - 0.14, md, 0.003, pai=g); [caixa(0.05, 0.05, mz - GZ - 0.03, x, y, GZ, md, 0.004, pai=g) for x in (GX0 + 0.09, GX0 + 0.64) for y in (7.36, 9.34)]; gav = caixa(0.52, 0.42, 0.56, cx - 0.03, 9.10, GZ + 0.10, fe, 0.008, pai=g)
    acesas = {c: luz_img("mini_" + c, "tela_%s.png" % c, 1.15, (0.86, 0.93, 1.0)) for c in TELAS if os.path.isfile(os.path.join(TEX, "tela_%s.png" % c))}; posto(N, gr, GX0 + 0.43, 8.36, mz, 90, g, acesas.get("vo"), acesas); N["l_tela"] = area(GX0 + 0.50, 8.36, mz + 0.27, 3.0, (1, 0, -0.05), 0.5, gr["guarita"], (0.72, 0.86, 1.0)); N["l_tela"].visible_glossy = False
    r = modelo("vintage_radio_transceiver", GX0 + 0.27, 7.665, mz, 82, larg=0.40, pai=g); N["radio"] = r
    N["tel"] = _telefone(GX0 + 0.24, 9.16, mz, 78, g)
    l = modelo("desk_lamp_arm_01", GX0 + 0.17, 7.425, mz, -8, alt=0.50, pai=g); N["lumin"] = l; N["l_mesa"] = foco(GX0 + 0.28, 7.47, mz + 0.45, energia * 3.2, (GX0 + 0.50, 7.66, mz), 118, gr["guarita"], 0.03, (1.0, 0.76, 0.46), 0.7); N["l_teto"] = ponto((GX0 + GX1) / 2 - 0.25, 8.35, 2.30, energia, gr["guarita"], 0.05, (1.0, 0.80, 0.55)); torno([(0.05, 0), (0.05, 0.02), (0.02, 0.05)], (GX0 + GX1) / 2 - 0.25, 8.35, 2.48, M("breu"), 16, g); b = bola(0.033, (GX0 + GX1) / 2 - 0.25, 8.35, 2.42, luz_mat("bulbo_gua", 26, (1.0, 0.80, 0.52)), sz=1.25, pai=g, seg=14); b.lightgroup = gr["guarita"]; b.visible_shadow = False; b.visible_glossy = False
    for o in filhos(l): o.visible_shadow = False
    # papéis: manual, pasta, foto, livro de ponto
    N["manual"] = _fichario(GX0 + 0.545, 7.665, mz, 84, g); N["pasta"] = _pasta(GX0 + 0.535, 9.03, mz, 97, g)
    tm = liso("garrafa", (0.30, 0.055, 0.04), 0.35, brilho=0.6); torno([(0.052, 0), (0.054, 0.02), (0.054, 0.21), (0.040, 0.235)], GX0 + 0.13, 8.95, mz, tm, 26, g); torno([(0.042, 0), (0.042, 0.055), (0.036, 0.062)], GX0 + 0.13, 8.95, mz + 0.235, M("louca"), 22, g); torno([(0.034, 0), (0.037, 0.075), (0.034, 0.075), (0.030, 0.012)], GX0 + 0.27, 8.945, mz, M("louca"), 22, g); torno([(0.032, 0), (0.032, 0.002)], GX0 + 0.27, 8.945, mz + 0.060, liso("cafe", (0.03, 0.015, 0.008), 0.1, brilho=0.7), 20, g); tubo([(GX0 + 0.305, 8.95, mz + 0.06), (GX0 + 0.328, 8.955, mz + 0.045), (GX0 + 0.305, 8.95, mz + 0.018)], 0.005, M("louca"), g)
    if os.path.isfile(os.path.join(TEX, "aviso_1.png")): papel_plano("aviso_1.png", GX0 + 0.565, 8.545, mz + 0.0012, 0.148, 0.205, 0, 82, g); caneta = tubo([(GX0 + 0.53, 8.65, mz + 0.006), (GX0 + 0.58, 8.66, mz + 0.006), (GX0 + 0.655, 8.675, mz + 0.006)], 0.0042, liso("caneta", (0.03, 0.05, 0.16), 0.3, brilho=0.6), g)
    # parede do fundo: calendário, planta da casa, quadro de avisos, interfone e quadro de luz
    xw = GX0 + 0.078; cort = textura("cortica", "dirt_floor", 0.5, (1.1, 0.85, 0.6), mundo=False); qc = vazio(xw, 8.36, GZ + 1.44, 90, "avisos", g); caixa(0.86, 0.02, 0.50, 0, 0, 0, cort, 0.002, pai=qc); [caixa(*d, 0, -0.004, z, md, 0.004, pai=qc) for d, z in (((0.92, 0.035, 0.03), -0.03), ((0.92, 0.035, 0.03), 0.50))]; [caixa(0.03, 0.035, 0.53, s * 0.445, -0.004, -0.015, md, 0.004, pai=qc) for s in (-1, 1)]
    for arq, x, z, w, h, r_ in (("planta_mesa.png", -0.22, 0.27, 0.34, 0.36, 2), ("aviso_1.png", 0.12, 0.34, 0.17, 0.23, -4), ("aviso_2.png", 0.31, 0.30, 0.15, 0.20, 3), ("aviso_3.png", 0.20, 0.12, 0.16, 0.11, 6)):
        if os.path.isfile(os.path.join(TEX, arq)): q = papel_plano(arq, x, -0.013, z, w, h, 90, 0, qc); q.rotation_euler[1] = rad(r_); bola(0.007, x, -0.02, z + h * 0.44, liso("tacha", (0.5, 0.06, 0.05), 0.3), pai=qc, seg=8)
    if os.path.isfile(os.path.join(TEX, "calendario.png")): papel_plano("calendario.png", xw + 0.004, 9.12, GZ + 1.66, 0.30, 0.42, 90, 90, g)
    it = vazio(xw, 9.12, GZ + 1.06, 90, "interfone", g); N["interfone"] = it; caixa(0.17, 0.045, 0.30, 0, -0.022, 0, liso("interf_i", (0.42, 0.41, 0.37), 0.45), 0.012, pai=it); caixa(0.115, 0.006, 0.085, 0, -0.046, 0.185, liso("telinha", (0.03, 0.035, 0.04), 0.08, brilho=0.8), 0.004, pai=it); [caixa(0.09, 0.004, 0.004, 0, -0.046, 0.15 - k * 0.012, M("breu"), 0, pai=it) for k in range(6)]; [torno([(0.014, 0), (0.013, 0.010)], x, -0.045, 0.045, liso(n, c, 0.4), 16, it, rx=90) for x, n, c in ((-0.04, "bt_v", (0.10, 0.30, 0.10)), (0.04, "bt_r", (0.42, 0.05, 0.04)))]
    ql = vazio(xw, 7.62, GZ + 1.32, 90, "quadro_luz", g); N["quadro"] = ql; caixa(0.36, 0.09, 0.48, 0, -0.045, 0, fe, 0.008, pai=ql); caixa(0.32, 0.012, 0.44, 0, -0.095, 0.02, liso("metal_cz2", (0.27, 0.28, 0.265), 0.5, 0.2), 0.004, pai=ql); caixa(0.03, 0.02, 0.05, 0.125, -0.105, 0.21, M("breu"), 0.003, pai=ql); [cil(0.012, 0.7, x, -0.04, 0.80, fe, pai=ql) for x in (-0.09, 0.02)]
    if os.path.isfile(os.path.join(TEX, "perigo.png")): papel_plano("perigo.png", 0.0, -0.103, 0.30, 0.13, 0.13, 90, 0, ql)
    ch = vazio(xw, 7.90, GZ + 1.20, 90, "chaves", g); caixa(0.20, 0.015, 0.06, 0, 0, 0, md, 0.004, pai=ch); [(tubo([((k - 1) * 0.06, -0.012, 0.02), ((k - 1) * 0.06, -0.03, 0.012), ((k - 1) * 0.06, -0.03, 0.03)], 0.002, M("latao"), ch), torno([(0.014, 0), (0.014, 0.003)], (k - 1) * 0.06, -0.026, -0.012, M("latao"), 14, ch, rx=90), caixa(0.007, 0.003, 0.045, (k - 1) * 0.06, -0.026, -0.068, M("latao"), 0, pai=ch)) for k in (0, 2)]
    N["interior"] = g


def cadeira(N, x, y, rz=90, bilhete=True):
    """Cadeira de escritório velha. O bilhete do Doze está colado nas costas, do lado que você nunca vê."""
    g = vazio(x, y, GZ + 0.02, rz, "cadeira_gua"); co = textura("courvin", "dark_wooden_planks", 1.0, (0.20, 0.20, 0.21), rel=0.4, sujeira=0.3, mundo=False, rugos=0.5); fe = liso("ferro_c", (0.05, 0.05, 0.05), 0.4, 0.6); caixa(0.46, 0.45, 0.075, 0, 0, 0.42, co, 0.03, pai=g); enc = vazio(0, 0.21, 0.47, 0, "encosto", g); enc.rotation_euler[0] = rad(-9); caixa(0.44, 0.055, 0.42, 0, 0.0, 0.13, co, 0.035, pai=enc); caixa(0.05, 0.02, 0.24, 0, 0.0, -0.05, fe, 0.004, pai=enc); cil(0.025, 0.36, 0, 0, 0.24, fe, pai=g)
    for k in range(5): a = rad(72 * k + 20); tubo([(0, 0, 0.09), (math.cos(a) * 0.14, math.sin(a) * 0.14, 0.085), (math.cos(a) * 0.27, math.sin(a) * 0.27, 0.055)], 0.016, fe, g); bola(0.026, math.cos(a) * 0.27, math.sin(a) * 0.27, 0.026, M("breu"), pai=g, seg=12)
    if bilhete: b = papel_plano("bilhete12.png", 0.03, 0.036, 0.36, 0.17, 0.12, 90, 180, enc); b.rotation_euler[1] = rad(-5); N["bilhete"] = b
    N["cadeira"] = g; return g


def _telefone(x, y, z, rz, pai):
    from mobilia import telefone
    t = telefone(x, y, z, rz)["g"]; t.parent = pai; return t


def _fichario(x, y, z, rz, pai):
    g = vazio(x, y, z, rz, "manual", pai); caixa(0.24, 0.31, 0.030, 0, 0, 0, liso("capa_man", (0.055, 0.085, 0.06), 0.6), 0.005, pai=g); caixa(0.225, 0.295, 0.022, 0.004, 0, 0.004, M("papel"), 0.001, pai=g)
    if os.path.isfile(os.path.join(TEX, "capa_manual.png")): papel_plano("capa_manual.png", 0, 0, 0.0312, 0.225, 0.295, 0, 0, g)
    return g


def _pasta(x, y, z, rz, pai):
    g = vazio(x, y, z, rz, "pasta", pai); caixa(0.27, 0.35, 0.006, 0, 0, 0, liso("cartolina", (0.55, 0.42, 0.25), 0.9), 0.001, pai=g)
    if os.path.isfile(os.path.join(TEX, "capa_pasta.png")): papel_plano("capa_pasta.png", 0, 0, 0.0068, 0.27, 0.35, 0, 0, g)
    f = vazio(0.035, -0.035, 0.0095, -9, "foto_mesa", g); caixa(0.155, 0.175, 0.0015, 0, 0, 0, M("papel"), 0, pai=f); plano(0.142, 0.160, 0, 0, 0.0021, foto_mat("foto79", os.path.join(REFS, "historia", "foto_1979_frente.webp"), None, "UV", "FLAT", 0.9, 0.35), 0, 0, f, "img_foto"); g["foto"] = 1; return g


def sem_vidro(N):
    """De fora, o vidro só traz granulado: o ruído dele não se limpa."""
    esconde(N["vidro_gua"], N["vidro_porta"])


def mundo_noite(forca=0.05): mundo(forca, (0.60, 0.62, 0.66))


def tudo(N, grupos=GRUPOS_EXT, mato=1.0, energia_gua=9.0, ocupado=True):
    terreno(N); jardim(N, mato); arvore(N); casa(N, grupos); muro(N); rua(N, grupos); van(N, grupos); guarita(N, grupos, True, energia_gua); cadeira(N, GX0 + 1.18, 8.36, 90 + 180)
    if ocupado: N["vigia"] = figura("vigia", GX0 + 1.17, 8.36, GZ + 0.02, 270, 0)
    mundo_noite(); return N
