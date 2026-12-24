"""CAM 7 · Porão: as cinco cenas da história, todas da terceira noite: o trato, a morte do Olavo, a comida que descia, o caixão dela e a capa que espera por você.
Entram no cômodo por base.historia(), na última linha de comodo_porao.py. As pessoas são de gente5b.py."""
from comodo_porao import *
import comodo_porao as C
from gente5b import estampa


def _soltas(): return [o for o in bpy.data.objects if o.name.split(".")[0] == "tabua" and o.parent is None]


def _pregos_boca(): return [o for o in bpy.data.objects if o.type == "MESH" and o.name.split(".")[0] == "torno" and o.parent is None and abs(o.location.z - (ALT + 0.036)) < 1e-3]


def _boca_livre(N, m):
    """O poço sem nenhuma tábua: nem na boca, nem no chão em volta."""
    m.esconder(N["tabuas"], *_soltas(), *_pregos_boca())


def _no_poco(ang, d):
    """Um lugar em volta do poço: ang = de que lado (graus), d = a que distância do centro. Devolve x, y e o giro de quem está de costas para ele."""
    a = rad(ang); return PX + d * math.cos(a), PY + d * math.sin(a), math.degrees(math.atan2(math.cos(a), -math.sin(a)))


def _luz_em(m, objs, forca, alvo):
    """A mesma claridade de clareia, só para algumas peças de uma figura."""
    col = bpy.data.collections.new("so_dele"); [col.objects.link(o) for o in objs]; a = Vector(alvo); p = Vector(CAM["pos"]) + Vector((0, 0, -0.45)); p += (a - p).normalized() * 0.35; l = area(p.x, p.y, p.z, forca * (a - p).length ** 2, a - p, 0.5, "amb", (1, 1, 1)); l.light_linking.receiver_collection = col; m.novo(l)


def _acordo(N, m, q=0):
    """1927: de joelhos na beira, Rosa estende as duas mãos juntas, e um braço comprido que sai do escuro fecha a mão em volta delas."""
    _boca_livre(N, m); m.esconder(N["balde"], N["corda"]); x, y, _ = _no_poco(165, 0.92); g = figura("rosa_trato", x, y, 0.016, 75); m.novo(g); clareia(m, g, CAM, 0.15, 1.0, alvo=(x + 0.2, y, 0.8)); _luz_em(m, [o for o in filhos(g) if o.type == "MESH" and o.name.startswith("braco_p")], 0.16, (x + 0.5, y - 0.1, 0.85))


def _olavo(N, m, q=0):
    """1975: Olavo morto com as costas nas pedras do poço, o martelo na mão, os olhos na câmera. As tábuas que ele pregou estão partidas em volta."""
    m.esconder(N["balde"], N["corda"], N["tabuas"].children[0], *[o for o in _soltas() if (o.location.x - PX) ** 2 + (o.location.y - PY) ** 2 > 0.95 ** 2]); m.mover(N["cesto"], (-0.12, 0, 0)); x, y, rz = _no_poco(204, R0 + 0.012); g = figura("olavo_poco", x, y, 0.016, rz); m.novo(g); clareia(m, g, CAM, 0.27, 1.0, alvo=(x - 0.25, y - 0.2, 0.55))
    for (cx, cy, gr, c, s) in ((2.05, 0.80, 25, 0.80, 21), (1.12, 2.30, -38, 0.82, 23)): a = rad(gr); m.novo(tabua(c, 0.17, 0.034, N["tab"], None, 0.30, s, cx - math.cos(a) * c / 2, cy - math.sin(a) * c / 2, 0.026, 0, 0, gr))


