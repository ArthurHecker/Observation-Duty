"""Quem para na porta da guarita (CAM 0), filmado de cima: três são gente, três não. E os corpos das aparições dessa câmera."""
from gente2 import *
from gente2 import _homem_vestido, _topo, _palma_no_vidro, _dedos_beira, _alisa_beira, _cats, _veu
from gente3 import _sem_feicoes, _grito, _olhos_ocos, _bracos, _leva, _ela, _pele_morta
from gente import _malha_grupo, _braco_len, _camisola, _alonga_ela, _gola
from gente5a import _eixo, _rosto
from gente4 import _cos, sapatos, veste_olavo, olavo_corpo
from gente5b import _mao as _mao5, _punho, _abre_dedos, _so_braco, _segura, _no_chao, _peito, _bone, _magro, _nos_olhos, _de_pe, _uniforme, _finos_brancos
from gente3 import _piso, _sob_pano

FIGURAS = "vis_nelson vis_padeiro vis_onze vis_cracha vis_moca vis_celia macaneta_mao atras_porta tres_vidro estatua sob_chuva abraco mesa_terno sentado12 vigia_vira bracos_telhado sobe_van cabelo_postigo menina_aponta escondido velha_calcada voce_porta"

CIMA = (0.9744, 0.0, 0.2250)                                                           # de quem está na porta para a lente do poste, no corpo (frente +X): 13 graus acima dos olhos
_CARAS = {}
_tx = lambda arq: os.path.join(RAIZ, "build", "tex", arq)


def _caras():
    """As caras do MakeHuman (poseunits, CC0): nome → [(osso, eixo, ângulo)], no corpo (frente +X, esquerda +Y)."""
    if _CARAS: return _CARAS
    nomes = MH.json.loads(MH._file("poseunits/face-poseunits.json"))["framemapping"]; ossos, quadros, dados = [], [], False; C = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]], float)
    for l in MH._file("poseunits/face-poseunits.bvh").splitlines():
        p = l.split()
        if not p: continue
        if p[0] in ("ROOT", "JOINT"): ossos.append(p[1])
        elif p[0] == "Frame": dados = True
        elif dados: quadros.append([float(x) for x in p])
    for nome, q in zip(nomes, quadros):
        r = []
        for o, (a, b, c) in zip(ossos, np.radians(np.array(q[3:]).reshape(-1, 3))):
            R = C @ MH._rot((1, 0, 0), a) @ MH._rot((0, 1, 0), b) @ MH._rot((0, 0, 1), c) @ C.T; w = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / 2; s = np.linalg.norm(w)
            if s > 1e-4: r.append((o, w / s, math.atan2(s, (np.trace(R) - 1) / 2)))
        _CARAS[nome] = r
    return _CARAS


def cara(H, **pesos):
    """Mexe os músculos do rosto: cara(H, InnerBrowUp=1, MouthPullDown=0.8). Sem Left ou Right no nome, vale dos dois lados. Os ossos de cima vão primeiro; cada giro é no eixo que o osso tem agora, com a cabeça já virada."""
    K = _caras(); soma = {}
    for n, k in pesos.items():
        for q in ([n] if n in K else [n.replace("Mouth", "Mouth" + l) if n.startswith("Mouth") else l + n for l in ("Left", "Right")]):
            for o, e, a in K[q]: soma.setdefault(o, []).append(MH._rot(e, a * k))
    for o in H._sub("root"):
        if o not in soma: continue
        R = np.eye(3)
        for q in soma[o]: R = q @ R
        u, _, v = np.linalg.svd(H.M[o][:3, :3]); A = u @ v; H.rotate(o, A @ R @ A.T)


# ── peças ──────────────────────────────────────────────────────────
def _na_cabeca(H, perfil, nome, mat, pai, sobe=0.0, tras=0.0, n=84, onda=None, esp=0.003, frente=0.0):
    """Peça torneada em volta da cabeça, na pose dela (chapéu, touca). perfil = (quanto do raio da cabeça, metros a mais, altura); tras = graus empurrada para a nuca; onda(ângulo, i) → (metros no raio, metros na altura)."""
    ce, ax, ra = carne._cranio(H); f, l, u = ax.T; t = rad(tras); f, u = f * math.cos(t) + u * math.sin(t), u * math.cos(t) - f * math.sin(t); c = ce + ax[:, 2] * sobe + ax[:, 0] * frente; m = len(perfil); vs = []
    for i, (k, e, z) in enumerate(perfil):
        for j in range(n): a = 2 * math.pi * j / n; dr, dz = onda(a, i / (m - 1)) if onda else (0.0, 0.0); vs.append(tuple(c + f * (k * (ra[0] + 0.004) + e + dr) * math.cos(a) + l * (k * (ra[1] + 0.004) + e + dr) * math.sin(a) + u * (z + dz)))
    o = malha(nome, vs, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)], mat, True, pai); e = o.modifiers.new("esp", "SOLIDIFY"); e.thickness = esp; e.offset = 1; return o


def _aneis(nome, aneis, mat, pai, n=84, onda=None, esp=0.004):
    """Pano em volta do pescoço e dos ombros: aneis = (altura, meia-largura, meia-fundura, x, y), de baixo para cima."""
    vs = []; m = len(aneis)
    for i, (z, rx, ry, x, y) in enumerate(aneis):
        for j in range(n): a = 2 * math.pi * j / n; d = onda(a, i / (m - 1)) if onda else 0.0; vs.append((x + (rx + d) * math.cos(a), y + (ry + d) * math.sin(a), z))
    o = malha(nome, vs, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)], mat, True, pai); e = o.modifiers.new("esp", "SOLIDIFY"); e.thickness = esp; e.offset = 1; return o


def _troca(o, peca, H, cores, **k):
    """As partes soltas de uma roupa numa malha só (jaqueta, gola, camisa de dentro), cada uma na sua cor. cores = {número da parte: cor}."""
    P = T_._peca(peca); r, info = P["partes"]; quadril = float(H.J[H.bones["root"]["head"]][2]); fs = [i for i in range(len(P["f"])) if info[r[i]][0] >= quadril - 0.06]
    for q, alvo in cores.items():
        uv = P["uv"][[x for i in fs if r[i] == q for x in P["fu"][i]]]; o.data.materials.append(T_.pano_foto(peca, alvo, T_._media(peca, uv), **k)); n = len(o.data.materials) - 1
        for f, i in zip(o.data.polygons, fs):
            if r[i] == q: f.material_index = n


def _barba(H, mat, pai, n=3400, comp=(0.010, 0.022), semente=9):
    """Barba curta: queixo, maxilar e costeletas, sem os lábios."""
    rng = np.random.default_rng(semente); c = _cats(); V0 = H.V0; ez = np.mean([q for q, _ in carne._olhos0(H)], 0); fr0 = max(V0[i][0] for i in c if c[i] == "head"); e = lambda p: (p[1], p[2] - ez[2])
    def ok(i):
        if c.get(i) not in ("head", "neck"): return False
        y, z = e(V0[i]); x = fr0 - V0[i][0]; boca = abs(y) < 0.030 and -0.089 < z < -0.050
        return not boca and ((-0.128 < z < -0.066 and x < 0.105) or (abs(y) > 0.052 and -0.128 < z < -0.018 and 0.055 < x < 0.112))
    faces = [f for f in MH.base()["f"]["body"] if all(ok(i) for i in f)]; p, q = carne._raizes(H, faces, n, rng); fr, la, ci = carne.eixos(H); d = q * 0.65 - ci * 0.75 + rng.normal(0, 0.16, (len(p), 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); L_ = rng.uniform(*comp, (len(p), 1)); P = [p]
    for i in range(5): d = d - ci * 0.10 - q * 0.06 + rng.normal(0, 0.05, d.shape); d /= np.linalg.norm(d, axis=1, keepdims=True); P.append(P[-1] + d * L_ / 5)
    return carne.fitas(np.stack(P, 1), 0.00034, mat, rng, None, "cabelo_barba", pai, 0.4)


def _penteado(H, mat, pai, n=11000, comp=(0.30, 0.55), alto=0.012, semente=5):
    """Cabelo de homem lambido para trás: cada fio anda por cima do crânio, da testa para a nuca. comp = fração do caminho."""
    carne.touca(H, mat, pai, 0.68, 0.22, -0.55); rng = np.random.default_rng(semente); p, q = carne._raizes(H, carne.couro(H, 0.46, -0.02, -0.70), n, rng, (0.60, 0.12, -0.62)); n = len(p); ce, ax, ra = carne._cranio(H); e = (p - ce) @ ax / ra; l0 = np.linalg.norm(e, axis=1, keepdims=True); e = e / l0; b = np.array([-0.95, 0.0, -0.30]); b = np.repeat((b / np.linalg.norm(b))[None], n, 0) + rng.normal(0, 0.07, (n, 3)); b[:, 1] += e[:, 1] * 0.55; b /= np.linalg.norm(b, axis=1, keepdims=True)
    w = np.arccos(np.clip((e * b).sum(1), -0.985, 0.9999))[:, None, None]; m = 12; T = np.linspace(0, 1, m)[None, :, None] * rng.uniform(*comp, (n, 1, 1)); P = (np.sin((1 - T) * w) * e[:, None] + np.sin(T * w) * b[:, None]) / np.sin(w); r = l0[:, None] + alto / ra.mean() * rng.uniform(0.25, 1.0, (n, 1, 1)) * np.sin(np.pi * np.clip(np.linspace(0, 1, m)[None, :, None] * 0.75, 0, 1)) + 0.010; return carne.fitas(ce + (P * r * ra) @ ax.T + rng.normal(0, 0.0007, (n, 1, 3)), 0.00036, mat, rng, None, "cabelo_c", pai, 0.4)


def _corpo_vestido(H, v, peca, cima, baixo, pele, jeito="viva", para=CIMA, partes=None, **k):
    """Corpo, olhos virados para a câmera e roupa de foto."""
    o = corpo_malha(H, pele_mat(*pele), v, sem=T_.por_baixo(peca)); olhos(H, v, 0.0, jeito=jeito, para=para); ro = T_.traje(H, peca, v, cima=cima, baixo=baixo, **k)
    if partes: _troca(ro[0], peca, H, partes, suja=k.get("suja", 0.35))
    return o, ro


# ── quem é gente ───────────────────────────────────────────────────
def vis_nelson():
    """Seu Nelson, 70 anos: o chapéu claro empurrado para trás, a jaqueta de lona, as mãos juntas na barriga, a testa franzida de preocupação."""
    g = vazio(nome="vis_nelson"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=70, male=1.0, muscle=0.35, weight=0.42, height=0.45), 1.69); junta_pes(H, 0.20); H.gira("spine05", (0, 1, 0), 4); H.gira("spine02", (0, 1, 0), 6); r = H.joint("root")
    for l, s, z in (("L", 1, 0.155), ("R", -1, 0.125)): H.braco(l, np.array([r[0] + 0.225, s * 0.060, r[2] + z]), (-0.6, 0.9, -0.5)); _mao5(H, l, (0.25, -s * 0.95, 0.05), (-0.95, -s * 0.2, -0.25), 0.55)
    H.assenta(); mira(H, CIMA, 3); cara(H, InnerBrowUp=1.0, MouthPullDown=0.55, UpperLidOpen=0.35, lowerLipUp=0.2, NasolabialDeepener=0.3)
    _corpo_vestido(H, v, "male_casualsuit05", (0.085, 0.078, 0.066), (0.060, 0.058, 0.055), ("pele_velho", (0.56, 0.47, 0.40), 0.30), partes={2: (0.42, 0.415, 0.39), 3: (0.060, 0.054, 0.046)}, suja=0.35); ca = cabelo_mat("cab_nelson", (0.50, 0.49, 0.47), 0.25); carne.curto(H, ca, v, comp=(0.016, 0.034)); carne.bigode(H, cabelo_mat("big_nelson", (0.40, 0.39, 0.37), 0.3), v, n=2200)
    _chapeu_claro(H, v); return g


