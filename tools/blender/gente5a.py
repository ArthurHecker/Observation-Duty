"""Quem aparece nas cenas da história de Frente, Sala e Cozinha (lore_frente.py, lore_sala.py, lore_cozinha.py).
Mesma regra de gente.py: frente −Y, pés em z = 0, uma figura por função. No esqueleto a frente é +X, a esquerda é +Y.
Quando duas pessoas se encostam (a mão na testa, as mãos nos ombros, a linha na boca) elas são uma figura só: assim o toque é exato."""
import copy
from gente import *
from gente import _malha_grupo, _braco_len, _camisola, _vestido_sentado, _alonga_ela
from gente2 import fita, roupa, bracos_baixos, tenis, _cats, _dedos_beira, _topo, _veu, cabelo_curto, HOMEM
from gente3 import _leva, _centra, _listrado, _olhos_ocos, _grito
from gente4 import rosa_corpo, veste_rosa, olavo_corpo, sapatos, olho_no_fundo
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
import assombra as A_
import carne
import trajes as T_

FIGURAS = "benze morta_moedas dedos_fresta olavo_martelo cafe costura romeiros doze_porta corpo_lencol"


# ── medidas do corpo já na pose ────────────────────────────────────
def _rosto(H):
    """Olhos, eixos da cabeça (frente, esquerda, cima) e pele(lado, cima): o ponto da pele mais à frente ali, medido a partir do meio dos olhos."""
    B = MH.base(); V = H.skin(); e = [V[sorted({i for f in B["f"][g] for i in f})] for g in ("helper-l-eye", "helper-r-eye")]; c = [(q.min(0) + q.max(0)) / 2 for q in e]; r = float(np.mean([np.linalg.norm(q - k, axis=1).mean() for q, k in zip(e, c)])); M_ = H.M["head"][:3, :3]; M_ = M_ / np.linalg.norm(M_[:, 0]); m = (c[0] + c[1]) / 2
    ca = _cats(); P = (V[np.array([i for i in ca if ca[i] == "head"])] - m) @ M_

    def pele(y=0.0, z=0.0, perto=0.012, sai=0.0):
        q = P[(np.abs(P[:, 1] - y) < perto) & (np.abs(P[:, 2] - z) < perto)]; return m + M_ @ np.array([(q[:, 0].max() if len(q) else P[:, 0].max()) + sai, y, z])
    return dict(olhos=c, raio=r, meio=m, eixos=M_, pele=pele)


def _mao(H, l, punho, dedos, palma, k=0.25, polo=None):
    """Punho no ponto, dedos na direção pedida e a palma virada para onde se diz. polo = para onde vai o cotovelo; o segundo número é sempre para fora (Corpo.arm espelha o lado direito)."""
    H.braco(l, np.asarray(punho, float), polo or (-0.4, 0.9, -0.5)); w = "wrist." + l; t = np.asarray(dedos, float); t = t / np.linalg.norm(t); H.rotate(w, MH._between(H.joint("finger3-1." + l) - H.joint(w), t))
    n = H._palm(l); a = np.asarray(palma, float); a = a - t * (a @ t); a = a / np.linalg.norm(a); H.rotate(w, MH._rot(tuple(t), math.atan2(float(np.cross(n, a) @ t), float(n @ a)))); H.dedos(l, k)


def _bv(*objs):
    """Tudo o que essas malhas cobrem, para achar a superfície com um raio."""
    V, F = [], []; bpy.context.view_layer.update()
    for o in objs: k = len(V); V += [o.matrix_world @ w.co for w in o.data.vertices]; F += [[k + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V, F)


def _faixa(H, corpo, mat, pai, normal, larg, folga=0.006, tras=0.0, dz=0.0, inclina=0.0, nome="faixa", n=96, k=5):
    """Pano esticado em volta da cabeça. normal = "cima" (venda, na altura dos olhos + dz) ou "frente" (lenço do queixo ao alto da cabeça). Estica por cima dos vãos: não entra nas órbitas."""
    R = _rosto(H); M_ = R["eixos"]; fr, la, ci = [Vector(R_BASE @ M_[:, i]) for i in range(3)]; ca = _cats(); us = corpo.get("pontos"); ok = {k_ for k_, i in enumerate(us) if ca.get(i) in ("head", "neck")}; V = [w.co.copy() for w in corpo.data.vertices]; F = [list(p.vertices) for p in corpo.data.polygons if all(i in ok for i in p.vertices)]; bv = BVHTree.FromPolygons(V, F); cab = [V[i] for i in ok if ca.get(us[i]) == "head"]; c = sum(cab, Vector()) / len(cab); m = Vector(R_BASE @ R["meio"])
    if normal == "cima": e1, e2, no = fr, la, ci; c = c + ci * ((m - c).dot(ci) + dz)
    else: a = rad(inclina); e1, e2, no = (ci * math.cos(a) - fr * math.sin(a)), la, (fr * math.cos(a) + ci * math.sin(a)); c = c + fr * dz
    raio = np.zeros((k + 1, n)); fase = math.pi if normal == "cima" else 0.0               # a emenda do pano fica atrás
    for j in range(k + 1):
        q = c + no * larg * (j / k - 0.5)
        for i in range(n): t = 2 * math.pi * i / n + fase; d = e1 * math.cos(t) + e2 * math.sin(t); h = bv.ray_cast(q + d * 0.26, -d, 0.26)[0]; raio[j, i] = (h - q).length if h else 0.0
    if normal == "cima": s = np.abs(np.sin(2 * np.pi * np.arange(n) / n + fase)); al = max(abs((p - c).dot(la)) for p in cab if abs((p - m).dot(ci) - 0.050) < 0.014); raio = np.where(s > 0.72, np.minimum(raio, al + 0.002 + (1 - s) * 0.10), raio)      # por cima da orelha, que fica achatada, e não por fora dela
    for _ in range(90): raio = np.maximum(raio, 0.5 * (np.roll(raio, 1, 1) + np.roll(raio, -1, 1)))
    raio = np.maximum(raio, 0.6 * raio.max(0)[None] + 0.4 * raio); rnd = random.Random(3); fa = [rnd.uniform(0, 6) for _ in range(4)]

    def p(u, v):
        i = int(round(u * n)) % n; j = int(round(v * k)); t = 2 * math.pi * i / n + fase; d = e1 * math.cos(t) + e2 * math.sin(t); at = max(0.0, -math.cos(t)) if normal == "cima" else 0.0; f = folga + tras * at + 0.0022 * math.sin(5 * v + 7 * t + fa[0]) * math.sin(3 * t + fa[1]); return tuple(c + no * larg * (v - 0.5) * (1 + 0.10 * math.sin(4 * t + fa[2])) + d * (raio[j, i] + f))
    o = grade(nome, n, k, p, mat, pai, 0.004); s = o.modifiers.new("lis", "SMOOTH"); s.iterations = 2; return o, c, (e1, e2, no), raio


# ── Sala: a benzedeira ─────────────────────────────────────────────
def benze():
    """Rosa em pé atrás de um homem ajoelhado de olhos vendados: a mão direita dela na testa dele, a esquerda erguida com o galho de arruda. Ela não olha para ele: olha para quem filma. Origem no quadril dele, no chão."""
    from comum import arruda
    g = vazio(nome="benze"); v = vazio(nome="v0", pai=g); A = Corpo(dict(age=47, male=1.0, muscle=0.42, weight=0.42, height=0.5), 1.72); senta(A, 62, 150, 8); [A.gira("foot." + l, (0, 1, 0), 50) for l in LADOS]; A.gira("spine05", (0, 1, 0), -4); _centra(A); A.assenta()
    for l, s in (("L", 1), ("R", -1)): S = A.joint("upperarm01." + l); A.braco(l, S + np.array([0.06, s * 0.10, -0.94 * _braco_len(A, l)]), (-1.0, 0.30, 0)); A.dedos(l, 0.35)
    mira(A, (1.0, 0.0, 0.26)); A.gira("jaw", (0, 1, 0), 6); pl = pele_mat("pele_homem", (0.42, 0.33, 0.27), 0.15); peca = "male_casualsuit01"; c = corpo_malha(A, pl, v, sem=T_.por_baixo(peca)); T_.traje(A, peca, v, cima=(0.58, 0.56, 0.50), baixo=(0.085, 0.080, 0.074), suja=0.45); sapatos(A, v); cabelo_curto(A, (0.05, 0.042, 0.036), v)
    inteiro = corpo_malha(A, pl); _faixa(A, inteiro, pano("venda", (0.93, 0.91, 0.86), 0.35, 90, 0.10), v, "cima", 0.080, 0.007, 0.012, 0.003, nome="venda", k=7); bpy.data.objects.remove(inteiro, do_unlink=True)
    R = rosa_corpo(1.64); junta_pes(R, 0.16); R.gira("spine05", (0, 1, 0), 6); R.gira("spine02", (0, 1, 0), 6); R.assenta(); _leva(R, -0.49, 0.03); F = _rosto(A); fr, la, ci = F["eixos"].T; te = F["pele"](0.0, 0.058)
    _mao(R, "R", te - la * 0.100 - fr * 0.004 + ci * 0.006, la * 1.0 + fr * 0.10 - ci * 0.06, -fr + la * 0.25, 0.30, (-0.1, 0.9, -0.3)); S = R.joint("upperarm01.L"); _mao(R, "L", S + np.array([0.26, 0.08, 0.32]), (0.94, -0.10, 0.30), (0, -1.0, 0.0), 0.92, (-0.2, 0.9, -0.5))
    veste_rosa(R, g, v, lambda h: mira(h, (1.0, 0.0, 0.52), 7), False, 0.05, boca=5, abre=1.25, olho="ela", quadros=24)
    a, b = _punhado(R, "L", 2), _punhado(R, "L", 5); e = _eixo(v, (a + b) / 2, b - a, (1, 0, 0), "ramo"); arruda(0, 0.03, 0.012, 0, False, e, 1.30); return g


# ── Sala: ela no caixão ────────────────────────────────────────────
DEITA = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float)                              # no esqueleto: de pé → de costas, o rosto para cima e a cabeça para trás (+Y na cena)


