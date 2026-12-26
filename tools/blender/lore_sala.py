"""CAM 2 · Sala: as cinco cenas da história. Cada uma é um instante parado, posto na frente da câmera.
1979, a árvore de Natal · 1935, a Rosa benze · 1998, ela no caixão com as moedas · as câmeras do Doze · o caixote com o seu número."""
import bmesh
import numpy as np
import carne
from comodo_sala import *
import comodo_sala as C

CX, CY, CZ = CAM["pos"]


# ── 24-12-1979 ─────────────────────────────────────────────────────
def _escova(V, F, rnd, p, q, comp, n, larg=0.0022, abre=0.95):
    """Agulhas em volta de um galho, da base para a ponta."""
    d = q - p; L_ = d.length; d = d / L_; a = d.orthogonal().normalized(); b = d.cross(a)
    for _ in range(n):
        o = p + d * L_ * rnd.random(); t = rnd.uniform(0, 6.2832); u = a * math.cos(t) + b * math.sin(t); e = (d * 0.70 + u * abre * rnd.uniform(0.7, 1.2)).normalized(); w = (b * math.cos(t) - a * math.sin(t)) * larg; k = len(V); V += [tuple(o - w), tuple(o + w), tuple(o + e * comp * rnd.uniform(0.70, 1.15))]; F.append((k, k + 1, k + 2))