def _chapeu_claro(H, v, tras=27.0):
    """O chapéu de aba larga dele, de pano claro costurado em voltas, a aba caída nos lados."""
    mt = pano("chapeu_n", (0.40, 0.375, 0.32), 0.45, 190, 0.35); cop = [(0.99, 0.004, 0.0), (0.985, 0.005, 0.020), (0.97, 0.004, 0.045), (0.94, 0.002, 0.066), (0.87, 0.0, 0.083), (0.76, 0.0, 0.095), (0.60, 0.0, 0.103), (0.40, 0.0, 0.107), (0.18, 0.0, 0.108), (0.02, 0.0, 0.108)]; per = [(1.0, e, z) for e, z in ((0.083, -0.022), (0.082, -0.018), (0.070, -0.013), (0.054, -0.008), (0.036, -0.004), (0.020, -0.001), (0.007, 0.0))] + cop
    P = []
    for a, b in zip(per, per[1:]): P += [tuple(x + (y - x) * t / 4 for x, y in zip(a, b)) for t in range(4)]
    P.append(per[-1]); m = len(P)

    def onda(a, i): z = P[int(round(i * (m - 1)))]; aba = min(1.0, max(0.0, z[1]) / 0.083) if i < 0.45 else 0.0; return 0.0011 * math.sin(i * m * 2.1), -0.014 * aba * math.sin(a) ** 2 + 0.006 * aba * math.sin(3 * a + 0.8) - 0.010 * (0 if aba else 1) * max(0.0, i - 0.6) * math.cos(a)
    _na_cabeca(H, P, "chapeu", mt, v, 0.050, tras, 96, onda, 0.0035); _na_cabeca(H, [(1.0, 0.0075, 0.002), (0.995, 0.0085, 0.012), (0.985, 0.0085, 0.024)], "fita_ch", liso("fita_ch_n", (0.085, 0.075, 0.060), 0.7), v, 0.050, tras, 96, None, 0.002)


def vis_padeiro():
    """Tião, o padeiro, 55 anos: touca clara estufada, barba curta e grisalha, a cesta de pão segura na frente com as duas mãos, um pano por cima."""
    g = vazio(nome="vis_padeiro"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=55, male=1.0, muscle=0.45, weight=0.62, height=0.45), 1.70); junta_pes(H, 0.22); H.gira("spine05", (0, 1, 0), -3); H.assenta(); b = np.array([0.355, 0.0, 1.00])
    for l, s in (("L", 1), ("R", -1)): H.braco(l, b + np.array([-0.085, s * 0.225, 0.035]), (-0.6, 0.9, -0.6)); _mao5(H, l, (0.93, -s * 0.10, -0.30), (0.0, -s * 1.0, 0.05), 0.22)
    mira(H, CIMA, -4); cara(H, MouthPullUp=0.70, MouthPullSide=0.30, CheekUp=0.45, OuterBrowUp=0.6, InnerBrowUp=0.45, UpperLidOpen=0.35)
    _corpo_vestido(H, v, "male_casualsuit01", (0.44, 0.43, 0.41), (0.10, 0.10, 0.11), ("pele_velho_t", (0.52, 0.42, 0.35), 0.20), suja=0.35); gr = cabelo_mat("cab_tiao", (0.42, 0.41, 0.39), 0.4); carne.curto(H, gr, v, comp=(0.010, 0.020)); carne.bigode(H, gr, v, n=1800); _barba(H, cabelo_mat("barba_tiao", (0.50, 0.49, 0.47), 0.35), v)
    mt = pano("touca_p", (0.62, 0.60, 0.55), 0.35, 120, 0.25); P = [(1.0, 0.006, -0.004), (1.0, 0.008, 0.014), (1.0, 0.007, 0.030), (1.0, 0.018, 0.035), (1.0, 0.033, 0.046), (1.0, 0.040, 0.064), (1.0, 0.035, 0.082), (0.96, 0.022, 0.096), (0.84, 0.012, 0.105), (0.62, 0.0, 0.110), (0.36, 0.0, 0.111), (0.02, 0.0, 0.110)]; onda = lambda a, i: ((0.0060 * math.sin(19 * a) + 0.004 * math.sin(7 * a + 1.0)) * math.sin(math.pi * min(1.0, max(0.0, (i - 0.2) / 0.7))), 0.007 * math.sin(3 * a + 2) * max(0.0, i - 0.35))
    _na_cabeca(H, P, "touca", mt, v, 0.044, 9.0, 120, onda, 0.003); _cesta(R_BASE @ b, v); return g


def _pao(p, eixo, pai, comp=0.13, r=0.034, cortes=1):
    """Pão de casca tostada, com o corte claro em cima. p = o meio dele; eixo = o comprido."""
    e = _eixo(pai, tuple(p), tuple(eixo), (0, -0.35, 0.94), "pao"); ca = madeira("casca_p", (0.42, 0.25, 0.115), (0.27, 0.145, 0.060), 2, 0.7); torno([(max(0.001, r * math.sqrt(max(0.0, 1 - abs(2 * t - 1) ** (3.2 if comp > 0.2 else 2.2)))), comp * (t - 0.5)) for t in [k / 18 for k in range(19)]], 0, 0, 0, ca, 22, e, "pao")
    for k in range(cortes): z = comp * ((k + 0.5) / cortes - 0.5) * 0.80; o = bola(1.0, r * 0.80, 0, z, liso("miolo_p", (0.70, 0.58, 0.40), 0.9), 0.0105, r * 0.30, comp * 0.34 / cortes ** 0.8, e, "corte_p", 14); o.rotation_euler[0] = rad(0 if cortes == 1 else 24)
    return e


def _cesta(b, pai):
    """A cesta de vime cheia: pães franceses, dois filões que saem por um lado e o pano xadrez jogado por cima do outro."""
    x, y, z = b; m = modelo("wicker_basket_01", x, y, z - 0.075, 0, larg=0.42, pai=pai); bpy.context.view_layer.update(); topo = max(p.z for o in filhos(m) if o.type == "MESH" for p in [o.matrix_world @ Vector(q) for q in o.bound_box]); print("CESTA topo %.3f" % topo); rnd = random.Random(4)
    for dx, dy, dz, a in ((-0.115, -0.045, 0.0, 20), (-0.050, -0.055, 0.004, -15), (0.018, -0.050, 0.0, 30), (-0.090, 0.030, 0.012, -30), (-0.020, 0.025, 0.016, 10), (-0.055, -0.012, 0.040, 60)): _pao((x + dx, y + dy, topo - 0.018 + dz), (math.cos(rad(a)), math.sin(rad(a)), rnd.uniform(-0.12, 0.12)), pai)
    _pao((x - 0.150, y + 0.030, topo + 0.085), (-0.42, 0.10, 0.90), pai, 0.40, 0.034, 4); _pao((x - 0.090, y + 0.052, topo + 0.095), (-0.16, 0.16, 0.95), pai, 0.42, 0.034, 4)

    def pn(u, w):                                                                       # o pano cobre o lado esquerdo dele e cai por fora da beira
        s = 0.030 + 0.215 * u; t = (w - 0.5) * 0.36; d = max(0.0, s - 0.200, abs(t) - 0.140); q = 0.022 * math.exp(-((s - 0.11) ** 2 + t * t) / 0.010); return (x + min(s, 0.208 + 0.10 * max(0.0, s - 0.208)) + 0.004 * math.sin(t * 60), y + max(-0.150, min(0.150, t)) + 0.004 * math.sin(s * 70 + 1), topo + 0.020 + q - 1.9 * d + 0.005 * math.sin(s * 48 + t * 35))
    o = grade("pano_pao", 34, 40, pn, foto_mat("pano_pao_v", _tx("chita.png"), (0.30, 0.30), "Object", "BOX"), pai, 0.003); o.modifiers.new("sub", "SUBSURF").render_levels = 1