def _deitada(H):
    for b in H.M: T = np.eye(4); T[:3, :3] = DEITA; H.M[b] = T @ H.M[b]
    H._dirty = True


def morta_moedas():
    """Albertina morta, deitada de costas (cabeça para +Y, a 0,80 m da origem), de vestido escuro e cabelo branco solto; um lenço do queixo ao alto da cabeça, um terço nas mãos e uma moeda em cima de cada olho. As costas ficam em z = 0."""
    g = vazio(nome="morta_moedas"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=80, male=0.0, muscle=0.2, weight=0.26, height=0.4), 1.58); junta_pes(H, 0.13); r = H.joint("root"); V = H.skin(); ca = _cats(); q = V[np.array([i for i in ca if ca[i] in ("torso", "hips")])]; z = r[2] + 0.19; bx = float(q[(np.abs(q[:, 2] - z) < 0.04) & (np.abs(q[:, 1]) < 0.08)][:, 0].max())
    _mao(H, "L", (bx + 0.030, 0.085, z - 0.015), (0.0, -1.0, 0.10), (-1.0, 0, 0), 0.22, (-0.35, 0.9, -0.7)); _mao(H, "R", (bx + 0.054, -0.080, z + 0.012), (-0.10, 1.0, -0.04), (-1.0, 0, 0), 0.22, (-0.35, 0.9, -0.7)); H.assenta()
    pl = pele_mat("pele_defunto", (0.62, 0.58, 0.55), 0.6); mt = camisola_mat("vestido_morta", (0.070, 0.066, 0.070), 0.2); c = corpo_malha(H, pl); ve = _camisola(H, 0.09, 0.96, 0.45, 20, c, massa=0.28, pregas=0.022, franzido=0.009); bpy.data.objects.remove(c, do_unlink=True); S_ = R_BASE @ DEITA @ R_BASE.T; P = pontos(ve) @ S_.T
    _deitada(H); V = H.skin(); cab = V[np.array([i for i in ca if ca[i] == "head"])]; tr = V[np.array([i for i in ca if ca[i] in ("torso", "hips")])]; d = (-(0.80 + float(cab[:, 0].min())), -float(H.joint("root")[1]), 0.006 - float(tr[:, 2].min())); _leva(H, *d); P = P + R_BASE @ np.array(d); P[:, 2] = np.maximum(P[:, 2], 0.004); poe_pontos(ve, P); veste(ve, mt, 0.004, 1, v)
    H.gira("neck01", (0, 1, 0), 9); H.gira("head", (0, 1, 0), 5); arregala(H, -1.2); c = corpo_malha(H, pl, v); olho_no_fundo(H, v); roupa(H, "manga", ("larm",), mt, 0.013, 0.005, 0.05, v); sapatos(H, v)
    br = cabelo_mat("cabelo_morta", (0.62, 0.61, 0.58), 0.18); cabelo(H, br, 1000, (0.26, 0.46), 0.0042, 24, False, 5, v, (), queda=0.95, volume_=0.006)
    for o in filhos(v):
        if o.type == "CURVES": Q = pontos(o); i = np.arange(len(Q)); b = 0.060 + 0.010 * np.abs(np.sin(i // max(1, int(o.get("fio", 1))) * 1.7)); b = np.where(Q[:, 1] > 0.50, b, 0.008); Q[:, 2] = np.maximum(Q[:, 2], b); poe_pontos(o, Q)
    le = pano("lenco_m", (0.80, 0.79, 0.75), 0.4, 80, 0.15); _, ce, (e1, e2, no), raio = _faixa(H, c, le, v, "frente", 0.050, 0.012, 0.0, 0.004, 10, "lenco_m"); t = ce + e1 * (float(raio[2, 0]) + 0.020); bola(0.014, *t, le, pai=v, seg=12, nome="no"); [tubo([tuple(t), tuple(t + e2 * s * 0.030 + e1 * 0.016), tuple(t + e2 * s * 0.058 + e1 * 0.004 + no * 0.012)], 0.0085, le, v, res=3) for s in (-1, 1)]
    F = _rosto(H); fr, la, ci = [Vector(R_BASE @ x) for x in F["eixos"].T]; mo = liso("moeda", (0.90, 0.88, 0.82), 0.30, 0.15, brilho=0.7)
    for i, e in enumerate(F["olhos"]):
        s = 1 if i == 0 else -1; p = Vector(R_BASE @ (e + F["eixos"][:, 0] * (F["raio"] * 1.02 + 0.004) + F["eixos"][:, 1] * s * 0.001)); k = torno([(0.0225, 0), (0.0230, 0.0008), (0.0230, 0.0026), (0.0215, 0.0032), (0.0200, 0.0024), (0.0110, 0.0026), (0.0085, 0.0034), (0.001, 0.0036)], *p, mo, 32, v, "moeda"); k.rotation_mode = "QUATERNION"; k.rotation_quaternion = (fr + la * s * 0.10 + ci * 0.03).to_track_quat("Z", "Y")
    b = _bv(c, ve); m = (H.junta("finger3-1.R") + H.junta("finger3-1.L")) / 2; co = liso("conta", (0.62, 0.60, 0.55), 0.25, brilho=0.8); alto = lambda x, y: (b.ray_cast(Vector((x, y, 1.0)), Vector((0, 0, -1)))[0] or Vector((x, y, 0.1))).z
    cam_ = [(m.x + 0.055 * math.sin(a), m.y + 0.030 - 0.105 * (1 - math.cos(a)) * 0.9) for a in [2 * math.pi * k / 34 for k in range(34)]] + [(m.x, m.y - 0.165 - 0.013 * k) for k in range(5)]; [bola(0.0062, x, y, alto(x, y) + 0.0075, co, pai=v, seg=8, nome="conta") for x, y in cam_]
    y = m.y - 0.165 - 0.013 * 5 - 0.026; z = alto(m.x, y) + 0.007; caixa(0.010, 0.062, 0.006, m.x, y - 0.004, z, co, 0.002, pai=v); caixa(0.038, 0.010, 0.006, m.x, y + 0.012, z, co, 0.002, pai=v); return g


# ── Sala: o que vai dentro do caixote ──────────────────────────────
def dedos_fresta():
    """Quatro dedos compridos que saem por uma fresta deitada e agarram a tábua de baixo. A fresta corre em X; a face da tábua é y = 0 e a beira de cima dela é z = 0; o resto da mão fica do lado de dentro (+Y)."""
    H = Corpo(VELHA, 1.72); H.dedos_longos(1.55); S = H.joint("upperarm01.L"); T = _braco_len(H, "L"); _mao(H, "L", S + np.array([0.90 * T, 0.0, 0.0]), (1, 0, -0.04), (0, 0, -1.0), 0.0, (0, 0.6, -0.8)); g = vazio(nome="dedos_fresta"); c = _cats()
    for d, k in ((2, 0.90), (3, 1.0), (4, 1.04), (5, 0.94)):                               # retos até passar da tábua, dobrados para baixo na segunda junta
        for seg, ang in ((1, 0.08), (2, 1.18), (3, 0.36)): b = f"finger{d}-{seg}.L"; n = H._palm("L"); e = H.joint(b, "tail") - H.joint(b); H.rotate(b, MH._rot(np.cross(e, n), ang * k))
    o = _malha_grupo(H, ["body"], "mao_m", pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6), lambda i: c.get(i) in ("larm", "hand") and H.V0[i][1] > 0, 0, g); q = sum((H.junta(f"finger{d}-2.L") for d in (2, 3, 4, 5)), Vector()) / 4; o.location = (-q.x, -q.y - 0.004, 0.012 - q.z); o.modifiers.new("sub", "SUBSURF").render_levels = 1; return g


# ── Cozinha: Olavo com o martelo ───────────────────────────────────
def _antebraco(H, p):
    """Onde o ponto do corpo em pé cai no antebraço: 0 = cotovelo, 1 = punho; longe do braço, -9."""
    p = np.asarray(p, float); l = "L" if p[1] > 0 else "R"; a, b = (np.asarray(H.J[H.bones[o + l]["head"]], float) for o in ("lowerarm01.", "wrist.")); d = b - a; t = float((p - a) @ d / (d @ d)); return t if np.linalg.norm(p - a - d * t) < 0.11 else -9.0


def _eixo(pai, p, z, x, nome="eixo"):
    """Um ponto de apoio com o Z e o X virados para onde se pede."""
    e = vazio(nome=nome, pai=pai); Z = Vector(z).normalized(); X = Vector(x); X = (X - Z * X.dot(Z)).normalized(); m = Matrix((X, Z.cross(X), Z)).transposed().to_4x4(); m.translation = Vector(p); e.matrix_local = m; return e


def _punhado(H, l, k):
    """O centro do que o dedo k fecha: por ali passa o cabo."""
    return sum((H.junta(f"finger{k}-{s}.{l}") for s in (1, 2, 3)), H.junta(f"finger{k}-3.{l}", "tail")) / 4


def _martelo(e):
    """Martelo de carpinteiro. Z = o cabo (a mão em 0), X = o lado da face que bate."""
    torno([(0.001, -0.080), (0.0150, -0.078), (0.0165, -0.050), (0.0135, 0.0), (0.0125, 0.06), (0.0105, 0.16), (0.0115, 0.262), (0.001, 0.264)], 0, 0, 0, madeira("cabo_mt", (0.64, 0.49, 0.31), (0.50, 0.36, 0.21), 2, 0.5), 16, e, "cabo_mt").scale.y = 1.25; a = liso("aco_mt", (0.52, 0.52, 0.53), 0.30, 0.30, brilho=0.7); cil(0.0140, 0.055, 0.030, 0, 0.245, a, "X", 14, pai=e)
    torno([(0.0140, 0), (0.0190, 0.008), (0.0195, 0.028), (0.0170, 0.032), (0.001, 0.0325)], 0.050, 0, 0.245, a, 18, e, "face_mt", ry=90); caixa(0.042, 0.032, 0.038, 0, 0, 0.226, a, 0.005, pai=e); [tubo([(-0.012, s * 0.006, 0.250), (-0.045, s * 0.009, 0.250), (-0.078, s * 0.013, 0.234), (-0.098, s * 0.016, 0.208)], 0.0072, a, e, res=4) for s in (-1, 1)]


def olavo_martelo():
    """Olavo em pé, de mangas arregaçadas e suspensório, o martelo pendurado na mão esquerda e três pregos presos entre os lábios. Olha para quem filma, com o rosto um pouco baixo."""
    g = vazio(nome="olavo_martelo"); v = vazio(nome="v0", pai=g); H = olavo_corpo(1.78); junta_pes(H, 0.26); H.gira("spine05", (0, 1, 0), 2); H.gira("spine02", (0, 1, 0), 6); H.assenta()
    S = H.joint("upperarm01.L"); T = _braco_len(H, "L"); _mao(H, "L", S + np.array([0.12, 0.17, -0.89 * T]), (-0.46, 0.04, -0.88), (-0.28, -0.95, 0.10), 0.95, (-0.8, 0.5, 0)); S = H.joint("upperarm01.R"); H.braco("R", S + np.array([0.05, -0.13, -0.95 * T]), (-1.0, 0.35, 0)); H.dedos("R", 0.55)
    H.gira("neck01", (0, 1, 0), 6); mira(H, (1.0, 0.0, 0.40), 3); H.gira("jaw", (0, 1, 0), 4); arregala(H, 0.35); peca = "male_casualsuit01"; camisa = (0.56, 0.54, 0.48)
    corpo_malha(H, pele_mat("pele_olavo", (0.47, 0.385, 0.32), 0.40), v, sem={i for i in T_.por_baixo(peca) if _antebraco(H, H.V0[i]) < 0.10}); olhos(H, v, 0.0, jeito="viva", fundo=0.24, para=(1.0, 0.0, 0.74)); T_.traje(H, peca, v, cima=camisa, baixo=(0.060, 0.056, 0.052), suja=0.5, so=lambda p: _antebraco(H, p) < 0.20)
    roupa(H, "arregaco", ("uarm", "larm"), pano("camisa_ar", (0.52, 0.50, 0.44), 0.6, 90, 0.4), 0.020, 0.008, 0.03, v, lambda i: 0.02 < _antebraco(H, H.V0[i]) < 0.36, 1); antes = A_.tom; A_.tom = lambda n: liso("couro_s", (0.030, 0.022, 0.016), 0.45, brilho=0.5) if n == "couro" else antes(n)
    try: A_.fitas(H, v, None, 0.030)
    finally: A_.tom = antes
    sapatos(H, v); cz = cabelo_mat("cabelo_olavo", (0.16, 0.155, 0.145), 0.5); carne.curto(H, cz, v, careca=0.30); carne.bigode(H, cz, v); a, b = _punhado(H, "L", 2), _punhado(H, "L", 5); e = _eixo(v, (a + b) / 2, a - b, (1, 0, 0), "martelo"); e.scale = (1.18,) * 3; _martelo(e)
    E = _rosto(H)["eixos"]; m = (H.joint("oris05", "tail") + H.joint("oris01", "tail")) / 2; ac = liso("aco_pg", (0.72, 0.72, 0.72), 0.28, 0.25, brilho=0.8)
    for y, x, z in ((-0.012, -0.34, -0.42), (0.000, 0.02, -0.26), (0.013, 0.36, -0.46)): e = _eixo(v, R_BASE @ (m + E @ np.array([-0.014, y, -0.001])), R_BASE @ (E @ np.array([1.0, x, z])), (0, 0, 1), "prego"); cil(0.0024, 0.078, 0, 0, 0.039, ac, pai=e, lados=8); cil(0.0058, 0.0026, 0, 0, 0.0785, ac, pai=e, lados=12)
    return g


# ── Cozinha: o café do menino ──────────────────────────────────────
def _listras(H, o, peca, passo=0.026, escura=(0.17, 0.18, 0.24)):
    """Listras de pijama na roupa já vestida: correm ao comprido no tronco, nas pernas e nas mangas (contadas no corpo em pé, para acompanhar as dobras)."""
    P = T_._peca(peca); p = T_._prende(H, P)[0]; r, info = T_._partes(P, p); quad = float(H.J[H.bones["root"]["head"]][2]) - 0.06; baixo = o.name.startswith("traje_baixo"); us = sorted({j for i, f in enumerate(P["f"]) if (info[r[i]][0] < quad) == baixo for j in f}); q = p[us]; s = q[:, 1].copy()
    if len(us) != len(o.data.vertices): return
    if not baixo:
        for l, k in (("L", 1), ("R", -1)): a, b = (np.asarray(H.J[H.bones[x + l]["head"]], float) for x in ("upperarm01.", "wrist.")); d = (b - a) / np.linalg.norm(b - a); e = np.cross(d, (1.0, 0, 0)); e /= np.linalg.norm(e); i = q[:, 1] * k > abs(a[1]) * 1.02; s[i] = (q[i] - a) @ e
    uv = o.data.uv_layers.new(name="lis"); ix = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", ix); uv.data.foreach_set("uv", np.stack([s[ix], s[ix] * 0], 1).astype(np.float32).ravel()); o.data.uv_layers.active_index = 0; o.data.uv_layers[0].active_render = True
    m = o.data.materials[0].copy(); nt = m.node_tree; b = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]; c = b.inputs["Base Color"].links[0].from_socket; u = nt.nodes.new("ShaderNodeUVMap"); u.uv_map = "lis"; x = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(u.outputs[0], x.inputs[0]); k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 2 * math.pi / passo; nt.links.new(x.outputs[0], k.inputs[0]); w = nt.nodes.new("ShaderNodeMath"); w.operation = "SINE"; nt.links.new(k.outputs[0], w.inputs[0]); nt.links.new(mistura(nt, c, rampa(nt, w.outputs[0], 0.35, 0.55, (1, 1, 1), escura), 1.0), b.inputs["Base Color"]); o.data.materials[0] = m