def _pinheiro(x, y, h=1.72, raio=0.47, semente=4):
    """Pinheiro de Natal num balde forrado de papel: galhos em andares, com falhas, que sobem e caem na ponta; festão, bolas de vidro, luzinhas e a estrela."""
    rnd = random.Random(semente); g = vazio(x, y, 0, 0, "arvore_natal"); E, C1 = ([], []), ([], []); pontas = []; topo = h - 0.13
    tubo([(0, 0, 0.10), (0.006, 0, 0.7), (-0.004, 0.004, 1.2), (0, 0, topo)], 0.017, liso("tronco_p", (0.10, 0.065, 0.040), 0.9), g); n = 13
    for i in range(n):
        t = i / (n - 1); z = 0.30 + (topo - 0.34) * t ** 0.94; R = raio * (1 - t) ** 0.86 + 0.055; m_ = max(5, round(11 - 5 * t)); a0 = rnd.uniform(0, 6.28)
        for k in range(m_):
            if rnd.random() < 0.07: continue
            a = a0 + 2 * math.pi * k / m_ + rnd.uniform(-0.20, 0.20); L_ = R * rnd.uniform(0.80, 1.10); r = Vector((math.cos(a), math.sin(a), 0)); la = Vector((-r.y, r.x, 0)); cai = rnd.uniform(0.20, 0.34); f = lambda s: r * L_ * s + Vector((0, 0, z + 0.16 * L_ * s - cai * L_ * s * s * 1.6)) + la * 0.04 * L_ * math.sin(s * 2.2); P = [f(s / 5) for s in range(6)]
            tubo([tuple(p) for p in P], 0.0045, liso("galho_p", (0.09, 0.06, 0.035), 0.9), g, res=2)
            for j in range(5): _escova(*E if (j + k) % 3 else C1, rnd, P[j], P[j + 1], 0.040, int(8 + 95 * L_ / 5))
            for s in (0.30, 0.46, 0.62, 0.78, 0.92):
                for lado in (-1, 1):
                    c = L_ * 0.50 * (1.12 - s) * rnd.uniform(0.8, 1.2); p = f(s); e = (r * 0.72 + la * lado * 0.85 + Vector((0, 0, -0.24))).normalized(); _escova(*(E if rnd.random() < 0.7 else C1), rnd, p, p + e * max(0.045, c), 0.038, int(10 + 170 * c))
            pontas.append((f(1.0), r, i))
    malha("agulhas", E[0], E[1], liso("agulha_e", (0.050, 0.080, 0.045), 0.55), False, g); malha("agulhas_c", C1[0], C1[1], liso("agulha_c", (0.115, 0.165, 0.095), 0.55), False, g)
    fe, fv = [], []; fio = []                                                             # festão prateado, em espiral, frouxo entre os galhos
    for k in range(260): t = k / 259; z = 0.40 + (topo - 0.52) * t; R = (raio * (1 - (z - 0.30) / (topo - 0.34)) ** 0.86 + 0.045) * 0.99; a = 2 * math.pi * 4.6 * t + 0.6; fio.append(Vector((math.cos(a) * R, math.sin(a) * R, z - 0.020 * abs(math.sin(a * 3.5)))))
    [_escova(fe, fv, rnd, fio[k], fio[k + 1], 0.021, 15, 0.0020, 1.5) for k in range(259)]; malha("festao", fe, fv, liso("festao", (0.66, 0.66, 0.65), 0.22, 0.35, brilho=0.9), False, g)
    vi = [liso("bola_n1", (0.74, 0.73, 0.71), 0.10, 0.25, brilho=1.0), liso("bola_n2", (0.38, 0.045, 0.040), 0.08, brilho=1.0), liso("bola_n3", (0.62, 0.50, 0.24), 0.12, 0.3, brilho=1.0)]; rnd.shuffle(pontas); cap = liso("bola_cap", (0.5, 0.48, 0.42), 0.3, 0.6)
    for k, (p, r, i) in enumerate(pontas[:30]):
        q = p - r * 0.035; b = 0.036 - 0.0011 * i; bola(b, q.x, q.y, q.z - b - 0.020, vi[k % 3], pai=g, seg=20); cil(b * 0.24, 0.010, q.x, q.y, q.z - 0.018, cap, pai=g, lados=8)
    lu = luz_mat("luzinha_n", 9.0, (1.0, 0.88, 0.66))
    for p, r, i in pontas[30:66]: b = bola(0.0088, p.x - r.x * 0.02, p.y - r.y * 0.02, p.z + 0.018, lu, sz=1.6, pai=g, seg=8); b.lightgroup = "out"
    rz = olha_camera(CAM, x, y); s = vazio(0, 0, h - 0.075, rz, "estrela", g); q = [(math.sin(math.pi * k / 5) * (0.088 if k % 2 == 0 else 0.036), 0, math.cos(math.pi * k / 5) * (0.088 if k % 2 == 0 else 0.036)) for k in range(10)]; malha("estrela", q + [(0, -0.020, 0), (0, 0.020, 0)], [(k, (k + 1) % 10, 10) for k in range(10)] + [((k + 1) % 10, k, 11) for k in range(10)], liso("estrela_n", (0.80, 0.74, 0.55), 0.28, 0.2, brilho=0.8), False, s)
    torno([(0.118, 0), (0.122, 0.01), (0.150, 0.235), (0.158, 0.245), (0.152, 0.250), (0.140, 0.235), (0.135, 0.20), (0.001, 0.20)], 0, 0, 0, pano("papel_balde", (0.60, 0.57, 0.50), 0.5, 40, 0.3), 30, g); torno([(0.140, 0), (0.143, 0.004), (0.146, 0.030), (0.143, 0.034)], 0, 0, 0.12, liso("fita_n", (0.22, 0.030, 0.028), 0.35, brilho=0.6), 30, g); return g


def _presente(x, y, rz, w, d, h, cor, fi, z=0.0):
    """Caixa embrulhada, com fita em cruz e o laço ainda feito."""
    g = vazio(x, y, z, rz, "presente"); caixa(w, d, h, 0, 0, 0, pano("papel_%d" % int(cor[0] * 100), cor, 0.25, 30, 0.12), 0.004, pai=g); ft = liso("fita_%d" % int(fi[0] * 100), fi, 0.30, brilho=0.7); caixa(0.030, d + 0.005, h + 0.0045, 0, 0, -0.001, ft, 0.002, pai=g); caixa(w + 0.005, 0.030, h + 0.0045, 0, 0, -0.001, ft, 0.002, pai=g)
    for a in (28, 152, -20, 205):
        b = vazio(0, 0, h + 0.004, a, "laco", g); c = 0.060 if a in (28, 152) else 0.075
        if a in (28, 152): grade("laco_m", 18, 2, lambda u, v: (c * (1 - math.cos(2 * math.pi * u)) * 0.62, (v - 0.5) * 0.028, 0.012 + 0.030 * math.sin(math.pi * u) + 0.016 * math.sin(2 * math.pi * u)), ft, b, 0.0015)
        else: grade("ponta_m", 10, 2, lambda u, v: (c * u, (v - 0.5) * 0.026 * (1 + 0.3 * u), 0.010 + 0.016 * math.sin(math.pi * u) - 0.004 * u), ft, b, 0.0015)
    bola(0.013, 0, 0, h + 0.012, ft, sz=0.8, pai=g, seg=12); return g