def vis_onze():
    """A Onze, uns 60 anos: capa de chuva de capuz com a beira franzida em volta do rosto cansado, uma mão fechando a gola."""
    g = vazio(nome="vis_onze"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=63, male=0.15, muscle=0.35, weight=0.45, height=0.45), 1.62); junta_pes(H, 0.20); bracos_baixos(H, 0.13, 0.05, 0.96); H.gira("spine02", (0, 1, 0), 5); H.assenta(); mira(H, CIMA, 6); R = _rosto(H); q = R["pele"](0.0, -0.115)
    H.braco("R", np.array([q[0] + 0.050, -0.085, q[2] - 0.155]), (-0.25, 0.85, -1.0)); _mao5(H, "R", (0.05, 0.80, 0.55), (-0.95, 0.10, -0.10), 0.72); cara(H, InnerBrowUp=0.55, UpperLidClosed=0.22, MouthPullDown=0.35, NasolabialDeepener=0.4)
    cor = (0.30, 0.29, 0.265); ca = pano("capa_onze", cor, 0.3, 40, 0.35); pl = ("pele_viva", (0.54, 0.45, 0.39), 0.20); c = corpo_malha(H, pele_mat(*pl)); ab = aba_casaco(H, v, ca, 0.40, c, rodada=0.75, massa=0.30, abre=0.03); bpy.data.objects.remove(c, do_unlink=True)
    _, ro = _corpo_vestido(H, v, "male_casualsuit05", cor, (0.05, 0.052, 0.06), pl, suja=0.3, solta=0.008, liso_=0.75); _cos(ab, ro[0], 0.004, 0.05, 0.10); carne.curto(H, cabelo_mat("cab_onze", (0.34, 0.33, 0.31), 0.4), v); _capuz(H, ca, v); return g


def _capuz(H, mat, pai, abre=(0.080, 0.118), beira=None, gola=True):
    """Capuz de capa de chuva vestido: a beira franzida num elástico grosso, claro, em volta do rosto inteiro; atrás ele faz uma ponta e desce até os ombros."""
    ce, ax, ra = carne._cranio(H); f, l, u = ax.T; c = ce - f * 0.010 + u * 0.004; n, m = 96, 30; vs = []; bei = []; R3 = np.array([0.128, 0.110, 0.146])
    for i in range(m):
        t = i / (m - 1); w = t * t * (3 - 2 * t)
        for j in range(n):
            a = 2 * math.pi * j / n; k = 1 - 0.10 * max(0.0, -math.sin(a)); p0 = np.array([0.088 - 0.016 * abs(math.cos(a)), abre[0] * math.cos(a), abre[1] * math.sin(a) * k - 0.006]); fi = rad(42 + (180 - 42) * t); d = np.array([math.cos(fi), math.sin(fi) * math.cos(a), math.sin(fi) * math.sin(a)]); p1 = d * R3 * (1 + 0.10 * max(0.0, d[2]) * max(0.0, -d[0] + 0.2)); fr = 0.0030 * math.sin(24 * a) * math.exp(-t * 9) + 0.004 * math.sin(5 * a + 3 * t) * math.sin(math.pi * t); s = min(1.0, t / 0.16); p = p0 * (1 - s) + p1 * s + d * fr; vs.append(tuple(c + ax @ p))
            if i == 0: bei.append(tuple(c + ax @ (p0 + np.array([0.002, 0, 0]) + d * 0.0012 * math.sin(13 * a))))
    o = malha("capuz", vs, [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(m - 1) for j in range(n)], mat, True, pai); e = o.modifiers.new("esp", "SOLIDIFY"); e.thickness = 0.005; e.offset = 0
    tubo(bei, 0.0095 if beira is None else 0.006, beira or pano("beira_capuz", (0.50, 0.485, 0.44), 0.35, 60, 0.3), pai, "beira", ciclico=True, res=5)
    if not gola: return
    om = (H.junta("upperarm01.L") + H.junta("upperarm01.R")) / 2; q = Vector(ce); _aneis("gola_capuz", [(om.z - 0.012, 0.176, 0.140, om.x, om.y + 0.010), (om.z + 0.018, 0.150, 0.128, om.x, (om.y * 2 + q.y) / 3), (om.z + 0.050, 0.116, 0.114, om.x, (om.y + q.y) / 2), (om.z + 0.085, 0.100, 0.108, q.x, q.y + 0.012), (om.z + 0.130, 0.098, 0.106, q.x, q.y + 0.014)], mat, pai, 96, lambda a, i: 0.006 * math.sin(7 * a + 2.0 * i) + 0.003 * math.sin(17 * a))


# ── quem não é ─────────────────────────────────────────────────────
def _torce(H, graus):
    """A cabeça vira para trás em volta do pescoço, o corpo não se mexe."""
    for o, k in (("neck01", 0.20), ("neck02", 0.28), ("neck03", 0.24), ("head", 0.28)): H.gira(o, (0, 0, 1), graus * k)


def vis_cracha():
    """O homem do crachá azul. O corpo está de costas para a câmera, de frente para a porta (−Y = a porta: põe-se na cena com mais 180 graus); a cabeça, inteira, está virada para trás, sorrindo para a lente. O crachá pende nas costas, do cordão."""
    g = vazio(nome="vis_cracha"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=44, male=1.0, muscle=0.45, weight=0.45, height=0.6), 1.80); junta_pes(H, 0.19); H.gira("spine05", (0, 1, 0), 6); H.gira("spine02", (0, 1, 0), 5); H.assenta(); q = H.joint("head")
    for l, s, z in (("L", 1, 0.02), ("R", -1, -0.10)): _palma_no_vidro(H, l, np.array([0.462, s * 0.208, q[2] + z]), 7.0, -7 * s, (-0.30, 0.95, -0.55))
    [H.alongar(o, 1.22) for o in ("neck01", "neck02", "neck03")]; _torce(H, 172); tr = (-0.971, -0.081, 0.225); mira(H, tr, 7)
    cara(H, MouthPullUp=1.05, MouthPullSide=1.35, UpperLipUp=1.0, lowerLipDown=1.0, JawDrop=0.30, CheekUp=0.7, NasolabialDeepener=0.6, UpperLidOpen=1.25, OuterBrowUp=0.6)
    o, ro = _corpo_vestido(H, v, "male_elegantsuit01", None, None, ("pele_homem", (0.60, 0.52, 0.46), 0.10), para=tr, cor=0.35, suja=0.12, amassa=0.003); carne.dentes(H, v, (0.86, 0.83, 0.76)); _penteado(H, cabelo_mat("cab_cracha", (0.050, 0.040, 0.032), 0.4), v); _cracha_costas(H, v); return g


def _cracha_costas(H, v):
    """O cordão em volta da gola e o crachá azul pendurado no meio das costas."""
    a, b = H.junta("neck01"), H.junta("spine03"); V = (R_BASE @ H.skin()[MH.B_body_idx()].T).T
    def fora(x, z): q = V[(np.abs(V[:, 0] - x) < 0.03) & (np.abs(V[:, 2] - z) < 0.03) & (V[:, 1] > a.y - 0.05)]; return float(q[:, 1].max()) if len(q) else a.y
    z1 = a.z - 0.255; fi = liso("cordao_cr", (0.02, 0.045, 0.22), 0.6); y1 = fora(a.x, z1) + 0.034
    for s in (-1, 1): tubo([(a.x + s * 0.070, a.y - 0.010, a.z + 0.016), (a.x + s * 0.066, fora(a.x + s * 0.06, a.z - 0.02) + 0.026, a.z + 0.000), (a.x + s * 0.040, fora(a.x + s * 0.04, a.z - 0.11) + 0.032, a.z - 0.110), (a.x + s * 0.008, y1, z1)], 0.0042, fi, v)
    e = vazio(a.x, y1 + 0.004, z1 - 0.150, 180, "cracha", v); e.rotation_euler[0] = rad(-3); caixa(0.098, 0.005, 0.146, 0, 0, 0, liso("azul_cr", (0.030, 0.085, 0.42), 0.35, brilho=0.6), 0.004, pai=e); f = plano(0.090, 0.136, 0, -0.0034, 0.073, foto_mat("cracha_az", _tx("cracha_azul.png"), None, "UV", "FLAT", 1.0, 0.35), pai=e); f.visible_shadow = False; caixa(0.020, 0.008, 0.016, 0, 0, 0.143, liso("presilha", (0.55, 0.55, 0.54), 0.3, 0.6), 0.002, pai=e)