def cafe():
    """Davi de pijama, sentado à mesa, a colher na mão, olhando para a tigela; atrás da cadeira a avó, alta demais, curvada, as duas mãos compridas nos ombros dele e o rosto virado para quem filma.
    Origem no quadril do menino, no chão: assento a 0,58 m (duas almofadas), tampo a 0,766 m, tigela em (0, -0,41)."""
    g = vazio(nome="cafe"); v = vazio(nome="v0", pai=g); v0, v = v, vazio(nome="menino_c", pai=v); A = Corpo(dict(age=8, male=0.9, muscle=0.35, weight=0.40, height=0.5), 1.30); senta(A, 84, 76, 6); A.gira("spine05", (0, 1, 0), 1); A.gira("spine02", (0, 1, 0), 3); assento(A, 0.58); peca = "male_casualsuit01"
    _mao(A, "R", (0.285, -0.110, 0.868), (0.72, 0.52, -0.12), (0.25, 0.45, -0.85), 0.62, (-0.5, 0.8, -0.5)); _mao(A, "L", (0.262, 0.150, 0.797), (0.93, -0.36, -0.04), (0, 0, -1.0), 0.14, (-0.5, 0.8, -0.5)); A.gira("neck01", (0, 1, 0), 3); mira(A, (1.0, 0.04, -0.13), 0); arregala(A, -0.20)
    corpo_malha(A, pele_mat("pele_davi", (0.54, 0.44, 0.37), 0.05), v, sem=T_.por_baixo(peca)); olhos(A, v, jeito="viva", para=(1.0, 0, -0.72)); tr = T_.traje(A, peca, v, cima=(0.40, 0.40, 0.41), baixo=(0.40, 0.40, 0.41), suja=0.10); [_listras(A, o, peca) for o in tr]; roupa(A, "meia", ("foot",), pano("meia_d", (0.55, 0.54, 0.50), 0.4, 90, 0.2), 0.005, 0.002, 0.05, v); cabelo_curto(A, (0.045, 0.030, 0.020), v, 0.013)
    p = (A.junta("finger1-3.R", "tail") + A.junta("finger2-3.R", "tail")) / 2; t = Vector((0.004, -0.405, 0.812)); d = (t - p).normalized(); ac = liso("aco_c", (0.66, 0.66, 0.66), 0.25, 0.35, brilho=0.7); tubo([tuple(p - d * 0.055 + Vector((0, 0, 0.012))), tuple(p), tuple(t + Vector((0, 0, 0.008)))], 0.0032, ac, v, res=3); b = bola(0.017, *t, ac, 1.0, 1.45, 0.34, v, "concha", 14); b.rotation_euler = (rad(12), 0, 0)
    v = vazio(nome="avo_c", pai=v0); H = Corpo(VELHA, 1.95); _alonga_ela(H); junta_pes(H, 0.13); H.gira("spine05", (0, 1, 0), 9); H.gira("spine03", (0, 1, 0), 12); H.gira("spine02", (0, 1, 0), 14); H.assenta(); _leva(H, -0.50 - float(H.joint("root")[0]), -float(H.joint("root")[1])); bv = _bv(*tr); alto = lambda q: (bv.ray_cast(Vector(R_BASE @ np.array([q[0], q[1], 1.6])), Vector((0, 0, -1)))[0] or Vector((0, 0, float(q[2]) + 0.045))).z
    for l, s in (("L", 1), ("R", -1)): S = A.joint("upperarm01." + l) + np.array([-0.035, -s * 0.010, 0]); _mao(H, l, (S[0] - 0.030, S[1], alto(S) + 0.024), (0.95, -s * 0.10, -0.16), (0, 0, -1.0), 0.0, (-0.45, 0.9, -0.2)); n = H._palm(l); [H.rotate(f"finger{k}-{q}.{l}", MH._rot(np.cross(H.joint(f"finger{k}-{q}.{l}", "tail") - H.joint(f"finger{k}-{q}.{l}"), n), a_)) for k in (2, 3, 4, 5) for q, a_ in ((1, 0.12), (2, 0.62), (3, 0.42))]
    pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6); c = corpo_malha(H, pl); cam = _camisola(H, 0.10, 0.90, 0.50, 32, c, massa=0.2); veste(cam, camisola_mat("camisola_avo", (0.60, 0.575, 0.52), 0.55), 0.003, 1, v); bpy.data.objects.remove(c, do_unlink=True); a = rad(31); H.gira("neck01", (0, 1, 0), -4); mira(H, (math.cos(a), math.sin(a), 0.30), 10); _grito(H, 7, 1.05); arregala(H, 0.7); corpo_malha(H, pl, v); _olhos_ocos(H, v, 9.0)
    omb = [tuple(H.junta("upperarm01." + l)) for l in LADOS]; cabelo(H, cabelo_mat("cabelo_avo", (0.40, 0.395, 0.375), 0.25), 1050, (0.45, 0.75), 0.0042, 26, False, 5, v, [(omb[0], 0.08), (omb[1], 0.08), (tuple(H.junta("spine01") + Vector((0, 0, 0.02))), 0.11)], queda=0.95, volume_=0.008); return g