def _panela(N, m, q=0):
    """Uma corda desce do alçapão com uma panela amarrada pelas alças; de dentro do poço, dois braços compridos esperam com os dedos abertos."""
    _boca_livre(N, m); m.esconder(N["balde"], N["corda"]); g = m.novo(figura("bracos_poco", PX, PY, -0.16, -54)); g.scale = (1.15,) * 3; p = vazio(PX, PY, 1.145, -54, "panela"); m.novo(p); al = aluminio(); r = 0.170
    torno([(0.001, 0), (r - 0.022, 0.001), (r - 0.006, 0.008), (r, 0.030), (r, 0.196), (r + 0.010, 0.202), (r + 0.010, 0.210), (r - 0.003, 0.208), (r - 0.007, 0.030), (r - 0.030, 0.012), (0.001, 0.010)], 0, 0, 0, al, 48, p); torno([(r + 0.0012, 0.150), (r + 0.004, 0.153), (r + 0.004, 0.159), (r + 0.0012, 0.162)], 0, 0, 0, al, 48, p)
    torno([(r - 0.010, 0.176), (r * 0.55, 0.186), (0.001, 0.190)], 0, 0, 0, pano("comida_p", (0.30, 0.22, 0.14), 1.0, 40, 0.5), 30, p); co = pano("corda_nova", (0.56, 0.49, 0.36), 1.0, 200, 0.3)
    for s in (-1, 1):
        tubo([(s * (r - 0.004), -0.048, 0.150), (s * (r + 0.040), -0.040, 0.158), (s * (r + 0.050), 0, 0.160), (s * (r + 0.040), 0.040, 0.158), (s * (r - 0.004), 0.048, 0.150)], 0.0085, al, p); tubo([(s * (r + 0.046), 0, 0.150), (s * (r + 0.050), 0, 0.185), (s * (r - 0.010), 0, 0.300), (s * 0.028, 0, 0.415), (0, 0, 0.436)], 0.0085, co, p); [bola(0.016, s * (r + 0.048), 0, 0.160 + 0.010 * k, co, sz=0.7, pai=p, seg=12) for k in range(3)]
    [bola(0.021 - 0.002 * k, 0.004 * (k % 2), 0, 0.432 + 0.018 * k, co, sz=0.75, pai=p, seg=14) for k in range(4)]; m.novo(tubo([(PX, PY, 1.580), (PX + 0.004, PY, 1.90), (PX, PY, H - 0.03)], 0.0115, co, res=4)); clareia(m, g, CAM, 0.52, 1.0, alvo=(PX, PY, 0.95)); clareia(m, p, CAM, 0.05, 1.0, alvo=(PX, PY, 1.25))


CX_PL = [(-0.18, -0.98), (0.18, -0.98), (0.34, 0.45), (0.22, 0.98), (-0.22, 0.98), (-0.34, 0.45)]                       # o contorno do caixão (o mesmo do velório da Sala): pé em −Y, cabeceira em +Y


def _larg_cx(y): return 0.18 + 0.16 * (y + 0.98) / 1.43 if y < 0.45 else 0.34 - 0.12 * (y - 0.45) / 0.53


def _madeira_cx(): return madeira("caixao_h", (0.150, 0.085, 0.050), (0.075, 0.042, 0.026), 1, 0.24)