def vis_moca():
    """Marta. O pescoço é comprido demais e a cabeça caiu de lado, deitada no ombro; o cabelo molhado escorre reto para o chão. Um dos braços, comprido demais, dá a volta por cima e segura a cabeça pela cara."""
    g = vazio(nome="vis_moca"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=20, male=0.0, muscle=0.35, weight=0.22, height=0.5), 1.64); junta_pes(H, 0.14); [H.alongar(o, f) for o, f in (("neck01", 1.35), ("neck02", 1.45), ("neck03", 1.45))]; [H.alongar(f"{o}.{l}", 1.42) for l in LADOS for o in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02")]; H.dedos_longos(1.50); H.assenta()
    [H.gira(o, (1, 0, 0), -k) for o, k in (("neck01", 40), ("neck02", 40), ("neck03", 18), ("head", 6))]; H.rotate("head", MH._between(H.M["head"][:3, :3] @ np.array([1.0, 0, 0]), CIMA)); bracos_baixos(H, 0.10, 0.02, 0.985); cara(H, UpperLidOpen=0.9, InnerBrowUp=0.3, JawDrop=0.10, MouthPullDown=0.3)
    R = _rosto(H); ex = R["eixos"]; m = R["meio"]; lado = m + ex @ np.array([-0.050, -0.118, 0.045]); H.braco("R", lado, (-0.2, 0.75, 1.0)); _mao5(H, "R", ex @ np.array([0.10, 0.30, 0.95]), ex @ np.array([-0.05, 0.93, -0.30]), None); _abre_dedos(H, "R", 9.0)
    for d, k in ((2, 0.9), (3, 1.0), (4, 1.05), (5, 0.95)):                              # os dedos compridos fazem a curva da cara
        for seg, ang in ((1, 0.34), (2, 0.50), (3, 0.30)): b_ = f"finger{d}-{seg}.R"; H.rotate(b_, MH._rot(np.cross(H.joint(b_, "tail") - H.joint(b_), H._palm("R")), ang * k))
    _corpo_vestido(H, v, "female_elegantsuit01", (0.055, 0.056, 0.062), (0.035, 0.035, 0.040), ("pele_moca_m", (0.66, 0.62, 0.59), 0.35), suja=0.4, liso_=0.94); omb = [tuple(H.junta("upperarm01." + l)) for l in LADOS]; cabelo(H, cabelo_mat("cab_marta", (0.030, 0.024, 0.020), 0.3), 1300, (0.45, 0.72), 0.0040, 26, True, 7, v, [(omb[0], 0.075), (omb[1], 0.075)], queda=0.95, volume_=0.006, frente=0.10); return g


def vis_celia():
    """Parece a Célia: vestido estampado, cabelo até o ombro, brincos, colar, acenando. v0 não tem rosto, só pele lisa; v1 tem só a boca, redonda e aberta demais."""
    g = vazio(nome="vis_celia"); H = Corpo(dict(age=39, male=0.0, muscle=0.4, weight=0.45, height=0.5), 1.65); junta_pes(H, 0.16); T = H.joint("upperarm01.R"); S = H.joint("upperarm01.L"); H.braco("L", S + np.array([0.04, 0.12, -0.96 * _braco_len(H, "L")]), (-1.0, 0.25, 0)); H.dedos("L", 0.35); H.braco("R", T + np.array([0.20, -0.17, 0.235]), (-0.25, 0.85, -1.0)); _mao5(H, "R", (0.10, -0.10, 1.0), (0.98, 0.10, -0.05), 0.04); _abre_dedos(H, "R", 8.0, 0.05); H.assenta()
    pl = pele_mat("pele_celia_v", (0.60, 0.48, 0.40), 0.08); c = corpo_malha(H, pl); ve = _camisola(H, 0.42, 0.62, 0.85, 22, c, massa=0.22, pregas=0.020); _gola(ve, H, 0.086, 0.088); veste(ve, foto_mat("vestido_cel", _tx("r7_guarita_estampa.png"), (0.46, 0.46), "Object", "BOX", 1.0, 0.85), 0.004, 1, g); bpy.data.objects.remove(c, do_unlink=True); mira(H, CIMA, 7)
    for i in range(2):
        v = vazio(nome=f"v{i}", pai=g); o = corpo_malha(H, pl, v); _sem_feicoes(H, o)
        if i: _so_boca(H, o); esconde(v)
        omb = [tuple(H.junta("upperarm01." + l)) for l in LADOS]; cabelo(H, cabelo_mat("cab_celia", (0.055, 0.036, 0.026), 0.4), 1500, (0.26, 0.40), 0.0040, 22, False, 5, v, [(omb[0], 0.070), (omb[1], 0.070)], queda=0.80, volume_=0.016)
        _brincos(H, v)
        if i: esconde(v)
    return g


def _brincos(H, v):
    """Brincos compridos de metal e um colar de contas."""
    la = liso("brinco_c", (0.62, 0.55, 0.36), 0.25, 0.7); ce, ax, ra = carne._cranio(H); V = (R_BASE @ H.skin().T).T; c = _cats(); P = V[[i for i in c if c[i] == "head"]]
    for s in (-1, 1):
        q = (P - ce) @ ax; w = P[(np.abs(q[:, 2] + 0.032) < 0.012) & (q[:, 1] * s > 0) & (np.abs(q[:, 0] + 0.005) < 0.02)]; p = w[np.argmax(((w - ce) @ ax)[:, 1] * s)] if len(w) else ce + ax @ np.array([0, s * ra[1], -0.032])
        for k, r in ((0.006, 0.0045), (0.018, 0.0060), (0.034, 0.0095)): bola(r, p[0] + s * 0.004, p[1], p[2] - k, la, sz=1.5 if k > 0.03 else 1, pai=v, seg=10)
    n = H.junta("neck01"); [bola(0.0062, n.x + 0.066 * math.sin(a), n.y - 0.012 - 0.074 * math.cos(a), n.z + 0.020 - 0.052 * math.cos(a) ** 3 if math.cos(a) > 0 else n.z + 0.020, liso("conta_c", (0.60, 0.57, 0.50), 0.4), pai=v, seg=10) for a in [rad(k) for k in range(-100, 101, 9)]]


def _so_boca(H, o, raio=(0.034, 0.052), fundo=0.075):
    """No rosto liso abre-se uma boca redonda: a pele afunda para dentro, escura, com a beira grossa."""
    n = len(o.data.vertices); P = pontos(o); m = P[n - 1].copy(); M_ = H.M["head"][:3, :3]; M_ = M_ / np.linalg.norm(M_[:, 0]); ax = np.stack([R_BASE @ (M_ @ np.array(e, float)) for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], 1); m = m - ax[:, 2] * 0.030; q = (P - m) @ ax; r = np.sqrt((q[:, 1] / raio[0]) ** 2 + (q[:, 2] / raio[1]) ** 2); perto = q[:, 0] > -0.06; k = np.clip(1 - r, 0, 1) * perto; dentro = np.clip((1.0 - r) / 0.22, 0, 1) * perto; labio = np.exp(-((r - 1.10) / 0.16) ** 2) * perto; P = P - np.outer(dentro * fundo * (0.55 + 0.45 * k), ax[:, 0]) + np.outer(labio * 0.0055, ax[:, 0]); poe_pontos(o, P); at = o.data.attributes["fundo"]; F = np.zeros(n, np.float32); at.data.foreach_get("value", F); at.data.foreach_set("value", np.maximum(F, (dentro ** 0.7).astype(np.float32)))


# ── as aparições da CAM 0 ──────────────────────────────────────────
UNI = dict(cima=(0.060, 0.062, 0.068), baixo=(0.050, 0.052, 0.060))
_sm = lambda t: (lambda q: q * q * (3 - 2 * q))(max(0.0, min(1.0, t)))


def _w(p, o): return np.array(p, float) - np.array(o, float)                        # figura posta em o com rz = 90 (olha para a câmera): os eixos do corpo são os do mundo
def _c(p, o): return np.array([o[0] - p[0], o[1] - p[1], p[2] - o[2]], float)         # figura posta em o com rz = 270 (olha para a guarita)
def _un(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


def _quadros(g, H, n, poe, pele, peca=None, cab=None, olho=None):
    """n quadros do mesmo corpo, em que só a cabeça muda: poe(h, t) vira o rosto e abre a boca; cab(h, v) põe cabelo, boné, capuz. A roupa fica em g, uma vez só."""
    for i in range(n):
        h = copy.deepcopy(H); poe(h, i / max(1, n - 1)); v = vazio(nome=f"v{i}", pai=g); corpo_malha(h, pele, v, sem=T_.por_baixo(peca) if peca else None); (olho or _olhos_ocos)(h, v)
        if cab: cab(h, v)
        if i: esconde(v)


def _mascara(H, pai):
    """A máscara de pano dos Lavadores, de boca costurada, na pose da cabeça."""
    ce, ax, ra = carne._cranio(H); f, l, u = ax.T; c = ce + f * 0.012 - u * 0.004; ms = camisola_mat("mascara_lav", (0.50, 0.485, 0.44), 0.45); ln = liso("linha_m", (0.018, 0.016, 0.015), 0.7)

    def rosto(p, w, sai=0.0):
        a = (p - 0.5) * 2.5; b = (w - 0.5) * 2.45; x = math.sin(a) * math.cos(b) * 0.090; z = math.sin(b) * 0.142; y = math.cos(a) * math.cos(b) * 0.108; nz = 0.017 * math.exp(-((x / 0.017) ** 2 + ((z + 0.012) / 0.035) ** 2)); ob = 0.013 * sum(math.exp(-(((x - s * 0.034) / 0.02) ** 2 + ((z - 0.026) / 0.017) ** 2)) for s in (-1, 1)); return tuple(c + l * x + u * z + f * (y + nz - ob + sai))
    grade("mascara", 40, 44, rosto, ms, pai, 0.003); vb = 0.5 + math.asin(-0.066 / 0.142) / 2.45; ub = lambda x: 0.5 + math.asin(max(-1, min(1, x / (0.090 * math.cos((vb - 0.5) * 2.45))))) / 2.5; tubo([rosto(ub(-0.043 + 0.086 * k / 12), vb + 0.006 * math.sin(k * 1.1), 0.003) for k in range(13)], 0.0042, ln, pai)
    for k in range(9): x = -0.040 + 0.010 * k; tubo([rosto(ub(x - 0.002), vb + 0.050, 0.003), rosto(ub(x), vb, 0.006), rosto(ub(x + 0.002), vb - 0.050, 0.003)], 0.0030, ln, pai, res=3)


O_MAC = (-5.02, 7.18, 0.12)


def macaneta_mao(n=8):
    """Um braço comprido que sobe de baixo do quadro, à esquerda da porta, e gira a maçaneta: v0 a mão só pousada, v7 a alavanca toda para baixo. Põe-se em O_MAC, rz = 270."""
    g = vazio(nome="macaneta_mao"); pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6); ye = yw = None
    for i in range(n):
        a = rad(44 * _sm(i / (n - 1))); H = _magro(1.80, 1.85, 1.95, 1.45)
        if ye is None: c = _cats(); q = np.abs(H.V0[[k for k in c if c[k] == "larm"]][:, 1]); ye, yw = q.min(), q.max()
        S = H.joint("upperarm01.R"); _leva(H, *(_c((-4.95, 7.27, 0.46), O_MAC) - S)); y, z = 7.865 - 0.066 * math.cos(a), 1.100 - 0.066 * math.sin(a); p = _c((-5.442, y, z), O_MAC); ei = np.array([0, 1.0, 0]) * math.cos(a) + np.array([0, 0, -1.0]) * math.sin(a); cima = np.cross(np.array([1.0, 0, 0]), ei); cima = cima * (1 if cima[2] > 0 else -1)
        _segura(H, "R", H.pos(p + cima * 0.006), np.array([0.93, 0, 0]) + cima * 0.34, np.array([0.30, 0, 0]) - cima * 0.95, 0.86, (-0.55, 0.45, 1.0)); v = vazio(nome=f"v{i}", pai=g); _so_braco(H, pl, v, ("R",)); roupa(H, "manga", ("uarm", "larm"), pano("manga_m", (0.055, 0.055, 0.060), 0.5, 90, 0.45), 0.016, 0.012, 0.05, v, lambda k: H.V0[k][1] < 0 and abs(H.V0[k][1]) < ye + 0.52 * (yw - ye))
        if i: esconde(v)
    return g


def atras_porta():
    """Alguém alto demais dentro da guarita, colado na fresta da porta: terno velho, o rosto branco inclinado para a rua, a boca um pouco aberta."""
    g = vazio(nome="atras_porta"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=74, male=0.8, muscle=0.05, weight=0.0, height=0.8), 1.84); junta_pes(H, 0.16); H.gira("spine05", (0, 1, 0), 5); H.gira("spine02", (0, 1, 0), 9); bracos_baixos(H, 0.06, 0.02, 0.985); H.assenta(); mira(H, (0.982, 0.048, 0.181), 17); _grito(H, 11, 1.12); arregala(H, 1.2)
    corpo_malha(H, pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6), v, sem=T_.por_baixo("male_elegantsuit01")); _olhos_ocos(H, v); T_.traje(H, "male_elegantsuit01", v, cor=0.3, suja=0.5, amassa=0.003); sapatos(H, v); cabelo_curto(H, (0.24, 0.235, 0.22), v, 0.010, 0.60); return g