# ── Cozinha: a boca costurada ──────────────────────────────────────
def costura():
    """O Doze sentado, os braços caídos, o rosto para cima e a boca fechada com cinco pontos. Ao lado dele um Lavador inclinado: a linha branca vai, esticada, da boca até a agulha na mão enluvada. A máscara do Lavador também é costurada, e está virada para quem filma.
    Origem no quadril do Doze, no chão; assento a 0,45 m."""
    g = vazio(nome="costura"); v = vazio(nome="v0", pai=g); v0, v = v, vazio(nome="homem_c", pai=v); A = Corpo(dict(age=36, male=1.0, muscle=0.42, weight=0.36, height=0.6), 1.79); senta(A, 82, 76, 9); A.gira("spine05", (0, 1, 0), -3); A.gira("spine02", (0, 1, 0), -2); assento(A, 0.475); peca = "male_casualsuit01"; li = liso("linha_b", (0.92, 0.91, 0.87), 0.6)
    for l, s in (("L", 1), ("R", -1)): S = A.joint("upperarm01." + l); A.braco(l, S + np.array([-0.05, s * 0.10, -0.97 * _braco_len(A, l)]), (-1.0, 0.3, 0)); A.dedos(l, 0.30)
    A.gira("neck01", (0, 1, 0), -12); mira(A, (0.74, 0.08, 0.68), -6); arregala(A, 0.9); c = corpo_malha(A, pele_mat("pele_doze", (0.40, 0.31, 0.255), 0.25), v, sem=T_.por_baixo(peca)); olhos(A, v, jeito="viva", para=(0.70, 0.06, 0.70)); tr = T_.traje(A, peca, v, cima=(0.070, 0.073, 0.085), baixo=(0.050, 0.052, 0.060), suja=0.25); sapatos(A, v); cabelo_curto(A, (0.030, 0.024, 0.020), v)
    F = _rosto(A); E = F["eixos"]; fr = Vector(R_BASE @ E[:, 0]); bv = _bv(c); m = E.T @ ((A.joint("oris05", "tail") + A.joint("oris01", "tail")) / 2 - F["meio"]); zm = float(m[2])

    def pele(y, z, sai=0.0): q = Vector(R_BASE @ (F["meio"] + E @ np.array([0.13, y, z]))); h = bv.ray_cast(q, -fr, 0.22)[0]; return tuple((h if h else q - fr * 0.09) + fr * sai)
    tubo([pele(y, zm - 4.0 * y * y, 0.0006) for y in np.linspace(-0.023, 0.023, 11)], 0.0026, liso("fresta_b", (0.012, 0.008, 0.007), 0.8), v, res=2); pt = (-0.022, -0.011, 0.0, 0.011, 0.022)
    for k, y in enumerate(pt): h = 0.0185 - 0.0040 * (abs(k - 2) == 2); tubo([pele(y - 0.002, zm + h, -0.001), pele(y - 0.001, zm + h * 0.5, 0.0030), pele(y, zm, 0.0036), pele(y + 0.001, zm - h * 0.5, 0.0030), pele(y + 0.002, zm - h, -0.001)], 0.0032, li, v, res=3)
    bt = _bv(*tr); h = bt.ray_cast(Vector((0.085, -1.2, 1.02)), Vector((0, 1, 0))); q, n = (h[0], h[1]) if h[0] else (Vector((0.085, -0.14, 1.02)), Vector((0, -1, 0))); n = -n if n.y > 0 else n; e = vazio(q.x, q.y, q.z, 0, "cracha", v); e.rotation_euler = (-math.asin(max(-1, min(1, n.z))), 0, math.atan2(n.x, -n.y)); caixa(0.100, 0.003, 0.144, 0, -0.012, -0.072, M("papel"), 0.001, pai=e); from comum import papel_plano
    papel_plano("cracha12.png", 0, -0.0145, 0, 0.098, 0.141, 90, 0, e); caixa(0.020, 0.006, 0.016, 0, -0.012, 0.070, liso("clipe", (0.6, 0.6, 0.6), 0.3, 0.4), 0.002, pai=e)
    X, Y, G = 0.64, 0.12, -50; w = vazio(X, Y, 0, G, "lavador_c", v0); ro = vazio(nome="cara_l", pai=w); cs, sn = math.cos(rad(G)), math.sin(rad(G)); dl = lambda d: R_BASE.T @ np.array([cs * d[0] + sn * d[1], -sn * d[0] + cs * d[1], d[2]]); pl = lambda p: dl((p[0] - X, p[1] - Y, p[2])); fora = lambda p: Vector((cs * p.x - sn * p.y + X, sn * p.x + cs * p.y + Y, p.z))
    L = Corpo(dict(age=45, male=1.0, muscle=0.45, weight=0.5, height=0.6), 1.84); junta_pes(L, 0.20); [L.gira(o, (0, 1, 0), a) for o, a in (("spine05", 3), ("spine03", 4), ("spine02", 6))]; L.assenta(); S = L.joint("upperarm01.L"); L.braco("L", S + np.array([0.10, 0.13, -0.95 * _braco_len(L, "L")]), (-1.0, 0.4, 0)); L.dedos("L", 0.5)
    _mao(L, "R", pl((0.280, 0.000, 1.690)), dl((-0.93, -0.30, 0.10)), dl((-0.20, -0.45, -0.85)), 0.55, (-0.2, 0.9, -0.6)); L.gira("neck01", (0, 1, 0), 4); mira(L, dl((-0.30, -1.34, 0.42)), 9); ce = camisola_mat("lona_lavador", (0.225, 0.225, 0.215), 0.85); c = corpo_malha(L, pele_mat()); om = (L.junta("upperarm01.L") + L.junta("upperarm01.R")) / 2; M_ = L.M["head"][:3, :3]; fr, la, ci = [Vector(R_BASE @ (M_[:, i] / np.linalg.norm(M_[:, i]))) for i in range(3)]; q = L.junta("head") + ci * 0.10
    tr_ = lambda k: (q.x - fr.x * k, q.y - fr.y * k); an = [(om.z - 0.34, 0.325, 0.225, om.x, om.y + 0.030), (om.z - 0.18, 0.312, 0.205, om.x, om.y + 0.015), (om.z - 0.04, 0.268, 0.168, om.x, om.y), (om.z + 0.035, 0.176, 0.142, om.x * 0.65 + q.x * 0.35, om.y * 0.6 + q.y * 0.4), (q.z - 0.115, 0.120, 0.126, *tr_(0.010)), (q.z + 0.01, 0.130, 0.134, *tr_(0.016)), (q.z + 0.10, 0.112, 0.118, *tr_(0.036)), (q.z + 0.158, 0.046, 0.056, *tr_(0.066))]
    cam = _camisola(L, 0.035, 0.5, 0.95, 26, c, massa=0.3, extra=(), pregas=0.045); ex = volume([funil((0, 0), an, 96, sobe=4, pregas=0.040)], 0.0115, "capuz", 2); recorta(ex, lambda p, n: ((p - q).dot(fr) > 0.045 and ((p - q).dot(la) / 0.090) ** 2 + (((p - q).dot(ci) + 0.010) / 0.138) ** 2 < 1) or (n.z < -0.6 and p.z < om.z - 0.30)); veste(cam, ce, 0.004, 0, w); veste(ex, ce, 0.007, 1, w)
    yo, yc = (abs(float(L.J[L.bones[b]["head"]][1])) for b in ("upperarm01.L", "lowerarm01.L")); roupa(L, "mangas", ("uarm", "larm"), ce, 0.030, 0.020, 0.08, w, lambda i: abs(L.V0[i][1]) > yo + 0.45 * (yc - yo), 0); lu = liso("luva_c", (0.33, 0.325, 0.30), 0.45, brilho=0.5); roupa(L, "luva", ("hand",), lu, 0.006, 0, 0.1, ro, None, 0); roupa(L, "bota", ("foot",), liso("luva_l", (0.045, 0.045, 0.045), 0.7), 0.012, 0, 0.1, w, None, 0); bpy.data.objects.remove(c, do_unlink=True)

    def cara(x, z, sai=0.0):                                                            # o pano esticado sobre um rosto: o nariz, as órbitas e a prega da boca
        b = math.asin(max(-1, min(1, z / 0.150))); a = math.asin(max(-1, min(1, x / max(1e-4, 0.094 * math.cos(b))))); y = math.cos(a) * math.cos(b) * 0.112 + 0.018 * math.exp(-((x / 0.017) ** 2 + ((z + 0.012) / 0.035) ** 2)) - 0.014 * sum(math.exp(-(((x - s * 0.034) / 0.02) ** 2 + ((z - 0.026) / 0.017) ** 2)) for s in (-1, 1)) - 0.006 * math.exp(-((x / 0.036) ** 2 + ((z + 0.070) / 0.007) ** 2)); return q + fr * (0.018 + y + sai) + la * x + ci * (z - 0.012)
    grade("mascara", 40, 44, lambda u, t: tuple(cara(math.sin((u - 0.5) * 2.5) * math.cos((t - 0.5) * 2.45) * 0.094, math.sin((t - 0.5) * 2.45) * 0.150)), camisola_mat("mascara_lav", (0.50, 0.485, 0.44), 0.45), ro, 0.003); fio = liso("linha_p", (0.015, 0.014, 0.014), 0.7); tubo([tuple(cara(x, -0.070 - 1.6 * x * x, 0.0035)) for x in np.linspace(-0.040, 0.040, 13)], 0.0028, fio, ro, res=2)
    for k in range(6): x = (k - 2.5) * 0.0145; h = 0.017 + 0.003 * (k % 2); tubo([tuple(cara(x + 0.002, -0.070 - 1.6 * x * x + h, 0.002)), tuple(cara(x, -0.070 - 1.6 * x * x, 0.0055)), tuple(cara(x - 0.002, -0.070 - 1.6 * x * x - h, 0.002))], 0.0032, fio, ro, res=3)
    p = fora((L.junta("finger1-3.R", "tail") + L.junta("finger2-3.R", "tail")) / 2); b = Vector(pele(pt[-1] + 0.001, zm - 0.004, 0.003)); u = (p - b).normalized(); ol = p - u * 0.045; tubo([tuple(b), tuple(b.lerp(ol, 0.5)), tuple(ol)], 0.0052, li, v, res=2); e = _eixo(v, ol - u * 0.004, u, (1, 0, 0), "agulha"); cil(0.0036, 0.160, 0, 0, 0.080, liso("aco_ag", (0.85, 0.85, 0.85), 0.18, 0.3, brilho=1.0), pai=e, lados=10, r2=0.0008); return g


