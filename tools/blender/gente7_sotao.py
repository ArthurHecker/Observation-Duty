"""Quem aparece no Sótão (rodada 7). Cada função é uma figura (build/figuras/<nome>.blend): a pose e o que é só dela; corpo, pele e roupa vêm de carne.py, trajes.py e gente4.py.
No esqueleto a frente é +X e a esquerda +Y; na cena a frente é −Y e os pés ficam em z = 0."""
from gente import *
from gente import _malha_grupo, _braco_len, _alonga_ela
from gente2 import roupa, cinto, _cats, _dedos_beira
from gente3 import _leva, _grito, _olhos_ocos, _deita_cabelo
from gente4 import veste_rosa, olavo_corpo, veste_olavo, olho_no_fundo, sapatos
from gente5a import _rosto, _bv, _deitada, _bone, _numero
from gente5b import _mao, _so_braco, _magro, _ombro_em, _bainha
import carne
import trajes as T_

FIGURAS = "levanta_lencol papai_noel olavo_bau folia rosa_embala cara_caixa braco_janela braco_corneta cabecas_chao sai_espelho farda_vazia"


# ── peças ──────────────────────────────────────────────────────────
def _liso_por(p, n, fecha=False):
    """Curva macia pelos pontos (Catmull-Rom), em n + 1 amostras."""
    p = np.array([tuple(q) for q in p], float); p = np.r_[p[-1:], p, p[:2]] if fecha else np.r_[[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]; m = len(p) - 3; r = []
    for k in range(n + 1): t = k / n * m; i = min(m - 1, int(t)); t -= i; a, b, c, d = p[i:i + 4]; r.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(r)


def _rolo(pts, mat, pai, fecha=False, n=None, lados=14, grumo=0.0, semente=1, nome="rolo", chato=1.0):
    """Tubo que passa pelos pontos (x, y, z, raio). grumo = caroços de pele falsa ou de algodão (fração do raio); chato < 1 achata na segunda direção."""
    comp = sum(math.dist(tuple(a)[:3], tuple(b)[:3]) for a, b in zip(pts, pts[1:])); n = n or max(8, round(comp / 0.012)); q = _liso_por(pts, n, fecha); c, r = q[:, :3], np.maximum(q[:, 3], 1e-4); rng = np.random.default_rng(semente)
    tg = np.roll(c[:-1], -1, 0) - np.roll(c[:-1], 1, 0) if fecha else None; tg = np.r_[tg, tg[:1]] if fecha else np.gradient(c, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None] + 1e-9; u = np.cross(tg[0], (1.0, 0, 0)); u = u if np.linalg.norm(u) > 0.2 else np.cross(tg[0], (0, 1.0, 0)); v = []; G = rng.normal(0, 1, (n + 1, lados)); G = (G + np.roll(G, 1, 1) + np.roll(G, 1, 0)) / 1.7
    if fecha: G[-1] = G[0]
    for i in range(n + 1):
        u = u - tg[i] * (u @ tg[i]); u /= np.linalg.norm(u); w = np.cross(tg[i], u)
        for k in range(lados): a = 2 * math.pi * k / lados; e = r[i] * (1 + grumo * G[i, k]); v.append(tuple(c[i] + e * (math.cos(a) * u + chato * math.sin(a) * w)))
    f = [(i * lados + k, i * lados + (k + 1) % lados, (i + 1) * lados + (k + 1) % lados, (i + 1) * lados + k) for i in range(n) for k in range(lados)]
    if not fecha: f += [tuple(range(lados))[::-1], tuple(n * lados + k for k in range(lados))]
    return malha(nome, v, f, mat, True, pai)


def _na_cabeca(H, pai):
    """Um eixo preso ao rosto: origem no meio dos olhos, −Y para a frente dele, +X para a esquerda dele, Z para o alto da cabeça."""
    F = _rosto(H); fr, la, ci = [Vector(R_BASE @ x).normalized() for x in F["eixos"].T]; o = vazio(*(R_BASE @ F["meio"]), 0, "na_cabeca", pai); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Matrix((la, -fr, ci)).transposed().to_quaternion(); return o


def _so(H, *partes): c = _cats(); return {i for i in c if c[i] in partes}


# ── o corpo debaixo do lençol ──────────────────────────────────────
DEFUNTO = dict(age=61, male=1.0, muscle=0.35, weight=0.66, height=0.5)


def _no_piso(H, a, curva=6):
    """No chão, as pernas esticadas para a frente e o tronco erguido a graus (0 = deitado de costas, 90 = sentado). O quadril fica na origem, os braços ao lado."""
    for l, s in (("L", 1), ("R", -1)): H.gira("upperleg01." + l, (1, 0, 0), s * 4); H.gira("upperleg01." + l, (0, 1, 0), -a)
    H.gira("spine05", (0, 1, 0), curva); H.gira("spine02", (0, 1, 0), curva); H.gira("root", (0, 1, 0), a - 90)
    for l, s in (("L", 1), ("R", -1)): H.gira("foot." + l, (0, 1, 0), 18); H.gira("foot." + l, (1, 0, 0), -s * 15)
    V = H.skin(); z = min(V[i][2] for i in _so(H, "torso", "hips", "uleg", "lleg", "foot")); r = H.joint("root"); _leva(H, -r[0], -r[1], 0.004 - z)
    for l, s in (("L", 1), ("R", -1)):
        S = H.joint("upperarm01." + l); d = np.array([math.cos(rad(a)) + 0.16, s * 0.22, -math.sin(rad(a))]); p = S + d / np.linalg.norm(d) * _braco_len(H, l) * 0.97; p[2] = max(p[2], 0.050); H.braco(l, p, (-0.5, 0.6, -0.2)); _mao(H, l, (1.0, s * 0.22, -0.06), (0, 0, -1), 0.12)


def _por_cima(P, y0, comp, atras=0.030):
    """A linha esticada por cima do corpo, das canelas (y0) até passar da cabeça e descer atrás dela. Devolve f(t) = (y, z), t de 0 a 1 ao longo de comp metros de pano."""
    q = P[P[:, 1] > y0][:, 1:]; q = q[np.argsort(q[:, 0])]; h = []
    for p in q:                                                                        # o contorno de cima, sem os vãos
        while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) >= 0: h.pop()
        h.append(tuple(p))
    h = np.array(h); h[:, 1] += 0.022; y1 = h[-1][0] + atras; h = np.r_[h, [(y1, h[-1][1] - 0.02), (y1 + 0.03, 0.012), (y1 + 2.0, 0.012)]]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(h, axis=0), axis=1))]
    return lambda t: (float(np.interp(t * comp, s, h[:, 0])), float(np.interp(t * comp, s, h[:, 1])))