O_TRES = (-5.10, 8.70, 0.12)


def tres_vidro(n=7):
    """Três vigias de antes, de costas, as mãos e a testa na janela da guarita: o Doze à esquerda, Albertina no meio, Olavo à direita. v0 os três olham para dentro; até v6 a cabeça de Olavo vai virando para trás, por cima do ombro, até a câmera. Põe-se em O_TRES, rz = 270."""
    g = vazio(nome="tres_vidro")

    def encosta(H, y, zs, abre=0.17, lean=(9, 8), cab=(-2, -5)):
        junta_pes(H, 0.19); H.gira("spine05", (0, 1, 0), lean[0]); H.gira("spine02", (0, 1, 0), lean[1]); H.gira("neck01", (0, 1, 0), cab[0]); H.gira("head", (0, 1, 0), cab[1]); H.assenta(); q = H.joint("head"); fr = float(H.skin()[MH.B_body_idx()][:, 0].max()); _leva(H, 0.325 - fr, _c((0, y, 0), O_TRES)[1] - q[1], 0); q = H.joint("head")
        for l, s, z in (("L", 1, zs[0]), ("R", -1, zs[1])): _palma_no_vidro(H, l, np.array([0.350, q[1] + s * abre, z]), 7.0, -5 * s, (-0.45, 0.45, -1.0))
        return H
    D = encosta(Corpo(HOMEM, 1.79), 7.86, (1.36, 1.24), 0.15); D.gira("neck01", (0, 0, 1), -12); vd = vazio(nome="doze", pai=g); _uniforme(D, vd, numero=False); _peito(D, vd, "spine02", "costas_n", True)
    A = encosta(Corpo(dict(age=79, male=0.0, muscle=0.15, weight=0.25, height=0.45), 1.56), 8.755, (1.13, 1.25), 0.145, (8, 10), (0, -10)); va = vazio(nome="albertina", pai=g); pl = pele_mat("pele_defunto", (0.60, 0.57, 0.54), 0.55, 0.45); c = corpo_malha(A, pl); cam = _camisola(A, 0.17, 0.70, 0.95, 26, c, massa=0.2); veste(cam, camisola_mat("camisola_alb", (0.60, 0.575, 0.52), 0.45), 0.003, 1, va); bpy.data.objects.remove(c, do_unlink=True); corpo_malha(A, pl, va)
    omb = [tuple(A.junta("upperarm01." + l)) for l in LADOS]; k = tuple(A.junta("spine02") + Vector((0, -0.02, 0.02))); cabelo(A, _finos_brancos(), 1300, (0.52, 0.70), 0.0042, 28, False, 7, va, [(omb[0], 0.088), (omb[1], 0.088), (k, 0.150)], queda=0.9, volume_=0.012)
    B = encosta(olavo_corpo(1.74), 9.29, (1.32, 1.44), 0.145); para = _un(_c((0.65, 8.12, 2.90), (-5.36, 9.27, 1.70)))
    for i in range(n):
        h = copy.deepcopy(B); t = _sm(i / (n - 1)); v = vazio(nome=f"v{i}", pai=g)
        if t: h.gira("spine02", (0, 0, 1), 14 * t); [h.gira(o, (0, 0, 1), 142 * t * k_) for o, k_ in (("neck01", 0.20), ("neck02", 0.28), ("neck03", 0.22), ("head", 0.30))]; mira(h, para, 10 * t, _sm((i / (n - 1) - 0.55) / 0.45))
        veste_olavo(h, g, v, boca=int(16 * _sm((i / (n - 1) - 0.6) / 0.4)), abre=0.6 + 0.7 * t)
        if i: esconde(v)
    return g


def estatua():
    """Uma santa de cemitério, de pedra manchada, de véu e vestido até o chão. v0 no pedestal, as mãos tapando o rosto; v1 no pedestal, as mãos já embaixo do queixo, o rosto à mostra; v2 sem pedestal, a boca aberta e uma das mãos estendida."""
    g = vazio(nome="estatua"); pe = pano("pedra_est", (0.40, 0.395, 0.37), 1.0, 22, 0.85)
    for i in range(3):
        H = Corpo(dict(age=30, male=0.0, muscle=0.35, weight=0.42, height=0.5), 1.66); junta_pes(H, 0.15); H.gira("spine02", (0, 1, 0), 6); H.assenta(); v = vazio(nome=f"v{i}", pai=g); r = H.joint("root")
        if i == 0: H.gira("neck01", (0, 1, 0), 12); H.gira("head", (0, 1, 0), 8); _nos_olhos(H, 1.0, 4, (0.35, 0.55, -1.0))
        elif i == 1:
            H.gira("neck01", (0, 1, 0), 6); q = H.joint("head")
            for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([q[0] + 0.115, s * 0.055, q[2] - 0.155]), (0.0, 0.7, -1.0)); _mao5(H, l, (0.10, -s * 0.25, 1.0), (-0.9, -s * 0.4, 0), 0.25)
        else:
            H.gira("spine05", (0, 1, 0), 7); H.gira("neck01", (0, 1, 0), 12); H.braco("R", np.array([0.485, -0.085, 1.185]), (-0.4, 0.6, -0.8)); _mao5(H, "R", (0.90, 0.12, -0.28), (0.15, 0, -1.0), 0.10); _abre_dedos(H, "R", 7.0, 0.12); H.braco("L", np.array([r[0] + 0.16, 0.10, r[2] + 0.13]), (-0.6, 0.9, -0.5)); _mao5(H, "L", (0.3, -0.9, 0.1), (-0.9, -0.2, -0.3), 0.4); _grito(H, 30, 1.35)
        c = corpo_malha(H, pe); ve = _camisola(H, 0.015, 0.95, 1.10, 24, c, massa=0.30, pregas=0.040); veste(ve, pe, 0.006, 1, v); bpy.data.objects.remove(c, do_unlink=True); corpo_malha(H, pe, v); [bola(r_ * 1.0, *p, pe, pai=v, seg=18) for p, r_ in ((tuple(H.pos(H.M["head"][:3, :3] @ e + H.M["head"][:3, 3])), r_) for e, r_ in carne._olhos0(H))]; _veu(H, pe, v, 0.86, 50)
        for o in filhos(v):
            if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(pe)
        if i < 2:
            for o in filhos(v):
                if o.type != "EMPTY": o.location.z += 0.34
            pd = textura("pedestal_e", "plastered_wall_04", 0.9, (0.42, 0.41, 0.385), rel=1.0, sujeira=0.8, mundo=False); [caixa(a, a, h, 0, 0, z, pd, 0.012, pai=v) for a, h, z in ((0.56, 0.09, 0.0), (0.47, 0.19, 0.09), (0.53, 0.06, 0.28))]
        else:                                                                          # os pés de pedra andaram: marca de barro na barra
            pass
        if i: esconde(v)
    return g


def _guarda_aberto(p, eixo, pai, raio=0.54, alto=0.165):
    """Guarda-chuva preto aberto. p = o alto da copa; eixo = para onde aponta a ponteira."""
    e = _eixo(pai, tuple(p), tuple(eixo), (1, 0.2, 0), "copa"); pr = pano("pano_gc", (0.020, 0.020, 0.023), 0.4, 200, 0.2); fe = M("ferro"); n = 8

    def copa(u, v):
        a = 2 * math.pi * u; k = (u * n) % 1.0; fu = 1 - 0.075 * v ** 1.5 * math.sin(math.pi * k); R = raio * v * fu; z = -alto * v ** 2.1 - 0.022 * v * math.sin(math.pi * k) ** 0.8; return (R * math.cos(a), R * math.sin(a), z)
    grade("copa_gc", 96, 16, copa, pr, e, 0.0022)
    for k in range(n): a = 2 * math.pi * k / n; tubo([(raio * v * math.cos(a), raio * v * math.sin(a), -alto * v ** 2.1 - 0.006) for v in (0.02, 0.25, 0.5, 0.75, 1.0)], 0.0022, fe, e, res=4); bola(0.005, raio * 1.005 * math.cos(a), raio * 1.005 * math.sin(a), -alto - 0.004, fe, pai=e, seg=8)
    torno([(0.004, 0.075), (0.007, 0.0), (0.024, -0.006), (0.024, -0.014)], 0, 0, 0, fe, 14, e); torno([(0.0065, -0.86), (0.0065, 0.0)], 0, 0, 0, fe, 12, e); tubo([(0, 0, -0.80), (0, 0, -0.90), (0.012, 0, -0.945), (0.045, 0, -0.955), (0.066, 0, -0.925), (0.066, 0, -0.900)], 0.0115, liso("cabo_gc", (0.26, 0.15, 0.08), 0.4, brilho=0.5), e); return e