def _natal(N, m, q=0):
    """A árvore de Natal de 1979, montada no canto livre, com dois presentes que ninguém abriu."""
    m.novo(_pinheiro(4.47, 2.17)); m.novo(_presente(3.90, 1.63, 24, 0.36, 0.27, 0.23, (0.62, 0.60, 0.54), (0.20, 0.028, 0.026))); m.novo(_presente(4.42, 1.52, -16, 0.25, 0.20, 0.14, (0.16, 0.18, 0.24), (0.68, 0.66, 0.60))); l = ponto(4.05, 1.72, 1.05, 2.2, "out", 0.10, (1.0, 0.86, 0.62)); l.visible_camera = False; m.novo(l)


# ── por volta de 1935 ──────────────────────────────────────────────
def _benze(N, m, q=0):
    """A Rosa benzendo um homem de olhos vendados. Ela olha para a câmera."""
    x, y = 3.30, 0.74; g = figura("benze", x, y, 0.014, olha_camera(CAM, x, y)); m.novo(g); clareia(m, g, CAM, 0.42, 1.2, alvo=(x, y, 1.0))


# ── 12-11-1998 ─────────────────────────────────────────────────────
def _caixao_aberto(x, y, z0, rz):
    """Caixão de seis lados aberto, forrado de cetim com babado na borda, em cima de dois cavaletes. A cabeça vai para +Y. Devolve (grupo, altura do forro)."""
    g = vazio(x, y, 0, rz, "caixao"); md = madeira("caixao_m", (0.15, 0.080, 0.046), (0.075, 0.041, 0.024), 1, 0.26); hh = 0.34; pl = [(-0.19, -0.98), (0.19, -0.98), (0.345, 0.46), (0.23, 0.98), (-0.23, 0.98), (-0.345, 0.46)]; n = 6; k0, k1 = 0.90, 0.985
    malha("cx", [(a * k0, b * k1, z0) for a, b in pl] + [(a, b, z0 + hh) for a, b in pl], [tuple(range(n))[::-1]] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], md, False, g)
    ex = 1.045; malha("borda", [(a, b, z0 + hh) for a, b in pl] + [(a * ex, b * 1.016, z0 + hh) for a, b in pl] + [(a * ex, b * 1.016, z0 + hh - 0.040) for a, b in pl] + [(a * 0.985, b * 0.995, z0 + hh - 0.040) for a, b in pl], [q for i in range(n) for j in [(i + 1) % n] for q in ((i, j, j + n, i + n), (i + n, j + n, j + 2 * n, i + 2 * n), (i + 2 * n, j + 2 * n, j + 3 * n, i + 3 * n))], md, False, g)
    [malha("friso", [(a * (k0 + (1 - k0) * t) * 1.012, b * (k1 + (1 - k1) * t) * 1.004, z0 + hh * t) for t in (a_, b_) for a, b in pl], [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], M("latao"), False, g) for a_, b_ in ((0.10, 0.13), (0.72, 0.75))]
    ce = pano("cetim_c", (0.74, 0.725, 0.68), 0.35, 46, 0.06); zf = z0 + 0.150; per = []                    # o forro: fundo fofo, paredes pregueadas e o babado virado para fora
    for i in range(n): a, b = Vector((*pl[i], 0)), Vector((*pl[(i + 1) % n], 0)); c = max(2, int((b - a).length / 0.012)); per += [a.lerp(b, k / c) for k in range(c)]
    np_ = len(per); prega = lambda i: 0.0055 * math.sin(i * 2 * math.pi / 5.0)
    grade("forro", np_, 5, lambda u, v: (lambda p, i: (p.x * (0.965 - 0.10 * (1 - v)) * (1 - prega(i)), p.y * (0.985 - 0.012 * (1 - v)) * (1 - prega(i) * 0.4), zf - 0.01 + (z0 + hh + 0.004 - zf + 0.01) * v))(per[int(round(u * np_)) % np_], int(round(u * np_))), ce, g, 0.0)
    grade("babado", np_, 4, lambda u, v: (lambda p, i: (p.x * (0.975 + 0.115 * v) * (1 + 1.6 * prega(i) * v), p.y * (0.990 + 0.040 * v) * (1 + 0.7 * prega(i) * v), z0 + hh + 0.010 * math.sin(v * math.pi) + 0.004 - 0.046 * v ** 1.6))(per[int(round(u * np_)) % np_], int(round(u * np_))), ce, g, 0.002)
    L_ = lambda yy: 0.19 + (0.345 - 0.19) * (yy + 0.98) / 1.44 if yy < 0.46 else 0.345 - (0.345 - 0.23) * (yy - 0.46) / 0.52
    grade("fundo_c", 26, 60, lambda u, v: (lambda yy: ((2 * u - 1) * L_(yy) * 0.875, yy, zf + 0.010 * math.sin(u * 19 + 1) * math.sin(v * 27) - 0.012 * (1 - abs(2 * u - 1) ** 4)))(-0.955 + 1.91 * v), ce, g, 0.0)
    grade("travesseiro", 22, 14, lambda u, v: (0.205 * (2 * u - 1) * (1 - 0.06 * abs(2 * v - 1) ** 3), 0.75 + 0.145 * (2 * v - 1) * (1 - 0.06 * abs(2 * u - 1) ** 3), zf + 0.006 + 0.056 * ((1 - abs(2 * u - 1) ** 4) * (1 - abs(2 * v - 1) ** 4)) ** 0.5 - 0.012 * math.exp(-((2 * u - 1) / 0.45) ** 2 - ((2 * v - 1) / 0.6) ** 2)), pano("fronha_c", (0.80, 0.785, 0.74), 0.30, 60, 0.05), g, 0.0)
    for s in (-1, 1):
        for yy in (-0.60, 0.02, 0.58): b = L_(yy) * 0.965; tubo([(s * b, yy - 0.10, z0 + 0.205), (s * (b + 0.052), yy - 0.075, z0 + 0.185), (s * (b + 0.052), yy + 0.075, z0 + 0.185), (s * b, yy + 0.10, z0 + 0.205)], 0.0105, M("latao"), g, res=4); [bola(0.017, s * b, yy + k * 0.10, z0 + 0.205, M("latao"), pai=g, seg=10) for k in (-1, 1)]
    cv = madeira("cavalete", (0.27, 0.185, 0.110), (0.15, 0.098, 0.060), 0, 0.8)
    for yy in (-0.58, 0.52):                                                             # cavalete: travessa em cima, quatro pés abertos e a trava
        caixa(0.74, 0.075, 0.075, 0, yy, z0 - 0.076, cv, 0.004, pai=g); [tubo([(sx * 0.29, yy + sy * 0.020, z0 - 0.070), (sx * 0.37, yy + sy * 0.155, 0.0)], 0.021, cv, g, res=2) for sx in (-1, 1) for sy in (-1, 1)]; [caixa(0.030, 0.22, 0.045, sx * 0.338, yy, z0 * 0.36, cv, 0.003, pai=g) for sx in (-1, 1)]
    return g, zf