def levanta_lencol():
    """Quem está embaixo do lençol, sentado no assoalho com os pés para a frente (−Y) e o quadril na origem. O pano é da cena, não da figura. v0 = só as pernas de calça escura e os pés descalços, que saem do pano;
    v1 = o corpo inteiro sentado, de camisa branca, a boca aberta até o peito; v2 = a cabeça tomba para o lado e a boca abre mais."""
    g = vazio(nome="levanta_lencol"); pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6); peca = "male_casualsuit01"
    for i, (a, curva) in enumerate(((0, 0), (84, 5), (86, 6))):
        H = Corpo(DEFUNTO, 1.72); _no_piso(H, a, curva); v = vazio(nome=f"v{i}", pai=g)
        if i: _grito(H, 34 if i == 1 else 38, 1.42 if i == 1 else 1.56); mira(H, (0.80, 0.0, 0.52) if i == 1 else (0.78, 0.10, 0.54), 0 if i == 1 else 24); arregala(H, 1.4)
        corpo_malha(H, pl, v, sem=T_.por_baixo(peca)); T_.traje(H, peca, v, cima=(0.52, 0.505, 0.465), baixo=(0.055, 0.052, 0.050), suja=0.3, amassa=0.005)
        if i: _olhos_ocos(H, v); carne.curto(H, cabelo_mat("cabelo_def", (0.16, 0.155, 0.15), 0.4), v, careca=0.55); esconde(v)
        else:
            for o in [o for o in filhos(v) if o.type == "MESH"]: W = o.matrix_world.copy(); recorta(o, lambda p, n: (W @ p).y > -0.16)
    return g