def sob_chuva():
    """Alguém parado na janela, de costas para a rua, debaixo do guarda-chuva aberto: casaco comprido escuro, e a copa tapa a cabeça de quem olha do alto. Origem nos pés; a frente (−Y) é para a guarita."""
    g = vazio(nome="sob_chuva"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=50, male=1.0, muscle=0.4, weight=0.35, height=0.7), 1.76); junta_pes(H, 0.15); bracos_baixos(H, 0.09, 0.02, 0.985); H.gira("spine02", (0, 1, 0), 4); H.assenta(); q = H.joint("head"); m = np.array([q[0] + 0.165, -0.105, q[2] - 0.215]); _segura(H, "R", H.pos(m), (0.35, 0.92, 0.15), (-0.75, 0.10, 0.0), 0.95, (-0.2, 0.8, -1.0)); p, ex = _punho(H, "R")
    cor = (0.085, 0.082, 0.078); ca = pano("capote_e", cor, 0.35, 70, 0.3); pl = pele_mat("pele_defunto", (0.60, 0.57, 0.54), 0.55, 0.45); c = corpo_malha(H, pl); ab = aba_casaco(H, v, ca, 0.36, c, rodada=0.45, massa=0.34, abre=0.02); bpy.data.objects.remove(c, do_unlink=True); corpo_malha(H, pl, v, sem=T_.por_baixo("male_casualsuit05")); ro = T_.traje(H, "male_casualsuit05", v, cima=cor, baixo=(0.04, 0.04, 0.045), suja=0.3, solta=0.010, liso_=0.7); _cos(ab, ro[0], 0.004, 0.05, 0.10); sapatos(H, v); carne.curto(H, cabelo_mat("cab_sob", (0.05, 0.045, 0.04), 0.3), v)
    d = Vector((0.10, 0.300, 0.95)).normalized(); _guarda_aberto(Vector(p) + d * 0.645, d, v); return g


O_ABR = (-7.02, 8.36, 0.0)


def abraco(n=8):
    """Dois braços brancos e compridos que vêm da frente, por baixo das telas, dão a volta em você e se fecham nas costas da cadeira. v0 só os dedos aparecem dos lados; v7 as duas mãos cruzadas, espalmadas. Põe-se em O_ABR, rz = 90."""
    g = vazio(nome="abraco"); pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6)
    for i in range(n):
        t = i / (n - 1); s0 = _sm(t); H = _magro(1.80, 1.80, 2.05, 1.60); S = (H.joint("upperarm01.L") + H.joint("upperarm01.R")) / 2; _leva(H, *(_w((-6.96, 8.36, 0.98), O_ABR) - S))
        for l, s, z in (("L", 1, 0.90), ("R", -1, 1.045)):
            y = 8.36 + s * (0.335 - 0.250 * s0); x = -6.150 - 0.045 * (1 - s0); H.braco(l, _w((x, y, z + 0.04 * (1 - s0)), O_ABR), (0.0, 1.0, 0.10)); _mao5(H, l, (-0.10 - 0.18 * (1 - s0), -s * 0.97, -0.12 * s if l == "L" else 0.10), (-1.0, 0.08 * s, 0.0), None); _abre_dedos(H, l, 9.0, 0.10 + 0.10 * (1 - s0))
        v = vazio(nome=f"v{i}", pai=g); _so_braco(H, pl, v, ("L", "R"))
        if i: esconde(v)
    return g


O_MESA = (-7.36, 8.97, 0.86)


def mesa_terno(n=8):
    """Um homem de terno agachado em cima da mesa, como um bicho, as mãos na beira entre os pés, o pescoço esticado para você. v0 olha para a sua cara; até v7 a cabeça vira para a câmera, sorrindo. Põe-se em O_MESA, rz = 90."""
    g = vazio(nome="mesa_terno"); H = Corpo(dict(age=58, male=1.0, muscle=0.15, weight=0.08, height=0.7), 1.80); [H.alongar(f"{o}.{l}", 1.14) for l in LADOS for o in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02")]; H.dedos_longos(1.25); [H.alongar(o, 1.22) for o in ("neck01", "neck02")]; senta(H, 112, 138, 11); H.gira("root", (0, 1, 0), 8); [H.gira("foot." + l, (0, 1, 0), -8) for l in LADOS]; H.gira("spine05", (0, 1, 0), 16); H.gira("spine03", (0, 1, 0), 12); H.gira("spine02", (0, 1, 0), 12); H.assenta(); c = _cats(); V = H.skin(); pe = V[[k for k in c if c[k] == "foot"]]; _leva(H, 0.295 - float(pe[:, 0].max()), 0, 0)
    for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([0.285, s * 0.085, 0.045]), (0.2, 1.0, -0.1)); _mao5(H, l, (0.93, s * 0.10, -0.30), (0, 0, -1.0), 0.10)
    T_.traje(H, "male_elegantsuit01", g, cor=0.35, suja=0.2, amassa=0.004); sapatos(H, g); r = H.joint("head"); voce = _un(_w((-6.60, 8.40, 1.30), O_MESA) - r); cam = _un(_w((0.65, 8.12, 2.90), O_MESA) - r)

    def poe(h, t): s = _sm(t / 0.72); d = _un(voce * (1 - s) + cam * s); mira(h, d, 20 * _sm((t - 0.45) / 0.55)); k = _sm((t - 0.40) / 0.60); cara(h, MouthPullUp=1.05 * k, MouthPullSide=1.35 * k, UpperLipUp=1.0 * k, lowerLipDown=1.0 * k, JawDrop=0.10 + 0.45 * k, CheekUp=0.6 * k, UpperLidOpen=0.8 + 0.4 * k); H_ = h
    _quadros(g, H, n, poe, pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6), "male_elegantsuit01", lambda h, v: _penteado(h, cabelo_mat("cab_mesa", (0.045, 0.040, 0.036), 0.4), v)); return g


def _venda(H, pai):
    """Uma faixa larga de pano branco amarrada nos olhos, pregueada, com o nó do lado esquerdo e as duas pontas caindo; na pose da cabeça."""
    ce, ax, ra = carne._cranio(H); f, l, u = ax.T; c = ce + f * 0.013 - u * 0.004; mt = camisola_mat("venda_b", (0.80, 0.78, 0.72), 0.18)

    def p_(a, z, sai=0.0): x = 0.099 * math.sin(a); y = 0.121 * math.cos(a) * math.cos(math.asin(max(-1, min(1, z / 0.142)))); nz = 0.013 * math.exp(-((x / 0.019) ** 2 + ((z + 0.012) / 0.035) ** 2)) if math.cos(a) > 0 else 0.0; return tuple(c + l * x + u * z + f * (y + nz + sai))
    grade("venda", 80, 16, lambda p, w: p_((p - 0.5) * 4.6, 0.025 + (w - 0.5) * (0.080 - 0.026 * abs(2 * p - 1) ** 1.5) + 0.0020 * math.sin(p * 19), 0.0024 * math.sin(w * 20 + 1.6 * math.sin(p * 9)) * (0.4 + abs(2 * p - 1))), mt, pai, 0.003)
    k = np.array(p_(1.30, 0.024, 0.006)); q = Vector(k + l * 0.006); bola(0.0135, q.x, q.y, q.z, mt, sz=1.25, pai=pai, seg=14, nome="venda_no")
    for a, b, d in ((0.012, 0.030, 0.150), (0.026, 0.006, 0.115)): grade("venda_ponta", 4, 14, lambda v, w, a=a, b=b, d=d: tuple(np.array(q) + l * (a * w ** 0.7 + 0.006 * math.sin(6 * w)) + f * (b * w + (v - 0.5) * (0.016 + 0.016 * w)) + np.array([0, 0, -d * w])), mt, pai, 0.0025)


def _indicador(H, l, d):
    """Só o indicador esticado, reto na direção d: os outros três fechados na palma, o polegar dobrado por cima deles."""
    n = H._palm(l)
    for seg in (1, 2, 3): bn = f"finger2-{seg}.{l}"; H.rotate(bn, MH._between(H.joint(bn, "tail") - H.joint(bn), _un(d)))
    for f in (3, 4, 5):
        e = None
        for seg, ang in ((1, 1.25), (2, 1.60), (3, 0.95)): bn = f"finger{f}-{seg}.{l}"; e = _un(np.cross(H.joint(bn, "tail") - H.joint(bn), n)) if e is None else e; H.rotate(bn, MH._rot(e, ang))
    for seg, ang in ((2, 0.50), (3, 0.70)): bn = f"finger1-{seg}.{l}"; H.rotate(bn, MH._rot(_un(np.cross(H.joint(bn, "tail") - H.joint(bn), n)), ang))


def sentado12(n=8):
    """O Doze sentado no chão, as costas na porta, os joelhos para cima. v0 a cabeça caída no peito; até v7 ele levanta o rosto para a câmera, os olhos vendados com um pano branco. Origem na porta, no chão; a frente (−Y) é para a rua."""
    g = vazio(nome="sentado12"); H = Corpo(HOMEM, 1.76); _no_chao(H, 124, 9, 10); H.gira("root", (0, 1, 0), -8); H.gira("spine05", (0, 1, 0), 5); H.gira("spine02", (0, 1, 0), 8); H.assenta(); r = H.joint("root"); k = H.joint("lowerleg01.L")
    H.braco("L", np.array([k[0] - 0.05, k[1] + 0.02, k[2] + 0.085]), (-0.6, 0.9, -0.3)); _mao5(H, "L", (0.80, -0.15, -0.62), (-0.2, 0.0, -1.0), 0.32); H.braco("R", np.array([r[0] + 0.14, r[1] - 0.33, 0.075]), (-0.7, 0.6, 0.2)); _mao5(H, "R", (0.80, -0.20, -0.20), (0.0, 0.25, 1.0), 0.35); V = H.skin()[MH.B_body_idx()]; q = V[(V[:, 2] > 0.25) & (V[:, 2] < 0.62)]; _leva(H, -float(q[:, 0].min()) + 0.025, 0)
    T_.traje(H, "male_casualsuit05", g, suja=0.4, cima=(0.085, 0.088, 0.096), baixo=(0.060, 0.062, 0.070)); sapatos(H, g); _peito(H, g); cam = np.array((0.949, 0.075, 0.306)); ch = np.array((0.70, 0.0, -0.71)); cb = cabelo_mat("cabelo_vigia", (0.040, 0.032, 0.026), 0.4)

    def poe(h, t): s = _sm(t / 0.62); mira(h, _un(ch * (1 - s) + cam * s), 13 * _sm((t - 0.5) / 0.5)); b = _sm((t - 0.40) / 0.60); _grito(h, 1 + 11 * b, 1.0 + 0.10 * b)
    _quadros(g, H, n, poe, pele_mat("pele_doze", (0.62, 0.58, 0.54), 0.5), "male_casualsuit05", lambda h, v: (carne.curto(h, cb, v), _venda(h, v)), lambda h, v: None); return g