def _castical(x, y, h=0.76, energia=7.0, semente=1):
    """Castiçal de chão, de madeira torneada, com a vela acesa."""
    g = vazio(x, y, 0, 0, "castical"); torno([(0.125, 0), (0.128, 0.018), (0.090, 0.040), (0.040, 0.060), (0.028, 0.12), (0.040, 0.16), (0.024, 0.20), (0.020, h * 0.55), (0.034, h * 0.60), (0.020, h * 0.66), (0.024, h - 0.06), (0.058, h - 0.022), (0.062, h), (0.001, h)], 0, 0, 0, madeira("castical_m", (0.23, 0.155, 0.080), (0.12, 0.075, 0.040), 2, 0.4), 28, g); vela(0, 0, 0.21, 0.021, h, True, g, energia=energia, semente=semente); return g


def _moedas(N, m, q=0):
    """Ela no caixão, atravessada na frente da câmera, com uma moeda em cima de cada olho."""
    x, y, a = 3.55, 0.96, -50; z0 = 0.52; g, zf = _caixao_aberto(x, y, z0, a); m.novo(g); f = figura("morta_moedas", x, y, zf + 0.012, a); m.novo(f)
    for o in filhos(f):                                                                # sem a faixa do queixo: vista de cima ela virava um aro em volta do rosto
        if any(k.material and k.material.name.startswith("lenco_m") for k in o.material_slots): o.hide_render = True
    m.novo(_castical(2.60, 0.78, semente=2)); m.novo(_castical(4.02, 2.02, semente=5))