# ── o Natal de 1979 ────────────────────────────────────────────────
def papai_noel():
    """Um Papai Noel largado na poltrona, os braços nos braços dela: roupa de cetim com barra de pele falsa, cinto, botas, luvas, gorro tombado, barba de algodão e a máscara de plástico sorrindo, com dois furos no lugar dos olhos. Assento a 0,44 m; origem no quadril."""
    g = vazio(nome="papai_noel"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=60, male=1.0, muscle=0.4, weight=0.78, height=0.5), 1.74); senta(H, 80, 74, 13); H.gira("spine05", (0, 1, 0), -10); H.gira("spine02", (0, 1, 0), 3); assento(H, 0.44); r = H.joint("root")
    for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([r[0] + 0.24, r[1] + s * 0.350, 0.735]), (-0.6, 0.9, -0.3)); _mao(H, l, (1.0, -s * 0.05, -0.30), (0, 0, -1), 0.30)
    H.gira("neck01", (0, 1, 0), 6); mira(H, (0.86, 0.02, 0.42), -13); peca = "male_casualsuit01"; pl = pele_mat("pele_defunto", (0.60, 0.57, 0.54), 0.55, 0.45); c = corpo_malha(H, pl); corpo_malha(H, pl, v, sem=T_.por_baixo(peca) | _so(H, "head", "hand"))
    vm = (0.225, 0.024, 0.021); fe = pano("pele_falsa", (0.70, 0.69, 0.65), 0.9, 220, 0.18); lu = pano("luva_n", (0.66, 0.65, 0.61), 0.4, 160, 0.2); co = liso("couro_n", (0.014, 0.012, 0.011), 0.30, brilho=0.7); tr = T_.traje(H, peca, v, cima=vm, baixo=vm, suja=0.25, amassa=0.006); roupa(H, "luva", ("hand",), lu, 0.005, 0.0, 0.05, v); sapatos(H, v)
    b = _bv(*[o for o in tr if o.type == "MESH"], c); q = H.junta("root"); fr = lambda x, z: next((h for h in [b.ray_cast(Vector((x, -1.2, z)), Vector((0, 1, 0)))[0]] if h), Vector((x, -0.16, z))); al = lambda x, y: next((h for h in [b.ray_cast(Vector((x, y, 1.6)), Vector((0, 0, -1)))[0]] if h), Vector((x, y, 0.58))); zp = H.junta("neck01").z
    zs = [zp - 0.050 - 0.052 * k for k in range(9)]; zs = [z for z in zs if z > q.z + 0.105]; _rolo([(*(fr(0.0, z) + Vector((0, -0.010, 0))), 0.030) for z in zs], fe, v, grumo=0.13, semente=2, nome="barra_n"); ym = q.y - 0.235                           # a tira do peito e a barra do casaco, por cima do colo
    _rolo([(*(al(x, ym + 0.10 * (abs(x) / 0.25) ** 2) + Vector((0, 0, 0.012))), 0.032) for x in (-0.265, -0.20, -0.13, -0.06, 0.0, 0.06, 0.13, 0.20, 0.265)], fe, v, grumo=0.13, semente=3, nome="barra_n"); cinto(H, v, co, q.z + 0.150, 0.014, 0.062, [o for o in tr if o.type == "MESH"]); p = fr(0.0, q.z + 0.150); ou = liso("fivela_n", (0.66, 0.54, 0.26), 0.30, 0.4, brilho=0.8)
    [caixa(*d, ou, 0.003, pai=v) for d in ((0.090, 0.010, 0.014, 0, p.y - 0.026, p.z + 0.026), (0.090, 0.010, 0.014, 0, p.y - 0.026, p.z - 0.040), (0.014, 0.010, 0.066, 0.038, p.y - 0.026, p.z - 0.036), (0.014, 0.010, 0.066, -0.038, p.y - 0.026, p.z - 0.036))]

    def anel(a, d, raio, rolo, s): d = Vector(d).normalized(); e = d.cross(Vector((0.31, 0.2, 0.93))).normalized(); f = d.cross(e); _rolo([(*(a + (e * math.cos(t) + f * math.sin(t)) * raio), rolo) for t in [2 * math.pi * k / 14 for k in range(14)]], fe, v, True, 44, 12, 0.13, s, "barra_n")
    for j, l in enumerate(LADOS):
        w, e = H.junta("wrist." + l), H.junta("lowerarm01." + l); anel(w + (e - w) * 0.16, e - w, 0.050, 0.026, 5 + j); to, jo = H.junta("foot." + l), H.junta("lowerleg01." + l); m_ = to.lerp(jo, 0.52); s_ = segmento(to + Vector((0, 0, -0.035)), m_, 0.066, 0.078, "cano_b"); s_.data.materials.clear(); s_.data.materials.append(co); s_.parent = v; anel(m_, jo - to, 0.080, 0.027, 8 + j)
    # a cabeça: máscara, barba, gorro
    h = _na_cabeca(H, v); ma = liso("mascara_n", (0.66, 0.47, 0.38), 0.32, brilho=0.55); ve = liso("furo_n", (0.0050, 0.0048, 0.0046), 1.0, brilho=0.0); G_ = lambda x, s: math.exp(-(x / s) ** 2)

    def rosto(az, el, fora=0.0): a, e = rad(az), rad(el); k = 0.011 * G_(abs(az) - 34, 15) * G_(el + 14, 15) + 0.005 * G_(el - 24, 7) * G_(abs(az) - 20, 16) - 0.007 * G_(abs(az) - 22, 11) * G_(el - 5, 9) + fora; return ((0.083 + k) * math.cos(e) * math.sin(a), 0.078 - (0.104 + k) * math.cos(e) * math.cos(a), -0.006 + (0.124 + k) * math.sin(e))
    grade("mascara", 60, 50, lambda u, w: rosto(-100 + 200 * u, -62 + 130 * w), ma, h, 0.003); bola(0.021, 0, -0.040, -0.040, liso("nariz_n", (0.42, 0.13, 0.10), 0.30, brilho=0.6), 1.08, 0.95, 0.92, h, "nariz_n", 20)
    for s in (-1, 1):
        p = rosto(s * 22, 3.5); bola(0.0150, p[0], p[1] + 0.0065, p[2], ve, 1.16, 0.72, 0.82, h, "furo_n", 20); _rolo([(*rosto(s * az, el, 0.003), r_) for az, el, r_ in ((9, 17, 0.006), (18, 23, 0.0100), (28, 23, 0.0095), (38, 16, 0.005))], fe, h, grumo=0.16, semente=11, nome="sobr_n"); bola(0.020, *rosto(s * 38, -13, -0.013), liso("faces_n", (0.50, 0.20, 0.155), 0.35, brilho=0.5), 1.1, 0.9, 0.95, h, "faces_n", 16)
        _rolo([(s * 0.004, -0.044, -0.064, 0.012), (s * 0.034, -0.044, -0.068, 0.017), (s * 0.064, -0.030, -0.080, 0.013), (s * 0.090, -0.008, -0.094, 0.004)], fe, h, grumo=0.12, semente=13, nome="bigode_n")
    _rolo([(*rosto(az, el, 0.001), r_) for az, el, r_ in ((-25, -34, 0.003), (-14, -40, 0.0068), (0, -42.5, 0.0085), (14, -40, 0.0068), (25, -34, 0.003))], ve, h, n=30, nome="sorriso_n"); rnd = random.Random(24); al_ = pano("algodao", (0.68, 0.67, 0.63), 0.9, 240, 0.15)
    for j in range(9):
        t = j / 8; zz = -0.098 - 0.215 * t; meia = 0.090 * (1 - 0.62 * t ** 1.5); nn = max(2, round(meia / 0.017))
        for k in range(-nn, nn + 1): x = meia * k / nn + rnd.uniform(-0.006, 0.006); yy = 0.040 - 0.066 * math.sqrt(max(0.0, 1 - (x / (meia + 0.018)) ** 2)) - 0.030 * math.sin(math.pi * min(1, t * 1.1)); bola(rnd.uniform(0.020, 0.028), x, yy, zz + 0.030 * (abs(k) / nn) ** 2 + rnd.uniform(-0.008, 0.008), al_, 1.0, 0.9, 1.25, h, "barba", 10)
    for s in (-1, 1): [bola(rnd.uniform(0.018, 0.024), s * 0.086, 0.030 + 0.020 * (j % 3), 0.035 - 0.024 * j, al_, 0.8, 1.1, 1.1, h, "barba", 10) for j in range(6)]
    _rolo([(0.098 * math.cos(t), 0.080 + 0.114 * math.sin(t), 0.070 + 0.022 * math.sin(t), 0.027) for t in [2 * math.pi * k / 16 for k in range(16)]], fe, h, True, 60, 14, 0.13, 21, "gorro_b"); go = pano("cetim_n", vm, 0.4, 70, 0.3)
    _rolo([(0, 0.080, 0.060, 0.097), (0.004, 0.088, 0.120, 0.092), (0.030, 0.092, 0.185, 0.070), (0.085, 0.088, 0.212, 0.048), (0.140, 0.070, 0.165, 0.034), (0.162, 0.050, 0.090, 0.020), (0.166, 0.040, 0.050, 0.012)], go, h, n=40, lados=30, grumo=0.035, semente=5, nome="gorro"); [bola(0.034, 0.168, 0.036, 0.020, fe, pai=h, seg=16), [bola(0.016, 0.168 + 0.026 * math.cos(t), 0.036 + 0.026 * math.sin(t * 2), 0.020 + 0.026 * math.sin(t), fe, pai=h, seg=8) for t in range(8)]]
    bpy.data.objects.remove(c, do_unlink=True); return g


