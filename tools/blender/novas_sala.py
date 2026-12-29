"""CAM 2 · Sala: as aparições (rodada 7). Cada uma é uma mudança na sala que comodo_sala.monta() deixou parada; a sala parada não muda.
No chão da frente os pontos vêm de no_chao(u, v): u anda para a direita da imagem, v para longe da câmera."""
from comodo_sala import *
import numpy as np
import comodo_sala as C

DIR, FUN = (0.6224, 0.7827), (-0.7827, 0.6224)                                         # a direita e o fundo da imagem, no assoalho
IMG = lambda n: os.path.join(TEX, "r7_sala_%s.png" % n)


# ── ajudantes ──────────────────────────────────────────────────────
def suave(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def no_chao(x, y, u, v=0.0): return x + DIR[0] * u + FUN[0] * v, y + DIR[1] * u + FUN[1] * v


def poe(m, nome, x, y, giro=0.0, z=0.0, v=0, luz=0.0, alvo=1.2, expo=1.0, e=1.0):
    """Uma figura pronta, virada para a câmera (mais giro graus), com um pouco de claridade só nela."""
    f = figura(nome, x, y, z, olha_camera(CAM, x, y) + giro, v); f.scale = (e,) * 3; m.novo(f)
    if luz: clareia(m, f, CAM, luz, expo, alvo=(x, y, alvo))
    return f


def fios(linhas, r, mat, pai=None, nome="fios", res=3):
    """Muitas linhas numa peça só."""
    cu = bpy.data.curves.new(nome, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 2; cu.resolution_u = res; cu.materials.append(mat)
    for pts in linhas:
        s = cu.splines.new("NURBS"); s.points.add(len(pts) - 1)
        for p, q in zip(s.points, pts): p.co = (*q, 1)
        s.use_endpoint_u = True; s.order_u = min(4, len(pts))
    o = bpy.data.objects.new(nome, cu); bpy.context.scene.collection.objects.link(o)
    if pai is not None: o.parent = pai
    return o


def _liso_por(pts, n):
    """Curva macia que passa pelos pontos (Catmull-Rom), em n + 1 amostras; cada ponto leva o raio junto."""
    p = np.array(pts, float); p = np.r_[[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]; m = len(pts) - 1; r = []
    for k in range(n + 1): t = k / n * m; i = min(m - 1, int(t)); t -= i; a, b, c, d = p[i:i + 4]; r.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(r)


def tromba(nome, pts, mat, pai=None, n=24, lados=20, forma=None, uvs=None):
    """Tubo de raio que varia: pts = [(x, y, z, raio), ...]. forma(a, t) multiplica o raio no ângulo a, à altura t; uvs = quantas vezes a imagem dá a volta e sobe."""
    q = _liso_por(pts, n); c, r = q[:, :3], np.maximum(q[:, 3], 1e-4); tg = np.gradient(c, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; u = np.cross(tg[0], (1.0, 0, 0)); u = u if np.linalg.norm(u) > 0.1 else np.cross(tg[0], (0, 1.0, 0)); v, uv = [], []; L_ = lados + (1 if uvs else 0)
    for i in range(n + 1):
        u = u - tg[i] * (u @ tg[i]); u /= np.linalg.norm(u); w = np.cross(tg[i], u)
        for k in range(L_): a = 2 * math.pi * k / lados; e = r[i] * (forma(a, i / n) if forma else 1); v.append(tuple(c[i] + e * (math.cos(a) * u + math.sin(a) * w))); uv.append((k / lados * (uvs or (1, 1))[0], i / n * (uvs or (1, 1))[1]))
    return malha(nome, v, [(i * L_ + k, i * L_ + (k + 1) % L_, (i + 1) * L_ + (k + 1) % L_, (i + 1) * L_ + k) for i in range(n) for k in range(lados)], mat, True, pai, uv if uvs else None)


def lencol(larg, comp, x, y, z, corpos, giro=0, passos=190, malha_=0.034, semente=1, chao=0.004, atrito=0.42, voltas=7, sobra=1.0, bico=None):
    """Lençol que cai de verdade em cima das coisas (a mesma conta do sótão): pontos ligados por fios que não esticam, soltos do alto sobre `corpos` e o chão.
    bico = (x, y, graus): o pano já começa em tenda por cima daquele ponto; estendido, ele caía tão depressa que atravessava uma cabeça sozinha.
    corpos = [(cx, cy, z0, dx, dy, dz, rz, canto)], caixas de canto redondo. sobra < 1 solta o pano já amassado. Devolve os pontos (linhas × colunas × 3)."""
    nx, ny = round(larg / malha_), round(comp / malha_); dx, dy = larg / nx, comp / ny; rng = np.random.default_rng(semente); c, s = math.cos(rad(giro)), math.sin(rad(giro)); X, Y = np.meshgrid((np.arange(nx + 1) / nx - 0.5) * larg, (np.arange(ny + 1) / ny - 0.5) * comp)
    X, Y, O = X * sobra, Y * (1 + sobra) / 2, (1 - sobra) * 0.10 * np.sin(X * 23 + 3 * np.sin(Y * 5 + semente)) + rng.normal(0, 0.004, X.shape); P_ = np.stack([x + X * c - Y * s, y + X * s + Y * c, z + O], -1).astype(np.float32)
    if bico: D = P_[..., :2] - np.array(bico[:2]); l = np.linalg.norm(D, axis=-1); k = np.maximum(l - 0.09, 0) / np.maximum(l, 1e-6); P_[..., :2] = np.array(bico[:2]) + D * (1 - k * (1 - math.cos(rad(bico[2]))))[..., None]; P_[..., 2] = np.maximum(P_[..., 2] - l * k * math.sin(rad(bico[2])), chao)
    Q = P_.copy(); dg = math.hypot(dx, dy); T = slice(None); pares = [((T, slice(k, -1, 2)), (T, slice(k + 1, None, 2)), dx, 0.5, 0) for k in (0, 1)] + [((slice(k, -1, 2), T), (slice(k + 1, None, 2), T), dy, 0.5, 0) for k in (0, 1)]
    for k in (0, 1): pares += [((slice(k, -1, 2), slice(0, -1)), (slice(k + 1, None, 2), slice(1, None)), dg, 0.16, 0), ((slice(k, -1, 2), slice(1, None)), (slice(k + 1, None, 2), slice(0, -1)), dg, 0.16, 0)]
    for k in range(4): pares += [((T, slice(k, -2, 4)), (T, slice(k + 2, None, 4)), 2 * dx, 0.05, 1), ((slice(k, -2, 4), T), (slice(k + 2, None, 4), T), 2 * dy, 0.05, 1)]
    caixas = [(np.array([a, b, z0 + h / 2], np.float32), np.array([l / 2, w / 2, h / 2], np.float32) - r, math.cos(rad(rz)), math.sin(rad(rz)), r + 0.010) for a, b, z0, l, w, h, rz, r in corpos]
    for it in range(passos):
        V = (P_ - Q) * (0.985 if it < passos * 0.7 else 0.93); Q = P_.copy(); P_ += V; P_[..., 2] -= 9.8 * 0.0165 ** 2
        for _ in range(voltas):
            for a, b, d, k, so in pares:
                A, B = P_[a], P_[b]; A = A[:B.shape[0], :B.shape[1]]; D = B - A; l = np.sqrt(np.einsum("ijk,ijk->ij", D, D)) + 1e-9; e = (1 - d / l) * k; e = np.minimum(e, 0) if so else e; D *= e[..., None]; A += D; B -= D
            for o, h, co, si, r in caixas:
                R = P_ - o; q = np.stack([R[..., 0] * co + R[..., 1] * si, R[..., 1] * co - R[..., 0] * si, R[..., 2]], -1); g = np.abs(q) - h; m = (g < r).all(-1)
                if not m.any(): continue
                q, g = q[m], g[m]; f = np.maximum(g, 0); lf = np.sqrt((f * f).sum(1)); d = lf + np.minimum(g.max(1), 0) - r; n = np.where((lf > 1e-6)[:, None], f / np.maximum(lf, 1e-6)[:, None], np.eye(3)[g.argmax(1)]) * np.sign(q); n = np.stack([n[:, 0] * co - n[:, 1] * si, n[:, 0] * si + n[:, 1] * co, n[:, 2]], 1); d = np.minimum(d, 0)[:, None]; W = P_[m] - n * d; F = W - Q[m]; F -= n * (F * n).sum(1)[:, None]; P_[m] = W - F * atrito * (d < 0)
            m = P_[..., 2] < chao; P_[m, 2] = chao; P_[m, :2] -= (P_[m, :2] - Q[m, :2]) * 0.6
    return P_


def pano_de(P_, mat, nome="lencol", pai=None):
    h, w = P_.shape[:2]; o = malha(nome, [tuple(float(c) for c in q) for q in P_.reshape(-1, 3)], [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(h - 1) for i in range(w - 1)], mat, True, pai, [(i / (w - 1), j / (h - 1)) for j in range(h) for i in range(w)]); s = o.modifiers.new("macio", "SUBSURF"); s.levels = s.render_levels = 1; return o


def copia(g, x, y, z, rz=0.0, e=1.0, pai=None):
    """Outra peça igual (o grupo e o que tem dentro), sem tirar a primeira do lugar."""
    n = vazio(x, y, z, rz, g.name, pai); n.scale = (e,) * 3; par = {g: n}
    for o in filhos(g):
        c = o.copy(); bpy.context.scene.collection.objects.link(c); c.hide_render = False; par[o] = c
    for o, c in par.items():
        if o is not g: c.parent = par[o.parent]; c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    return n


# ── leves ──────────────────────────────────────────────────────────
def novelo(r, cor, nome, pai, semente):
    """Novelo de lã: a bola e as voltas do fio por cima, em cinco direções."""
    g = vazio(nome="novelo", pai=pai); mt = pano(nome, cor, 1.0, 30, 0.1); bola(r * 0.95, 0, 0, 0, pano(nome + "_e", tuple(c * 0.45 for c in cor), 1.0, 30, 0.1), pai=g, seg=24); rnd = random.Random(semente); L_ = []
    for b in range(6):
        R = Euler((rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), 0)).to_matrix()
        for j in range(-3, 4): d = j * r * 0.155; c = math.sqrt(r * r - d * d) * 1.03; L_.append([tuple(R @ Vector((c * math.cos(2 * math.pi * k / 14), c * math.sin(2 * math.pi * k / 14), d))) for k in range(15)])
    fios(L_, r * 0.070, mt, g, "voltas"); return g


LAS = ((0.66, 0.63, 0.55), (0.40, 0.42, 0.47), (0.62, 0.48, 0.45), (0.70, 0.68, 0.63), (0.47, 0.42, 0.33))


def _novelos(N, m, q=0):
    """Os novelos saem do cesto um atrás do outro e param em fila, do mesmo tamanho o vão entre eles. O fio de cada um fica esticado até o cesto."""
    b = [o for o in N["cesto"].children if o.name.startswith("bola")]; m.esconder(*[o for o in N["cesto"].children if not o.name.startswith(("wicker", "vara"))][:3 + 6 * 3 if q > 0.45 else 6 * 2]); g = vazio(nome="novelos"); r = 0.082; X, Y = 3.52, 2.20
    for k in range(5):
        t = suave((q - 0.10 * k) / 0.60)
        if t <= 0: continue
        tx, ty = no_chao(3.76, 1.30, 0.37 * (k - 2)); d = Vector((tx - X, ty - Y, 0)); L_ = d.length; d.normalize(); s = 0.20 + (L_ - 0.20) * t; x, y = X + d.x * s, Y + d.y * s; o = novelo(r, LAS[k], "la_nv%d" % k, g, k + 2); o.location = (x, y, r + 0.003); o.rotation_euler = Matrix.Rotation((s - L_) / r, 4, Vector((-d.y, d.x, 0))).to_euler(); e = (1 - t) * 0.09
        p = [(X - 0.03 * d.x, Y - 0.03 * d.y, 0.10), (X + 0.10 * d.x, Y + 0.10 * d.y, 0.190), (X + 0.205 * d.x, Y + 0.205 * d.y, 0.150 if s > 0.42 else 0.17)]
        if s > 0.42: p += [(X + d.x * (0.30 + (s - 0.36) * w) - d.y * e * math.sin(w * 9 + k), Y + d.y * (0.30 + (s - 0.36) * w) + d.x * e * math.sin(w * 9 + k), 0.010) for w in [i / 10 for i in range(11)]]
        else: p += [(x, y, r)]
        tubo(p, 0.0058, pano("la_nv%d" % k, LAS[k], 1.0, 30, 0.1), g, res=4)
    m.novo(g)


def _quinto_retrato(N, m, q=0):
    """Um quinto retrato, embaixo do da Célia: uma cadeira de balanço vazia."""
    m.novo(quadro(0.035, 1.90, 1.50, 0.33, 0.43, 90, None, "escura", torto=-1.2, mat_img=foto_mat("tx_sala_cadeira", IMG("cadeira"), None, "UV", "FLAT", 1.45, 0.35)))


def _relogio_porta(N, m, q=0):
    """A porta de vidro da caixa do relógio abre devagar. O pêndulo não está lá; os ponteiros pararam em 3:33."""
    r = N["rel"]; m.esconder(r["pendulo"]); m.mover(r["hora"], giro=(0, 98.5, 0)); m.mover(r["minuto"], giro=(0, 102, 0)); w, h = 0.335, 0.90; p = vazio(-0.168, -0.132, 0.56, -112 * suave(q), "porta_rel", r["g"]); md = madeira("porta_rel", (0.30, 0.185, 0.105), (0.18, 0.105, 0.060), 2, 0.3)
    for x in (0.0225, w - 0.0225): caixa(0.045, 0.024, h, x, 0, 0, md, 0.005, pai=p)
    for z in (0.0, h - 0.055): caixa(w - 0.09, 0.022, 0.055, w / 2, 0, z, md, 0.005, pai=p)
    plano(w - 0.085, h - 0.10, w / 2, 0.002, h / 2, liso("vidro_rel", (0.62, 0.66, 0.66), 0.12, brilho=0.8, alfa=0.10), 90, 0, p, "vidro_rel"); bola(0.014, w - 0.022, -0.022, h / 2, M("latao"), pai=p, seg=12); m.novo(p)


def _tacas(N, m, q=0):
    """Treze taças da cristaleira no chão, em cunha, apontando para a câmera. Todas cheias até a boca. Na cristaleira só cabiam onze."""
    P_ = [o for o in filhos(N["cri"]["louca"]) if o.type == "MESH"]; m.esconder(*P_[:5], *P_[9:15]); g = vazio(nome="tacas"); liq = liso("vinho_s", (0.030, 0.004, 0.005), 0.04, brilho=1.0); br = P_[1]
    for v, n in ((0.60, 5), (0.36, 4), (0.11, 3), (-0.15, 1)):
        for k in range(n):
            x, y = no_chao(3.80, 1.17, 0.245 * (k - (n - 1) / 2), v); t = vazio(x, y, 0.001, 0, "taca", g); t.scale = (1.42, 1.42, 1.36); c = br.copy(); bpy.context.scene.collection.objects.link(c); c.parent = t; c.location = (0, 0, 0); c.hide_render = False; torno([(0.0655, 0), (0.0655, 0.0015)], 0, 0, 0.226, liq, 28, t, "vinho")
    m.novo(g)


def _cortina_fecha(N, m, q=0):
    """As duas cortinas se fecham devagar, sem ninguém."""
    k = suave(q); m.esconder(*N["cort"])
    for x0, x1, s in ((1.98, 2.32 + 0.41 * k, 3), (3.08 - 0.41 * k, 3.42, 5)):
        m.novo(cortina(x0, x1, P - 0.13, 2.62, 2.5, N["cort_m"], (x1 - x0) / (5.01 if k > 0 else 3.01), 0.085 - 0.02 * k, semente=s))


CARTAS = [(3, 0.0)] + [None] * 7


def _cartas(N, m, q=0):
    """As cartas da Célia entram por baixo da porta da rua, umas atrás das outras. Nenhuma foi aberta."""
    n = (4, 9, 15, 22, 29, 36, 43, 50)[int(q)]; rnd = random.Random(31); v, f, uv, topo_ = [], [], [], []; W, H_ = 0.255, 0.175
    for k in range(n):
        d = 0.22 + 1.18 * (rnd.random() ** 1.15) * min(1.0, 0.45 + k / 22); a = rnd.gauss(0, 0.42); x, y = 0.10 + d * math.cos(a), 1.10 + 0.80 * d * math.sin(a); g = rnd.uniform(0, 360); i = rnd.randrange(8)
        if k == n - 1: x, y, g = 0.055, 0.86 + 0.48 * ((int(q) * 0.62) % 1.0), 90 + rnd.uniform(-9, 9)      # a última ainda está na metade
        z = max([0.004] + [t + 0.0045 for tx, ty, t in topo_ if math.hypot(tx - x, ty - y) < 0.215]); topo_.append((x, y, z)); c, s = math.cos(rad(g)), math.sin(rad(g)); ix, iy = rnd.uniform(-0.05, 0.05) * (z > 0.005), rnd.uniform(-0.05, 0.05) * (z > 0.005); b = len(v)
        for px, py in ((-1, -1), (1, -1), (1, 1), (-1, 1)): lx, ly = px * W / 2, py * H_ / 2; v.append((x + lx * c - ly * s, y + lx * s + ly * c, z + 0.007 * (abs(ix) + abs(iy)) / 0.05 + ix * lx + iy * ly)); uv.append((((i % 4) + (px + 1) / 2) / 4, (1 - i // 4 + (py + 1) / 2) / 2))
        f.append((b, b + 1, b + 2, b + 3))
    o = malha("cartas", v, f, foto_mat("tx_cartas_c", IMG("cartas"), None, "UV", "FLAT", 1.15, 0.9), False, None, uv); s = o.modifiers.new("e", "SOLIDIFY"); s.thickness = 0.0018; s.offset = 1; m.novo(o)


def _tv_pilha(N, m, q=0):
    """Quatro televisões empilhadas no meio da sala, todas ligadas no chuvisco."""
    X, Y = 3.42, 1.20; rz = olha_camera(CAM, X, Y); pai = vazio(X, Y, 0, rz, "pilha")
    for k, (dx, dy, g) in enumerate(((0.0, 0.0, 0), (0.05, 0.01, -7), (-0.04, 0.02, 6), (0.02, 0.0, -4))):
        T = televisao(0, 0, 0); base_ = T["g"]; bpy.context.view_layer.update()      # sem isto o lugar das peças novas ainda vale zero
        for o in list(filhos(base_)):
            zs = [(o.matrix_local @ w.co).z for w in o.data.vertices]
            if min(zs) < 0.495 or (k < 3 and min(zs) > 0.955): bpy.data.objects.remove(o, do_unlink=True)      # sem o móvel, e antena só na de cima
        base_.parent = pai; base_.location = (dx, dy, -0.5 + 0.473 * k); base_.rotation_euler[2] = rad(g); t = T["tela"]; t.data.materials[0] = tela_acesa("tv_%d.png" % ((int(q) + k) % 3), 0.85); t.lightgroup = "out"
    m.novo(pai); d = Vector((math.sin(rad(rz)), -math.cos(rad(rz)), 0)); l = area(X + d.x * 0.45, Y + d.y * 0.45, 0.95, (30, 23, 27)[int(q) % 3], (d.x, d.y, -0.30), 0.40, "out", (0.80, 0.88, 1.0), 1.5); l.visible_glossy = False; m.novo(l)


# ── estranhas ──────────────────────────────────────────────────────
def _afunda(o, cx, cy, r, fundo, costas):
    """Malha nova da peça, com a almofada cedendo em (cx, cy) do mundo e o encosto atrás dela também. A almofada do modelo é um quadrado só: aqui ela ganha pontos no meio."""
    import bmesh
    bpy.context.view_layer.update(); mw = o.matrix_world.copy(); inv = mw.inverted(); me = o.data.copy(); bm = bmesh.new(); bm.from_mesh(me)
    for volta in range(2):
        E_ = {e for fc in bm.faces for e in fc.edges if (lambda c: abs(c.x - cx) < 0.62 and 3.02 < c.y < 3.95 and c.z > 0.30)(mw @ fc.calc_center_median()) and e.calc_length() * mw.to_scale()[0] > 0.05}
        bmesh.ops.subdivide_edges(bm, edges=list(E_), cuts=3 if volta == 0 else 1, use_grid_fill=True)
    for v in bm.verts:
        p = mw @ v.co; dx, dy = (p.x - cx) / r, (p.y - cy) / (r * 0.92)
        if 0.30 < p.z < 0.60 and p.y < 3.74: k = math.exp(-(dx * dx + dy * dy) ** 1.25 * 1.1); p.z -= fundo * k * min(1.0, max(0.0, (p.z - 0.33) / 0.12)); p.y -= 0.018 * k * (1 if p.y < 3.2 else 0) * fundo / 0.15
        elif p.z >= 0.55 and p.y > 3.60 and p.z < 1.0: k = math.exp(-(dx * dx) * 1.3 - ((p.z - 0.78) / 0.20) ** 2); p.y += costas * k
        v.co = inv @ p
    bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    if hasattr(me, "use_auto_smooth"): me.use_auto_smooth = False                      # as normais guardadas do modelo são as da almofada cheia
    return me


def _sofa_senta(N, m, q=0):
    """O assento do sofá afunda devagar, como se alguém pesado se sentasse. A toalhinha do encosto escorrega junto."""
    k = suave(q); cx = 2.60
    for o in filhos(N["sofa"]):
        if o.type != "MESH": continue
        a = o.data; m._g(lambda o=o, a=a: setattr(o, "data", a)); o.data = _afunda(o, cx, 3.38, 0.30, 0.175 * k, 0.055 * k)
    m.mover(N["croche"][2], (-0.03 * k, -0.02 * k, -0.075 * k), (-6 * k, 9 * k, 4 * k))


def _tecla(x, w, y0, y1, z, h, mat, pai): return caixa(w, y1 - y0, h, x, (y0 + y1) / 2, z, mat, 0.0015, pai=pai)


def _piano(N, m, q=0):
    """Um piano de armário no meio da sala, com as velas acesas e a partitura aberta. As teclas descem sozinhas."""
    X, Y = 3.42, 1.22; g = vazio(X, Y, 0, olha_camera(CAM, X, Y), "piano"); W = 1.40; pr, px_ = madeira("piano", (0.115, 0.062, 0.036), (0.060, 0.032, 0.020), 2, 0.22), madeira("piano_x", (0.115, 0.062, 0.036), (0.060, 0.032, 0.020), 0, 0.22); la = M("latao"); br, pt = liso("marfim", (0.74, 0.71, 0.62), 0.25, brilho=0.6), liso("ebano", (0.010, 0.009, 0.009), 0.2, brilho=0.7)
    for s in (-1, 1): caixa(0.05, 0.56, 1.18, s * (W / 2 - 0.025), 0.03, 0, pr, 0.010, pai=g); caixa(0.07, 0.30, 0.13, s * (W / 2 - 0.035), -0.20, 0.625, pr, 0.014, pai=g); torno([(0.030, 0), (0.036, 0.03), (0.022, 0.07), (0.030, 0.30), (0.040, 0.50), (0.026, 0.56), (0.036, 0.625)], s * (W / 2 - 0.055), -0.29, 0, pr, 16, g)
    caixa(W - 0.09, 0.30, 0.50, 0, 0.13, 0.70, px_, 0.004, pai=g); caixa(W + 0.05, 0.40, 0.035, 0, 0.11, 1.18, px_, 0.012, pai=g); caixa(W - 0.09, 0.02, 0.56, 0, -0.01, 0.07, px_, 0.004, pai=g); caixa(W - 0.09, 0.05, 0.08, 0, -0.03, 0, px_, 0.006, pai=g); caixa(W - 0.03, 0.34, 0.050, 0, -0.17, 0.630, px_, 0.006, pai=g); caixa(W - 0.12, 0.022, 0.022, 0, -0.330, 0.680, px_, 0.004, pai=g)
    for s in (-1, 1): caixa(0.36, 0.012, 0.30, s * 0.42, -0.026, 0.82, pr, 0.010, pai=g); caixa(0.24, 0.012, 0.36, s * 0.0 + s * 0.12, -0.028, 0.79, pr, 0.010, pai=g) if s > 0 else caixa(0.24, 0.012, 0.36, -0.12, -0.028, 0.79, pr, 0.010, pai=g)
    caixa(W - 0.13, 0.020, 0.115, 0, -0.050, 0.700, px_, 0.004, rx=-12, pai=g); n, w = 36, 0.0335; x0 = -n * w / 2; rnd = random.Random(int(q) * 7 + 3); acorde = {[(4, 6, 8), (2, 5, 9), (6, 8, 11), (1, 4, 8), (3, 5, 7), (5, 9, 12)][int(q)][k] for k in range(3)} | {[(20, 22, 24, 27), (23, 25, 28, 30), (18, 21, 23, 26), (25, 27, 29, 32), (21, 24, 26, 28), (17, 19, 22, 24)][int(q)][k] for k in range(4)}; pre = {(7, 21), (10, 24), (3, 17), (11, 28), (8, 22), (0, 31)}; pre = [(7, 21), (10, 24), (3, 17), (11, 28), (8, 22), (0, 31)][int(q)]
    for k in range(n): b = 0.026 if k in acorde else 0.0; _tecla(x0 + (k + 0.5) * w, w - 0.0022, -0.316, -0.062, 0.683 - b, 0.034, br, g)
    j = 0
    for k in range(n - 1):
        if k % 7 in (2, 6): continue
        b = 0.017 if j in pre else 0.0; j += 1; _tecla(x0 + (k + 1) * w, 0.0165, -0.225, -0.062, 0.712 - b, 0.021, pt, g)
    caixa(0.075, 0.27, 0.050, -(n * w / 2 + 0.030), -0.19, 0.680, px_, 0.004, pai=g); caixa(0.075, 0.27, 0.050, n * w / 2 + 0.030, -0.19, 0.680, px_, 0.004, pai=g); caixa(0.56, 0.030, 0.015, 0, -0.075, 0.860, px_, 0.003, pai=g); papel_plano(IMG("partitura"), 0, -0.058, 1.015, 0.46, 0.30, 79, 0, g, False, ganho=1.25)
    for s in (-1, 1): c = vazio(s * 0.47, -0.05, 1.02, 0, "castical", g); tubo([(0, 0.02, 0), (0, -0.05, -0.02), (0, -0.10, 0.0), (0, -0.10, 0.025)], 0.0075, la, c); torno([(0.034, 0), (0.036, 0.006), (0.014, 0.010), (0.013, 0.030)], 0, -0.10, 0.020, la, 20, c); vela(0, -0.10, 0.10, 0.011, 0.032, True, c, energia=2.6, semente=s + 3); [caixa(0.05, 0.10, 0.014, s * 0.07 * 0.9, -0.075, 0.035, la, 0.005, pai=g)]
    for k in range(3): a = 2 * math.pi * k / 3 + 0.5; tubo([(0.02, -0.72, 0.20), (0.02 + 0.10 * math.cos(a), -0.72 + 0.10 * math.sin(a), 0.14), (0.02 + 0.19 * math.cos(a), -0.72 + 0.19 * math.sin(a), 0.016)], 0.016, pr, g, res=5)
    m.novo(g)


def _copo(N, m, q=0):
    """As letras da brincadeira do copo em roda no chão, com três velas. O copo emborcado anda sozinho: para no S, no A, no I."""
    X, Y = 3.655, 1.270; g = vazio(nome="roda_copo"); R, RV = 0.655, 0.455; T_ = 0.108; v, f, uv = [], [], []

    def carta(k, n, x, y, giro):
        c, s = math.cos(rad(giro)), math.sin(rad(giro)); b = len(v); cx, li = k % 8, k // 8; w = T_ * (n - 0.04)
        for px, py in ((-1, -1), (1, -1), (1, 1), (-1, 1)): u_, w_ = px * w / 2, py * T_ / 2; u_, w_ = u_ * c - w_ * s, u_ * s + w_ * c; v.append((*no_chao(x, y, u_, w_), 0.0035)); uv.append(((cx + 0.02 * n + (n - 0.04 * n) * (px + 1) / 2) / 8, (4 - li + 0.02 + 0.96 * (py + 1) / 2) / 5))
        f.append((b, b + 1, b + 2, b + 3))
    P_ = {}; rnd = random.Random(4)
    for k in range(26): a = rad(90 - 11 - k * 326 / 25); P_[chr(65 + k)] = p = no_chao(X, Y, R * math.cos(a), RV * math.sin(a)); carta(k, 1, *p, rnd.uniform(-7, 7))
    carta(36, 2, *no_chao(X, Y, -0.17, 0.20), 2); carta(38, 2, *no_chao(X, Y, 0.17, 0.20), -2)
    for k in range(10): carta(26 + k, 1, *no_chao(X, Y, -0.262 + 0.131 * (k % 5), 0.00 - 0.145 * (k // 5)), rnd.uniform(-5, 5))
    o = malha("letras", v, f, foto_mat("tx_letras_c", IMG("letras"), None, "UV", "FLAT", 1.2, 0.9), False, g, uv); s = o.modifiers.new("e", "SOLIDIFY"); s.thickness = 0.0015; s.offset = 1
    c = [Vector(P_[l]) for l in "SAI"]; t = min(1.9999, max(0.0, q * 2)); i = int(t); t = suave(t - i); p = c[i].lerp(c[i + 1], t); vd = liso("vidro_copo", (0.86, 0.88, 0.88), 0.10, brilho=1.0, alfa=0.60); be = liso("vidro_beira", (0.95, 0.96, 0.96), 0.12, brilho=1.0); k_ = vazio(p.x, p.y, 0.007, 0, "copo", g)
    torno([(0.054, 0), (0.0555, 0.004), (0.046, 0.128), (0.043, 0.138), (0.002, 0.140)], 0, 0, 0, vd, 36, k_); aro_ = lambda r, z, e: fios([[(r * math.cos(2 * math.pi * j / 24), r * math.sin(2 * math.pi * j / 24), z) for j in range(25)]], e, be, k_, "aro"); aro_(0.0565, 0.005, 0.0052); aro_(0.0465, 0.136, 0.0046); k_.scale = (1.18,) * 3
    for i, (u, w) in enumerate(((-0.88, 0.06), (0.88, 0.10), (-0.72, -0.40))): x, y = no_chao(X, Y, u, w); g_ = vela(x, y, 0.11 + 0.03 * i, 0.020, 0.0, True, g, energia=3.2, semente=i)
    m.novo(g)


def FELTRO(): return pano("feltro_cl", (0.50, 0.46, 0.38), 0.3, 200, 0.15), liso("fita_ch", (0.030, 0.024, 0.022), 0.6)


def _jornal(N, m, q=0):
    """Alguém lê o jornal na poltrona, de chapéu. O jornal baixa devagar: em cima dele só tem o chapéu."""
    p = N["polt1"]; m.mover(p, giro=(0, 0, -34)); k = suave(q); g = vazio(0, 0, 0, 0, "leitor", p); a = 7 + 66 * k; W, H_ = 0.76, 0.54; j = vazio(0, -0.36 + 0.06 * k, 1.02 - 0.37 * k, 0, "jornal", g); j.rotation_euler[0] = rad(-a)
    for s, img in ((1, os.path.join(TEX, "r7_sotao_jornal.png")), (-1, os.path.join(TEX, "jornal_veu.png"))):
        mt = foto_mat("jornal_s%d" % s, img, None, "UV", "FLAT", 1.15, 0.95)
        def f(u, v, s=s): x = (u if s > 0 else 1 - u); return (s * x * W / 2 * 0.985, 0.085 * x + 0.012 * math.sin(v * 5 + s) * x + 0.03 * k * math.sin(v * math.pi) * x, (v - 0.5) * H_ - 0.03 * k * x)
        grade("folha_j", 14, 14, f, mt, j, 0.002)
    h = copia(N["cab"]["chapeu"], 0, 0, 0, 0, 1.10, g); [(setattr(o, "data", o.data.copy()), o.data.materials.__setitem__(0, mt)) for o, mt in zip([o for o in filhos(h) if o.type == "MESH"], FELTRO())]; h.location = (0, -0.060, 1.245); h.rotation_euler = (rad(-6 + 8 * k), 0, rad(180)); m.novo(g)


def coruja(x, y, z, rz, e, vira=0.0, sobe=0.0):
    """Coruja-branca (a rasga-mortalha) pousada: corpo em gota, asas fechadas, a cara branca em forma de coração. Frente −Y; vira = quanto a cabeça girou."""
    g = vazio(x, y, z, rz, "coruja"); g.scale = (e,) * 3; pn = foto_mat("pena_cor", IMG("coruja"), None, "UV", "FLAT", 0.62, 0.9); br = pano("pena_br", (0.92, 0.91, 0.87), 0.3, 90, 0.03); es = liso("orla_cor", (0.150, 0.095, 0.058), 0.9); ol = liso("olho_cor", (0.004, 0.004, 0.004), 0.05, brilho=1.0); bi = liso("bico_cor", (0.55, 0.45, 0.38), 0.4, brilho=0.5)
    tromba("corpo_c", [(0, 0.040, -0.030, 0.026), (0, 0.022, 0.045, 0.070), (0, 0.006, 0.125, 0.094), (0, 0.0, 0.205, 0.093), (0, 0.0, 0.265, 0.070), (0, 0.0, 0.310, 0.052)], pn, g, 26, 30, lambda a, t: 1 + 0.015 * math.sin(a * 9 + t * 30), (1.3, 1.1)); bola(0.086, 0, -0.024, 0.145, br, 0.90, 0.94, 1.42, g, "barriga_c", 26)
    for s in (-1, 1):
        tromba("asa_c", [(s * 0.050, -0.030, 0.272, 0.018), (s * 0.084, 0.006, 0.215, 0.047), (s * 0.086, 0.036, 0.125, 0.046), (s * 0.056, 0.066, 0.030, 0.030), (s * 0.020, 0.088, -0.070, 0.006)], pn, g, 24, 18, lambda a, t: 1 + 0.05 * math.sin(a * 4 + t * 26), (0.5, 1.0))
        tromba("perna_c", [(s * 0.034, -0.030, 0.070, 0.026), (s * 0.036, -0.034, 0.020, 0.015), (s * 0.036, -0.036, -0.004, 0.011)], br, g, 10, 12); [tubo([(s * 0.036, -0.036, 0.004), (s * 0.036 + dx, -0.060, 0.008), (s * 0.036 + dx * 1.3, -0.078, -0.012)], 0.0052, bi, g, res=3) for dx in (-0.016, 0, 0.016)]
    grade("cauda_c", 10, 8, lambda u, v: ((u - 0.5) * (0.060 + 0.050 * v), 0.052 + 0.045 * v - 0.012 * abs(2 * u - 1), 0.02 - 0.13 * v), pn, g, 0.006)
    c = vazio(0, -0.002, 0.322, 0, "cabeca_c", g); c.rotation_euler = (rad(-sobe), 0, rad(vira)); tromba("cranio_c", [(0, 0.004, -0.046, 0.020), (0, 0.006, -0.030, 0.062), (0, 0.006, 0.010, 0.085), (0, 0.004, 0.055, 0.080), (0, 0.000, 0.092, 0.050), (0, -0.002, 0.108, 0.004)], pn, c, 24, 30, None, (1.2, 0.8)); R = lambda a: 0.0900 * (1 - 0.21 * math.exp(-(((a - math.pi / 2) / 0.34) ** 2)) + 0.05 * math.exp(-(((a + math.pi / 2) / 0.40) ** 2)) - 0.05 * sum(math.exp(-(((a + math.pi / 2 - q_) / 0.42) ** 2)) for q_ in (-0.95, 0.95)))

    def cara(u, v):
        a = u * 2 * math.pi - math.pi; r = R(a) * v; px, pz = r * math.cos(a), r * math.sin(a) * 0.96; d = min(math.hypot(px - 0.029, pz - 0.012), math.hypot(px + 0.029, pz - 0.012)); return (px, -0.060 - 0.028 * (1 - v * v) + 0.016 * math.exp(-(d / 0.022) ** 2) - 0.008 * math.exp(-(px / 0.009) ** 2) * (1 - v), 0.030 + pz)
    grade("cara_c", 60, 14, cara, br, c); fios([[cara(k / 48, 1.0) for k in range(49)]], 0.0052, es, c, "orla"); fios([[(s * 0.0045, -0.0925, 0.062), (s * 0.010, -0.0925, 0.046), (s * 0.0115, -0.0935, 0.030)] for s in (-1, 1)], 0.0034, es, c, "ruga")
    for s in (-1, 1): bola(0.0215, s * 0.031, -0.0665, 0.044, ol, 1, 0.62, 1.12, c, "olho_c", 18)
    tromba("bico_c", [(0, -0.086, 0.022, 0.0060), (0, -0.098, 0.010, 0.0066), (0, -0.099, -0.004, 0.0044), (0, -0.092, -0.013, 0.0010)], bi, c, 12, 12); return g


def _coruja(N, m, q=0):
    """Uma coruja branca, enorme, no encosto da poltrona, de costas. Só a cabeça vira, até olhar para trás."""
    x, y = 2.862, 1.318; o = -16; g = coruja(x, y, 0.985, olha_camera(CAM, x, y) + 180 + o, 1.62, (180 - o) * suave(q) * -1 if o > 0 else (180 - o) * suave(q), 26 * suave(q * 1.2 - 0.2)); m.novo(g); clareia(m, g, CAM, 0.045, 1.0, alvo=(x, y, 1.35)); clareia(m, next(o for o in g.children if o.name.startswith("cabeca_c")), CAM, 0.20, 1.0, alvo=(x, y, 1.55))


def _retratos_gritam(N, m, q=0):
    """Os quatro retratos abrem a boca juntos, devagar."""
    for g, n in zip([*N["ret"], N["ret_lado"]], ("ret_rosa3", "ret_vo", "ret_olavo3", "ret_celia2")):
        for o in filhos(g):
            if o.name.startswith("imagem"): m.material(o, foto_mat("tx_grito_%s_%d" % (n, int(q)), IMG("%s_%d" % (n, int(q))), None, "UV", "FLAT", 1.45, 0.35))


def vulto(nu=144, nv=136):
    """Alguém em pé debaixo de um lençol, de frente para −Y: a cabeça, os ombros, e o pano afundado nos olhos e puxado para dentro da boca. Devolve os pontos para pano_de."""
    NZ = [(1.648, 0.003, 0.003, 0.003), (1.640, 0.034, 0.038, 0.042), (1.615, 0.066, 0.074, 0.082), (1.575, 0.086, 0.097, 0.105), (1.520, 0.093, 0.107, 0.110), (1.465, 0.090, 0.108, 0.100), (1.425, 0.089, 0.098, 0.090), (1.390, 0.104, 0.088, 0.085), (1.350, 0.152, 0.092, 0.092), (1.312, 0.206, 0.106, 0.102), (1.265, 0.238, 0.122, 0.112), (1.190, 0.248, 0.136, 0.120), (1.020, 0.246, 0.156, 0.128), (0.800, 0.246, 0.172, 0.140), (0.520, 0.260, 0.190, 0.160), (0.250, 0.284, 0.212, 0.182), (0.0, 0.306, 0.236, 0.204)]
    Z = np.array(NZ)[::-1]; zz = np.linspace(0, 1.648, 825); nu_ = np.exp(-((np.arange(-14, 15) * 0.002 / 0.011) ** 2)); L_ = [zz]
    for k, topo_ in ((1, 0.093), (2, 0.107), (3, 0.110)): e = np.interp(zz, Z[:, 0], Z[:, k]); l = np.convolve(np.pad(e, 14, "edge"), nu_ / nu_.sum(), "valid"); L_.append(np.where(zz > 1.52, topo_ * np.sqrt(np.clip(1 - ((zz - 1.52) / 0.128) ** 2, 0.0004, 1)), l * (1 - np.clip((zz - 1.48) / 0.04, 0, 1)) + topo_ * np.clip((zz - 1.48) / 0.04, 0, 1)))
    Z = np.stack(L_, 1); ang = np.linspace(-math.pi, math.pi, nu + 1) + math.pi / 2; c, w = np.cos(ang), np.sin(ang); arco = np.concatenate([np.linspace(0, 0.22, 49)[:-1], np.linspace(0.22, 1, nv - 47)]); P_ = np.zeros((nv + 1, nu + 1, 3))
    barra = 0.085 + 0.030 * np.cos(4 * ang + 0.5) + 0.016 * np.cos(3 * ang + 2.0) + 0.010 * np.cos(11 * ang)
    for j in range(nv + 1):
        t = arco[j]; z = 1.648 - (1.648 - barra) * t ** 1.18
        rx, rf, rb = (np.interp(z, Z[:, 0], Z[:, k]) for k in (1, 2, 3)); ry = np.where(w < 0, rf, rb); n = 2 + 0.7 * np.clip((1.33 - z) / 0.10, 0, 1) * np.clip((z - 0.3) / 0.6, 0, 1); r = (np.abs(c / rx) ** n + np.abs(w / ry) ** n) ** (-1 / n)
        k = np.clip((1.30 - z) / 1.2, 0, 1); d = (0.5 + 0.5 * np.cos(9 * ang + 0.7 + 0.55 * np.sin(z * 3.1))) ** 1.7; e = (0.5 + 0.5 * np.cos(14 * ang + 2.1 - 0.5 * np.sin(z * 4.3 + 1))) ** 2.2; r = r + k ** 0.8 * (0.058 * d + 0.026 * e - 0.028); p = np.clip(1 - np.abs(z - 1.375) / 0.075, 0, 1) * np.clip(np.abs(c) * 1.3, 0, 1); r = r + 0.011 * p * np.cos(17 * ang)
        x, y = r * c, r * w; f = (w < 0) * np.clip((z - 1.39) / 0.04, 0, 1); g = lambda a, x0, b, z0: np.exp(-((x - x0) / a) ** 2 - ((z - z0) / b) ** 2)
        y = y + f * (0.030 * (g(0.021, -0.035, 0.0165, 1.546) + g(0.021, 0.035, 0.0165, 1.546)) - 0.020 * g(0.0125, 0, 0.028, 1.512) - 0.010 * np.exp(-((z - 1.574) / 0.011) ** 2 - (x / 0.055) ** 2) + 0.052 * g(0.0245, 0, 0.0275, 1.448) - 0.007 * (g(0.017, -0.050, 0.02, 1.50) + g(0.017, 0.050, 0.02, 1.50))); P_[j] = np.stack([x, y, z], 1)
    return P_


SOFA_ = [(SX, 3.39, 0, 1.96, 0.70, 0.52, 0, 0.06), (SX, 3.81, 0, 2.08, 0.24, 1.035, 0, 0.08), (SX, 3.83, 0, 1.15, 0.24, 1.09, 0, 0.08)] + [(SX + s * 0.98, 3.40, 0, 0.18, 0.74, 0.715, 0, 0.05) for s in (-1, 1)] + [(SX + s * 0.985, 3.75, 0, 0.20, 0.36, 1.0, 0, 0.05) for s in (-1, 1)]


def _lencois(N, m, q=0):
    """A sala coberta de lençóis, como casa fechada. Um dos volumes, na frente, não é móvel: tem cabeça, ombros e dois pés."""
    mt = pano("lencol_s", (0.50, 0.49, 0.455), 0.3, 160, 0.30); m.esconder(*N["croche"], N["vaso"], N["album"], N["toalha"]); PO = [(0, -0.04, 0, 0.64, 0.62, 0.47, 0, 0.06), (0, 0.29, 0, 0.70, 0.18, 1.00, 0, 0.08), (-0.345, -0.03, 0, 0.13, 0.62, 0.665, 0, 0.05), (0.345, -0.03, 0, 0.13, 0.62, 0.665, 0, 0.05)]
    for p, s in ((N["polt1"], 4), (N["polt2"], 7)): m.novo(pano_de(lencol(1.44, 1.72, 0, 0.10, 1.10, PO, 4, sobra=0.95, semente=s, chao=0.019), mt, "lencol", p))
    m.novo(pano_de(lencol(2.78, 1.95, SX + 0.025, SY + 0.02, 1.26, SOFA_, 2, 170, 0.042, 2, chao=0.019, sobra=0.96), mt, "lencol"))
    m.novo(pano_de(lencol(1.66, 1.18, MX, MY, 0.62, [(MX, MY, 0, 1.085, 0.585, N["tz"] + 0.004, 0, 0.02)], 3, 130, semente=5, chao=0.019), mt, "lencol")); X, Y = 3.52, 1.14; g = vazio(X, Y, 0, olha_camera(CAM, X, Y) + 12, "coberta"); pano_de(vulto(), mt, "lencol", g); figura("pes", 0.0, -0.115, 0.0, 0, 0, g); m.novo(g); clareia(m, g, {"pos": (4.90, 1.55, 2.90)}, 0.17, 1.0, alvo=(X, Y, 1.40))


suave_np = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


def _sal(N, m, q=0):
    """O chão da frente coberto de sal, e um rastro de pés descalços que vem da porta e para no meio da sala, com os dois pés juntos."""
    from PIL import Image as _I
    x0, x1, y0, y1, d = 0.45, 5.06, 0.04, 2.36, 0.0060; nx, ny = int((x1 - x0) / d), int((y1 - y0) / d); X, Y = np.meshgrid(x0 + np.arange(nx + 1) * d, y0 + np.arange(ny + 1) * d); rng = np.random.default_rng(5)

    def nuv(e, s, o=4):
        r = np.random.default_rng(s); t = np.zeros(X.shape); a = 1.0
        for k in range(o): n = [max(2, int(v / e * 2 ** k)) + 2 for v in ((y1 - y0), (x1 - x0))]; t += a * np.asarray(_I.fromarray((r.random(n) * 255).astype(np.uint8)).resize((X.shape[1], X.shape[0]), _I.BICUBIC), float) / 255; a *= 0.5
        return (t - t.min()) / (t.max() - t.min())
    b = np.minimum.reduce([X - x0 - 0.10, Y - y0 + 0.12, np.minimum(1.52, 9) + 0.55 * suave_np((X - 3.22) / 0.60) - Y, x1 - X + 0.12]); h = 0.0115 * np.clip((b + 0.62 * (nuv(0.55, 1, 5) - 0.62)) / 0.075, 0, 1) ** 0.6 + 0.0035 * (nuv(0.045, 2, 3) - 0.5) + rng.normal(0, 0.0007, X.shape) - 0.0022
    pe = np.asarray(_I.open(os.path.join(TEX, "pegada.png")).convert("RGBA"))[..., 3].astype(float) / 255; lp, ap = 0.130, 0.290; cam = [(0.75, 1.02), (3.62, 0.98)]; n = 9; passos = [(cam[0][0] + (cam[1][0] - 0.05 - cam[0][0]) * k / n, cam[0][1] + (cam[1][1] - cam[0][1]) * k / n + (0.075 if k % 2 else -0.075), k % 2, (4 if k % 2 else -4)) for k in range(n + 1)]; passos = passos[:-1] + [(3.62, 1.055, 1, 3), (3.62, 0.905, 0, -3)]
    for px, py, lado, g in passos:                                                     # o pé aponta para +X
        c, s = math.cos(rad(g)), math.sin(rad(g)); u, w = (X - px) * c + (Y - py) * s, -(X - px) * s + (Y - py) * c; i, j = (0.5 - u / ap) * pe.shape[0], (0.5 + (-1 if lado else 1) * w / lp) * pe.shape[1]; ok = (i >= 0) & (i < pe.shape[0]) & (j >= 0) & (j < pe.shape[1]); a = np.zeros(X.shape); a[ok] = pe[i[ok].astype(int), j[ok].astype(int)]; r = np.hypot(u / (ap * 0.56), w / (lp * 0.66)); h = np.where(a > 0.25, -0.006, h + 0.0060 * np.exp(-((r - 1.08) / 0.16) ** 2) * (h > 0))
    v = np.stack([X, Y, h], -1).reshape(-1, 3); W = nx + 1; J, I = np.mgrid[0:ny, 0:nx]; a = (J * W + I).ravel(); viva = np.maximum.reduce([h[:-1, :-1], h[1:, :-1], h[:-1, 1:], h[1:, 1:]]).ravel() > 0; a = a[viva]; F_ = np.stack([a, a + 1, a + W + 1, a + W], 1); us = np.unique(F_); mp = np.zeros(len(v), int); mp[us] = np.arange(len(us)); o = malha("sal_chao", v[us].tolist(), mp[F_].tolist(), sal_mat(), True); m.novo(o)


# ── medonhas ───────────────────────────────────────────────────────
def _relogio_rosto(N, m, q=0):
    """O relógio de pé saiu do canto e está no meio da sala, virado para a câmera. No lugar do mostrador, um rosto de olhos fechados. Os olhos abrem devagar."""
    r = N["rel"]; X, Y = 4.12, 1.98; m.esconder(r["hora"], r["minuto"]); m.mover(r["g"], (X, Y, 0), (0, 0, olha_camera(CAM, X, Y)), True); f = figura("sala_rosto", 0, -0.225, 1.790, 0, round(q * 5), r["g"]); f.scale = (1.62, 1.25, 1.62); m.novo(f); clareia(m, f, {"pos": (4.95, 0.40, 2.10)}, 0.24, 1.0, alvo=(X, Y, 1.75)); clareia(m, r["g"], CAM, 0.08, 1.0, alvo=(X, Y, 1.2))


def _danca(N, m, q=0):
    """Olavo e Albertina dançam de rosto colado, devagar, de um lado para o outro. Não tem música, e os pés não encostam no chão."""
    a = 2 * q - 1; X, Y = no_chao(3.70, 1.28, 0.07 * a); f = poe(m, "sala_casal", X, Y, 16 * a, 0.17 + 0.014 * (1 - a * a), 0, 0.17, 1.5); f.rotation_euler[1] = rad(2.4 * a)


def _suave_min(a, b, k): h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)


def campo_caveira(vx=0.0050):
    """A caveira do boi como campo de distância (dentro positivo): o focinho em −Y, o alto da testa em +Z, a origem entre as órbitas. Devolve (campo, canto, passo)."""
    lo = np.array([-0.175, -0.52, -0.125]); n = np.ceil((np.array([0.175, 0.185, 0.085]) - lo) / vx).astype(int) + 1; X, Y, Z = np.meshgrid(*[lo[i] + vx * np.arange(n[i]) for i in range(3)], indexing="ij"); A = np.abs(X); P_ = np.stack([A, Y, Z], -1)

    def caps(a, b, ra, rb): a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((P_ - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P_ - (a + t[..., None] * d), axis=-1) - (ra + (rb - ra) * t)
    def bloco(c, h, r): q = np.abs(P_ - np.array(c)) - np.array(h); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
    def ovo(c, r): r = np.array(r); q = (P_ - np.array(c)) / r; l = np.linalg.norm(q, axis=-1); return (l - 1) * r.min()
    d = _suave_min(bloco((0, 0.062, -0.022), (0.062, 0.062, 0.030), 0.034), bloco((0, -0.030, 0.006), (0.080, 0.072, 0.006), 0.024), 0.03); d = _suave_min(d, caps((0, -0.09, -0.016), (0, -0.37, -0.046), 0.066, 0.038), 0.04); d = _suave_min(d, caps((0, -0.06, 0.012), (0, -0.315, -0.018), 0.036, 0.020), 0.02); d = _suave_min(d, caps((0.058, -0.12, -0.050), (0.034, -0.40, -0.070), 0.030, 0.020), 0.02); d = _suave_min(d, caps((0.024, -0.35, -0.052), (0.021, -0.462, -0.060), 0.018, 0.012), 0.012)
    c, e = np.array((0.094, -0.088, 0.000)), np.array((0.78, -0.22, 0.58)); e = e / np.linalg.norm(e); w = P_ - c; h = w @ e; rr = np.sqrt(np.maximum((w * w).sum(-1) - h * h, 0)); d = _suave_min(d, np.sqrt((rr - 0.037) ** 2 + h ** 2) - 0.0115, 0.012); d = _suave_min(d, caps((0.100, -0.125, -0.036), (0.106, 0.030, -0.040), 0.013, 0.011), 0.012); d = _suave_min(d, caps((0.080, 0.078, 0.016), (0.140, 0.074, 0.030), 0.036, 0.032), 0.02)
    cava = np.minimum(np.maximum(rr - 0.0285, np.abs(h + 0.020) - 0.045), caps((0, -0.335, 0.004), (0, -0.50, -0.030), 0.017, 0.022)); cava = np.minimum(cava, ovo((0, -0.372, -0.012), (0.026, 0.062, 0.040))); cava = np.minimum(cava, ovo((0.118, -0.004, 0.006), (0.026, 0.046, 0.030))); cava = np.minimum(cava, ovo((0, 0.150, 0.045), (0.045, 0.040, 0.030))); d = -_suave_min(-d, cava, 0.006); return (-d / vx).astype(np.float32), lo, vx


def flor_papel(x, y, z, r, cor, miolo, pai, tomba=(0, 0)):
    g = vazio(x, y, z, 0, "flor_p", pai); g.rotation_euler = (rad(tomba[0]), rad(tomba[1]), 0); [bola(r * 0.46, 0.60 * r * math.cos(a), 0.60 * r * math.sin(a), 0, cor, 1, 1, 0.42, g, "petala", 12) for a in [2 * math.pi * k / 6 for k in range(6)]]; bola(r * 0.30, 0, 0, r * 0.16, miolo, 1, 1, 0.7, g, "miolo", 12)


BOI = (3.83, 1.58, -20)                                                                # onde fica o boi, e o giro dele


def _boi(N, m, q=0):
    """Um boi de folguedo no meio da sala: pano de veludo bordado, caveira de verdade com chifres, flores e fitas. Embaixo do pano, quatro pés de gente. Ele balança devagar de um lado para o outro."""
    b = 2 * q - 1; X, Y, rz = BOI; g = vazio(X, Y, 0, rz, "boi"); c = vazio(0, 0, 0, 0, "boi_corpo", g); c.rotation_euler = (0, rad(4.5 * b), rad(2.0 * b)); ve = pano("veludo_boi", (0.050, 0.034, 0.038), 0.4, 70, 0.2); re = pano("renda_boi", (0.66, 0.63, 0.55), 0.6, 90, 0.15); LX, LY, HEM, ZC, R = 0.265, 0.620, 0.60, 0.95, 0.300; W0 = 0.42; sg = lambda a: math.copysign(1, a)

    def planta(t): e = 2 / 3.0; return LX * sg(math.cos(t)) * abs(math.cos(t)) ** e, LY * sg(math.sin(t)) * abs(math.sin(t)) ** e
    def manto(u, w):
        t = 2 * math.pi * u; px, py = planta(t)
        if w < W0: k = w / W0; z = HEM + (ZC - HEM) * k; s = 1 + 0.10 * (1 - k); d = (0.022 * math.sin(19 * t) + 0.012 * math.sin(31 * t + 1)) * (1 - k) ** 1.2; return px * s + d * math.cos(t), py * (1 + 0.04 * (1 - k)) + d * math.sin(t), z
        f = (w - W0) / (1 - W0) * math.pi / 2; s = max(1e-4, math.cos(f)) ** 0.62; x, y = px * s, py * s; return x, y, ZC + R * math.sin(f) + 0.10 * math.exp(-((y + 0.40) / 0.15) ** 2 - (x / 0.15) ** 2)
    nu, nw = 152, 34; v = [manto(i / nu, j / nw) for j in range(nw + 1) for i in range(nu)]; F_ = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nw) for i in range(nu)]; uv = []
    for j in range(nw + 1):
        for i in range(nu): w = j / nw; px, _ = planta(2 * math.pi * i / nu); a = 0.5 + 0.5 * (1 - w / W0) if w < W0 else 0.5 * (1 - (w - W0) / (1 - W0)); uv.append((0.5 + 0.5 * sg(px) * a * min(1, abs(px) / LX * 1.04), 0.5 + 0.5 * v[j * nu + i][1] / (LY + 0.03)))
    lado = [f for f in F_ if max(abs(v[i][1]) for i in f) < 0.565 and min(v[i][0] for i in f) * max(v[i][0] for i in f) >= 0]; resto = [f for f in F_ if f not in set(lado)]; o = malha("boi_pano", v, lado, foto_mat("tx_boi", IMG("boi"), None, "UV", "FLAT", 1.25, 0.8), True, c, uv); malha("boi_veludo", v, resto, ve, True, c)

    def barra(u, w): t = 2 * math.pi * u; x, y, z = manto(u % 1.0, 0.0); return x * (1.012 + 0.03 * w) + 0.004 * math.cos(t), y * (1.008 + 0.02 * w) + 0.004 * math.sin(t), HEM + 0.020 - w * (0.075 + 0.016 * abs(math.sin(t * 22)))
    grade("boi_renda", 264, 3, barra, re, c, 0.003); tromba("boi_pescoco", [(0, -0.44, 1.02, 0.200), (0, -0.57, 1.11, 0.178), (0, -0.70, 1.17, 0.138), (0, -0.79, 1.20, 0.100)], ve, c, 20, 26); tromba("boi_rabo", [(0, 0.61, 1.06, 0.022), (0.01, 0.70, 1.02, 0.018), (0.02, 0.74, 0.84, 0.015), (0.03, 0.75, 0.68, 0.016), (0.03, 0.75, 0.60, 0.036), (0.03, 0.76, 0.48, 0.006)], ve, c, 24, 12)
    rx, ry = rad(40), rad(46 + 5 * b); loc = Vector((0.03, -0.875, 1.205)); h = vazio(*loc, 0, "boi_cabeca", c); h.rotation_euler = (rx, 0, ry); E = 0.88; h.scale = (E,) * 3; from gente import _casca_de
    k = _casca_de(*campo_caveira(), "caveira"); k.parent = h; k.data.materials.append(camisola_mat("osso_boi", (0.70, 0.655, 0.545), 0.45)); k.data.polygons.foreach_set("use_smooth", [True] * len(k.data.polygons)); s_ = k.modifiers.new("lis", "SMOOTH"); s_.iterations = 5; s_.factor = 0.5; oco = liso("oco_boi", (0.0062, 0.0056, 0.0052), 1.0, brilho=0.0); vo = liso("olho_boi", (0.020, 0.018, 0.016), 0.04, brilho=1.0); ch = liso("chifre_boi", (0.40, 0.335, 0.25), 0.35, brilho=0.6); pt = liso("chifre_pt", (0.050, 0.042, 0.036), 0.3, brilho=0.6)
    co = [pano("papel_b%d" % i, cc, 0.4, 90, 0.05) for i, cc in enumerate(((0.80, 0.77, 0.69), (0.46, 0.085, 0.075), (0.66, 0.49, 0.16), (0.16, 0.24, 0.42)))]; bola(0.030, 0, -0.385, -0.036, oco, 0.72, 1.7, 0.8, h, "oco", 16)

    def solto(p): x, y, z = (p[0] * E, p[1] * E, p[2] * E); y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx); return Vector((x * math.cos(ry) - y * math.sin(ry), x * math.sin(ry) + y * math.cos(ry), z)) + loc
    rnd = random.Random(8)
    for s in (-1, 1):
        bola(0.028, s * 0.080, -0.084, -0.010, oco, 1, 1, 1, h, "oco", 16); bola(0.0135, s * 0.099, -0.093, 0.008, vo, pai=h, seg=14); H_ = [(s * 0.105, 0.074, 0.026, 0.037), (s * 0.190, 0.078, 0.036, 0.034), (s * 0.280, 0.056, 0.078, 0.027), (s * 0.338, 0.018, 0.155, 0.0185), (s * 0.346, -0.022, 0.235, 0.010), (s * 0.334, -0.046, 0.290, 0.0015)]; tromba("chifre", H_, ch, h, 30, 18); tromba("chifre_p", [(*a[:3], a[3] + 0.0012) for a in H_[3:]], pt, h, 12, 18)
        for j, (t, cc, L_) in enumerate(((0.10, 0, 0.50), (0.20, 1, 0.42), (0.32, 2, 0.46), (0.44, 0, 0.36), (0.56, 3, 0.40), (0.68, 1, 0.30))):
            p = _liso_por(H_, 50)[int(t * 50)]; tromba("no_fita", [(*(p[:3] - np.array((s * 0.010, 0, 0.002))), p[3] + 0.004), (*(p[:3] + np.array((s * 0.010, 0, 0.002))), p[3] + 0.004)], co[cc], h, 4, 14); q0 = solto(p[:3]); a = rad(46 + rnd.uniform(-35, 35)); fa = rnd.uniform(0, 6); L_ *= rnd.uniform(0.85, 1.1)
            grade("fita", 3, 16, lambda u, w, q0=q0, a=a, fa=fa, L_=L_, r_=p[3]: (q0.x + (u - 0.5) * 0.026 * math.cos(a) - math.sin(a) * (0.012 * math.sin(w * 6 + fa) * w), q0.y + (u - 0.5) * 0.026 * math.sin(a) + math.cos(a) * (0.012 * math.sin(w * 6 + fa) * w), q0.z - r_ * E * 0.4 - w * L_), co[cc], c, 0.0012)
    for i, (x, y, z, r, cc, mi) in enumerate(((0.0, 0.050, 0.052, 0.050, 1, 2), (-0.074, 0.058, 0.046, 0.042, 0, 2), (0.074, 0.058, 0.046, 0.042, 0, 2), (-0.040, 0.112, 0.040, 0.040, 2, 1), (0.040, 0.112, 0.040, 0.040, 2, 1), (0.0, -0.022, 0.044, 0.030, 0, 1))): flor_papel(x, y, z, r, co[cc], co[mi], h, (-14 if y > 0.1 else 8, x * 160))
    figura("sala_pernas", 0, 0, 0, 0, 0, g); m.novo(g); clareia(m, g, CAM, 0.15, 1.0, alvo=(X, Y, 0.9))


def _armario_gente(N, m, q=0):
    """O armário de louça está no meio da sala. Dentro dele, onde ficavam as taças, uma mulher dobrada, com as duas palmas e o rosto no vidro, olhando para a câmera."""
    c = N["cri"]; g = c["g"]; X, Y = 3.42, 1.222; bpy.context.view_layer.update(); pecas = [o for o in filhos(c["louca"]) if o.type == "MESH"]; tab = [o for o in g.children if o.type == "MESH" and (lambda z, x: max(z) - min(z) < 0.05 and 1.0 < min(z) < 1.45 and max(x) - min(x) > 0.9)(*zip(*[((o.matrix_local @ w.co).z, (o.matrix_local @ w.co).x) for w in o.data.vertices]))]; m.esconder(*pecas[:15], *tab); m.mover(g, (X, Y, 0), (0, 0, olha_camera(CAM, X, Y) - 90), True)
    k = vazio(0, 0, 0, 0, "no_armario", g); figura("sala_dobrada", 0.365, 0, 0.752, -90, 0, k)      # sem o vidro: ele só punha grão e escuro na frente dela
    m.novo(k); clareia(m, k, CAM, 0.24, 1.0, alvo=(X, Y, 1.25)); clareia(m, g, CAM, 0.05, 1.0, alvo=(X, Y, 1.0))


def _atras_sofa(N, m, q=0):
    """A poltrona veio para perto da câmera, de costas. Uns dedos no alto do encosto; uma velha sobe devagar de trás dele, sorrindo, até o queixo passar."""
    p = N["polt2"]; m.mover(p, (3.442, 1.335, 0), (0, 0, 27.8), True); f = figura("sala_velha", -0.003, 0.3175, 0.992, 180, round(q * 7), p); m.novo(f); clareia(m, f, {"pos": (4.90, 0.28, 2.55)}, 0.30, 1.0, alvo=(3.70, 1.15, 1.10))


ANOM = {"sala_novelos": _novelos, "sala_quinto_retrato": _quinto_retrato, "sala_relogio_porta": _relogio_porta, "sala_tacas": _tacas, "sala_cortina_fecha": _cortina_fecha, "sala_cartas": _cartas, "sala_tv_pilha": _tv_pilha,
        "sala_sofa_senta": _sofa_senta, "sala_piano": _piano, "sala_copo": _copo, "sala_jornal": _jornal, "sala_coruja": _coruja, "sala_retratos_gritam": _retratos_gritam, "sala_lencois": _lencois, "sala_sal": _sal,
        "sala_relogio_rosto": _relogio_rosto, "sala_danca": _danca, "sala_boi": _boi, "sala_armario_gente": _armario_gente, "sala_atras_sofa": _atras_sofa}
Q = lambda n, a=0.0: [round(a + (1 - a) * k / (n - 1), 3) for k in range(n)]
QUADROS = {"sala_novelos": Q(8, 0.12), "sala_relogio_porta": Q(8), "sala_cortina_fecha": Q(8), "sala_cartas": list(range(8)), "sala_tv_pilha": [0, 1, 2], "sala_sofa_senta": Q(8), "sala_piano": list(range(6)), "sala_copo": Q(8), "sala_jornal": Q(8), "sala_coruja": Q(8), "sala_retratos_gritam": list(range(7)),
           "sala_relogio_rosto": Q(6), "sala_danca": Q(8), "sala_boi": Q(7), "sala_atras_sofa": Q(8)}
NOITES = {k: [2, 3] if k in ("sala_relogio_rosto", "sala_danca", "sala_boi", "sala_armario_gente", "sala_atras_sofa") else [1, 2, 3] for k in ANOM}
PODE = [("lencol", "mesa_centro"), ("lencol", "polt1"), ("lencol", "polt2"), ("lencol", "sofa")]