def _caixao_vazio(pe, cab, para, pai=None):
    """Caixão aberto e vazio, do pé à cabeceira, com a boca virada para `para`: o forro de cetim rasgado e a marca funda de um corpo."""
    pe, cab = Vector(pe), Vector(cab); a = (cab - pe).normalized(); n = Vector(para) - (pe + cab) / 2; n = (n - a * n.dot(a)).normalized(); l = a.cross(n); g = vazio(*((pe + cab) / 2 - n * 0.205), 0, "caixao_h", pai); g.rotation_mode = "QUATERNION"; g.rotation_quaternion = Matrix((l, a, n)).transposed().to_quaternion(); mt = _madeira_cx(); hh = 0.36; k6 = len(CX_PL)
    v = [(px * 0.90, py * 0.985, 0) for px, py in CX_PL] + [(px, py, hh) for px, py in CX_PL]; f = [tuple(range(k6))[::-1]] + [(i, (i + 1) % k6, (i + 1) % k6 + k6, i + k6) for i in range(k6)]; o = malha("cx_h", v, f, mt, False, g); s = o.modifiers.new("e", "SOLIDIFY"); s.thickness = 0.028; s.offset = -1
    cont = lambda e, z: [(px * e, py * (1 + (e - 1) * 0.35), z) for px, py in CX_PL]
    for e, z, r in ((1.015, hh - 0.010, 0.016), (1.0, hh - 0.075, 0.008), (0.935, 0.030, 0.016)): P_ = cont(e, z); [tubo([P_[i], P_[(i + 1) % k6]], r, mt, g, res=2) for i in range(k6)]
    lt = liso("latao_cx", (0.46, 0.38, 0.22), 0.30, 0.6, brilho=0.7)
    for sx in (-1, 1):
        for yy in (-0.60, -0.05, 0.42): w = _larg_cx(yy) * 0.975; [bola(0.018, sx * w, yy + d * 0.085, 0.205, lt, sy=0.8, pai=g, seg=12) for d in (-1, 1)]; tubo([(sx * w, yy - 0.085, 0.205), (sx * (w + 0.050), yy - 0.060, 0.190), (sx * (w + 0.058), yy, 0.186), (sx * (w + 0.050), yy + 0.060, 0.190), (sx * w, yy + 0.085, 0.205)], 0.0105, lt, g, res=4)

    def corpo(x, y):                                                                   # 1 = fundo da marca
        e = lambda cx, cy, rx, ry, p=2.4: math.exp(-((abs((x - cx) / rx) ** p + abs((y - cy) / ry) ** p)) * 1.1); t = [e(0, 0.700, 0.098, 0.125), e(0, 0.545, 0.055, 0.090), e(0, 0.300, 0.185, 0.215, 3.2), e(0, 0.030, 0.150, 0.190), e(0, -0.120, 0.172, 0.150)]
        t += [e(s_ * (0.082 - 0.010 * k), -0.300 - 0.175 * k, 0.070 - 0.007 * k, 0.140) for s_ in (-1, 1) for k in range(4)] + [e(s_ * 0.232, 0.10 - 0.13 * k, 0.040, 0.110) for s_ in (-1, 1) for k in range(3)]; return max(t)
    rnd = random.Random(8); NU, NV = 84, 190; fd = [rnd.uniform(0, 6.28) for _ in range(6)]

    def cetim(u, w):
        y = -0.935 + 1.87 * w; W = _larg_cx(y) - 0.034; xi = (u - 0.5) * 2; x = xi * W; b = max(0.0, (abs(xi) - 0.78) / 0.22); b = b * b * (3 - 2 * b); pa = max(0.0, (abs(y) - 0.86) / 0.075); pa = min(1.0, pa) ** 2 * (3 - 2 * min(1.0, pa)); sobe = max(b, pa)
        ch = 0.115 + 0.030 * math.cos(x * 7.0) * (1 - sobe) - 0.074 * corpo(x, y) * (1 - sobe) + 0.215 * sobe; q = corpo(x, y); ch += (0.0052 * math.sin(26 * x + 9 * y + fd[0] + 2.2 * math.sin(7 * y + fd[1])) + 0.0040 * math.sin(41 * y - 17 * x + fd[2] + 1.8 * math.sin(9 * x + fd[3]))) * (1 - 0.55 * q); x += (0.006 * math.sin(38 * y + fd[4]) + 0.003 * math.sin(77 * y + fd[5])) * sobe; return (x * (1 - 0.05 * sobe), y * (1 - 0.012 * pa), ch)
    ce, nt, N_, L_, b_ = novo_mat("cetim_h"); v_ = coord(nt, "Object"); at = N_.new("ShaderNodeAttribute"); at.attribute_name = "marca"; c_ = mistura(nt, (0.50, 0.48, 0.43), rampa(nt, ruido(nt, v_, 4.0, 8, 0.65), 0.34, 0.64, (0.62, 0.56, 0.46), (1, 1, 1)), 0.8); c_ = mistura(nt, c_, (0.060, 0.048, 0.036), at.outputs["Fac"], "MIX"); L_.new(c_, b_.inputs["Base Color"]); b_.inputs["Roughness"].default_value = 0.42; b_.inputs["Specular IOR Level"].default_value = 0.35; b_.inputs["Sheen Weight"].default_value = 0.2
    o = grade("cetim_h", NU, NV, cetim, ce, g, 0.0); co = [tuple(p.co) for p in o.data.vertices]; at_ = o.data.attributes.new("marca", "FLOAT", "POINT"); at_.data.foreach_set("value", [min(1.0, 0.86 * corpo(x, y) ** 1.5 * (0.78 + 0.22 * math.sin(31 * x + 17 * y) * math.sin(23 * y - 11 * x))) if z < 0.16 else 0.0 for x, y, z in co])
    import bmesh
    cortes = [((0.205 - 0.034 * k + rnd.uniform(-0.006, 0.006), 0.72 - 0.035 * k), (0.235 - 0.040 * k, 0.16 - 0.055 * k + rnd.uniform(-0.05, 0.03)), 0.0105) for k in range(4)] + [((-0.290 + 0.030 * k, 0.55 - 0.05 * k), (-0.235 + 0.024 * k, 0.04 - 0.07 * k), 0.0095) for k in range(4)] + [((-0.10, -0.62), (0.17, -0.44), 0.016), ((-0.20, 0.84), (0.02, 0.90), 0.018)]
    bm = bmesh.new(); bm.from_mesh(o.data); fora = []
    for fc in bm.faces:
        p = fc.calc_center_median()
        for (x0, y0), (x1, y1), w in cortes:
            dx, dy = x1 - x0, y1 - y0; t = ((p.x - x0) * dx + (p.y - y0) * dy) / (dx * dx + dy * dy)
            if 0 < t < 1 and abs((p.x - x0) * dy - (p.y - y0) * dx) / math.hypot(dx, dy) < w * math.sin(math.pi * t) ** 0.6 * (0.8 + 0.35 * math.sin(p.y * 90)): fora.append(fc); break
    bmesh.ops.delete(bm, geom=fora, context="FACES"); bm.to_mesh(o.data); bm.free()
    ba = pano("babado_h", (0.56, 0.54, 0.49), 0.4, 60, 0.35); P_ = CX_PL + CX_PL[:1]; per = [0.0]                       # o babado preso na beira, com pedaços arrancados
    for p, q in zip(P_, P_[1:]): per.append(per[-1] + math.dist(p, q))

    def babado(u, w):
        s_ = u * per[-1]; k = max(i for i in range(k6) if per[i] <= s_ + 1e-9); t = (s_ - per[k]) / (per[k + 1] - per[k]); x, y = (P_[k][j] + (P_[k + 1][j] - P_[k][j]) * t for j in (0, 1)); e = 0.955 - 0.13 * w - 0.020 * math.sin(s_ * 95) * w; return (x * e, y * (1 - (1 - e) * 0.42), hh - 0.004 - 0.060 * w ** 1.4 + 0.012 * math.sin(s_ * 95 + 1.2) * w)
    bb = grade("babado_h", 420, 5, babado, ba, g, 0.002); bm = bmesh.new(); bm.from_mesh(bb.data); bmesh.ops.delete(bm, geom=[fc for fc in bm.faces if (lambda p: (p.x > 0.12 and 0.30 < p.y < 0.62) or (p.x < -0.1 and -0.25 < p.y < -0.02))(fc.calc_center_median())], context="FACES"); bm.to_mesh(bb.data); bm.free()
    for (x, y, z, dx, dy) in ((0.285, 0.60, 0.330, 0.03, -0.20), (0.300, 0.36, 0.335, 0.05, -0.16), (-0.262, -0.05, 0.330, -0.04, -0.17)): grade("tira_h", 4, 16, lambda u, w, x=x, y=y, z=z, dx=dx, dy=dy: (x + dx * w + (u - 0.5) * 0.030 * (1 - 0.6 * w), y + dy * w, z + 0.030 * math.sin(w * 3.0) - 0.030 * w * w + 0.004 * math.sin(w * 14 + u * 3)), ba, g, 0.002)
    return g