# ── o baú ──────────────────────────────────────────────────────────
def olavo_bau():
    """Olavo agachado dentro do baú: os olhos logo acima da beira da frente, os dedos das duas mãos por cima dela. Origem no centro do baú, no chão (a beira da frente fica em y = −0,195 e z = 0,343). O que ficaria fora do baú não existe. v0 = sem as mãos, para enquanto ele sobe; v1 = inteiro."""
    g = vazio(nome="olavo_bau"); v0 = vazio(nome="v0", pai=g); v = vazio(nome="v1", pai=g); H = olavo_corpo(1.74); H.gira("spine05", (0, 1, 0), 4); H.gira("neck01", (0, 1, 0), 4); F = _rosto(H); _leva(H, 0.030 - float(F["meio"][0]), 0, 0.425 - float(F["meio"][2]))
    for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([0.145, s * 0.215, 0.352]), (-0.2, 0.35, -1.0)); _mao(H, l, (1.0, -s * 0.06, 0.10), (0, 0, -1), None); _dedos_beira(H, l)
    mira(H, (0.88, 0.0, 0.47), 7); veste_olavo(H, g, v, pele="pele_defunto", cor=(0.66, 0.62, 0.58), boca=0, abre=1.5, olho="morta")
    for o in [o for o in filhos(v) if o.type == "MESH"]:
        W = o.matrix_world.copy(); n0 = len(o.data.polygons); recorta(o, lambda p, n: (lambda q: q.z < 0.045 or (q.z < 0.335 and (abs(q.x) > 0.385 or not -0.170 < q.y < 0.168)))(W @ p)); print("BAU", o.name, n0, len(o.data.polygons))
        c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); c.parent = v0; c.matrix_parent_inverse.identity(); c.matrix_basis = W; recorta(c, lambda p, n: (lambda q: q.y < -0.128 and q.z < 0.40)(W @ p))
    for o in [o for o in filhos(v) if o.type != "MESH" and o.type != "EMPTY"]: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.parent = v0; c.matrix_parent_inverse.identity(); c.matrix_basis = o.matrix_world.copy()
    esconde(v); return g