# ── 17-12-1998 ─────────────────────────────────────────────────────
def _caco(x, y, z, r, rnd, mat, pai):
    """Pedaço de reboco: um caroço de faces quebradas."""
    import bmesh
    bm = bmesh.new(); [bm.verts.new(Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * r * rnd.uniform(0.75, 1.1)) for _ in range(16)]; bmesh.ops.convex_hull(bm, input=bm.verts); [setattr(v.co, "z", v.co.z * 0.55) for v in bm.verts]; me = bpy.data.meshes.new("caco"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("caco", me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); o.parent = pai; o.location = (x, y, z); return o


def _camera_caida(x, y, giro, sobe, rola, semente, esc=1.5):
    """Uma câmera arrancada da parede: o braço torto com o pedaço de reboco nos parafusos é o que a deixa de pé, virada para cima; o fio arrebentado ficou para trás. giro e sobe = quantos graus a lente erra, para o lado e para baixo, a câmera que filma."""
    rnd = random.Random(semente); g = vazio(nome="cam_caida"); sobe = math.degrees(math.atan2(CZ - 0.25, math.hypot(CX - x, CY - y))) - sobe; a = math.atan2(CY - y, CX - x) + rad(giro); s, c = math.sin(rad(sobe)), math.cos(rad(sobe)); d = Vector((math.cos(a) * c, math.sin(a) * c, s)); z = esc * (0.150 * s + 0.044 * c) + 0.004
    k = camera_vigia(x, y, z, tuple(Vector((x, y, z)) + d), None, esc, True); k.parent = g; k.rotation_euler.rotate_axis("Y", rad(rola)); bpy.context.view_layer.update(); mw = k.matrix_world.copy(); w = lambda *p: mw @ Vector(p)
    aro = liso("aro_l", (0.74, 0.74, 0.72), 0.30, brilho=0.8); caixa(0.1055, 0.006, 0.0885, 0, -0.1125, -0.044, liso("frente_l", (0.012, 0.012, 0.013), 0.5), 0.002, pai=k); torno([(0.0325, 0), (0.0410, 0.002), (0.0410, 0.017), (0.0385, 0.020), (0.0352, 0.020), (0.0330, 0.017), (0.0325, 0.001)], 0, -0.136, 0, aro, 36, k, rx=90); torno([(0.0328, 0.004), (0.0315, 0.0085), (0.0275, 0.0135), (0.0215, 0.0175), (0.0140, 0.0203), (0.0070, 0.0215), (0.0010, 0.0218)], 0, -0.136, 0, liso("vidro_l", (0.002, 0.002, 0.003), 0.06, brilho=0.45), 36, k, rx=90); bola(0.0050, -0.012, -0.1553, 0.013, luz_mat("reflexo_l", 3.0, (1, 1, 1)), sy=0.3, pai=k, seg=10).lightgroup = "ir"          # o aro tem de voltar por dentro: torno() tampa a primeira e a última volta
    al, re, fe = liso("cam_cx", (0.56, 0.56, 0.54), 0.4, brilho=0.5), textura("reboco_q", "plastered_wall_04", 0.7, (0.95, 0.92, 0.86), rel=1.4, mundo=False), M("ferro"); p0, p1 = w(0, -0.030, -0.046), w(0, -0.034, -0.075); u = Vector((math.cos(a), math.sin(a), 0)); b = Vector((p1.x, p1.y, 0.034)) + u * 0.045
    tubo([tuple(p0), tuple(p1), tuple((p1 + b) / 2 - u * 0.030), tuple(b)], 0.0105 * esc / 1.5, al, g, res=5); t = torno([(0.052, 0), (0.054, 0.004), (0.050, 0.009), (0.001, 0.009)], b.x, b.y, 0.030, al, 24, g, rx=rnd.uniform(-14, 14), ry=rnd.uniform(-14, 14)); _caco(b.x + 0.01, b.y - 0.008, 0.020, 0.075, rnd, re, g)
    [cil(0.0045, 0.030, b.x + 0.034 * math.cos(q), b.y + 0.034 * math.sin(q), 0.046, fe, pai=g, lados=8) for q in (0.5, 2.6, 4.7)]
    f0, f1 = w(0.012, 0.148, -0.010), w(0.012, 0.205, -0.016); tr = -u; la = Vector((-tr.y, tr.x, 0)) * rnd.choice((-1, 1)); pts = [f0, f1, Vector((f1.x, f1.y, 0)) + tr * 0.07 + Vector((0, 0, 0.012)), Vector((f1.x, f1.y, 0.007)) + tr * 0.18 + la * 0.06, Vector((f1.x, f1.y, 0.007)) + tr * 0.27 + la * 0.17, Vector((f1.x, f1.y, 0.007)) + tr * 0.24 + la * 0.30, Vector((f1.x, f1.y, 0.016)) + tr * 0.33 + la * 0.38]
    tubo([tuple(p) for p in pts], 0.0065, liso("fio_cam", (0.30, 0.30, 0.29), 0.5), g, res=6); e = pts[-1]; [tubo([tuple(e), tuple(e + tr * 0.022 + la * (0.012 + 0.012 * q_) + Vector((0, 0, 0.010 * (q_ - 1)))), tuple(e + tr * 0.036 + la * (0.012 + 0.030 * (q_ - 1)) + Vector((0, 0, 0.014 * (q_ - 1))))], 0.0022, liso("cobre", (0.72, 0.52, 0.36), 0.3, 0.5), g, res=2) for q_ in range(3)]
    for _ in range(6): t_, r_ = rnd.uniform(0, 6.28), rnd.uniform(0.10, 0.26); _caco(b.x + math.cos(t_) * r_, b.y + math.sin(t_) * r_, 0.006, rnd.uniform(0.010, 0.024), rnd, re, g)
    return g


CAIDAS = ((2.80, 0.90, -3, 9, 4), (3.24, 1.02, 4, 5, -7), (3.28, 0.46, -2, 8, 6), (3.70, 0.74, 3, 4, -4), (3.98, 1.24, -4, 7, 8))


def _cameras(N, m, q=0):
    """As cinco câmeras do Doze, arrancadas, no chão. Todas as lentes apontam para a câmera que está filmando."""
    for k, (x, y, giro, sobe, rola) in enumerate(CAIDAS): m.novo(_camera_caida(x, y, giro, sobe, rola, 11 + k))


# ── 24-12-1998 ─────────────────────────────────────────────────────
def _treze(x, z):
    """O 13 do molde: x, z a partir do centro, em metros; 45 cm de altura. As pontes do molde cortam os números."""
    def arco(cx, cz, a0, a1): r = math.hypot(x - cx, z - cz); a = math.degrees(math.atan2(z - cz, x - cx)) % 360; return 0.052 < r < 0.119 and any(a0 <= a + k <= a1 for k in (0, 360, -360))
    if -0.150 < x < -0.082 and abs(z) < 0.225 and abs(z + 0.02) > 0.010: return True                       # o 1
    if 0.150 < z < 0.225 and -0.205 < x < -0.150 and z < 0.225 - (-0.150 - x) * 0.9 and z > 0.170 - (-0.150 - x) * 0.55: return True
    if abs(x - 0.098) < 0.008 and z > 0.05: return False
    return arco(0.098, 0.106, -62, 168) or arco(0.098, -0.106, 192, 422) or (0.030 < x < 0.118 and abs(z) < 0.036 and x > 0.052)


def _caixote(N, m, q=0):
    """Um caixote em pé, de tábuas deitadas com vão entre elas, amarrado com corda. O 13 foi pintado com molde na frente. Por duas frestas saem dedos compridos; de outra cai uma mecha de cabelo branco."""
    x, y = 3.32, 0.86; W, D, H_ = 0.80, 0.56, 2.04; rz = olha_camera(CAM, x, y) - 5; g = vazio(x, y, 0, rz, "caixote"); m.novo(g); rnd = random.Random(13); tb = [madeira("pinho_%d" % k, a, b, 0, 0.85) for k, (a, b) in enumerate((((0.56, 0.44, 0.29), (0.42, 0.31, 0.19)), ((0.49, 0.38, 0.25), (0.36, 0.265, 0.165)), ((0.60, 0.475, 0.32), (0.45, 0.335, 0.21))))]; mt = madeira("pinho_v", (0.50, 0.385, 0.25), (0.36, 0.265, 0.165), 2, 0.85)
    n = 11; pas = (H_ - 0.02) / n; alt = pas - 0.036; e = 0.022; tinta = liso("tinta_molde", (0.016, 0.015, 0.015), 0.75, brilho=0.2); caixa(W - 0.12, D - 0.12, H_ - 0.06, 0, 0, 0.03, liso("dentro_cx", 0.0016, 1.0, brilho=0.0), 0, pai=g); V, F = [], []; zc = 1.475
    for i in range(n):
        z = 0.012 + pas * i; dz = rnd.uniform(-0.004, 0.004); t = tb[rnd.randrange(3)]; caixa(W, e, alt, 0, -D / 2 + e / 2, z + dz, t, 0.0025, pai=g, ry=rnd.uniform(-0.35, 0.35)); caixa(W, e, alt, 0, D / 2 - e / 2, z, tb[rnd.randrange(3)], 0.0025, pai=g); [caixa(e, D - 2 * e, alt, s * (W / 2 - e / 2), 0, z + rnd.uniform(-0.004, 0.004), tb[rnd.randrange(3)], 0.0025, pai=g) for s in (-1, 1)]
        c = 0.0042                                                                      # a tinta: só onde há tábua, gasta pela escova
        for iz in range(int(alt / c)):
            for ix in range(-52, 52):
                px, pz = ix * c, z + dz + 0.003 + iz * c
                if _treze(px + c / 2, pz + c / 2 - zc) and noise.noise((px * 24, pz * 24, 1.0)) + 0.55 * noise.noise((px * 90, pz * 90, 4.0)) < 0.46: k = len(V); V += [(px, 0, pz), (px + c, 0, pz), (px + c, 0, pz + c), (px, 0, pz + c)]; F.append((k, k + 1, k + 2, k + 3))
    o = malha("treze_molde", V, F, tinta, False, g); o.location.y = -D / 2 - 0.0016
    for sx in (-1, 1):
        caixa(0.070, 0.020, H_ - 0.01, sx * (W / 2 - 0.036), -D / 2 - 0.010, 0.005, mt, 0.003, pai=g); [caixa(0.020, 0.070, H_ - 0.01, sx * (W / 2 + 0.010), sy * (D / 2 - 0.036), 0.005, mt, 0.003, pai=g) for sy in (-1, 1)]; [cil(0.0055, 0.005, sx * (W / 2 - 0.036) + rnd.uniform(-0.012, 0.012), -D / 2 - 0.0215, 0.012 + pas * i + alt * 0.5, M("ferro"), "Y", 8, pai=g) for i in range(n)]
    [caixa(W + 0.03, 0.105, 0.022, 0, -D / 2 + 0.05 + 0.1155 * k, H_, tb[k % 3], 0.003, pai=g) for k in range(5)]
    co = pano("corda_cx", (0.56, 0.48, 0.35), 1.0, 120, 0.3); a, b = W / 2 + 0.026, D / 2 + 0.026                         # a corda: duas voltas e uma por cima, com o nó na frente
    for z in (0.53, 1.80): tubo([(-a, -b, z), (0.0, -b - 0.004, z - 0.010), (a, -b, z + 0.004), (a, b, z), (-a, b, z)], 0.0095, co, g, ciclico=False, res=1); tubo([(-a, b, z), (-a, -b, z)], 0.0095, co, g, res=1)
    xk = -0.262; tubo([(xk, -b - 0.008, 0.02), (xk, -b - 0.010, 0.53), (xk, -b - 0.010, 1.80), (xk, -b - 0.006, H_ + 0.030), (xk, b, H_ + 0.030)], 0.0095, co, g, res=1)
    for z in (0.53, 1.80): bola(0.021, xk, -b - 0.010, z, co, sx=1.2, sy=0.7, pai=g, seg=12); [tubo([(xk, -b - 0.012, z), (xk + s * 0.035, -b - 0.020, z - 0.035), (xk + s * 0.050, -b - 0.012, z - 0.105)], 0.0070, co, g, res=3) for s in (-1, 1)]
    beira = lambda i: 0.012 + pas * i + alt                                              # a beira de cima da tábua i: é nela que os dedos se seguram
    for i, xx, esp in ((5, 0.150, 1), (4, -0.100, -1)):
        f = figura("dedos_fresta", xx, -D / 2 - 0.014, beira(i) + 0.004, 0, 0, g); f.scale = (1.55 * esp, 1.50, 1.50); bpy.context.view_layer.update()
        for o in filhos(f):                                                            # o polegar fica do lado de dentro: a ponta dele furava a tábua
            if o.type == "MESH": b = bmesh.new(); b.from_mesh(o.data); M_ = f.matrix_world.inverted() @ o.matrix_world; bmesh.ops.delete(b, geom=[v for v in b.verts if (M_ @ v.co).x < -0.066 and (M_ @ v.co).z < 0.045], context="VERTS"); b.to_mesh(o.data); b.free()
        clareia(m, f, CAM, 1.3, 1.2, alvo=(x, y, 1.0))
    rng = np.random.default_rng(3); nf = 260; z0 = beira(3) + 0.012; t = np.linspace(0, 1, 26); x0 = 0.205 + rng.normal(0, 0.018, nf); L_ = rng.uniform(0.30, 0.46, nf); P = np.zeros((nf, 26, 3)); fa = rng.uniform(0, 6.28, nf)      # a mecha: sai da fresta, dobra na beira e cai
    for j, s in enumerate(t): c = s * L_; fora = np.clip(c / 0.060, 0, 1); P[:, j, 0] = x0 + 0.014 * np.sin(s * 5 + fa * 0.25) * s + (x0 - 0.205) * -0.35 * s; P[:, j, 1] = -D / 2 + 0.045 - 0.062 * np.sin(fora * math.pi / 2) - rng.uniform(0, 0.006, nf) - 0.004 * np.sin(s * 9 + fa); P[:, j, 2] = z0 - np.maximum(0, c - 0.045)
    h = vazio(nome="mecha_c", pai=g); carne.fitas(P, 0.00065, cabelo_branco(), rng, None, "mecha", h, 0.35); clareia(m, h, CAM, 1.0, 1.2, alvo=(x, y, 0.8))


def cabelo_branco():
    from gente import cabelo_mat
    return cabelo_mat("cabelo_mecha", (0.74, 0.73, 0.70), 0.15)


ANOM = {"sala_natal": _natal, "sala_benze": _benze, "sala_moedas": _moedas, "sala_cameras": _cameras, "sala_caixote": _caixote}
NOITES = {"sala_natal": [1, 2], "sala_benze": [2, 3], "sala_moedas": [2, 3], "sala_cameras": [3], "sala_caixote": [3]}
QUADROS = {}
PODE = [("caixao", "morta_moedas"), ("caixote", "dedos_fresta"), ("cam_caida", "piso")]