def _tampa(x, y, z, rz, corte, cabeceira, semente, rx=0.0, ry=0.0):
    """Metade da tampa do caixão, partida na altura `corte`, com a beira em farpas. cabeceira = a metade de cima (com a cruz)."""
    rnd = random.Random(semente); mt = _madeira_cx(); g = vazio(x, y, z, rz, "tampa_h"); g.rotation_euler[0] = rad(rx); g.rotation_euler[1] = rad(ry); w = _larg_cx(corte) * 1.03; n = 13; zz = [((-1 + 2 * k / n) * w, corte + (rnd.uniform(0.02, 0.13) if k % 2 else -rnd.uniform(0.0, 0.05)) * (1 if 0 < k < n else 0.3)) for k in range(n + 1)]; pl = [(px * 1.03, py * 1.012) for px, py in CX_PL]
    pol = zz[::-1] + [pl[5], pl[4], pl[3], pl[2]] if cabeceira else zz + [pl[1], pl[0]]
    if cabeceira: pol = zz + [pl[2], pl[3], pl[4], pl[5]]
    cy = sum(p[1] for p in ((0, corte), (0, 0.98 if cabeceira else -0.98))) / 2; pol = [(px, py - cy) for px, py in pol]; k_ = len(pol); esp = 0.034
    malha("tampa_m", [(px, py, 0) for px, py in pol] + [(px, py, esp) for px, py in pol], [tuple(range(k_))[::-1], tuple(range(k_, 2 * k_))] + [(i, (i + 1) % k_, (i + 1) % k_ + k_, i + k_) for i in range(k_)], mt, False, g); borda = pl[2:] if cabeceira else [pl[1], pl[0]]
    pts = ([zz[-1]] + borda + [zz[0]]); [tubo([(p[0] * 0.965, p[1] - cy, esp), (q[0] * 0.965, q[1] - cy, esp)], 0.015, mt, g, res=2) for p, q in zip(pts, pts[1:])]
    cl = liso("lasca_h", (0.52, 0.38, 0.24), 0.9, brilho=0.1)                             # a madeira crua onde ela quebrou
    for p, q in zip(zz, zz[1:]): s_ = 1 if cabeceira else -1; malha("quebra_h", [(p[0], p[1] - cy, 0.002), (q[0], q[1] - cy, 0.002), (q[0], q[1] - cy + s_ * 0.030, esp + 0.0015), (p[0], p[1] - cy + s_ * 0.022, esp + 0.0015), (p[0], p[1] - cy - s_ * 0.0015, esp + 0.0015), (q[0], q[1] - cy - s_ * 0.0015, esp + 0.0015)], [(0, 1, 5, 4), (4, 5, 2, 3)], cl, False, g)
    if cabeceira: lt = liso("latao_cx", (0.46, 0.38, 0.22), 0.30, 0.6, brilho=0.7); caixa(0.034, 0.40, 0.012, 0, 0.02, esp, lt, 0.003, pai=g); caixa(0.22, 0.034, 0.012, 0, 0.10, esp + 0.0005, lt, 0.003, pai=g)
    return g