# ── a Folia de Reis ────────────────────────────────────────────────
def folia():
    """Mascarados da Folia de Reis, de joelhos, de roupa de chita, chapéu pontudo de fitas e máscara de couro com barba de crina. v0 debruçado para a frente, as mãos numa beira a 0,58 m; v1 reto, o rosto virado para a esquerda dele; v2 o rosto virado para a direita dele, as mãos juntas."""
    g = vazio(nome="folia"); couro = ((0.20, 0.125, 0.075), (0.115, 0.075, 0.050), (0.27, 0.19, 0.125))
    for i, (sp, alt) in enumerate(((dict(age=45, male=1.0, muscle=0.5, weight=0.5, height=0.55), 1.74), (dict(age=30, male=1.0, muscle=0.35, weight=0.2, height=0.7), 1.82), (dict(age=58, male=1.0, muscle=0.4, weight=0.62, height=0.4), 1.66))):
        H = Corpo(sp, alt); senta(H, (16, 10, 12)[i], 104, 7); [H.gira("foot." + l, (0, 1, 0), 56) for l in LADOS]; H.gira("spine05", (0, 1, 0), (13, 3, 5)[i]); H.gira("spine02", (0, 1, 0), (12, 2, 5)[i]); H.assenta(); _leva(H, -float(H.joint("root")[0]), -float(H.joint("root")[1])); v = vazio(nome=f"v{i}", pai=g); z = H.joint("upperarm01.L")[2]
        if i == 0: [(H.braco(l, np.array([0.500, s * 0.20, 0.600]), (-0.4, 0.8, -0.6)), _mao(H, l, (1.0, -s * 0.10, -0.20), (0, 0, -1), 0.35)) for l, s in (("L", 1), ("R", -1))]
        elif i == 1: [(H.braco(l, np.array([0.300, s * 0.120, z - 0.500]), (-0.5, 0.8, -0.4)), _mao(H, l, (0.75, -s * 0.30, -0.55), (-0.2, -s * 0.7, -0.6), 0.25)) for l, s in (("L", 1), ("R", -1))]
        else: [(H.braco(l, np.array([0.300, s * 0.040, z - 0.200]), (-0.5, 0.8, -0.6)), _mao(H, l, (0.45, 0.0, 0.85), (0, -s, 0), 0.05)) for l, s in (("L", 1), ("R", -1))]
        mira(H, ((0.82, 0.0, 0.10), (0.55, 0.72, 0.40), (0.55, -0.72, 0.40))[i], (6, -9, 11)[i]); peca = "male_casualsuit01"; pl = pele_mat("pele_homem", (0.50, 0.40, 0.33), 0.12); corpo_malha(H, pl, v, sem=T_.por_baixo(peca) | _so(H, "head")); T_.traje(H, peca, v, cima=(0.170, 0.158, 0.142), baixo=(0.12, 0.115, 0.105), suja=0.2, amassa=0.006); sapatos(H, v)
        h = _na_cabeca(H, v); cm = madeira("couro_f%d" % i, couro[i], tuple(k * 0.55 for k in couro[i]), 2, 0.55); ve = liso("furo_n", (0.0050, 0.0048, 0.0046), 1.0, brilho=0.0); os_ = liso("osso_f", (0.60, 0.54, 0.42), 0.6, brilho=0.3); G_ = lambda x, s: math.exp(-(x / s) ** 2)

        def rosto(az, el, fora=0.0): a, e = rad(az), rad(el); k = 0.012 * G_(el - 26, 9) * G_(abs(az) - 20, 20) - 0.012 * G_(abs(az) - 24, 12) * G_(el - 6, 10) + 0.010 * G_(abs(az) - 36, 14) * G_(el + 16, 12) + 0.003 * math.sin(az * 0.21 + el * 0.16) + fora; return ((0.088 + k) * math.cos(e) * math.sin(a), 0.078 - (0.108 + k) * math.cos(e) * math.cos(a), -0.008 + (0.128 + k) * math.sin(e))
        grade("mascara", 60, 50, lambda u, w: rosto(-100 + 200 * u, -66 + 134 * w), cm, h, 0.004); _rolo([(0, -0.020, 0.022, 0.012), (0, -0.046, -0.004, 0.016), (0, -0.080 - 0.018 * i, -0.036, 0.021), (0, -0.066 - 0.010 * i, -0.056, 0.012)], cm, h, n=18, lados=18, nome="nariz_f")
        for s in (-1, 1): p = Vector(rosto(s * 25, 4)); bola(0.0205, p.x, p.y + 0.0085, p.z, ve, 1.06, 0.72, 1.0, h, "furo_f", 22); _rolo([(*(Vector(rosto(s * 25 + 13.5 * math.cos(t), 4 + 9.2 * math.sin(t), 0.001))), 0.0052) for t in [2 * math.pi * k / 12 for k in range(12)]], os_, h, True, 36, 8, nome="aro_f")
        _rolo([(*rosto(az, -33 - 5 * math.cos(rad(az * 2.6)), -0.004), r_) for az, r_ in ((-34, 0.006), (-18, 0.013), (0, 0.016), (18, 0.013), (34, 0.006))], ve, h, n=30, chato=1.0, nome="boca_f"); [caixa(0.0105, 0.007, 0.019, *(Vector(rosto(az, -31.5 - 5 * math.cos(rad(az * 2.6)), 0.010)) + Vector((0, 0, -0.012 * (k % 2)))), os_, 0.002, pai=h, rz=-az, ry=(k * 37) % 13 - 6) for k, az in enumerate((-22, -13, -4.5, 4.5, 13, 22))]
        rnd = random.Random(60 + i); cr = (liso("crina_a", (0.24, 0.23, 0.205), 0.9, brilho=0.1), liso("crina_b", (0.050, 0.043, 0.038), 0.8, brilho=0.25), liso("crina_c", (0.13, 0.108, 0.084), 0.9, brilho=0.1))[i]; V, Fc = [], []
        for k in range(760):                                                           # a crina cai do queixo e das faces até o peito
            az = rnd.uniform(-88, 88); el = -44 - 14 * math.cos(rad(az)) + 40 * (abs(az) / 88) ** 2 + rnd.uniform(-9, 5); p = Vector(rosto(az, el, 0.001)); c_ = rnd.uniform(0.13, 0.23) * (1 - 0.35 * abs(az) / 88); d = Vector((p.x * 1.6 + rnd.uniform(-0.05, 0.05), -0.15 + rnd.uniform(-0.05, 0.03), -0.55)).normalized(); m_ = p + d * c_ * 0.55 + Vector((0, 0, 0.004)); f_ = m_ + Vector((d.x * 0.4, d.y * 0.1 + 0.05, -1)).normalized() * c_ * 0.5; e = Vector((math.cos(az), 0.4, 0)).normalized() * 0.0030; b = len(V); V.extend(tuple(q) for q in (p - e, p + e, m_ + e, m_ - e, f_)); Fc.extend([(b, b + 1, b + 2, b + 3), (b + 3, b + 2, b + 4)])
        malha("crina", V, Fc, cr, False, h); ch = pano("chapeu_f%d" % i, ((0.25, 0.225, 0.185), (0.075, 0.068, 0.072), (0.19, 0.155, 0.125))[i], 0.4, 90, 0.25); fa = pano("chapeu_l%d" % i, ((0.07, 0.060, 0.064), (0.30, 0.285, 0.25), (0.30, 0.28, 0.24))[i], 0.4, 90, 0.2); alto = (0.44, 0.52, 0.38)[i]; q = vazio(0, 0.084, 0.052, 0, "chapeu_f", h); q.rotation_euler[0] = rad(-9); torno([(0.112, 0.0), (0.116, 0.004), (0.110, 0.020), (0.006, alto), (0.001, alto + 0.004)], 0, 0, 0, ch, 40, q)
        for f0, f1 in ((0.02, 0.10), (0.36, 0.43), (0.66, 0.72)): ra, rb = 0.1135 * (1 - f0) + 0.006 * f0, 0.1135 * (1 - f1) + 0.006 * f1; torno([(ra + 0.001, alto * f0), (ra + 0.004, alto * f0 + 0.002), (rb + 0.004, alto * f1 - 0.002), (rb + 0.001, alto * f1)], 0, 0, 0, fa, 40, q)
        bola(0.026, 0, 0, alto + 0.012, fa, pai=q, seg=14); fz = [pano("fita_f%d" % k, c_, 0.3, 90, 0.15) for k, c_ in enumerate(((0.27, 0.255, 0.22), (0.08, 0.070, 0.076), (0.17, 0.135, 0.10)))]
        for k in range(11):                                                            # fitas: saem da ponta, descem por fora do cone e passam do ombro
            a = 2 * math.pi * (k + 0.5) / 11 + rnd.uniform(-0.1, 0.1); co_, si = math.cos(a), math.sin(a); L_ = rnd.uniform(0.16, 0.30) * (0.45 if si < -0.55 else 1); la = 0.011

            def fita_(u, w, co_=co_, si=si, L_=L_, a=a): t = w * (alto + L_); r_ = 0.006 + 0.1110 * min(1, t / alto) + 0.008; r_ += 0.020 * max(0, (t - alto) / L_) ** 0.6 if t > alto else 0; zz = alto - t; on = 0.006 * math.sin(t * 26 + a * 5) * min(1, t * 3); return (co_ * (r_ + on) - si * (u - 0.5) * 2 * la, si * (r_ + on) + co_ * (u - 0.5) * 2 * la, zz)
            grade("fita_f", 2, 34, fita_, fz[k % 3], q, 0.0012)
        if i: esconde(v)
    return g