PELE_VOCE = ("pele_voce", (0.58, 0.50, 0.45), 0.3)


def vigia_vira(n=8):
    """Você na cadeira, virado de frente para a câmera, as mãos nas coxas. v0 de boca fechada; até v7 a cabeça tomba e a boca abre além do que dá. Origem = a da cadeira."""
    g = vazio(nome="vigia_vira"); H = Corpo(HOMEM, 1.76); senta(H, 84, 84, 10); H.gira("spine05", (0, 1, 0), 2); H.gira("spine02", (0, 1, 0), 5); assento(H, 0.48)
    for l, s in (("L", 1), ("R", -1)): q = H.joint("lowerleg01." + l); r = H.joint("root"); H.braco(l, r + (q - r) * 0.62 * np.array([1, 0, 1]) + np.array([0, q[1] - r[1], 0.128]), (-0.6, s * 0.8, -0.35)); _mao5(H, l, (0.97, -s * 0.12, -0.10), (0.0, 0.0, -1.0), 0.20)
    T_.traje(H, "male_casualsuit05", g, suja=0.25, **UNI); sapatos(H, g)

    def poe(h, t): mira(h, CIMA, 19 * _sm((t - 0.1) / 0.9)); b = _sm((t - 0.08) / 0.92); _grito(h, 1 + 45 * b, 1.0 + 0.80 * b); arregala(h, 0.6 + 0.9 * t)
    _quadros(g, H, n, poe, pele_mat(*PELE_VOCE), "male_casualsuit05", lambda h, v: cabelo_curto(h, (0.03, 0.025, 0.02), v)); return g


def voce_porta():
    """Você, em pé na frente da porta, os braços caídos, olhando para a câmera. v0 sem expressão; v1 a cabeça tombada, sorrindo."""
    g = vazio(nome="voce_porta"); H = Corpo(HOMEM, 1.76); H.gira("spine02", (0, 1, 0), 3); _de_pe(H, 0.17, 0.08, 0.03); T_.traje(H, "male_casualsuit05", g, suja=0.25, **UNI); sapatos(H, g)

    def poe(h, t):
        mira(h, CIMA, 26 * t)
        if t: cara(h, MouthPullUp=1.05, MouthPullSide=1.30, UpperLipUp=0.9, lowerLipDown=0.9, JawDrop=0.30, CheekUp=0.5, UpperLidOpen=1.2)
        else: cara(h, UpperLidOpen=0.8)
    _quadros(g, H, 2, poe, pele_mat(*PELE_VOCE), "male_casualsuit05", lambda h, v: cabelo_curto(h, (0.03, 0.025, 0.02), v)); return g


O_TEL = (-5.06, 8.37, 0.0)


def bracos_telhado():
    """Dois braços sem fim que descem da beira do telhado, os cotovelos abertos e as mãos espalmadas no vidro, uma de cada lado da sua cabeça; no meio, o cabelo de quem está lá em cima. v1 e v2 os dedos batendo. Põe-se em O_TEL, rz = 90."""
    g = vazio(nome="bracos_telhado"); pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6)
    for i in range(3):
        H = Corpo(dict(age=72, male=0.9, muscle=0.35, weight=0.20, height=0.8), 1.92); [H.alongar(f"{o}.{l}", f) for l in LADOS for o, f in (("upperarm01", 2.05), ("upperarm02", 2.05), ("lowerarm01", 2.15), ("lowerarm02", 2.15))]; H.dedos_longos(1.95); S = (H.joint("upperarm01.L") + H.joint("upperarm01.R")) / 2; _leva(H, *(_w((-4.98, 8.315, 2.78), O_TEL) - S))
        for l, s, z in (("L", 1, 1.800), ("R", -1, 1.845)):
            H.braco(l, _w((-5.350, 8.300 + s * 0.215, z), O_TEL), (0.55, s * 1.0, 0.25)); _mao5(H, l, (-0.22, -s * 0.20, -0.95), (-0.95, 0, 0.22), None); _abre_dedos(H, l, 13.0, 0.05); ab = (("finger2", "finger4"), ("finger3", "finger5"))[i - 1] if i else ()
            for f in ab: bn = f + "-1." + l; H.rotate(bn, MH._rot(np.cross(H.joint(bn, "tail") - H.joint(bn), H._palm(l)), -0.42)); bn = f + "-2." + l; H.rotate(bn, MH._rot(np.cross(H.joint(bn, "tail") - H.joint(bn), H._palm(l)), 0.75))
        v = vazio(nome=f"v{i}", pai=g); _so_braco(H, pl, v, ("L", "R"))
        if i: esconde(v)
    rng = np.random.default_rng(3); n, m = 900, 24; y0 = rng.normal(0, 0.048, n); L_ = rng.uniform(0.62, 1.00, n); t = np.linspace(0, 1, m); fa, fb = rng.uniform(0, 6.3, (2, n)); P = np.stack([0.02 + rng.normal(0, 0.026, n)[:, None] + 0.014 * np.sin(5 * t[None] + fa[:, None]), -0.055 + y0[:, None] * (1 + 0.35 * t[None]) + 0.014 * np.sin(4 * t[None] + fb[:, None]) * t[None], 3.04 - L_[:, None] * t[None] * np.ones((n, 1))], 2)
    P = (R_BASE @ P.reshape(-1, 3).T).T.reshape(n, m, 3); carne.fitas(carne.feixe(P, rng, 7, 0.0085, 0.30, 0.0024), 0.00036, cabelo_mat("cabelo_breu", (0.020, 0.019, 0.018)), rng, None, "cabelo", g); return g


O_VAN = (-5.33, 10.02, 0.0)


def sobe_van(n=8):
    """Um Lavador que sobe por trás da van: v0 só as luvas na beira do teto; até v7 aparecem o capuz, a máscara de boca costurada e o peito. Põe-se em O_VAN, rz = 90."""
    g = vazio(nome="sobe_van"); lo = camisola_mat("lona_lavador", (0.225, 0.225, 0.215), 0.85); lu = pano("luva_clara", (0.56, 0.54, 0.48), 0.4, 120, 0.3); cam = _un(np.array((0.65, 8.12, 2.90)) - np.array((-5.25, 10.02, 2.15)))
    for i in range(n):
        t = _sm(i / (n - 1)); H = Corpo(dict(age=45, male=1.0, muscle=0.45, weight=0.40, height=0.6), 1.82); [H.alongar(f"{o}.{l}", 1.18) for l in LADOS for o in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02")]; H.gira("spine05", (0, 1, 0), 12); H.gira("spine02", (0, 1, 0), 10); q = H.joint("head"); _leva(H, *(_w((-5.27 + 0.05 * t, 10.02, 1.66 + 0.385 * t), O_VAN) - q)); mira(H, cam, 15 * t)
        for l, s in (("L", 1), ("R", -1)): H.braco(l, _w((-4.985, 10.02 + s * 0.285, 1.985), O_VAN), (-0.7, 0.8, 0.5)); _mao5(H, l, (0.95, -s * 0.12, -0.22), (0, 0, -1.0), 0.16)
        v = vazio(nome=f"v{i}", pai=g); roupa(H, "capa_l", ("torso", "uarm", "larm"), lo, 0.040, 0.016, 0.09, v); roupa(H, "luva", ("hand",), lu, 0.006, 0, 0.1, v, None, 1); _capuz(H, lo, v, (0.086, 0.126), lo); _mascara(H, v)
        if i: esconde(v)
    return g


O_CAB = (-5.98, 7.65, 0.12)


def cabelo_postigo(n=8):
    """Alguém de cabelo comprido demais que vai saindo pelo postigo da porta: v0 só os dedos na beira; até v7 a cabeça está toda do lado de fora, virada para o chão, e o cabelo desce até embaixo do quadro. Põe-se em O_CAB, rz = 90."""
    g = vazio(nome="cabelo_postigo"); pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6); mt = cabelo_mat("cabelo_poco", (0.052, 0.048, 0.044), 0.45); tr = camisola_mat("trapo_c", (0.50, 0.475, 0.42), 0.6); c = _cats(); fora = {k for k in c if c[k] in ("uleg", "lleg", "foot", "hips", "torso", "uarm")}; ore = None
    for i in range(n):
        t = i / (n - 1); H = Corpo(dict(age=64, male=0.0, muscle=0.05, weight=0.0, height=0.6), 1.62); H.dedos_longos(1.30); [H.alongar(o, 1.55) for o in ("neck01", "neck02", "neck03")]
        for o, k in (("spine05", 24), ("spine03", 20), ("spine02", 20), ("neck01", 6), ("neck02", 8), ("neck03", 8), ("head", 4 + 18 * t)): H.gira(o, (0, 1, 0), k)
        x = -5.80 if i == 0 else -5.455 + 0.065 * _sm((i - 1) / max(1, n - 2)); q = H.joint("head"); _leva(H, *(_w((x, 7.65, 1.515 - 0.035 * t), O_CAB) - q))
        for l, s in (("L", 1), ("R", -1)): H.braco(l, _w((-5.602, 7.65 + s * 0.120, 1.340), O_CAB), (-1.0, s * 0.55, -0.5)); _mao5(H, l, (0.97, -s * 0.04, -0.14), (0, 0, -1.0), None); _dedos_beira(H, l)
        v = vazio(nome=f"v{i}", pai=g); ore = ore or {k for k in c if c[k] == "head" and abs(H.V0[k][1]) > 0.060}; corpo_malha(H, pl, v, sem=fora | ore); roupa(H, "manto", ("torso", "uarm"), tr, 0.014, 0.008, 0.09, v, lambda k, H=H: H.V0[k][2] > 1.06); L_ = 0.34 if i < 2 else 0.34 + 0.86 * _sm((i - 1) / max(1, n - 2)); cabelo(H, mt, 1300, (L_ * 0.92, L_ * 1.10), 0.0040, 34, True, 8, v, (), queda=0.95, volume_=0.026)
        if i: esconde(v)
    return g