def _caixao(N, m, q=0):
    """O caixão da dona Albertina sai de dentro do poço, aberto e vazio. A tampa está no chão, em dois pedaços."""
    _boca_livre(N, m); m.esconder(N["balde"], N["corda"], N["cesto"]); g = _caixao_vazio((2.25, 1.65, 0.05), (3.09, 2.25, 1.70), CAM["pos"]); m.novo(g); clareia(m, g, CAM, 0.050, 1.0, alvo=(2.65, 1.95, 1.0)); t1, t2 = _tampa(1.13, 1.98, 0.030, -28, -0.13, True, 3), _tampa(1.76, 0.98, 0.030, 38, -0.17, False, 9); m.novo(t1, t2)
    for t in (t1, t2): clareia(m, t, CAM, 0.05, 1.0, alvo=(t.location.x, t.location.y, 0.1))


def _fita_metrica(m, g, dx=0.150, larg=0.026):
    """Fita métrica largada no ombro: desce na frente e atrás, com os traços dos centímetros."""
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update(); dep = bpy.context.evaluated_depsgraph_get(); V, F = [], []
    for o in filhos(g):
        if o.type == "MESH" and o.name.startswith("manto"): e = o.evaluated_get(dep); k = len(V); V += [e.matrix_world @ q.co for q in e.data.vertices]; F += [[k + i for i in p.vertices] for p in e.data.polygons]
    bv = BVHTree.FromPolygons(V, F); W = g.matrix_world; R3 = W.to_3x3(); P = []; topo = None
    for k in range(200):                                                               # sobe pela frente, passa o ombro, desce por trás
        z = 0.96 + 0.60 * k / 99 if k < 100 else 1.56 - 0.40 * (k - 100) / 99; s = 1 if k < 100 else -1; x = dx + 0.012 * math.sin(z * 9) * s; h = bv.ray_cast(W @ Vector((x, -0.8 * s, z)), R3 @ Vector((0, s, 0)))
        if h[0] is None: continue
        P.append(h[0] + (h[1] if h[1].dot(R3 @ Vector((0, s, 0))) < 0 else -h[1]) * 0.0045)
    Q = [P[0]]
    for p in P[1:]:
        if (p - Q[-1]).length > 0.012: Q.append(p)
    lat = R3 @ Vector((1, 0, 0)); vs, f1, f2 = [], [], []
    for p in Q: vs += [tuple(p - lat * larg / 2), tuple(p + lat * larg / 2)]
    ama = liso("fita_met", (0.74, 0.68, 0.46), 0.6); m.novo(malha("fita_met", vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(Q) - 1)], ama, True)); tr = liso("traco_met", (0.02, 0.018, 0.016), 0.8); vs, fs = [], []
    for i in range(1, len(Q) - 1, 2):
        d = (Q[i + 1] - Q[i]).normalized(); no = d.cross(lat).normalized(); no = no if no.dot(Vector(CAM["pos"]) - Q[i]) > 0 else -no; c = larg * (0.62 if i % 10 == 1 else 0.36); k = len(vs); a = Q[i] + no * 0.0014 - lat * larg / 2; vs += [tuple(a), tuple(a + lat * c), tuple(a + lat * c + d * 0.0045), tuple(a + d * 0.0045)]; fs.append((k, k + 1, k + 2, k + 3))
    m.novo(malha("traco_met", vs, fs, tr, False))