# ── 1927 ───────────────────────────────────────────────────────────
def rosa_embala():
    """Rosa em pé, moça ainda, com um embrulho de mantas no colo, enfaixado como criança de colo. De dentro dele pende um braço comprido demais, branco, até a altura do joelho dela. Ela olha para quem filma."""
    g = vazio(nome="rosa_embala"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=36, male=0.0, muscle=0.22, weight=0.24, height=0.5), 1.64); junta_pes(H, 0.16); H.gira("spine02", (0, 1, 0), -4); H.assenta(); r = H.joint("root"); _leva(H, -float(r[0]), -float(r[1])); z = float(H.joint("upperarm01.L")[2])
    H.braco("L", np.array([0.275, -0.060, z - 0.330]), (-0.3, 0.9, -0.8)); _mao(H, "L", (0.15, -1.0, 0.10), (-0.55, 0.0, 0.85), 0.25); H.braco("R", np.array([0.310, 0.020, z - 0.215]), (-0.3, 0.9, -0.8)); _mao(H, "R", (0.10, 1.0, 0.10), (-0.9, 0.0, -0.10), 0.22)
    veste_rosa(H, g, v, lambda h: (h.gira("neck01", (0, 1, 0), -2), mira(h, (0.86, 0.02, 0.42), 13)), False, barra=0.030, pele="pele_celia", cor=(0.62, 0.55, 0.50), boca=0, abre=1.2, olho="morta", vestido=(0.16, 0.148, 0.142))
    e0, e1 = Vector((0.235, -0.245, z - 0.105)), Vector((-0.215, -0.255, z - 0.290)); mt = pano("manta_r", (0.56, 0.535, 0.47), 0.7, 110, 0.25); fa = pano("faixa_r", (0.66, 0.64, 0.58), 0.5, 90, 0.2); P = [e0.lerp(e1, t) for t in (0.0, 0.10, 0.25, 0.45, 0.65, 0.85, 1.0)]; R_ = (0.066, 0.086, 0.098, 0.102, 0.094, 0.074, 0.030); _rolo([(*p, r_) for p, r_ in zip(P, R_)], mt, v, n=40, lados=34, grumo=0.028, semente=4, nome="embrulho"); d = (e1 - e0).normalized(); a, b = d.cross(Vector((0, 0, 1))).normalized(), None; b = d.cross(a)
    for k, t in enumerate((0.20, 0.34, 0.48, 0.62, 0.76)): rr = float(np.interp(t, (0.0, 0.10, 0.25, 0.45, 0.65, 0.85, 1.0), R_)) + 0.004; c = e0.lerp(e1, t); s = 0.030 * (1 if k % 2 else -1); _rolo([(*(c + (a * math.cos(w) + b * math.sin(w)) * rr + d * s * math.cos(w)), 0.0105) for w in [2 * math.pi * j / 16 for j in range(16)]], fa, v, True, 48, 8, 0.05, k, "faixa", 0.35)
    bola(0.058, *(e0 + d * 0.006), liso("vao_r", (0.0060, 0.0056, 0.0052), 1.0, brilho=0.0), 1, 1, 1, v, "vao", 20); _rolo([(*(e0 - d * 0.004 + (a * math.cos(w) + b * math.sin(w)) * 0.064), 0.017) for w in [2 * math.pi * j / 14 for j in range(14)]], mt, v, True, 44, 10, 0.10, 9, "beira_r")
    B_ = _magro(1.80, 1.30, 1.30, 1.55); _ombro_em(B_, "L", (-(e0.y) - 0.030, e0.x - 0.05, e0.z - 0.010)); S = B_.joint("upperarm01.L"); B_.braco("L", S + np.array([0.075, 0.125, -0.93 * _braco_len(B_, "L")]), (-0.1, 1.0, 0.1)); _mao(B_, "L", (0.10, -0.05, -1.0), (0.2, -0.95, 0.0), 0.10); _so_braco(B_, pele_mat("pele_cal", (0.80, 0.78, 0.74), 0.5), v); _bainha(g, ("camisola", "vestido"), 0.006, 0.0); return g


# ── a caixa de papelão ─────────────────────────────────────────────
def cara_caixa():
    """Só a cabeça, deitada de costas, olhando reto para cima: para a caixa de papelão. Origem no meio dos olhos; o rosto para +Z e o alto da cabeça para +Y."""
    g = vazio(nome="cara_caixa"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=47, male=1.0, muscle=0.35, weight=0.42, height=0.5), 1.72); _grito(H, 9, 1.05); arregala(H, 1.5); _deitada(H); F = _rosto(H); _leva(H, *(-F["meio"])); pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6); corpo_malha(H, pl, v, sem=set(_cats()) - _so(H, "head", "neck")); olho_no_fundo(H, v, "morta", 0.14); carne.curto(H, cabelo_mat("cabelo_cx", (0.030, 0.026, 0.022), 0.4), v); return g


# ── braços compridos demais ────────────────────────────────────────
def _arco(H, l, dedos): [H.rotate(f"finger{d}-{seg}.{l}", MH._rot(np.cross(H.joint(f"finger{d}-{seg}.{l}", "tail") - H.joint(f"finger{d}-{seg}.{l}"), H._palm(l)), a)) for d in range(2, 6) for seg, a in zip((1, 2, 3), dedos)]