# ── Frente: a fila dos doentes, por volta de 1935 ──────────────────
def _muleta(pai, pe, sovaco):
    """Muleta de madeira antiga: duas hastes que se juntam embaixo, a travessa da mão e o apoio forrado."""
    p, q = Vector(pe), Vector(sovaco); L_ = (q - p).length; e = _eixo(pai, p, q - p, (0, -1, 0), "muleta"); md = madeira("muleta_m", (0.52, 0.39, 0.24), (0.36, 0.26, 0.15), 2, 0.6); [tubo([(0, 0, 0.0), (s * 0.010, 0, L_ * 0.26), (s * 0.044, 0, L_ * 0.50), (s * 0.052, 0, L_ - 0.02)], 0.0115, md, e, res=4) for s in (-1, 1)]
    cil(0.0135, 0.10, 0, 0, L_ * 0.60, md, "X", 12, pai=e); caixa(0.165, 0.040, 0.045, 0, 0, L_ - 0.030, pano("forro_mu", (0.46, 0.41, 0.33), 0.5, 80, 0.5), 0.018, pai=e); return p.lerp(q, 0.60)


def _tipoia(H, v, tr, mat):
    """A tipoia: um triângulo de pano que segura o antebraço direito e sobe até o outro lado do pescoço, com a ponta de trás passando pela nuca."""
    bv = _bv(*tr); a, b, n = H.junta("wrist.R"), H.junta("lowerarm01.R"), H.junta("neck01"); topo = n + Vector((0.070, -0.015, 0.010)); frente = lambda x, z: (bv.ray_cast(Vector((x, -1.2, z)), Vector((0, 1, 0)))[0] or Vector((x, n.y - 0.05, z))).y

    def f(u, t_):
        c = a.lerp(b, -0.34 + 1.40 * u); c = c + Vector((0, -0.050, -0.052 + 0.012 * math.sin(u * 5))); p = c.lerp(topo + Vector((0.034 * (0.5 - u), 0, 0.010 * (u - 0.5))), t_); y = c.y + (topo.y - c.y) * t_ ** 0.8; return (p.x, min(y, frente(p.x, p.z) - 0.016) - 0.007 * math.sin(u * 17 + 3 * t_) * math.sin(math.pi * min(1, t_ * 1.2)), p.z)
    grade("tipoia_f", 34, 30, f, mat, v, 0.004); fita([tuple(topo), tuple(n + Vector((0.052, 0.050, 0.030))), tuple(n + Vector((-0.020, 0.072, 0.034))), tuple(n + Vector((-0.074, 0.020, 0.014))), tuple(n + Vector((-0.092, -0.052, -0.040)))], 0.034, mat, v)