O_MEN = (-6.28, 8.96, 0.14)


def menina_aponta(n=6):
    """Uma menina de vestido claro, de perfil, atrás e à direita da sua cadeira, o braço esticado e o dedo quase na sua nuca. v0 ela olha para você; até v5 só o rosto vira para a câmera. Põe-se em O_MEN, rz = 0 (de frente para você)."""
    g = vazio(nome="menina_aponta"); H = Corpo(dict(age=8, male=0.0, muscle=0.35, weight=0.35, height=0.5), 1.27); junta_pes(H, 0.12); bracos_baixos(H, 0.10, 0.02, 0.97); H.assenta(); S = H.joint("upperarm01.L"); H.dedos_longos(1.28); u = _un((0.93, -0.14, 0.31)); H.braco("L", S + u * 0.97 * _braco_len(H, "L"), (-0.3, 0.8, -1.0)); _mao5(H, "L", u, (-0.1, -0.5, -1.0), None); _indicador(H, "L", u)
    pl = pele_mat("pele_menina", (0.66, 0.62, 0.58), 0.22); c = corpo_malha(H, pl); ve = _camisola(H, 0.42, 0.34, 1.25, 26, c, massa=0.2); veste(ve, camisola_mat("vestido_m", (0.74, 0.72, 0.67), 0.35), 0.004, 1, g); bpy.data.objects.remove(c, do_unlink=True)
    for i in range(n):
        t = _sm(i / (n - 1)); az, el = rad(-16 + 98 * t), rad(8 + 6 * t); d = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)]); h = copy.deepcopy(H); mira(h, d, 7 * t); cara(h, UpperLidOpen=0.7 * t, MouthPullDown=0.25); v = vazio(nome=f"v{i}", pai=g); corpo_malha(h, pl, v); olhos(h, v, 0.0, jeito="viva", para=d)
        omb = [tuple(h.junta("upperarm01." + q)) for q in LADOS]; cabelo(h, cabelo_mat("escuro", (0.030, 0.026, 0.023)), 1200, (0.25, 0.33), 0.0036, 22, False, 5, v, [(omb[0], 0.055), (omb[1], 0.055)], queda=0.95, volume_=0.008)
        if i: esconde(v)
    return g


O_ESC = (-5.10, 8.62, 0.12)


def escondido():
    """Um homem que passa agachado por baixo da sua janela, colado na parede. v0 e v1 os dois passos, a cabeça baixa; v2 parado, escutando; v3 vira o rosto para a câmera; v4 e v5 leva o dedo à boca, e sorri. Põe-se em O_ESC, rz = 0 (anda para a esquerda do quadro)."""
    g = vazio(nome="escondido"); cam = _un((0.50, 5.75, 1.98)); peca = "male_casualsuit01"
    for i in range(6):
        anda = i < 2; s0 = 1 if i == 0 else -1; H = Corpo(dict(age=50, male=1.0, muscle=0.25, weight=0.30, height=0.55), 1.72); senta(H, 112, 134, 7)
        if anda: [H.gira("upperleg01." + l, (0, 1, 0), -13 * s0 * s) for l, s in (("L", 1), ("R", -1))]
        for o, k in (("spine05", 24), ("spine03", 17), ("spine02", 15)) if anda else (("spine05", 15), ("spine03", 9), ("spine02", 7)): H.gira(o, (0, 1, 0), k)
        H.assenta(); S = {l: H.joint("upperarm01." + l) for l in LADOS}; k = H.joint("lowerleg01.L")
        if anda: H.braco("R", np.array([S["R"][0] + 0.27 - 0.09 * s0, -0.300, 0.420]), (-0.3, -0.6, -1.0)); _mao5(H, "R", (0.96, 0.0, 0.28), (0.0, -1.0, 0.0), None); _abre_dedos(H, "R", 9.0, 0.03)
        else: H.braco("R", np.array([S["R"][0] + 0.23, -0.262, 0.655]), (-0.2, -0.5, -1.0)); _mao5(H, "R", (0.25, -0.96, -0.02), (0.0, 0.0, -1.0), None); _abre_dedos(H, "R", 6.0, 0.10)
        if anda: H.gira("neck01", (0, 1, 0), -14); mira(H, _un((1.0, 0.10, -0.05 + 0.05 * s0)), 0); d = _un((1.0, 0.1, 0.0))
        elif i == 2: d = _un((0.80, 0.55, -0.12)); mira(H, d, 6)
        else: d = cam; mira(H, d, 6 if i < 5 else 11)
        if i < 4: H.braco("L", k + np.array([-0.02 + (0.12 * s0 if anda else 0.0), 0.05, 0.075]), (-0.4, 0.9, -0.2)); _mao5(H, "L", (0.80, -0.10, -0.55), (-0.3, 0.0, -1.0), 0.25)
        else:
            R = _rosto(H); ex = R["eixos"]; b = R["pele"](0.0, -0.066, 0.012, 0.010); alvo = b + ex @ np.array([0.0, 0.0, 0.010]) if i == 5 else b + ex @ np.array([0.100, 0.055, -0.150]); w = alvo - ex[:, 2] * 0.15
            for _ in range(5): H.braco("L", w, (0.5, 0.7, -1.0)); _mao5(H, "L", ex @ np.array([-0.10, -0.06, 1.0]), ex @ np.array([-0.35, -1.0, 0.0]), None); w = w + (alvo - H.joint("finger2-3.L"))
            _indicador(H, "L", ex @ np.array([-0.06, -0.03, 1.0]))
        if i == 5: cara(H, MouthPullUp=0.95, MouthPullSide=0.95, CheekUp=0.7, UpperLidOpen=1.25, OuterBrowUp=0.9, NasolabialDeepener=0.5)
        elif i >= 3: cara(H, UpperLidOpen=1.1, OuterBrowUp=0.5)
        v = vazio(nome=f"v{i}", pai=g); corpo_malha(H, pele_mat("pele_esc", (0.63, 0.56, 0.50), 0.25), v, sem=T_.por_baixo(peca)); olhos(H, v, 0.0, jeito="viva", para=d); T_.traje(H, peca, v, cima=(0.50, 0.48, 0.43), baixo=(0.060, 0.062, 0.070), suja=0.5); cabelo_curto(H, (0.10, 0.09, 0.08), v, 0.010, 0.62)
        if i: esconde(v)
    return g


O_VEL = (-4.74, 9.00, 0.12)


def velha_calcada(n=8):
    """Uma velha de xale sentada numa cadeira de plástico na calçada, de costas para a câmera, vendo você pela janela como quem vê televisão. v0 a cabeça direita; até v7 ela cai para trás, por cima do encosto, o rosto de cabeça para baixo virado para a câmera, a boca aberta. Assento a 0,43 m. Põe-se em O_VEL, rz = 270."""
    g = vazio(nome="velha_calcada"); H = Corpo(dict(age=81, male=0.0, muscle=0.1, weight=0.20, height=0.45), 1.60); senta(H, 84, 82, 5); H.gira("spine05", (0, 1, 0), -8); H.gira("spine02", (0, 1, 0), -2); [H.alongar(o, 1.30) for o in ("neck01", "neck02", "neck03")]; assento(H, 0.43, -0.055)
    for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([0.20, s * 0.262, 0.690]), (-0.5, s * 0.9, -0.3)); _mao5(H, l, (0.97, -s * 0.05, -0.20), (0, 0, -1.0), 0.25)
    peca = "female_elegantsuit01"; T_.traje(H, peca, g, cima=(0.16, 0.155, 0.150), baixo=(0.055, 0.054, 0.056), suja=0.3); o = (H.junta("upperarm01.L") + H.junta("upperarm01.R")) / 2; k = tuple(H.junta("spine02") + Vector((0, -0.02, 0.02))); omb = [tuple(H.junta("upperarm01." + l)) for l in LADOS]
    _aneis("xale", [(o.z - 0.34, 0.285, 0.200, o.x, o.y - 0.010), (o.z - 0.24, 0.272, 0.190, o.x, o.y - 0.006), (o.z - 0.12, 0.250, 0.165, o.x, o.y), (o.z - 0.02, 0.218, 0.135, o.x, o.y + 0.004), (o.z + 0.035, 0.160, 0.110, o.x, o.y + 0.006), (o.z + 0.065, 0.098, 0.090, o.x, o.y + 0.004)], foto_mat("xale_v", "colcha.png", (0.42, 0.42), "Object", "BOX", 1.0, 0.9, rel=0.5), g, 96, lambda a, i: (0.010 * math.sin(9 * a) + 0.006 * math.sin(17 * a + 1.3)) * (1 - i))

    def poe(h, t):
        s = _sm((t - 0.12) / 0.80); [h.gira(q, (0, 1, 0), 5 * f_ - 160 * s * f_) for q, f_ in (("neck01", 0.20), ("neck02", 0.27), ("neck03", 0.22), ("head", 0.31))]
        if s: h.gira("neck02", (1, 0, 0), 9 * s); b = _sm((t - 0.45) / 0.55); _grito(h, 1 + 23 * b, 1.0 + 0.30 * b); arregala(h, 0.9)
    _quadros(g, H, n, poe, pele_mat("pele_defunto", (0.60, 0.57, 0.54), 0.55, 0.45), peca, lambda h, v: cabelo(h, _finos_brancos(), 1300, (0.24, 0.36), 0.0040, 24, False, 7, v, [(omb[0], 0.075), (omb[1], 0.075)], queda=0.92, volume_=0.012)); return g