def braco_janela():
    """O braço que entra pela janela redonda e balança o berço. Origem no ombro, do lado de fora da parede; o punho fica 1,24 m adiante, para baixo, e os dedos passam por cima da cabeceira."""
    g = vazio(nome="braco_janela"); H = _magro(3.20, 1.42, 1.42, 1.12); _ombro_em(H, "R", (0, 0, 0)); pu = np.array([0.885, 0.200, -0.760]); H.braco("R", pu, (0.8, 0.10, 0.55)); _mao(H, "R", (0.55, 0.12, -0.72), (-0.55, 0.0, -0.75), None); _arco(H, "R", (0.10, 0.42, 0.40))
    e, w = H.joint("lowerarm01.R"), H.joint("wrist.R"); print("JANELA cotovelo", np.round(e, 3), "punho", np.round(w, 3), "pedido", pu, "ponta", np.round(H.joint("finger3-3.R", "tail"), 3)); _so_braco(H, pele_mat("pele_cal", (0.80, 0.78, 0.74), 0.5), g, ("R",)); return g


def braco_corneta():
    """O braço que sai da corneta do gramofone, dobra no ar e desce até a caixa, com uma bola de Natal entre os dedos. Origem no centro da boca da corneta, eixos da cena (rz = 0). O que ficaria dentro do cano não existe."""
    g = vazio(nome="braco_corneta"); H = _magro(2.75, 1.42, 1.62, 1.10); S = np.array([-0.120, 0.124, -0.106]); _ombro_em(H, "R", S); pu = np.array([0.075, -0.560, -0.215]); H.braco("R", pu, (0.35, 0.0, 1.0)); _mao(H, "R", (-0.10, -0.62, -0.75), (-0.55, 0.20, -0.70), None); _arco(H, "R", (0.55, 0.62, 0.38)); H.rotate("finger1-2.R", MH._rot(_u(H.joint("finger2-1.R") - H.joint("wrist.R")), 0.35))
    o = _so_braco(H, pele_mat("pele_cal", (0.80, 0.78, 0.74), 0.5), g, ("R",)); ex = Vector((-0.62, -0.60, 0.49)).normalized(); recorta(o, lambda p, n: p.dot(ex) < -0.150); e, w = H.joint("lowerarm01.R"), H.joint("wrist.R"); print("CORNETA cotovelo", np.round(e, 3), "punho", np.round(w, 3), "pedido", pu)
    c = sum((H.junta(f"finger{d}-3.R") for d in (2, 3, 4)), Vector()) / 3; n = Vector(R_BASE @ H._palm("R")).normalized(); k = (H.junta("finger3-1.R") + c) / 2 + n * 0.055; bola(0.0465, *k, liso("bola_clara", (0.60, 0.60, 0.58), 0.16, 0.25, brilho=0.8), pai=g, seg=26, nome="bola_mao"); return g


def _u(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)


# ── os doze ────────────────────────────────────────────────────────
def cabecas_chao():
    """Vigias de antes: só do nariz para cima, saindo do assoalho. v0 a v3 são quatro homens diferentes, os olhos abertos virados para o alto, para quem filma. Origem no chão, entre os olhos; o resto fica debaixo das tábuas."""
    g = vazio(nome="cabecas_chao"); GENTE = ((dict(age=66, male=1.0, muscle=0.35, weight=0.62, height=0.5), (0.64, 0.585, 0.54), (0.50, 0.49, 0.47), 0.70), (dict(age=31, male=1.0, muscle=0.40, weight=0.28, height=0.5), (0.70, 0.645, 0.585), (0.030, 0.026, 0.022), 0.0), (dict(age=50, male=1.0, muscle=0.40, weight=0.80, height=0.5), (0.60, 0.545, 0.50), (0.085, 0.066, 0.050), 0.25), (dict(age=43, male=1.0, muscle=0.30, weight=0.18, height=0.5), (0.72, 0.68, 0.63), (0.20, 0.17, 0.14), 0.45))
    for i, (sp, pe, ca, careca) in enumerate(GENTE):
        H = Corpo(sp, 1.74); v = vazio(nome=f"v{i}", pai=g); mira(H, (0.74, 0.0, 0.67), (5, -7, 0, 10)[i]); arregala(H, 1.5); m = _rosto(H)["meio"]; _leva(H, 0.055 - float(m[0]), -float(m[1]), 0.030 - float(m[2])); corpo_malha(H, pele_mat("pele_af%d" % i, pe, 0.55), v, sem=set(_cats()) - _so(H, "head")); olhos(H, v, 0.0, jeito="viva", fundo=0.06); carne.curto(H, cabelo_mat("cabelo_af%d" % i, ca, 0.35), v, careca=careca)
        if i: esconde(v)
    return g