def _retrato_nas_maos(pai, x, y, z, larg=0.23, alt=0.29):
    """O retrato emoldurado de quem ficou doente em casa: as romeiras levavam no colo, apoiado nas duas mãos e encostado no peito. (x, y, z) = o meio da borda de baixo."""
    q = quadro(x, y, z, larg, alt, 0, os.path.join(RAIZ, "build", "rostos", "fan_rosto_43.png"), "escura", 0.022); q.parent = pai; t = 15; h = alt / 2 + 0.030; q.rotation_euler[0] = rad(-t); q.location = (x, y + h * math.sin(rad(t)), z + h * math.cos(rad(t))); return q


def _alguem(H, v, pl, peca=None, olho="morta", pes=("L", "R"), **k):
    """Corpo, olhos, roupa pronta e sapatos."""
    corpo_malha(H, pl, v, sem=T_.por_baixo(peca) if peca else None); olhos(H, v, 0.0, jeito=olho, fundo=0.24)
    tr = T_.traje(H, peca, v, **k) if peca else []; sapatos(H, v, pes); return tr


def romeiros():
    """Quem vinha se curar com a Rosa. v0 muletas, v1 mulher com um retrato emoldurado no colo, v2 velho na bengala, v3 de olhos vendados (o mesmo homem que ela benze na Sala), v4 mulher de xale, v5 braço na tipoia, olhando para quem filma."""
    g = vazio(nome="romeiros"); br = pano("atadura", (0.80, 0.78, 0.72), 0.5, 90, 0.25); PL = lambda i, c: pele_mat("pele_rom%d" % i, c, 0.45); terno, comum_ = "male_elegantsuit01", "male_casualsuit01"; vs = [vazio(nome=f"v{i}", pai=g) for i in range(6)]
    # v0: um pé enfaixado, no ar
    v = vs[0]; H = Corpo(dict(age=50, male=1.0, muscle=0.28, weight=0.18, height=0.5), 1.70); junta_pes(H, 0.18); H.gira("upperleg01.L", (0, 1, 0), -20); H.gira("lowerleg01.L", (0, 1, 0), 56); H.gira("spine05", (0, 1, 0), 6); H.gira("spine02", (0, 1, 0), 6); H.assenta(); _centra(H); mira(H, (1.0, 0.0, 0.10), 4)
    for l, s in (("L", 1), ("R", -1)): S = H.junta("upperarm01." + l); c = _muleta(v, (s * 0.37, S.y - 0.15, 0), (S.x + s * 0.020, S.y - 0.010, S.z - 0.105)); p = R_BASE.T @ np.array(c); _mao(H, l, p + np.array([0.0, s * 0.026, 0.088]), (0.10, 0.0, -1.0), (0.0, -s * 1.0, -0.1), 0.92, (-0.9, 0.35, 0.0))
    _alguem(H, v, PL(0, (0.50, 0.41, 0.35)), comum_, pes=("R",), cima=(0.60, 0.58, 0.52), baixo=(0.12, 0.105, 0.09), suja=0.55); cabelo_curto(H, (0.10, 0.09, 0.08), v); roupa(H, "faixa_pe", ("foot", "lleg"), br, 0.020, 0.010, 0.04, v, lambda i: H.V0[i][1] > 0 and H.V0[i][2] < 0.20)
    # v1: o retrato no colo
    v = vs[1]; H = Corpo(dict(age=42, male=0.0, muscle=0.25, weight=0.35, height=0.45), 1.58); junta_pes(H, 0.15); H.gira("spine05", (0, 1, 0), -4); r = H.joint("root"); zt = float(r[2]) + 0.30; H.assenta(); [_mao(H, l, (0.255, s * 0.125, zt - 0.150), (0.55, -s * 0.80, 0.10), (0.05, 0, 1.0), 0.30, (-0.5, 0.8, -0.6)) for l, s in (("L", 1), ("R", -1))]
    pl = PL(1, (0.47, 0.38, 0.32)); c = corpo_malha(H, pl); ve = _camisola(H, 0.10, 0.88, 0.70, 24, c, massa=0.24, pregas=0.03, franzido=0.012); veste(ve, camisola_mat("vestido_q1", (0.270, 0.245, 0.225), 0.3), 0.003, 1, v); bpy.data.objects.remove(c, do_unlink=True); mira(H, (1.0, 0.0, 0.08), -5); corpo_malha(H, pl, v); olhos(H, v, 0.0, jeito="morta", fundo=0.22); carne.preso(H, cabelo_mat("cabelo_q1", (0.07, 0.06, 0.05), 0.2), v, cheio=2.6, mechas=2); sapatos(H, v); _retrato_nas_maos(v, 0, -0.285, zt - 0.128)
    # v2: curvado na bengala
    v = vs[2]; H = Corpo(dict(age=84, male=1.0, muscle=0.12, weight=0.15, height=0.4), 1.68); junta_pes(H, 0.20); [H.gira(o, (0, 1, 0), a) for o, a in (("spine05", 18), ("spine03", 18), ("spine02", 14))]; [H.gira(f"upperleg01.{l}", (0, 1, 0), -9) or H.gira(f"lowerleg01.{l}", (0, 1, 0), 16) or H.gira(f"foot.{l}", (0, 1, 0), -7) for l in LADOS]; H.assenta(); _centra(H, "foot.L"); _leva(H, 0, -float(H.joint("root")[1])); r = H.joint("root")
    bx, by = float(r[0]) + 0.62, 0.17; _mao(H, "L", (bx - 0.085, by + 0.010, 0.835), (0.92, -0.05, -0.36), (0.1, 0.0, -1.0), 0.75, (-0.4, 0.8, -0.6)); S = H.joint("upperarm01.R"); H.braco("R", S + np.array([0.02, -0.06, -0.93 * _braco_len(H, "R")]), (-1.0, 0.3, 0)); H.dedos("R", 0.5)
    q = _punhado(H, "L", 3); tubo([(by - 0.004, -bx - 0.02, 0.0), (q.x, q.y - 0.055, 0.70), (q.x, q.y - 0.050, q.z - 0.035), (q.x, q.y - 0.015, q.z + 0.004), (q.x, q.y + 0.045, q.z + 0.004), (q.x, q.y + 0.085, q.z - 0.020)], 0.0125, madeira("bengala_q", (0.34, 0.22, 0.12), (0.22, 0.14, 0.08), 2, 0.4), v, res=5); mira(H, (1.0, 0.0, 0.02), 6); _alguem(H, v, PL(2, (0.50, 0.42, 0.37)), comum_, cima=(0.42, 0.39, 0.33), baixo=(0.11, 0.10, 0.09), suja=0.6); cabelo_curto(H, (0.62, 0.61, 0.58), v, careca=0.55)
    # v3: a venda, a mão procurando o caminho
    v = vs[3]; H = Corpo(dict(age=47, male=1.0, muscle=0.42, weight=0.42, height=0.5), 1.72); junta_pes(H, 0.19); H.assenta(); S = H.joint("upperarm01.L"); _mao(H, "L", S + np.array([0.47, -0.02, -0.10]), (0.97, -0.05, 0.10), (0.30, 0, -1.0), 0.12, (-0.4, 0.8, -0.7)); S = H.joint("upperarm01.R"); H.braco("R", S + np.array([0.08, -0.10, -0.95 * _braco_len(H, "R")]), (-1.0, 0.3, 0)); H.dedos("R", 0.4); mira(H, (1.0, 0.0, 0.16), 0)
    _alguem(H, v, pele_mat("pele_homem", (0.42, 0.33, 0.27), 0.15), comum_, cima=(0.58, 0.56, 0.50), baixo=(0.085, 0.080, 0.074), suja=0.45); cabelo_curto(H, (0.05, 0.042, 0.036), v); c = corpo_malha(H, pele_mat("pele_homem")); _faixa(H, c, pano("venda", (0.93, 0.91, 0.86), 0.35, 90, 0.10), v, "cima", 0.080, 0.007, 0.012, 0.003, nome="venda", k=7); bpy.data.objects.remove(c, do_unlink=True)
    # v4: o xale por cima da cabeça
    v = vs[4]; H = Corpo(dict(age=60, male=0.0, muscle=0.2, weight=0.30, height=0.45), 1.56); junta_pes(H, 0.14); H.gira("spine02", (0, 1, 0), 9); H.assenta(); r = H.joint("root"); [_mao(H, l, (0.205, s * 0.075, float(r[2]) + 0.23 + 0.02 * s), (0.25, -s * 0.90, 0.25), (-1.0, 0, 0.0), 0.55, (-0.5, 0.8, -0.5)) for l, s in (("L", 1), ("R", -1))]
    pl = PL(4, (0.49, 0.41, 0.35)); c = corpo_malha(H, pl); ve = _camisola(H, 0.09, 0.88, 0.75, 24, c, massa=0.24, pregas=0.03, franzido=0.012); veste(ve, camisola_mat("vestido_q4", (0.200, 0.180, 0.165), 0.3), 0.003, 1, v); bpy.data.objects.remove(c, do_unlink=True); H.gira("neck01", (0, 1, 0), 8); corpo_malha(H, pl, v); olhos(H, v, 0.0, jeito="morta", fundo=0.22); sapatos(H, v); _veu(H, pano("xale", (0.60, 0.57, 0.50), 0.7, 60, 0.35), v, 0.70, 50)
    # v5: o último virou o rosto
    v = vs[5]; H = Corpo(dict(age=38, male=1.0, muscle=0.35, weight=0.25, height=0.6), 1.76); junta_pes(H, 0.20); H.assenta(); r = H.joint("root"); _mao(H, "R", (0.215, -0.030, float(r[2]) + 0.215), (0.22, 0.95, 0.10), (-1.0, 0, 0.1), 0.35, (-0.4, 0.9, -0.6)); S = H.joint("upperarm01.L"); H.braco("L", S + np.array([0.05, 0.11, -0.96 * _braco_len(H, "L")]), (-1.0, 0.3, 0)); H.dedos("L", 0.45)
    H.gira("neck01", (0, 1, 0), 6); mira(H, (1.0, 0.0, 0.36), 9); H.gira("jaw", (0, 1, 0), 5); arregala(H, 0.9); tr = _alguem(H, v, PL(5, (0.60, 0.53, 0.48)), terno, "ela", cor=0.30, suja=0.4); cabelo_curto(H, (0.045, 0.038, 0.032), v); br2 = pano("tipoia", (0.66, 0.64, 0.58), 0.5, 90, 0.35)
    roupa(H, "tipoia", ("larm", "hand"), br2, 0.024, 0.010, 0.05, v, lambda i: H.V0[i][1] < 0 and -0.10 < _antebraco(H, H.V0[i]) < 1.15, 1); _tipoia(H, v, tr, br2)
    [esconde(q) for q in vs[1:]]; return g