def _capa(N, m, q=0):
    """24-12-1998: a capa de Lavador num manequim de costura, com o número 13. A fita métrica no ombro e os alfinetes na bainha: falta quem vista."""
    x, y = 1.28, 1.95; g = figura("capa_manequim", x, y, 0.020, -32); m.novo(g); estampa(m, g, "numero_13.png", 0.38, 0.29, 0.0, -0.165, ("manto",), "peito_c", ganho=1.45); _fita_metrica(m, g); clareia(m, g, CAM, 0.36, 1.0, alvo=(x, y, 0.95)); _luz_em(m, [o for o in filhos(g) if o.type == "MESH" and o.name.startswith("mascara")], 0.30, (x, y, 1.58))


PODE = [("rosa_trato", "poco"), ("rosa_trato", "chao"), ("olavo_poco", "poco"), ("olavo_poco", "chao"), ("bracos_poco", "poco"), ("bracos_poco", "panela"), ("caixao_h", "poco"), ("caixao_h", "chao"), ("caixao_h", "piso"), ("capa_manequim", "chao"), ("capa_manequim", "estampa"), ("tampa_h", "chao")]
ANOM = {"por_acordo": _acordo, "por_olavo": _olavo, "por_panela": _panela, "por_caixao": _caixao, "por_capa": _capa}
NOITES = {k: [3] for k in ANOM}
QUADROS = {}