# ── o espelho ──────────────────────────────────────────────────────
def sai_espelho():
    """Ela saindo de um espelho deitado no chão. O vidro é o plano z = 0 e a origem é o meio dele (a moldura vai a ±0,30 em X e fica 3 cm acima); o que está abaixo do vidro não se vê, porque o vidro é preto. v0 os olhos na linha do vidro e as mãos na moldura; v1 o peito de fora; v2 até a cintura, uma mão já no assoalho."""
    g = vazio(nome="sai_espelho")
    for i, (zr, incl, mE, mD, polo, tomba) in enumerate(((-0.660, (4, 4, 4), (0.27, 0.300, 0.050), (0.20, -0.300, 0.050), (-0.2, 0.9, 0.7), 4), (-0.400, (10, 9, 9), (0.42, 0.300, 0.050), (0.33, -0.300, 0.050), (-0.5, 0.9, 0.5), -8), (-0.085, (14, 14, 12), (0.67, 0.235, 0.040), (0.50, -0.300, 0.050), (-0.6, 0.9, 0.35), 15))):
        H = Corpo(VELHA, 1.70); _alonga_ela(H); [H.gira(o, (0, 1, 0), k) for o, k in zip(("spine05", "spine03", "spine02"), incl)]; r = H.joint("root"); _leva(H, -0.16 - float(r[0]), -float(r[1]), zr - float(r[2])); v = vazio(nome=f"v{i}", pai=g)
        for l, s, q in (("L", 1, mE), ("R", -1, mD)): H.braco(l, np.array(q), polo); _mao(H, l, (0.86, s * 0.30, -0.22) if i == 2 and l == "L" else (0.25, s * 0.86, -0.42), (-0.1, 0.0, -1.0), 0.28 if i == 2 and l == "L" else 0.42)
        mira(H, (0.70, 0.0, 0.71), tomba); corpo_malha(H, pele_mat(), v); olhos(H, v, 9.0); t = roupa(H, "trapo", ("torso", "hips", "uarm", "larm"), camisola_mat("trapo_m", (0.42, 0.40, 0.36), 0.7), 0.040, 0.026, 0.09, v); t.modifiers["lis"].iterations = 20
        cabelo(H, cabelo_mat("cabelo_esp", (0.030, 0.028, 0.027)), 1500, (0.55, 0.90), 0.0044, 28, True, 5 + i, v, (), queda=0.9, volume_=0.012, frente=0.55); _deita_cabelo(v, 0.004); print("ESPELHO v%d" % i, "olhos z %.3f" % float(_rosto(H)["meio"][2]), "ombro z %.3f" % float(H.joint("upperarm01.L")[2]), "punho", np.round(H.joint("wrist.L"), 3))
        if i: esconde(v)
    return g


# ── a farda do Doze ────────────────────────────────────────────────
def farda_vazia():
    """A farda do Vigia 12 estendida no assoalho, de bruços, vazia: o 12 nas costas, as mangas abertas, as calças, o boné no lugar da cabeça e os sapatos em pé no fim das pernas. Em volta, um contorno de sal. Origem no quadril; a cabeça vai para +Y."""
    g = vazio(nome="farda_vazia"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=36, male=1.0, muscle=0.42, weight=0.36, height=0.6), 1.80); junta_pes(H, 0.34)
    for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); H.braco(l, S + np.array([0.0, s * 0.33, -0.86 * _braco_len(H, l)]), (-0.2, 1.0, -0.2))
    H.assenta(); r = H.joint("root"); _leva(H, -float(r[0]), -float(r[1])); zq = float(H.joint("root")[2]); peca = "male_casualsuit01"; tr = [o for o in T_.traje(H, peca, v, cima=(0.185, 0.192, 0.215), baixo=(0.105, 0.108, 0.122), suja=0.25, amassa=0.012) if o.type == "MESH"]; q = H.junta("spine02"); bv = _bv(*tr); n12 = _numero("12", 0.250, bv, q.x, q.z + 0.020, pano("numero_v", (0.74, 0.73, 0.69), 0.3, 120, 0.35), v)
    def deita(o, sobe=0.0):                                                            # de pé → de bruços, e murcha: a grossura do corpo vira um quinto
        for md in [m for m in o.modifiers if m.type == "SUBSURF"]: o.modifiers.remove(md)
        P = pontos(o).astype(float); z = P[:, 2]; fa = np.clip((z / 0.06).astype(int), 0, 40); baixo_ = np.array([P[fa == k, 1].min() if (fa == k).any() else 9.0 for k in range(41)]); ok = baixo_ < 8; baixo_ = np.interp(np.arange(41), np.flatnonzero(ok), baixo_[ok]); b = np.interp(z / 0.06 - 0.5, np.arange(41), baixo_); poe_pontos(o, np.c_[-P[:, 0], z - zq, np.maximum(0.005, (P[:, 1] - b) * 0.20 + 0.006) + sobe])
    [deita(o) for o in tr]; alto = float(max(pontos(o)[:, 2].max() for o in tr)); b2 = _bv(*tr); P = pontos(n12).astype(float)
    for k, w in enumerate(P): x, y = -w[0], w[2] - zq; h = b2.ray_cast(Vector((x, y, 1.0)), Vector((0, 0, -1)))[0]; P[k] = (x, y, (h.z if h else 0.03) + 0.0025)
    poe_pontos(n12, P); vb = vazio(nome="bone_solto", pai=v); _bone(H, vb, pano("bone_v", (0.090, 0.094, 0.108), 0.4, 110, 0.15)); c = H.junta("head"); vb.location = (0.02, c.z - zq + 0.07 - c.y, 0.030 - (c.z + 0.124)); vb.location.z = 0.012 - (c.z + 0.112); vs = vazio(nome="sapatos_so", pai=v); sapatos(H, vs); pe = H.junta("foot.L"); vs.location = (0, -zq - 0.150, 0); print("FARDA grossura %.3f" % alto, "quadril %.2f" % zq, "ombro y %.2f" % (H.junta("upperarm01.L").z - zq), "mao", np.round(H.joint("wrist.L"), 2))
    C = [(0.0, 0.925), (0.125, 0.875), (0.165, 0.735), (0.185, 0.600), (0.335, 0.490), (0.480, 0.260), (0.640, 0.030), (0.625, -0.095), (0.500, -0.105), (0.360, 0.045), (0.295, -0.100), (0.310, -0.450), (0.330, -0.930), (0.305, -1.245)]; C = C + [(0.0, -1.330)] + [(-x, y) for x, y in C[:0:-1]]
    rng = np.random.default_rng(3); _rolo([(x + rng.uniform(-0.012, 0.012), y + rng.uniform(-0.012, 0.012), 0.004, rng.uniform(0.022, 0.030)) for x, y in C], __import__("comum").sal_mat(), v, True, 420, 9, 0.16, 5, "sal_contorno", 0.55); return g