# ── Frente: o Doze na porta ────────────────────────────────────────
def _bone(H, v, mat):
    """Boné de uniforme: a calota e a aba, no eixo da cabeça."""
    M_ = H.M["head"][:3, :3]; fr, u = [Vector(R_BASE @ (M_ @ np.array(a))).normalized() for a in ((1.0, 0, 0), (0, 0, 1.0))]; t = H.junta("head") + u * 0.124 + fr * 0.016; la = u.cross(fr).normalized(); A_._elipse(tuple(t), (tuple(fr), tuple(la), tuple(u)), (0.120, 0.099, 0.092), mat, v).visible_shadow = True; A_._elipse(tuple(t + fr * 0.125 - u * 0.002), (tuple(fr), tuple(la), tuple(u)), (0.075, 0.080, 0.011), mat, v).visible_shadow = True


def _numero(txt, alt, bv, x, z, mat, pai):
    """O número do vigia, pintado nas costas: cada ponto encosta no pano."""
    cu = bpy.data.curves.new("num", "FONT"); cu.body = txt; cu.size = alt * 1.42; cu.align_x = "CENTER"; cu.align_y = "CENTER"; t = bpy.data.objects.new("num_t", cu); bpy.context.scene.collection.objects.link(t); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t, do_unlink=True); o = bpy.data.objects.new("numero", me); bpy.context.scene.collection.objects.link(o); o.parent = pai; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True); bm.to_mesh(me); bm.free()
    for w in me.vertices: q = Vector((x - w.co.x, 1.0, z + w.co.y)); h = bv.ray_cast(q, Vector((0, -1, 0)))[0]; w.co = (h + Vector((0, 0.006, 0))) if h else Vector((q.x, 0.13, q.z))
    me.materials.clear(); me.materials.append(mat); return o


def doze_porta():
    """O Vigia 12 visto por trás, na porta da casa: a mão direita na maçaneta (em x = -0,316, y = -0,512, z = 1,04), a lanterna na esquerda, na altura do ombro. Origem nos pés."""
    g = vazio(nome="doze_porta"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=36, male=1.0, muscle=0.42, weight=0.36, height=0.6), 1.80); junta_pes(H, 0.22); H.gira("spine05", (0, 1, 0), 4); H.gira("spine02", (0, 1, 0), 5); H.assenta(); _centra(H, "foot.L"); _leva(H, 0, -float(H.joint("root")[1]))
    _mao(H, "R", (0.430, -0.300, 1.062), (0.94, -0.12, -0.12), (0.0, 0.45, -0.90), 0.72, (-0.3, 0.8, -0.8)); _mao(H, "L", (0.105, 0.300, 1.190), (0.14, -0.30, 0.94), (0.05, -0.95, -0.28), 0.95, (-0.2, 0.9, -0.9)); H.gira("neck01", (0, 1, 0), 8); mira(H, (1.0, -0.16, -0.06), -3); peca = "male_casualsuit01"; tr = None
    corpo_malha(H, pele_mat("pele_doze", (0.40, 0.31, 0.255), 0.25), v, sem=T_.por_baixo(peca)); olhos(H, v, jeito="viva"); tr = T_.traje(H, peca, v, cima=(0.120, 0.125, 0.142), baixo=(0.075, 0.078, 0.090), suja=0.2); sapatos(H, v); cabelo_curto(H, (0.030, 0.024, 0.020), v); _bone(H, v, pano("bone_v", (0.060, 0.063, 0.075), 0.4, 110, 0.15)); q = H.junta("spine02"); _numero("12", 0.215, _bv(*tr), q.x, q.z + 0.040, pano("numero_v", (0.74, 0.73, 0.69), 0.3, 120, 0.35), v)
    m = (_punhado(H, "L", 2) + _punhado(H, "L", 5)) / 2; e = _eixo(v, m, Vector((-0.24, -1.0, 0.10)), (0, 0, 1), "lanterna_v"); pr, cr = liso("lan_p", (0.03, 0.03, 0.03), 0.4), liso("lan_c", (0.32, 0.32, 0.32), 0.3, 0.4); cil(0.0175, 0.17, 0, 0, 0.005, pr, pai=e, lados=18); torno([(0.0175, 0.088), (0.030, 0.112), (0.031, 0.142), (0.027, 0.143), (0.026, 0.138), (0.001, 0.137)], 0, 0, 0, cr, 24, e); torno([(0.025, 0.1395), (0.001, 0.1400)], 0, 0, 0, luz_mat("lan_acesa", 40, (1.0, 0.95, 0.84)), 20, e, "lente"); return g


# ── Frente: o corpo no lençol ──────────────────────────────────────
CORDAS = (-0.50, -0.02, 0.36)                                                            # onde as cordas apertam, ao longo do corpo (mais uma no pescoço e outra no alto da cabeça)


def corpo_lencol():
    """Um homem comprido, morto, enrolado num lençol branco e amarrado; os pés descalços ficaram de fora. O pano aperta no pescoço, junta num feixe acima da cabeça e está molhado e grudado no rosto, virado para a câmera: aparecem os olhos e a boca abertos. De costas em z = 0, cabeça para +Y, a origem no meio dele."""
    g = vazio(nome="corpo_lencol"); v = vazio(nome="v0", pai=g); H = olavo_corpo(1.80); junta_pes(H, 0.09)
    for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); H.braco(l, S + np.array([0.05, -s * 0.010, -0.96 * _braco_len(H, l)]), (-1.0, 0.25, 0)); H.dedos(l, 0.3)
    _grito(H, 23, 1.16); arregala(H, 1.2); H.gira("neck01", (0, 0, 1), 12); H.gira("head", (0, 0, 1), 28); H.assenta(); [H.gira("foot." + l, (0, 1, 0), 24) for l in LADOS]; _deitada(H); V = H.skin(); ca = _cats(); q = V[np.array(list(ca))]; tr = V[np.array([i for i in ca if ca[i] in ("torso", "hips")])]; _leva(H, -float(q[:, 0].min() + q[:, 0].max()) / 2, -float(H.joint("root")[1]), 0.012 - float(tr[:, 2].min()))
    c = corpo_malha(H, pele_mat("pele_defunto", (0.60, 0.57, 0.54), 0.6), v); bv = _bv(c); P = np.array([c.matrix_world @ w.co for w in c.data.vertices]); F = _rosto(H); fr, la, ci = [Vector(R_BASE @ x) for x in F["eixos"].T]; ro = Vector(R_BASE @ F["pele"](0.0, -0.045)); t0 = math.atan2(fr.z, fr.x); zs = np.arange(-0.060, -0.112, -0.004); bo = min(((float((F["pele"](0.0, z, 0.007) - F["meio"]) @ F["eixos"][:, 0]), z) for z in zs))[1]; bp = Vector(R_BASE @ F["pele"](0.0, bo, 0.030)); hp = (H.skin()[np.array([i for i in ca if ca[i] == "head"])] - F["meio"]) @ F["eixos"]; qx = float(hp[hp[:, 0] > -0.045][:, 2].min()); yq = float((R_BASE @ (F["meio"] + F["eixos"] @ np.array([0.0, 0.0, qx])))[1])          # bo = a boca, yq = o queixo
    yt = float(P[:, 1].max()); yb = yt + 0.050; y1 = yt + 0.165; y0 = float(H.junta("foot.L").y) + 0.075; n, k = 160, 214; ys = np.linspace(y0, y1, k + 1); te = 2 * np.pi * np.arange(n) / n; R0 = np.zeros((k + 1, n)); J = lambda y: int(np.argmin(np.abs(ys - y)))
    zc = np.array([(lambda s: (s[:, 2].min() + s[:, 2].max()) / 2 if len(s) else np.nan)(P[np.abs(P[:, 1] - y) < 0.03]) for y in ys]); jt = J(yt - 0.030); zc[jt:] = zc[jt] + (0.046 - zc[jt]) * np.clip((ys[jt:] - ys[jt]) / 0.110, 0, 1); zc = np.where(np.isnan(zc), 0.10, zc); ker = np.ones(15) / 15; zc = np.convolve(np.pad(zc, 7, "edge"), ker, "valid")
    for j, y in enumerate(ys):
        for i, t in enumerate(te): d = Vector((math.cos(t), 0, math.sin(t))); o = Vector((0, float(y), float(zc[j]))); h = bv.ray_cast(o + d * 0.55, -d, 0.55)[0]; R0[j, i] = (h - o).length if h else 0.0
    R = R0.copy()
    for _ in range(260): R = np.maximum(R, 0.5 * (np.roll(R, 1, 1) + np.roll(R, -1, 1)))
    yn = max(yq - 0.012, float(H.junta("neck01").y) - 0.005); jn = J(yn); Rn = R[jn].copy()                          # a corda do pescoço passa logo abaixo do queixo: a boca fica à mostra
    for _ in range(10): R[1:-1] = np.maximum(R[1:-1], 0.5 * (R[:-2] + R[2:]))                                       # o pano passa esticado dos joelhos aos pés e por cima do peito
    Y, T = np.meshgrid(ys, te, indexing="ij"); w = np.exp(-((Y - yn) / 0.045) ** 2); R = np.maximum(R * (1 - w) + (Rn[None] + 0.002) * w, R0 + 0.002)
    js = J(yt - 0.050); u = np.clip((Y - ys[js]) / (yb - ys[js]), 0, 1); R = np.where(Y > ys[js], np.maximum(0.034 + (R[js][None] - 0.034) * np.sqrt(np.clip(1 - u * u, 0, 1)), np.where(Y < yt, R0 + 0.002, 0)), R); s = np.clip((Y - yb) / (y1 - yb), 0, 1); R = R + 0.050 * s ** 0.8          # o feixe: junta acima da cabeça e abre na ponta
    rnd = random.Random(12); f = [rnd.uniform(0, 6.28) for _ in range(8)]; cab = np.exp(-((Y - ro.y) / 0.115) ** 4) * np.clip((np.cos(T - t0) - 0.10) / 0.45, 0, 1); G = R0.copy()
    for _ in range(2): G[1:-1] = (G[:-2] + 2 * G[1:-1] + G[2:]) / 4; G = (np.roll(G, 1, 1) + 2 * G + np.roll(G, -1, 1)) / 4
    G = np.maximum(G, R - 0.036); R = R * (1 - cab) + (G + 0.001) * cab; no = np.zeros_like(R); ap = np.zeros_like(R); cordas = CORDAS + (yn, yb)
    for c_ in cordas: w = np.exp(-((Y - c_) / (0.13 if c_ in CORDAS else 0.075)) ** 2); ap += np.exp(-((Y - c_) / 0.035) ** 2) * (1 if c_ in CORDAS else 0); no += w * (0.0085 * np.sin(17 * T + f[0] + 4 * c_) + 0.0060 * np.sin(11 * T + 9 * (Y - c_) + f[1])) * (1 if c_ in CORDAS else 0.62)
    no += 0.0070 * np.sin(5 * T + 7 * Y + f[2]) * np.sin(3 * Y + f[3]) + 0.0035 * np.sin(9 * T - 15 * Y + f[4]); beira = 1.15 + 0.55 * Y + 0.05 * np.sin(8 * Y); no += 0.010 * ((T > beira) & (T < beira + 1.5)) * np.clip((beira + 1.5 - T) / 1.2, 0, 1); pe_ = np.clip((ys[0] + 0.16 - Y) / 0.16, 0, 1); no += pe_ * (0.012 + 0.016 * np.sin(7 * T + f[5])) + s * (0.018 * np.sin(8 * T + f[6]) + 0.009 * np.sin(13 * T + f[7]))
    R = (R + 0.010 + no * (1 - 0.92 * cab)) * (1 - 0.075 * np.minimum(ap, 1)); R[-1] = 0.0005; ys[-1] = ys[-2] - 0.006

    def f_(u, t): i, j = int(round(u * n)) % n, int(round(t * k)); r = R[j, i]; q_ = float(s[j, i]); x, z = math.cos(te[i]) * r * (1 + 0.25 * q_), float(zc[j]) + math.sin(te[i]) * r * (1 - 0.50 * q_); return (x * (1 + 0.10 * max(0.0, (0.05 - z) / 0.05)), float(ys[j]) + (0.022 * math.sin(3 * te[i] + f[2]) * q_), max(z, 0.004 + 0.003 * math.sin(i * 0.9 + j * 0.3)))
    m = pano("lencol_c", (0.74, 0.725, 0.68), 0.35, 110, 0.30); nt = m.node_tree; b = [x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"][0]; ln = b.inputs["Base Color"].links; cor = ln[0].from_socket if ln else tuple(b.inputs["Base Color"].default_value)[:3]
    print("LENCOL pescoço %.3f (base %.3f) queixo %.3f alto %.3f boca %.3f em y %.3f, vira %.0f; raio no pescoço %.3f" % (yn, float(H.junta("neck01").y), yq, yt, bo, bp.y, math.degrees(t0), Rn.mean()))
    for p, r0, r1, c0 in [(ro, 0.085, 0.150, (0.88, 0.85, 0.80))] + [(Vector(R_BASE @ e) + fr * 0.017, 0.016, 0.035, (0.08, 0.075, 0.07)) for e in F["olhos"]] + [(bp - fr * 0.008 + ci * d, 0.019, 0.040, (0.07, 0.065, 0.06)) for d in (0.012, -0.012)]:          # molhado: mais escuro no rosto, quase preto onde o pano afunda nos olhos e na boca
        di = nt.nodes.new("ShaderNodeVectorMath"); di.operation = "DISTANCE"; nt.links.new(coord(nt, "Object"), di.inputs[0]); di.inputs[1].default_value = tuple(p); cor = mistura(nt, cor, rampa(nt, di.outputs["Value"], r0, r1, c0, (1, 1, 1)), 1.0)
    nt.links.new(cor, b.inputs["Base Color"]); grade("lencol_corpo", n, k, f_, m, v, 0.0025); co = pano("corda_c", (0.36, 0.29, 0.20), 1.0, 120, 0.3)
    for c_ in cordas:
        j = J(c_); tubo([(math.cos(t) * (R[j, i] + 0.004), c_ + 0.010 * math.sin(2 * t + c_), max(0.008, float(zc[j]) + math.sin(t) * (R[j, i] + 0.004))) for i, t in enumerate(te) if i % 4 == 0], 0.0095, co, v, "corda", True, 2); i = n // 4 - (6 if c_ in CORDAS else 18); q = Vector((math.cos(te[i]) * (R[j, i] + 0.012), c_, float(zc[j]) + math.sin(te[i]) * (R[j, i] + 0.012))); bola(0.017, *q, co, sx=1.3, sz=0.8, pai=v, seg=12, nome="no")
        for a, L_ in ((0.55, 0.13), (2.5, 0.10)): p = [q + Vector((math.cos(a) * L_ * t_, -0.03 * t_, -0.055 * t_ * t_ + 0.012 * math.sin(t_ * 3))) for t_ in (0, 0.35, 0.7, 1.0)]; tubo([tuple(x) for x in p], 0.0070, co, v, "ponta_c", res=3)
    return g
