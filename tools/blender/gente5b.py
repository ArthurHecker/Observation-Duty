"""Quem aparece nas cenas da história do Corredor, do Davi, da Vó e do Porão. Cada função é uma figura (build/figuras/<nome>.blend): só a pose; corpo, pele e roupa vêm de carne.py, trajes.py e gente4.py.
No esqueleto a frente é +X e a esquerda +Y; na cena a frente é −Y e os pés ficam em z = 0."""
import copy
from gente import *
from gente import _malha_grupo, _braco_len, _camisola, _vestido_sentado, _alonga_ela, recorta
from gente2 import fita, roupa, bracos_baixos, tenis, _cats, HOMEM, cabelo_curto, _alisa_beira
from gente3 import _leva, _centra, _piso, _grito, _olhos_ocos, _sem_feicoes, _listrado, _pele_morta
from gente4 import rosa_corpo, veste_rosa, olavo_corpo, veste_olavo, olho_no_fundo, sapatos, _tecido, _saia, _cos, _sentado
import assombra as A_
import carne
import trajes as T_

FIGURAS = "rosa_morta albertina_moca coberta_vo davi_chao olavo_alcapao vigia_balanco rosa_trato olavo_poco bracos_poco capa_manequim pano_espelho promessas celia_fone ela_dobrada doze_olhos rosa_costas albertina_costas olavo_costas doze_costas davi_tenda ela_tenda lavador_chao"


# ── peças ──────────────────────────────────────────────────────────
def _u(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)


def _mao(H, l, dedos, palma=None, k=None):
    """Vira a mão: os dedos na direção dedos, a palma virada para palma (no corpo). Metade da torção fica no antebraço, como no braço de verdade. k = quanto ela fecha."""
    w, a = "wrist." + l, "lowerarm02." + l; d = _u(dedos); aponta = lambda: H.rotate(w, MH._between(H.joint("finger3-1." + l) - H.joint(w), d)); aponta()
    if palma is not None:
        def falta(e): n, q = H._palm(l), _u(palma); n, q = n - e * (n @ e), q - e * (q @ e); return math.atan2(np.cross(n, q) @ e, n @ q)
        t = falta(d); H.rotate(a, MH._rot(_u(H.joint(w) - H.joint(a)), t * 0.5)); aponta(); H.rotate(w, MH._rot(d, falta(d)))
    if k is not None: H.dedos(l, k)


def _bainha(g, pecas, z=0.010, abre=0.75, cx=0.0, cy=0.0):
    """O pano que passaria do chão deita em cima dele, virado para fora."""
    bpy.context.view_layer.update()
    for o in filhos(g):
        if o.type != "MESH" or not o.name.startswith(pecas): continue
        W = o.matrix_world.copy(); I = W.inverted()
        for q in o.data.vertices:
            p = W @ q.co; d = z - p.z
            if d <= 0: continue
            r = math.hypot(p.x - cx, p.y - cy) + 1e-6; k = abre * d / r; q.co = I @ Vector((p.x + (p.x - cx) * k, p.y + (p.y - cy) * k, z + 0.003 * (1 + math.sin(p.x * 61 + 1) * math.sin(p.y * 47))))
        o.data.update()


def _punho(H, l):
    """O oco da mão fechada: o ponto e a direção do que ela segura (do mindinho para o polegar), já na cena."""
    w, i, p = H.joint("wrist." + l), H.joint("finger2-1." + l), H.joint("finger5-1." + l); c = (i + p) / 2; return H.pos(w + (c - w) * 1.02 + H._palm(l) * 0.028), Vector(R_BASE @ _u(i - p))


def martelo(p, eixo, cabeca, pai, cabo=0.33, antes=0.09, esc=1.0):
    """Martelo de carpinteiro. p = onde a mão segura; eixo = para onde vai o cabo até a cabeça; cabeca = para onde aponta a cara dela."""
    e = Vector(eixo).normalized(); f = Vector(cabeca); f = (f - e * f.dot(e)).normalized(); g = vazio(*p, 0, "martelo", pai); g.rotation_mode = "QUATERNION"; g.rotation_quaternion = Matrix((f, e.cross(f), e)).transposed().to_quaternion(); g.scale = (esc,) * 3
    cb, fe = madeira("cabo_m", (0.46, 0.33, 0.20), (0.30, 0.20, 0.12), 2, 0.55), liso("ferro_m", (0.20, 0.20, 0.205), 0.34, 0.6, brilho=0.7); torno([(0.0135, -antes), (0.016, -antes + 0.02), (0.0145, 0.0), (0.0115, 0.14), (0.0125, cabo - antes - 0.02)], 0, 0, 0, cb, 16, g).scale.y = 0.78
    z = cabo - antes; caixa(0.074, 0.027, 0.030, 0.010, 0, z - 0.017, fe, 0.005, pai=g); torno([(0.0135, 0), (0.0165, 0.004), (0.0165, 0.022), (0.011, 0.030)], 0.074, 0, z - 0.002, fe, 18, g, ry=-90); [tubo([(-0.024, s * 0.006, z - 0.002), (-0.052, s * 0.011, z - 0.006), (-0.080, s * 0.015, z - 0.026)], 0.0062, fe, g, res=4) for s in (-1, 1)]; return g


def _peito(H, v, osso="spine01", nome="peito", costas=False):
    """Marca o meio do peito (ou das costas): é por ali que a cena projeta o número na roupa (estampa)."""
    M_ = H.M[osso][:3, :3]; k = -1.0 if costas else 1.0; f, e, u = (_u(M_ @ np.array(a, float)) for a in ((k, 0, 0), (0, k, 0), (0, 0, 1))); p = H.junta(osso); o = vazio(*p, 0, nome, v); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Matrix((Vector(R_BASE @ e), Vector(R_BASE @ -f), Vector(R_BASE @ u))).transposed().to_quaternion(); return o


def estampa(m, g, img, larg, alt, dx=0.0, dz=0.0, pecas=("traje_cima",), marca="peito", folga=0.0022, n=30, ganho=1.0):
    """Pinta uma imagem na roupa de uma figura já posta na cena: projeta a folha de frente no pano, prega por prega."""
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update(); dono = [o for o in filhos(g) if o.name.split(".")[0] == marca and not o.hide_render][0]; E = dono.matrix_world; dep = bpy.context.evaluated_depsgraph_get(); V, F = [], []
    for o in filhos(g):
        if o.type != "MESH" or o.hide_render or not o.name.startswith(pecas): continue
        e = o.evaluated_get(dep); k = len(V); V += [e.matrix_world @ q.co for q in e.data.vertices]; F += [[k + i for i in p.vertices] for p in e.data.polygons]
    bv = BVHTree.FromPolygons(V, F); R3 = E.to_3x3().normalized(); d = R3 @ Vector((0, 1, 0)); ult = [None]

    def p(u, v):
        a = E.translation + R3 @ Vector((dx + (u - 0.5) * larg, -0.60, dz + (v - 0.5) * alt)); h, no, _i, _d = bv.ray_cast(a, d)
        if h is None: h, no = (ult[0] or a + d * 0.45), -d
        ult[0] = h; return tuple(h - d * folga + (no if no.dot(d) < 0 else -no) * folga * 0.5)
    o = grade("estampa", n, n, p, foto_mat("tx_" + img, os.path.join(RAIZ, "build", "tex", img), None, "UV", "FLAT", ganho, 0.85, alfa="canal")); o.visible_shadow = False; o["de"] = dono.name; m.novo(o); return o


def _bone(H, v, cor=(0.045, 0.047, 0.052)):
    """Boné de uniforme: a copa sai do próprio crânio e a aba nasce na testa."""
    B = MH.base(); V0 = H.V0; ez = np.mean([V0[sorted({i for f in B["f"][q] for i in f})].mean(0) for q in ("helper-l-eye", "helper-r-eye")], 0); c = _cats(); hd = V0[[i for i in c if c[i] == "head"]]; alto = hd[:, 2].max() - ez[2]; xm = (hd[:, 0].min() + hd[:, 0].max()) / 2; mt = pano("bone_v", cor, 0.35, 120, 0.2)
    o = roupa(H, "bone", ("head",), mt, 0.016, 0.0, 0.05, v, lambda i: V0[i][2] > ez[2] + alto * (0.40 if V0[i][0] > xm else 0.24), 1); o.modifiers["lis"].iterations = 26; o.modifiers["esp"].thickness = 0.006
    q = hd[np.abs(hd[:, 2] - ez[2] - alto * 0.44) < 0.012]; x1, ry = q[:, 0].max() + 0.010, np.abs(q[:, 1]).max() + 0.010; x0 = (q[:, 0].min() + q[:, 0].max()) / 2; rx = x1 - x0; z0 = ez[2] + alto * 0.44; T = H.M["head"]

    def aba(u, w):
        a = (u - 0.5) * 2.0; f = a * 1.08; bx, by = x0 + rx * math.cos(f), ry * math.sin(f); s = 0.078 * (1 - abs(a) ** 2.6) ** 0.5 if abs(a) < 1 else 0.0; p = np.array([bx + w * s, by * (1 + 0.05 * w), z0 - 0.004 - 0.020 * w - 0.016 * w * a * a]); return tuple(R_BASE @ (T[:3, :3] @ p + T[:3, 3]))
    grade("aba", 30, 8, aba, mt, v, 0.005); return o


def _uniforme(H, v, pele=("pele_homem", (0.50, 0.40, 0.33), 0.12), olho="viva", numero=True, para=None, tom=1.0):
    """O uniforme da Véu: jaqueta escura, calça, sapato preto e boné."""
    peca = "male_casualsuit05"; corpo_malha(H, pele_mat(*pele), v, sem=T_.por_baixo(peca)); olhos(H, v, 0.0, jeito=olho, para=para); T_.traje(H, peca, v, cima=tuple(c * tom for c in (0.060, 0.062, 0.068)), baixo=tuple(c * tom for c in (0.050, 0.052, 0.060)), suja=0.3); sapatos(H, v); carne.curto(H, cabelo_mat("cabelo_vigia", (0.040, 0.032, 0.026), 0.4), v); _bone(H, v)
    if numero: _peito(H, v)


def _no_chao(H, coxa, abre=3, mais=0):
    """Sentado no chão com os joelhos para cima: o traseiro e os pés no mesmo piso (acha sozinho a dobra do joelho). mais = graus a mais na perna esquerda, que fica mais dobrada."""
    senta(H, coxa, coxa - 20, abre); H.gira("upperleg01.L", (0, 1, 0), -mais); c = _cats(); ip = {l: [i for i in c if c[i] == "foot" and H.V0[i][1] * s > 0] for l, s in (("L", 1), ("R", -1))}; iq = [i for i in c if c[i] == "hips"]
    for _ in range(9):
        V = H.skin(); z = float(np.quantile(V[iq][:, 2], 0.02))
        for l in LADOS: dz = float(V[ip[l]][:, 2].min()) - z; t = math.degrees(dz / max(0.12, np.linalg.norm(H.joint("foot." + l) - H.joint("lowerleg01." + l)))); t = max(-14, min(14, t)); H.gira("lowerleg01." + l, (0, 1, 0), t); H.gira("foot." + l, (0, 1, 0), -t)
    H.assenta(); _leva(H, -float(H.joint("root")[0]), -float(H.joint("root")[1]))


def _finos_brancos(nome="cabelo_velha"): return cabelo_mat(nome, (0.46, 0.455, 0.44), 0.18)


# ── Quarto da Vó ───────────────────────────────────────────────────
BALANCO = 0.557                                                                        # altura do assento da cadeira de balanço (comodo_vo.cadeira_balanco); os braços dela ficam a 0,93 m, a ±0,31 m do meio


def rosa_morta():
    """Rosa morta na cadeira de balanço: a cabeça caiu para trás e para o lado, a boca e os olhos abertos; um braço no braço da cadeira, o outro pendurado para fora. Origem = a da cadeira."""
    g = vazio(nome="rosa_morta"); v = vazio(nome="v0", pai=g); H = rosa_corpo(1.62); [H.alongar(f"lowerleg0{k}.{l}", 1.07) for k in (1, 2) for l in LADOS]; senta(H, 80, 76, 3); H.gira("spine05", (0, 1, 0), -11); H.gira("spine02", (0, 1, 0), -4); H.gira("spine02", (1, 0, 0), 5); assento(H, BALANCO, -0.03)
    H.braco("L", np.array([0.19, 0.315, 0.966]), (-0.5, 0.9, -0.2)); _mao(H, "L", (1.0, 0.05, -0.42), (0, 0, -1), 0.30); H.braco("R", np.array([0.05, -0.455, 0.705]), (-0.15, 0.6, 1.0)); _mao(H, "R", (0.06, -0.02, -1.0), (-0.3, 1.0, 0), 0.32)
    veste_rosa(H, g, v, lambda h: (h.gira("neck01", (0, 1, 0), -16), mira(h, (0.70, -0.40, 0.60), -13)), True, boca=21, abre=1.15, olho="morta", barra=0.07); _bainha(g, ("vestido",), 0.027); return g


MOCA = dict(age=31, male=0.0, muscle=0.32, weight=0.38, height=0.5)


def albertina_moca():
    """Albertina aos 30 anos, em pé, a mão direita no canto do encosto da cadeira (0,55 m para a direita dela, a 1,27 m do chão), a cabeça baixa: olha para o tapete, à esquerda."""
    g = vazio(nome="albertina_moca"); v = vazio(nome="v0", pai=g); H = Corpo(MOCA, 1.63); junta_pes(H, 0.13); H.assenta(); S = H.joint("upperarm01.L"); H.braco("L", S + np.array([0.05, 0.06, -0.965 * _braco_len(H, "L")]), (-1.0, 0.3, 0)); H.dedos("L", 0.30)
    H.braco("R", np.array([0.045, -0.485, 1.325]), (-0.75, 0.40, -0.75)); _mao(H, "R", (-0.25, -0.80, -0.45), (0.10, 0.20, -1.0), 0.42); pl = pele_mat("pele_celia", (0.52, 0.42, 0.36), 0.05); c = corpo_malha(H, pl); mt = _tecido("vestido_alb", (0.27, 0.255, 0.235), 0.15)
    d = _camisola(H, 0.24, 0.5, 1.05, 26, c, massa=0.24, pregas=0.036, franzido=0.012); veste(d, mt, 0.003, 1, v); _cos(d, T_.traje(H, "female_elegantsuit01", v, cima=(0.27, 0.255, 0.235), pecas=("cima",), suja=0.15, solta=0.004, liso_=0.80, alisa=4)[0]); roupa(H, "gola_a", ("torso", "neck"), _tecido("gola_alb", (0.66, 0.64, 0.58), 0.1), 0.006, 0.0015, 0.02, v, None, 1, float(H.J[H.bones["neck01"]["head"]][2]) - 0.050); bpy.data.objects.remove(c, do_unlink=True)
    olha_ = (0.60, 0.30, -0.75); mira(H, (0.84, 0.30, -0.42), 4); corpo_malha(H, pl, v, sem=T_.por_baixo("female_elegantsuit01")); olhos(H, v, 0.0, jeito="viva", para=olha_); carne.preso(H, cabelo_mat("cabelo_alb", (0.050, 0.036, 0.026), 0.4), v, cheio=3.0, raio=0.046, alto=0.10, mechas=2); sapatos(H, v); return g


def coberta_vo():
    """Alguém sentado na cadeira de balanço, inteiro debaixo de uma colcha: o alto da cabeça, os ombros, as mãos nos braços da cadeira e os joelhos marcam o pano. Embaixo aparecem os pés, de chinelo. Origem = a da cadeira.
    O material da colcha é posto pela cena (objeto "colcha_c", com as costuras da foto na malha)."""
    g = vazio(nome="coberta_vo"); H = Corpo(dict(age=77, male=0.0, muscle=0.25, weight=0.40, height=0.45), 1.58); [H.alongar(f"lowerleg0{k}.{l}", 1.07) for k in (1, 2) for l in LADOS]; senta(H, 82, 80, 7); H.gira("spine05", (0, 1, 0), -7); H.gira("spine02", (0, 1, 0), 6); assento(H, BALANCO, -0.02)
    for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([0.20, s * 0.315, 0.968]), (-0.5, 0.9, -0.2)); _mao(H, l, (1.0, 0, -0.30), (0, 0, -1), 0.25)
    H.gira("neck01", (0, 1, 0), 10); H.gira("head", (0, 1, 0), 12); H.gira("head", (1, 0, 0), -7); pl = pele_mat("pele_defunto", (0.60, 0.57, 0.54), 0.55, 0.45); c = corpo_malha(H, pl)
    col = [c, caixa(0.60, 0.53, 0.05, 0, -0.05, 0.51, None, 0), *[caixa(0.095, 0.63, 0.035, s * 0.31, -0.05, 0.885, None, 0) for s in (-1, 1)], *[caixa(0.07, 0.07, 0.90, s * 0.30, -0.275, 0.0, None, 0) for s in (-1, 1)]]; en = caixa(0.60, 0.16, 0.74, 0, 0.32, 0.55, None, 0); en.rotation_euler[0] = rad(-8.4); col.append(en)
    t = H.junta("head", "tail"); V = (R_BASE @ H.skin().T).T; ix = [i for i in _cats() if _cats()[i] == "head"]; topo = V[ix][np.argmax(V[ix][:, 2])]; hy, hz = float(topo[1]), float(topo[2]) + 0.010
    cam = [(hy + 0.150, hz - 0.17), (hy + 0.115, hz - 0.055), (hy, hz), (hy - 0.10, hz - 0.012), (hy - 0.20, hz - 0.10), (-0.40, 0.98), (-0.60, 0.74), (-0.74, 0.50), (-0.80, 0.24)]; ac = [0.0]
    for a, b in zip(cam, cam[1:]): ac.append(ac[-1] + math.dist(a, b))
    print("COLCHA comprimento %.2f topo %.2f %.2f" % (ac[-1], hy, hz)); NX, NY = 92, int(ac[-1] / 0.0165); L_ = 1.52

    def f(u, w):
        s = w * ac[-1]; k = max(i for i in range(len(cam) - 1) if ac[i] <= s + 1e-9); q = (s - ac[k]) / (ac[k + 1] - ac[k]); x = (u - 0.5) * L_; return (x, cam[k][0] + (cam[k + 1][0] - cam[k][0]) * q, cam[k][1] + (cam[k + 1][1] - cam[k][1]) * q - 0.10 * abs(x) ** 1.5 + 0.004 * math.sin(x * 31 + s * 5))
    o = grade("colcha_c", NX, NY, f, None, g, 0.0)
    simula(o, col, 62, lambda co: 1.0 if math.hypot(co.x, co.y - hy) < 0.035 else 0.0, massa=0.34, tensao=16, dobra=0.45, qualidade=7, folga=0.009, atrito=14.0)
    [bpy.data.objects.remove(x, do_unlink=True) for x in col]; s_ = o.modifiers.new("sub", "SUBSURF"); s_.levels = s_.render_levels = 1; e = o.modifiers.new("esp", "SOLIDIFY"); e.thickness = 0.010; e.offset = 1; o.data.materials.clear(); o.data.materials.append(liso("colcha_prov", (0.6, 0.58, 0.52), 0.9))
    ct = _cats(); _malha_grupo(H, ["body"], "pes_v", pl, lambda i: ct[i] == "foot" or (ct[i] == "lleg" and H.V0[i][2] < 0.24), 0.0, g); roupa(H, "chinelo_v", ("foot",), pano("feltro", (0.30, 0.27, 0.25), 0.4, 90, 0.4), 0.011, 0.003, 0.05, g, lambda i: H.V0[i][2] < 0.062); _bainha(g, ("colcha_c",), 0.028, 0.8); return g


GURI = dict(age=8, male=0.9, muscle=0.4, weight=0.45, height=0.5)


def _pijama(H, v, corpo=True):
    """O pijama listrado do Davi, descalço."""
    pl = pele_mat("pele_celia", (0.55, 0.44, 0.37), 0.04); pj = _listrado()
    if corpo: corpo_malha(H, pl, v)
    zc = float(H.J[H.bones["root"]["head"]][2]); roupa(H, "pijama_c", ("torso", "hips", "uarm", "larm"), pj, 0.024, 0.008, 0.06, v, None, 1, zc - 0.05); roupa(H, "pijama_p", ("hips", "uleg", "lleg"), pj, 0.021, 0.008, 0.07, v)


def davi_chao():
    """Davi, 8 anos, de pijama, sentado no chão, abraçado nos joelhos juntos, o ombro esquerdo encostado na avó, o rosto virado para a direita dele, para a câmera. Vivo e bem, só cansado."""
    g = vazio(nome="davi_chao"); v = vazio(nome="v0", pai=g); H = Corpo(GURI, 1.27); _no_chao(H, 134, 0); [H.gira("upperleg01." + l, (0, 0, 1), -s * 13) for l, s in (("L", 1), ("R", -1))]; H.gira("spine05", (0, 1, 0), 14); H.gira("spine03", (0, 1, 0), 8); H.gira("spine02", (0, 1, 0), 8); q = (H.joint("lowerleg01.L") + H.joint("lowerleg01.R")) / 2
    for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([q[0] + 0.118 + 0.026 * (s < 0), s * 0.066, q[2] - 0.062 - 0.030 * (s < 0)]), (-0.1, 0.9, -0.5)); _mao(H, l, (0.05, -s * 1.0, -0.15), (-0.85, 0, -0.5), 0.35)
    H.gira("neck01", (0, 1, 0), -10); mira(H, (0.62, -0.66, 0.30), 9); _pijama(H, v); olhos(H, v, 0.0, jeito="viva", para=(0.50, -0.72, 0.42)); carne.curto(H, cabelo_mat("cabelo_davi", (0.050, 0.034, 0.024), 0.4), v, comp=(0.030, 0.055)); return g


def olavo_alcapao():
    """Olavo descendo no alçapão: de pé, o piso do quarto na altura do peito (0,90 m). A esquerda segura o martelo, apoiada no assoalho; a direita puxa a beira da tampa aberta a 75 graus. Olha para a câmera."""
    g = vazio(nome="olavo_alcapao"); v = vazio(nome="v0", pai=g); H = olavo_corpo(1.74); junta_pes(H, 0.18); H.gira("spine05", (0, 1, 0), 6); H.gira("spine02", (0, 1, 0), 5); H.assenta()
    H.braco("L", np.array([0.195, 0.365, 0.972]), (-0.5, 0.9, 0.5)); _mao(H, "L", (0.80, 0.42, -0.10), (0.0, -0.10, -1.0), 0.92); H.braco("R", np.array([-0.012, -0.492, 1.575]), (0.2, 0.9, -0.9)); _mao(H, "R", (0.183, 0.183, 0.966), (-0.683, -0.683, 0.259), 0.42)
    H.gira("neck01", (0, 1, 0), 4); mira(H, (0.93, 0.0, 0.36), -5); p, e = _punho(H, "L"); veste_olavo(H, g, v, pele="pele_homem", cor=(0.52, 0.43, 0.36), olho="viva", abre=0.7); martelo(p, e, (0, 0, -1), v, esc=1.12); return g


def vigia_balanco():
    """Um vigia sentado na cadeira de balanço, as mãos nos braços dela, a cabeça baixa para o alçapão (à esquerda dele): o boné tapa o rosto. Origem = a da cadeira."""
    g = vazio(nome="vigia_balanco"); v = vazio(nome="v0", pai=g); H = Corpo(HOMEM, 1.76); [H.alongar(f"lowerleg0{k}.{l}", 1.08) for k in (1, 2) for l in LADOS]; senta(H, 82, 80, 8); H.gira("spine05", (0, 1, 0), -9); H.gira("spine02", (0, 1, 0), 1); H.gira("spine05", (0, 0, 1), -9); H.gira("spine02", (0, 0, 1), -10); assento(H, BALANCO + 0.004, -0.02)
    for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([0.20, s * 0.318, 0.970]), (-0.5, 0.9, -0.2)); _mao(H, l, (1.0, -s * 0.05, -0.36), (0, 0, -1), 0.40)
    H.gira("neck01", (0, 1, 0), 18); mira(H, (0.76, 0.10, -0.62), 0); _uniforme(H, v); return g


# ── Porão ──────────────────────────────────────────────────────────
def _so_braco(H, pl, pai, lados=("L",), partes=("uarm", "larm", "hand"), nome="braco_p"):
    """Só os braços do corpo (o resto fica no escuro do poço)."""
    c = _cats(); ok = {i for i in c if c[i] in partes and any(H.V0[i][1] * (1 if l == "L" else -1) > 0 for l in lados)}; o = _malha_grupo(H, ["body"], nome, pl, lambda i: i in ok, 0, pai); o.modifiers.new("sub", "SUBSURF").render_levels = 1; o.modifiers["sub"].levels = 1; return o


def _magro(alt=1.80, braco_=1.5, ante=1.5, dedo=1.55):
    H = Corpo(dict(age=78, male=0.35, muscle=0.05, weight=0.0, height=0.6), alt); [H.alongar(f"{o}.{l}", f) for l in LADOS for o, f in (("upperarm01", braco_), ("upperarm02", braco_), ("lowerarm01", ante), ("lowerarm02", ante))]; H.dedos_longos(dedo); return H


def _ombro_em(H, l, p): S = H.joint("upperarm01." + l); _leva(H, *(np.asarray(p, float) - S))


def rosa_trato():
    """1927: Rosa de joelhos na beira do poço (a boca fica a 0,92 m para a frente dela; a pedra vai de 0,30 a 0,45 m, com 0,60 m de altura), as duas mãos juntas estendidas por cima da pedra. Um braço comprido e claro sai do escuro e fecha a mão em volta das dela."""
    g = vazio(nome="rosa_trato"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=36, male=0.0, muscle=0.22, weight=0.24, height=0.5), 1.62); senta(H, 14, 104, 5); [H.gira("foot." + l, (0, 1, 0), 58) for l in LADOS]; H.gira("spine05", (0, 1, 0), 7); H.gira("spine02", (0, 1, 0), 8); H.assenta(); _leva(H, -float(H.joint("root")[0]), 0)
    for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([0.335, s * 0.030, 0.800]), (-0.6, 0.7, -0.8)); _mao(H, l, (1.0, -s * 0.05, 0.10), (0.0, -s * 1.0, 0.0), 0.06)
    veste_rosa(H, g, v, lambda h: (h.gira("neck01", (0, 1, 0), 8), mira(h, (0.93, 0.0, -0.36), 0)), False, barra=0.015, pele="pele_celia", cor=(0.55, 0.45, 0.39), boca=0, abre=0.3, olho="viva")
    B_ = _magro(1.80, 1.45, 1.42, 1.50); _ombro_em(B_, "L", (0.95, 0.03, 0.17)); B_.braco("L", np.array([0.502, -0.066, 0.872]), (0.3, 0.25, 1.0)); _mao(B_, "L", (-0.96, 0.06, -0.22), (0.05, 0.96, -0.25), None)
    for f, k in ((2, 0.30), (3, 0.36), (4, 0.42), (5, 0.48)):                              # os dedos passam por cima das mãos dela e descem do outro lado
        for seg, a in ((1, 0.75), (2, 1.25), (3, 0.9)): bn = f"finger{f}-{seg}.L"; n = B_._palm("L"); d = B_.joint(bn, "tail") - B_.joint(bn); B_.rotate(bn, MH._rot(np.cross(d, n), a * k * 1.6))
    _so_braco(B_, pele_mat("pele_cal", (0.80, 0.78, 0.74), 0.5), v); _bainha(g, ("camisola", "vestido"), 0.006, 0.0); return g


def olavo_poco():
    """Olavo morto, sentado no chão com as costas nas pedras do poço, os joelhos dobrados, a cabeça para trás na beira, os olhos arregalados para a câmera; o martelo ainda na mão esquerda. Origem na pedra, no chão; a frente (−Y) é para o cômodo."""
    g = vazio(nome="olavo_poco"); v = vazio(nome="v0", pai=g); H = olavo_corpo(1.74); _no_chao(H, 131, 9, 15); H.gira("upperleg01.L", (0, 0, 1), 4); H.gira("root", (0, 1, 0), -7); H.gira("spine05", (0, 1, 0), 3); H.assenta(); r = H.joint("root")
    H.braco("L", np.array([r[0] + 0.12, r[1] + 0.43, 0.075]), (-0.7, 0.8, 0.3)); _mao(H, "L", (0.75, 0.62, -0.12), (0.10, -0.12, -1.0), 0.90); H.braco("R", np.array([r[0] + 0.15, r[1] - 0.36, 0.070]), (-0.7, 0.8, 0.2)); _mao(H, "R", (0.80, -0.30, -0.20), (0.0, 0.25, 1.0), 0.35)
    H.gira("neck01", (0, 1, 0), -12); mira(H, (0.83, -0.05, 0.56), 9); V = H.skin()[MH.B_body_idx()]; q = V[(V[:, 2] > 0.25) & (V[:, 2] < 0.58)]; _leva(H, -float(q[:, 0].min()) + 0.035, -float(H.joint("root")[1])); p, e = _punho(H, "L")
    veste_olavo(H, g, v, pele="pele_defunto", cor=(0.62, 0.58, 0.54), boca=12, abre=1.5, olho="morta"); martelo(p, e, (0.2, -1, -0.15), v, esc=1.12); return g


def bracos_poco():
    """Dois braços compridos e claros que sobem de dentro do poço, as palmas abertas para a frente (−Y) e para dentro, os dedos em leque dos dois lados do fundo da panela. Origem no centro da boca (z = 0 no chão do porão; a beira fica a 0,60 m): as pontas dos dedos chegam a uns 1,10 m."""
    g = vazio(nome="bracos_poco"); H = _magro(1.80, 1.35, 1.45, 1.50); S = (H.joint("upperarm01.L") + H.joint("upperarm01.R")) / 2; _leva(H, -S[0], -S[1], 0.23 - S[2])
    for l, s in (("L", 1), ("R", -1)):
        H.braco(l, np.array([0.03 * s, s * 0.215, 0.860 + 0.034 * s]), (-0.55, 1.0, -0.2)); _mao(H, l, (0.10, -s * 0.10, 1.0), (0.94, -s * 0.42, 0.10), None); n = H._palm(l)
        for d, k in ((2, 1.0), (3, 0.30), (4, -0.45), (5, -1.25)): H.rotate(f"finger{d}-1.{l}", MH._rot(n, (1 if l == "L" else -1) * -k * math.radians(14)))
        for d in range(2, 6):
            for seg, a in ((1, 0.04), (2, 0.26), (3, 0.30)): bn = f"finger{d}-{seg}.{l}"; H.rotate(bn, MH._rot(np.cross(H.joint(bn, "tail") - H.joint(bn), H._palm(l)), a))
    o = _so_braco(H, pele_mat("pele_cal", (0.80, 0.78, 0.74), 0.5), g, ("L", "R")); z = max(H.joint(f"finger3-3.{l}", "tail")[2] for l in LADOS); print("BRACOS ponta em %.3f" % z); return g


def capa_manequim():
    """Um manequim de costura de tripé, com a capa cinza dos Lavadores: o capuz, a máscara lisa de boca costurada sem ninguém atrás, as mangas vazias. A bainha para a 0,47 m do chão; embaixo aparecem o pé de madeira torneada e as três pernas. O número do peito é posto pela cena (estampa, peça "manto")."""
    g = vazio(nome="capa_manequim"); H = Corpo(dict(age=45, male=1.0, muscle=0.40, weight=0.45, height=0.6), 1.78); junta_pes(H, 0.15); bracos_baixos(H, 0.09, 0.02, 0.985); H.assenta(); ce = camisola_mat("lona_lavador", (0.225, 0.225, 0.215), 0.85); c = corpo_malha(H, pele_mat()); hd = H.junta("head"); om = (H.junta("upperarm01.L") + H.junta("upperarm01.R")) / 2; q = hd + Vector((0, 0.0, 0.10))
    cz = funil((0, 0), [(om.z - 0.30, 0.345, 0.245, om.x, om.y - 0.01), (om.z - 0.16, 0.330, 0.222, om.x, om.y - 0.005), (om.z - 0.03, 0.288, 0.188, om.x, om.y), (om.z + 0.045, 0.190, 0.150, om.x, (om.y + q.y) / 2), (q.z - 0.115, 0.126, 0.140, q.x, q.y + 0.01), (q.z + 0.01, 0.136, 0.158, q.x, q.y + 0.014), (q.z + 0.10, 0.116, 0.150, q.x, q.y + 0.034), (q.z + 0.160, 0.045, 0.085, q.x, q.y + 0.070)], 64, sobe=4, pregas=0.012); cz = volume([cz], 0.014, "capuz", 4)
    cam = _camisola(H, 0.47, 0.98, 1.0, 26, c, massa=0.3, pregas=0.030); recorta(cz, lambda p, n: (p.y < q.y - 0.045 and ((p.x - q.x) / 0.098) ** 2 + ((p.z - (q.z - 0.010)) / 0.145) ** 2 < 1) or (n.z < -0.6 and p.z < om.z - 0.26)); cam.name = "manto"; cz.name = "manto_capuz"; veste(cam, ce, 0.004, 1, g); veste(cz, ce, 0.007, 1, g); bola(0.1, q.x, q.y + 0.034, q.z + 0.058, ce, 1.0, 1.32, 0.95, g).name = "manto_alto"
    ms = camisola_mat("mascara_lav", (0.50, 0.485, 0.44), 0.45); ln = liso("linha_m", (0.018, 0.016, 0.015), 0.7)

    def rosto(u, w, sai=0.0):
        a = (u - 0.5) * 2.5; b = (w - 0.5) * 2.45; x = math.sin(a) * math.cos(b) * 0.094; z = math.sin(b) * 0.150; y = -math.cos(a) * math.cos(b) * 0.112; nz = 0.017 * math.exp(-((x / 0.017) ** 2 + ((z + 0.012) / 0.035) ** 2)); ob = 0.012 * sum(math.exp(-(((x - s * 0.034) / 0.02) ** 2 + ((z - 0.026) / 0.017) ** 2)) for s in (-1, 1)); return (q.x + x, q.y - 0.018 + y - nz + ob - sai, q.z - 0.012 + z)
    grade("mascara", 40, 44, rosto, ms, g, 0.003); vb = 0.5 + math.asin(-0.066 / 0.150) / 2.45; ub = lambda x: 0.5 + math.asin(max(-1, min(1, x / (0.094 * math.cos((vb - 0.5) * 2.45))))) / 2.5; tubo([rosto(ub(-0.043 + 0.086 * k / 12), vb + 0.006 * math.sin(k * 1.1), 0.003) for k in range(13)], 0.0040, ln, g)
    for k in range(9): x = -0.040 + 0.010 * k; tubo([rosto(ub(x - 0.002), vb + 0.050, 0.003), rosto(ub(x), vb, 0.006), rosto(ub(x + 0.002), vb - 0.050, 0.003)], 0.0028, ln, g, res=3)
    bpy.data.objects.remove(c, do_unlink=True); md = madeira("tripe_m", (0.40, 0.27, 0.16), (0.24, 0.15, 0.085), 2, 0.35)      # o manequim: a haste, o cubo e as três pernas curvas
    torno([(0.020, 0.40), (0.030, 0.42), (0.038, 0.45), (0.026, 0.48), (0.022, 0.62), (0.030, 0.66), (0.020, 0.70), (0.018, 1.0)], 0, 0, 0, md, 24, g, "haste"); torno([(0.016, 0.27), (0.046, 0.29), (0.056, 0.34), (0.050, 0.39), (0.026, 0.41)], 0, 0, 0, md, 26, g, "cubo_t")
    for k in range(3): a = rad(-90 + 34 + 120 * k); ca, sa = math.cos(a), math.sin(a); tubo([(0.035 * ca, 0.035 * sa, 0.335), (0.12 * ca, 0.12 * sa, 0.330), (0.20 * ca, 0.20 * sa, 0.225), (0.265 * ca, 0.265 * sa, 0.085), (0.335 * ca, 0.335 * sa, 0.026)], 0.0225, md, g, "perna_t"); bola(0.032, 0.350 * ca, 0.350 * sa, 0.024, md, sz=0.75, pai=g, seg=16)
    torno([(0.001, 0.80), (0.115, 0.82), (0.135, 0.95), (0.118, 1.08), (0.145, 1.28), (0.125, 1.40), (0.055, 1.47), (0.048, 1.53), (0.001, 1.54)], om.x, om.y + 0.01, 0, pano("lona_m", (0.42, 0.37, 0.29), 0.4, 80, 0.3), 30, g, "torso_m").scale.x = 1.22
    vazio(om.x, om.y, om.z - 0.36, 0, "peito_c", g); return g


# ── Corredor ───────────────────────────────────────────────────────
def _segura(H, l, p, dedos, palma, k, polo):
    """Leva a mão até o ponto p (na cena) ficar no oco dela, os dedos e a palma nas direções pedidas (no corpo)."""
    alvo = R_BASE.T @ np.array(tuple(p), float); w = alvo - _u(dedos) * 0.085 - _u(palma) * 0.028
    for _ in range(4): H.braco(l, w, polo); _mao(H, l, dedos, palma); w = w + (alvo - R_BASE.T @ np.array(tuple(_punho(H, l)[0]), float))
    H.dedos(l, k)


def _abre_dedos(H, l, graus=9.0, dobra=0.0):
    """Os quatro dedos em leque, e uma dobra leve em cada junta."""
    n = H._palm(l)
    for d, k in ((2, 1.0), (3, 0.30), (4, -0.45), (5, -1.25)): H.rotate(f"finger{d}-1.{l}", MH._rot(n, (1 if l == "L" else -1) * -k * math.radians(graus)))
    if dobra:
        for d in range(2, 6):
            for seg in (1, 2, 3): bn = f"finger{d}-{seg}.{l}"; H.rotate(bn, MH._rot(np.cross(H.joint(bn, "tail") - H.joint(bn), H._palm(l)), dobra))


def pano_espelho():
    """O pano preto por cima do espelho do corredor: preso no alto da moldura, amarrado com uma corda, em pregas até embaixo. Do lado de +X a ponta da moldura escapa. Origem na parede, embaixo do meio do espelho; a frente é −Y."""
    from mathutils.bvhtree import BVHTree
    g = vazio(nome="pano_espelho"); e = modelo("ornate_mirror_01", 0, -0.022, 1.36, 0, alt=0.98); bpy.context.view_layer.update(); dep = bpy.context.evaluated_depsgraph_get(); V, F = [], []
    for o in filhos(e):
        if o.type == "MESH": q = o.evaluated_get(dep); k = len(V); V += [q.matrix_world @ p.co for p in q.data.vertices]; F += [[k + i for i in p.vertices] for p in q.data.polygons]
    bv = BVHTree.FromPolygons(V, F); xs, ys, zs = zip(*V); w = max(-min(xs), max(xs)); fundo = min(ys); topo = max(zs); print("ESPELHO meia largura %.3f, frente %.3f, z %.3f a %.3f" % (w, fundo, min(zs), topo))

    def alto(x): h = bv.ray_cast(Vector((x, (fundo - 0.0) * 0.5, 3.0)), Vector((0, 0, -1)))[0]; return h.z if h else None
    X0, X1 = -w - 0.055, w * 0.34; ZR, ZB = topo - 0.285, 0.95; NX, NY = 150, 118; LP = X1 - X0; alt_ = {}; ult = None                                   # o pano vai de X0 (longe da câmera) a X1; daí para lá, a moldura aparece
    for i in range(NX + 1): x = X0 + LP * i / NX; z = alto(max(-w * 0.97, min(w * 0.97, x))); ult = z or ult or topo; alt_[i] = ult + 0.012

    def f(u, v):
        i = round(u * NX); x = X0 + LP * u; zt = alt_[i]; ab = 1.0 + 0.55 * max(0.0, v - 0.2); xc = X0 + LP * 0.52; x = xc + (x - xc) * ab; pr = math.sin(u * 2 * math.pi * 11 + 1.3 * math.sin(u * 9)); pr2 = math.sin(u * 2 * math.pi * 6.3 + 2.0)
        if v < 0.035: return (x, fundo * 0.5 + (fundo - 0.010 - fundo * 0.5) * v / 0.035, zt - 0.004 * v / 0.035)
        z = zt - 0.004 - (v - 0.035) / 0.965 * (zt - 0.004 - ZB); perto = math.exp(-((z - ZR) / 0.05) ** 2); y = fundo - 0.014 - (0.022 + 0.012 * pr2 + 0.022 * pr) * (0.35 + 0.9 * v) * (1 - 0.8 * perto) - 0.004 * pr * perto; return (x, y, z)
    p = grade("pano_esp", NX, NY, f, None, g, 0.0); par = caixa(2.4, 0.03, 2.6, 0, 0.0155, 0.4, None, 0); fr_ = lambda x, z: (lambda h: h.y if h else 0.002)(bv.ray_cast(Vector((x, -0.8, z)), Vector((0, 1, 0)))[0]); mol = grade("molde_e", 46, 60, lambda u, v: ((u - 0.5) * 2.08 * w, fr_((u - 0.5) * 2.08 * w, min(zs) + (topo - min(zs)) * v), min(zs) + (topo - min(zs)) * v), None, None, 0.0); col = [mol, par]      # a moldura simplificada: basta para o pano assentar
    simula(p, col, 58, lambda c: 1.0 if c.y > fundo * 0.75 or abs(c.z - ZR) < 0.009 else 0.0, massa=0.42, tensao=15, dobra=0.30, qualidade=7, folga=0.006, atrito=10.0)
    s_ = p.modifiers.new("sub", "SUBSURF"); s_.levels = s_.render_levels = 1; q = p.modifiers.new("esp", "SOLIDIFY"); q.thickness = 0.004; q.offset = 0; ce = pano("cetim_p", (0.020, 0.019, 0.021), 0.12, 160, 0.1); b = next(n for n in ce.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = 0.40; b.inputs["Specular IOR Level"].default_value = 0.75; b.inputs["Sheen Weight"].default_value = 0.35; p.data.materials.clear(); p.data.materials.append(ce)
    bpy.context.view_layer.update(); dep = bpy.context.evaluated_depsgraph_get(); q = p.evaluated_get(dep); V += [q.matrix_world @ c.co for c in q.data.vertices]; n0 = len(V) - len(q.data.vertices); F += [[n0 + i for i in c.vertices] for c in q.data.polygons]; bv = BVHTree.FromPolygons(V, F); R_ = 0.0085; lin = []      # a corda: dá a volta na moldura por cima do pano
    for k in range(81):
        x = -w - 0.03 + (2 * w + 0.06) * k / 80; h = bv.ray_cast(Vector((x, -0.8, ZR)), Vector((0, 1, 0)))[0]; lin.append((x, min(-0.012, (h.y if h else 0.0) - R_ * 0.8), ZR))
    liso_ = [(x, min(lin[j][1] for j in range(max(0, i - 3), min(81, i + 4))), z + 0.004 * math.sin(i * 0.4)) for i, (x, y, z) in enumerate(lin)]; co = pano("corda_e", (0.50, 0.43, 0.31), 1.0, 220, 0.3); tubo([(-w - 0.04, -0.004, ZR)] + liso_[::2] + [(w + 0.04, -0.004, ZR)], R_, co, g, res=3)
    kx = X0 + LP * 0.60; ky = min(y for x, y, z in liso_ if abs(x - kx) < 0.05) - 0.010; [bola(0.021 - 0.003 * k, kx + 0.012 * (k - 1), ky - 0.004 * k, ZR + 0.007 * (k - 1), co, 1.25 - 0.2 * k, 0.8, 1.0, g, seg=16) for k in range(3)]
    for s, c in ((-1, 0.20), (1, 0.27)):                                                # as duas pontas do nó
        P = [(kx + s * 0.012, ky, ZR - 0.008)]
        for k in range(1, 9): z = ZR - 0.012 - c * k / 8; x = kx + s * (0.018 + 0.030 * math.sin(k / 8 * 1.9)); h = bv.ray_cast(Vector((x, -0.8, z)), Vector((0, 1, 0)))[0]; P.append((x, (h.y if h else -0.02) - R_, z))
        tubo(P, R_ * 0.9, co, g, res=4); bola(R_ * 1.35, *P[-1], co, sz=1.6, pai=g, seg=12)
    for o in [*filhos(e), e, par, mol]: bpy.data.objects.remove(o, do_unlink=True)
    return g


def _lenho():
    """Madeira clara e gasta, sem verniz: veio fino ao longo da peça e a marca do formão."""
    nome = "lenho"
    if nome in base_mats(): return base_mats()[nome]
    m, nt, N, L, b = novo_mat(nome); n = ruido(nt, coord(nt, "Object", [52.0, 52.0, 4.0]), 1.6, 7, 0.6, 1.0); c = mistura(nt, rampa(nt, n, 0.33, 0.66, (0.30, 0.205, 0.125), (0.60, 0.465, 0.315)), rampa(nt, ruido(nt, coord(nt, "Object"), 13, 5, 0.65), 0.28, 0.62, (0.62, 0.58, 0.52), (1.04, 1.03, 1.0)), 0.9); L.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.72; b.inputs["Specular IOR Level"].default_value = 0.25
    bw = N.new("ShaderNodeBump"); bw.inputs["Strength"].default_value = 0.35; bw.inputs["Distance"].default_value = 0.0015; L.new(n, bw.inputs["Height"]); L.new(bw.outputs["Normal"], b.inputs["Normal"]); base_mats()[nome] = m; return m


def _corta_reto(o, p, n):
    """Corta a peça num plano e fecha o corte: a base chapada. Sai o lado para onde n aponta."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector(p), plane_no=Vector(n), clear_outer=True); b = [e for e in bm.edges if e.is_boundary]
    if b: bmesh.ops.holes_fill(bm, edges=b, sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); o.data.update(); return o


def _entalha(H, nome, filtro, p, n, extra=(), alca=None, voxel=0.0032, alisa=4, faces=2600):
    """Um pedaço do corpo vira talha: bloco fechado, em facetas de formão, com a base cortada reta no plano (p, n). alca = onde vai o pitão (sem isso, o meio do corte), que passa a ser a origem. Devolve a malha."""
    o = _malha_grupo(H, ["body"], nome, liso("tmp_v", 0.5), filtro); p, n = Vector(p), Vector(n); _corta_reto(o, p + n * 0.014, n); o = volume([o, *extra], voxel, nome, alisa); _corta_reto(o, p, n); d = o.modifiers.new("dec", "DECIMATE"); d.ratio = min(1.0, faces / max(1, 2 * len(o.data.polygons))); aplica(o); me = o.data
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); q = co[np.abs((co - np.array(p)) @ np.array(n)) < 0.002]; c = np.array(alca) if alca is not None else (q.min(0) + q.max(0)) / 2; me.vertices.foreach_set("co", (co - c).astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [False] * len(me.polygons)); me.materials.clear(); me.materials.append(_lenho()); me.update(); bpy.data.objects.remove(o); return me


VOTOS = [(0.31, 5.40, 2.36, "cabeca_a", 4), (0.80, 5.27, 2.40, "mao_L", -14), (1.21, 5.13, 2.24, "pe_R", 22), (0.53, 5.00, 2.46, "mao_R", 20), (0.97, 4.87, 2.30, "cabeca_b", -5), (0.27, 4.74, 2.40, "pe_L", -24), (0.72, 4.61, 2.44, "cabeca_a", 3), (1.21, 4.48, 2.44, "mao_R", -16), (0.48, 4.35, 2.26, "mao_L", 18), (0.98, 4.22, 2.42, "pe_L", 14), (0.27, 4.10, 2.32, "cabeca_b", 6), (0.62, 4.06, 2.44, "mao_R", 10), (1.22, 3.94, 2.40, "cabeca_a", -4), (0.45, 3.72, 2.42, "pe_R", -18), (0.91, 3.50, 2.32, "mao_L", -22), (0.28, 3.46, 2.38, "mao_R", 16), (0.70, 3.30, 2.36, "cabeca_b", 0)]      # x, y, altura do pitão, peça, quanto ela torceu no barbante


def promessas(teto=3.10):
    """Dezessete promessas de madeira clara, do tamanho de verdade, penduradas por barbante no teto do corredor: mãos, pés e cabeças. As cabeças têm nariz e boca, mas onde vão os olhos a madeira é lisa. Já nas medidas do corredor (origem no canto do cômodo)."""
    g = vazio(nome="promessas"); M = {}
    for k, sp, alt in (("a", dict(age=48, male=1.0, muscle=0.45, weight=0.45, height=0.5), 1.74), ("b", dict(age=36, male=0.0, muscle=0.35, weight=0.5, height=0.5), 1.64)):
        H = Corpo(sp, alt); junta_pes(H, 0.22); bracos_baixos(H, 0.16, 0.02, 0.985); [H.dedos(l, 0.02) for l in LADOS]; [_abre_dedos(H, l, 7, 0.05) for l in LADOS]; H.assenta(); c = _cats(); V = (R_BASE @ H.skin().T).T; cab = V[[i for i in c if c[i] == "head"]]; nq = H.junta("neck01", "tail"); ol = []
        for grupo in ("helper-l-eye", "helper-r-eye"): P = V[sorted({i for f_ in MH.base()["f"][grupo] for i in f_})]; q = (P.min(0) + P.max(0)) / 2; ol.append(bola(0.0195, q[0], q[1] - 0.0030, q[2] + 0.002, liso("tmp_v", 0.5), 1.42, 0.86, 1.18, seg=28))      # tapa a órbita: sobra só uma curva lisa entre a testa e a maçã do rosto
        t = cab[np.argmax(cab[:, 2])]; M["cabeca_" + k] = _entalha(H, "cabeca_" + k, lambda i: c[i] in ("head", "neck"), (nq.x, nq.y, nq.z - 0.012), (0, 0.25, -1), ol, (float(t[0]), float(t[1]), float(t[2]) + 0.001), faces=3400)
        if k == "b": continue
        for l, s in (("L", 1), ("R", -1)):
            w, a = H.junta("wrist." + l), H.junta("lowerarm01." + l); d = (a - w).normalized(); n = Vector(R_BASE @ H._palm(l)); M["giro_" + l] = 90 - math.degrees(math.atan2(n.y, n.x)); M["mao_" + l] = _entalha(H, "mao_" + l, lambda i, s=s: c[i] in ("hand", "larm") and H.V0[i][1] * s > 0, w + d * 0.045, d, voxel=0.0026, alisa=2); f_ = H.junta("foot." + l)
            M["pe_" + l] = _entalha(H, "pe_" + l, lambda i, s=s: c[i] in ("foot", "lleg") and H.V0[i][1] * s > 0, (f_.x, f_.y, 0.125), (0, 0, 1), voxel=0.003, alisa=3)
    bar = pano("barbante", (0.50, 0.44, 0.33), 0.8, 300, 0.2); fe = liso("pitao", (0.16, 0.155, 0.15), 0.4, 0.6, brilho=0.6)
    for x, y, z, qual, torce in VOTOS:
        o = bpy.data.objects.new("voto_" + qual, M[qual]); bpy.context.scene.collection.objects.link(o); o.parent = g; o.location = (x, y, z); cab = qual.startswith("cabeca"); o.rotation_euler[2] = rad(torce + (math.degrees(math.atan2(0.75 - x, -(6.85 - y))) if cab else M["giro_" + qual[-1]] if qual.startswith("mao") else 180))
        tubo([(x + 0.0075 * math.sin(k / 10 * 6.283), y, z + 0.0085 - 0.0085 * math.cos(k / 10 * 6.283)) for k in range(11)], 0.0017, fe, g, res=2); tubo([(x, y, z + 0.0155), (x + 0.002, y, (z + teto) / 2), (x, y, teto)], 0.0024, bar, g, res=2); tubo([(x, y, z + 0.022), (x + 0.007, y, z + 0.020), (x + 0.011, y - 0.002, z + 0.006)], 0.0020, bar, g, res=3)
    return g


def _fone(orelha, boca, fora, pai):
    """O fone do telefone preto encostado na orelha: o mesmo desenho do de mobilia.telefone. "fio_c" marca por onde sai o fio."""
    b = liso("baquelite", (0.018, 0.017, 0.017), 0.16, brilho=0.8); x = (Vector(boca) - Vector(orelha)).normalized(); z = Vector(fora); z = (z - x * z.dot(x)).normalized(); g = vazio(*(Vector(orelha) + x * 0.104 + z * 0.0245), 0, "fone", pai); g.rotation_mode = "QUATERNION"; g.rotation_quaternion = Matrix((x, z.cross(x), z)).transposed().to_quaternion(); g.scale = (1.12,) * 3
    tubo([(-0.088, 0, 0.0), (-0.045, 0, 0.020), (0.045, 0, 0.020), (0.088, 0, 0.0)], 0.0135, b, g); [torno([(0.026, -0.020), (0.030, -0.014), (0.026, 0.006), (0.010, 0.014)], s * 0.094, 0, -0.006, b, 20, g) for s in (-1, 1)]; vazio(0.106, 0, 0.004, 0, "fio_c", g); return g


def celia_fone():
    """Célia, 38 anos, em pé, o fone na orelha esquerda e um jornal dobrado na mão direita, ao longo da perna. Blusa e saia escuras, dos anos 90. O jornal é o objeto "jornal_c": a cena põe a página."""
    g = vazio(nome="celia_fone"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=38, male=0.0, muscle=0.35, weight=0.50, height=0.5), 1.63); junta_pes(H, 0.13); H.gira("upperleg01.R", (0, 1, 0), -5); H.gira("lowerleg01.R", (0, 1, 0), 9); H.gira("foot.R", (0, 1, 0), -4); H.gira("clavicle.L", (1, 0, 0), 7); H.assenta(); mira(H, (0.95, -0.22, 0.02), 7)
    c_ = _cats(); V = H.skin(); M_ = H.M["head"][:3, :3]; fr, la, ci = (_u(M_ @ np.array(a, float)) for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1))); ix = np.array([i for i in c_ if c_[i] == "head"]); q = V[ix]; o_ = q[np.argmax(q @ la)]; o_ = o_ + fr * 0.004 - la * 0.004; bo = o_ + fr * 0.112 - ci * 0.128 - la * 0.020; fo = _fone(H.pos(o_), H.pos(bo), R_BASE @ la, v)
    bpy.context.view_layer.update(); meio = fo.matrix_world @ Vector((0.004, 0, 0.022)); ax = _u(bo - o_); ded = _u(fr * 0.80 + ci * 0.55 - la * 0.10); _segura(H, "L", meio, ded, -la, 0.62, (0.55, 0.85, -0.45))
    S = H.joint("upperarm01.R"); H.braco("R", S + np.array([0.115, -0.085, -0.965 * _braco_len(H, "R")]), (-0.9, 0.45, 0)); _mao(H, "R", (0.10, 0.06, -1.0), (0.25, 1.0, 0.0), 0.42)
    pl = pele_mat("pele_celia", (0.52, 0.41, 0.34), 0.05); c = corpo_malha(H, pl); mt = _tecido("saia_c", (0.095, 0.092, 0.100), 0.12); d = _camisola(H, 0.40, 0.5, 0.75, 24, c, massa=0.24, pregas=0.026, franzido=0.010); veste(d, mt, 0.003, 1, v); _cos(d, T_.traje(H, "female_elegantsuit01", v, cima=(0.060, 0.056, 0.064), pecas=("cima",), suja=0.10, solta=0.003, liso_=0.80)[0]); bpy.data.objects.remove(c, do_unlink=True)
    H.gira("jaw", (0, 1, 0), 5); corpo_malha(H, pl, v, sem=T_.por_baixo("female_elegantsuit01")); olhos(H, v, 0.0, jeito="viva", para=(0.80, -0.30, -0.42)); omb = [tuple(H.junta("upperarm01." + l)) for l in LADOS]; carne.preso(H, cabelo_mat("cabelo_celia", (0.060, 0.038, 0.026), 0.4), v, cheio=2.2, raio=0.040, alto=0.16, mechas=3, fios=22); sapatos(H, v)
    p, e = _punho(H, "R"); f = Vector((0.10, -1, 0.0)).normalized(); l_ = Vector((1, 0.10, 0)).normalized(); W_, A_l = 0.235, 0.325      # o jornal desce da mão, a primeira página para a frente

    def folha(u, w, k=0.0): x = (u - 0.62) * W_; z = 0.028 - w * A_l; r = p + l_ * x + Vector((0, 0, z)) + f * (0.020 + k + 0.012 * math.sin(u * math.pi) + 0.035 * w * w); return tuple(r)
    j = grade("jornal_c", 14, 18, lambda u, w: folha(u, 1 - w), liso("jornal_prov", (0.62, 0.60, 0.54), 0.9), v, 0.0); [grade("jornal_v", 14, 18, lambda u, w, k=k: folha(u, 1 - w, -0.0035 * k - 0.004 * math.sin(w * 3 + k)), liso("jornal_b", (0.52, 0.50, 0.45), 0.9), v, 0.0015) for k in (1, 2, 3)]; return g


def ela_dobrada():
    """Ela, dobrada (assim mesmo com 2,20 m de altura) por cima de quem está na frente (0,62 m adiante, 0,11 m para a esquerda dela): os braços compridos abertos dos dois lados, as mãos na altura do ombro, sem encostar. O rosto levantado para a câmera."""
    g = vazio(nome="ela_dobrada"); H = Corpo(VELHA, 1.74); _alonga_ela(H); [H.alongar(f"{o}.{l}", f) for l in LADOS for o, f in (("upperarm01", 1.30), ("upperarm02", 1.30), ("lowerarm01", 1.38), ("lowerarm02", 1.38))]; junta_pes(H, 0.19); H.gira("spine05", (0, 1, 0), 24); H.gira("spine03", (0, 1, 0), 24); H.gira("spine02", (0, 1, 0), 26); H.gira("neck01", (0, 1, 0), 8)
    H.assenta()
    for _ in range(2): V = H.skin()[MH.B_body_idx()]; dz = 2.20 - float(V[:, 2].max()); q = float(H.joint("upperleg01.L")[2]); k = (q + dz) / q; [H.alongar(f"{o}.{l}", k) for l in LADOS for o in ("upperleg01", "upperleg02", "lowerleg01", "lowerleg02")]; H.assenta()
    for l, y, z in (("L", 0.545, 1.50), ("R", -0.285, 1.40)): s = 1 if l == "L" else -1; H.braco(l, np.array([0.56, y, z]), (-0.35, 1.0, 0.25)); _mao(H, l, (0.62, -s * 0.30, -0.72), (0.15, -s * 1.0, -0.15), 0.10); _abre_dedos(H, l, 9, 0.12)
    pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6); c = corpo_malha(H, pl); cam = _camisola(H, 0.62, 0.55, 0.85, 32, c, massa=0.2); veste(cam, camisola_mat(), 0.004, 1, g); bpy.data.objects.remove(c, do_unlink=True); mira(H, (0.95, -0.02, 0.24), 13); _grito(H, 9, 1.15); arregala(H, 0.9); v = vazio(nome="v0", pai=g); corpo_malha(H, pl, v); _olhos_ocos(H, v, 9.0)
    omb = [tuple(H.junta("upperarm01." + l)) for l in LADOS]; cabelo(H, cabelo_mat("grisalho", (0.17, 0.165, 0.155)), 1000, (0.24, 0.40), 0.0042, 24, False, 5, v, [(omb[0], 0.08), (omb[1], 0.08)], queda=0.95, volume_=0.008); return g


def doze_olhos():
    """O Doze sentado no chão de pernas cruzadas, o tronco reto, as duas mãos espalmadas nos olhos e os cotovelos para os lados: embaixo deles aparece o número no peito. O rosto levantado para a câmera."""
    g = vazio(nome="doze_olhos"); v = vazio(nome="v0", pai=g); H = Corpo(HOMEM, 1.76); _de_indio(H, 50); H.gira("spine05", (0, 1, 0), 3); H.gira("neck01", (0, 1, 0), -5); mira(H, (0.92, 0.0, 0.38), 0); _nos_olhos(H, 1.0, 11, (0.15, 1.0, -0.62)); _uniforme(H, v, tom=1.7); return g


def _de_pe(H, dist=0.15, abre=0.08, frente=0.03): junta_pes(H, dist); bracos_baixos(H, abre, frente, 0.985); [H.dedos(l, 0.30) for l in LADOS]; H.assenta()


def rosa_costas():
    """Rosa em pé, feita para se ver de costas: vestido escuro até o chão, coque."""
    g = vazio(nome="rosa_costas"); v = vazio(nome="v0", pai=g); H = rosa_corpo(1.62); H.gira("spine02", (0, 1, 0), 5); _de_pe(H, 0.13); veste_rosa(H, g, v, lambda h: h.gira("neck01", (0, 1, 0), 9), False, barra=0.045); return g


def albertina_costas():
    """Albertina velha em pé, de camisola, o cabelo branco solto até o meio das costas; um pouco curvada, descalça."""
    g = vazio(nome="albertina_costas"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=79, male=0.0, muscle=0.15, weight=0.25, height=0.45), 1.55); H.gira("spine05", (0, 1, 0), 7); H.gira("spine02", (0, 1, 0), 13); _de_pe(H, 0.14); pl = pele_mat("pele_defunto", (0.60, 0.57, 0.54), 0.55, 0.45); c = corpo_malha(H, pl); cam = _camisola(H, 0.17, 0.92, 0.95, 30, c, massa=0.2); veste(cam, camisola_mat("camisola_alb", (0.60, 0.575, 0.52), 0.45), 0.003, 1, v); bpy.data.objects.remove(c, do_unlink=True); H.gira("neck01", (0, 1, 0), 8); corpo_malha(H, pl, v)
    omb = [tuple(H.junta("upperarm01." + l)) for l in LADOS]; k = tuple(H.junta("spine02") + Vector((0, -0.02, 0.02))); cabelo(H, _finos_brancos(), 1300, (0.52, 0.70), 0.0042, 28, False, 7, v, [(omb[0], 0.088), (omb[1], 0.088), (k, 0.150)], queda=0.9, volume_=0.012); return g


def olavo_costas():
    """Olavo em pé, de camisa clara e suspensório, feito para se ver de costas."""
    g = vazio(nome="olavo_costas"); v = vazio(nome="v0", pai=g); H = olavo_corpo(1.74); H.gira("spine02", (0, 1, 0), 4); _de_pe(H, 0.17); H.gira("neck01", (0, 1, 0), 7); veste_olavo(H, g, v); return g


def doze_costas():
    """O Doze em pé, de uniforme e boné, feito para se ver de costas. "costas_n" marca onde vai o nome da firma."""
    g = vazio(nome="doze_costas"); v = vazio(nome="v0", pai=g); H = Corpo(HOMEM, 1.79); H.gira("spine02", (0, 1, 0), 4); _de_pe(H, 0.17); H.gira("neck01", (0, 1, 0), 7); _uniforme(H, v, numero=False); _peito(H, v, "spine02", "costas_n", True); return g


# ── Quarto do Davi ─────────────────────────────────────────────────
def _de_indio(H, abre=50, cai=0.10, pes=(0.30, 0.13)):
    """Sentado no chão de pernas cruzadas: a canela esquerda na frente da direita."""
    for l, s, fx in (("L", 1, pes[0]), ("R", -1, pes[1])):
        a = math.radians(abre); u, k, f = "upperleg01." + l, "lowerleg01." + l, "foot." + l; H.rotate(u, MH._between(H.joint(k) - H.joint(u), _u((math.cos(a), s * math.sin(a), -cai)))); q = H.joint(k); e = H.V0[:, 2].max() / 1.7; H.rotate(k, MH._between(H.joint(f) - q, _u(np.array([fx * e + H.joint(u)[0], -s * 0.05 * e, q[2] - 0.045 * e]) - q))); H.rotate(f, MH._between(H.joint(f, "tail") - H.joint(f), _u((0.50, -s * 0.85, -0.10))))
    H.assenta(); _leva(H, -float(H.joint("root")[0]), -float(H.joint("root")[1]))


def _nos_olhos(H, k=1.0, abre=9, cotovelo=(0.45, 0.85, -0.9)):
    """As duas mãos espalmadas nos olhos, os dedos para a testa. k = tamanho do corpo em relação a um adulto."""
    T = H.M["head"]; f, la, u = (_u(T[:3, :3] @ np.array(a, float)) for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
    for l, s, (e, r) in zip(LADOS, (1, -1), sorted(carne._olhos0(H), key=lambda q: -q[0][1])): e = T[:3, :3] @ e + T[:3, 3]; d = _u(u * 0.95 - la * s * 0.20 - f * 0.22); H.braco(l, e + (f * 0.040 + la * s * 0.020 - d * 0.082) * k, cotovelo); _mao(H, l, d, -f * 0.95 - la * s * 0.12, 0.06); _abre_dedos(H, l, abre, 0.10)


def davi_tenda():
    """Davi de pernas cruzadas, com as duas mãos nos olhos. Só serve para fazer a sombra na cabana."""
    g = vazio(nome="davi_tenda"); v = vazio(nome="v0", pai=g); H = Corpo(GURI, 1.27); _de_indio(H, 52); H.gira("spine05", (0, 1, 0), 8); H.gira("spine02", (0, 1, 0), 7); _nos_olhos(H, 0.74, 9, (0.15, 1.0, -0.55)); _pijama(H, v); carne.curto(H, cabelo_mat("cabelo_davi", (0.050, 0.034, 0.024), 0.4), v, comp=(0.030, 0.055)); return g


def _fecha(o):
    """Tampa os buracos da malha, para virar bloco fechado."""
    bm = bmesh.new(); bm.from_mesh(o.data); b = [e for e in bm.edges if e.is_boundary]
    if b: bmesh.ops.holes_fill(bm, edges=b, sides=0)
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); o.data.update(); return o


def _casco(P, nome="casco"):
    """O menor volume que abraça os pontos: o pano esticado de um joelho ao outro."""
    me = bpy.data.meshes.new(nome); bm = bmesh.new(); [bm.verts.new(tuple(p)) for p in P]; r = bmesh.ops.convex_hull(bm, input=bm.verts[:]); fora = [v for v in {*r["geom_interior"], *r["geom_unused"]} if isinstance(v, bmesh.types.BMVert) and v.is_valid]; bmesh.ops.delete(bm, geom=fora, context="VERTS"); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free(); return _novo_obj(nome, me)


def _novo_obj(nome, me): o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); return o


def _pontos(H, partes, passo=5): c = _cats(); V = (R_BASE @ H.skin().T).T; return V[[i for i in c if c[i] in partes]][::passo]


def _manto(H, c, casco, tira=None, manga=0.92, quadros=18, voxel=0.0135, folga=0.030, raio=(0.082, 0.078, 0.088), massa=0.30, chao=True, dobra=0.08, gola=None):
    """Roupa larga de quem está dobrado no chão: o tronco, as mangas e um casco por cima das pernas viram um volume só, que depois cai no corpo. tira(p, n) abre a barra."""
    ct = _cats(); sL, sR = H.junta("upperarm01.L"), H.junta("upperarm01.R"); zt = max(sL.z, sR.z); pecas = [_fecha(_malha_grupo(H, ["body"], "tronco_m", liso("tmp_v", 0.5), lambda i: ct[i] in ("torso", "hips"), folga)), casco]; fim = []
    for l in LADOS: a, b, w = H.junta("upperarm01." + l), H.junta("lowerarm01." + l), H.junta("wrist." + l); pecas += [segmento(a, b, raio[0], raio[1]), segmento(b, b + (w - b) * manga, raio[1], raio[2])]; fim.append((b, w))
    g = volume(pecas, voxel, "manto", 4)

    def abre(p, n):
        if tira and tira(p, n): return True
        if (p - gola[0]).length < gola[1] if gola else p.z > zt + 0.060 and n.z > 0.5: return True
        return False
    recorta(g, abre); [corta(g, b + (w - b) * manga, w - b, 3 + 2 * k) for k, (b, w) in enumerate(fim)]; col = [c]      # a boca das mangas: peças 3 e 5
    if chao: col.append(caixa(4, 4, 0.04, 0, 0, -0.041, None, 0))
    if quadros: simula(g, col, quadros, lambda co: 1.0 if co.z > zt + 0.005 else 0.0, massa=massa, tensao=14, dobra=dobra, folga=0.008, atrito=12.0)
    if chao: bpy.data.objects.remove(col[-1], do_unlink=True)
    return g


def ela_tenda():
    """Ela agachada, os joelhos na altura dos ombros, debruçada para a frente: a mão esquerda, comprida, espalmada no lençol da cabana, que desce inclinado (0,65 m à frente, 0,90 m do chão); a outra no joelho. O rosto virado um pouco para a esquerda dela. Origem entre os pés."""
    g = vazio(nome="ela_tenda"); v = vazio(nome="v0", pai=g); H = Corpo(VELHA, 1.92); _alonga_ela(H); [H.alongar(f"{o}.{l}", 1.26) for l in LADOS for o in ("upperleg01", "upperleg02", "lowerleg01", "lowerleg02")]; senta(H, 122, 140, 13); H.gira("spine05", (0, 1, 0), 14); H.gira("spine03", (0, 1, 0), 12); H.gira("spine02", (0, 1, 0), 14); H.gira("neck01", (0, 1, 0), 12); H.assenta(); q = (H.joint("foot.L") + H.joint("foot.R")) / 2; _leva(H, -float(q[0]) - 0.05, -float(q[1]))
    H.braco("L", np.array([0.584, 0.017, 0.834]), (-0.1, 1.0, -0.5)); _mao(H, "L", (0.392, -0.208, 0.896), (0.791, -0.420, -0.444), 0.03); _abre_dedos(H, "L", 12, 0.0); j = H.joint("lowerleg01.R"); H.braco("R", np.array([j[0] + 0.02, j[1] + 0.01, j[2] + 0.115]), (-0.5, 0.35, -0.7)); _mao(H, "R", (0.75, 0.05, -0.62), (0.1, 0.1, -1.0), 0.18)      # a palma deitada na inclinação do lençol
    pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6); c = corpo_malha(H, pl); Q = _pontos(H, ("lleg",)); P = np.concatenate([_pontos(H, ("uleg", "hips")), Q[Q[:, 2] > 0.27]]); m_ = P.mean(0); B = np.stack([m_[0] + (P[:, 0] - m_[0]) * 1.12, m_[1] + (P[:, 1] - m_[1]) * 1.10, P[:, 2] * 0 - 0.16], 1); P = np.concatenate([P + (P - m_) / np.linalg.norm(P - m_, axis=1, keepdims=True) * 0.045, B])
    barra = lambda y: 0.22 - 0.12 * max(0.0, min(1.0, (y + 0.02) / 0.18))                # a barra: no fim da canela na frente, quase no chão atrás
    cam = _manto(H, c, _casco(P), lambda p, n: p.z < barra(p.y), 0.50, 26, raio=(0.086, 0.078, 0.082), massa=0.26, dobra=0.04, gola=(H.junta("neck01").lerp(H.junta("head"), 0.40), 0.088), voxel=0.015); veste(cam, camisola_mat("camisola_tenda", (0.27, 0.258, 0.235), 0.70), 0.003, 1, v); bpy.data.objects.remove(c, do_unlink=True); mira(H, (0.90, 0.42, 0.02), -6); _grito(H, 10, 1.15); arregala(H, 0.9); corpo_malha(H, pl, v); _olhos_ocos(H, v, 0.0)
    omb = [tuple(H.junta("upperarm01." + l)) for l in LADOS]; cabelo(H, _finos_brancos(), 1100, (0.42, 0.66), 0.0042, 26, False, 5, v, [(omb[0], 0.09), (omb[1], 0.09), (tuple(H.junta("spine02")), 0.13)], queda=0.92, volume_=0.008); return g


def _tomba_topo(o, pivo, rx, rz, z0, z1):
    """Vira o alto da malha (a cabeça do capuz) sem mexer nos ombros: o giro cresce de z0 a z1."""
    p0 = Vector(pivo)
    for q in o.data.vertices:
        t = max(0.0, min(1.0, (q.co.z - z0) / (z1 - z0))); t = t * t * (3 - 2 * t)
        if t > 0: q.co = p0 + Matrix.Rotation(rad(rz * t), 3, "Z") @ Matrix.Rotation(rad(rx * t), 3, "X") @ (q.co - p0)
    o.data.update(); return o


def lavador_chao(sobe=-24, vira=-9):
    """Um Lavador sentado no chão de pernas cruzadas, a capa espalhada em volta, as mãos de luva clara dos dois lados do que ele tem no colo (0,34 m à frente, a uns 0,20 m do chão; entre elas cabem 0,46 m). A máscara de boca costurada levantada para a câmera, um pouco de lado."""
    g = vazio(nome="lavador_chao"); H = Corpo(dict(age=45, male=1.0, muscle=0.45, weight=0.45, height=0.6), 1.80); _de_indio(H, 50); H.gira("spine05", (0, 1, 0), 9); H.gira("spine02", (0, 1, 0), 10); H.gira("neck01", (0, 1, 0), 6); ce = camisola_mat("lona_lavador", (0.225, 0.225, 0.215), 0.85)
    for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([0.290, s * 0.365, 0.262]), (-0.5, 1.0, -0.1)); _mao(H, l, (0.42, -s * 0.80, -0.22), (0.10, -s * 0.62, -0.70), 0.30)
    c = corpo_malha(H, pele_mat()); P = _pontos(H, ("uleg", "lleg", "foot", "hips")); m_ = P.mean(0); R_ = np.linalg.norm(P - m_, axis=1, keepdims=True); E = P[P[:, 2] < 0.20] - m_; E[:, 2] = 0; barra = m_ + E * (1.0 + 0.13 / np.maximum(0.10, np.linalg.norm(E, axis=1, keepdims=True))); barra[:, 2] = 0.004; q0 = P[P[:, 2] < 0.20]; meio = m_ + E * (1.0 + 0.05 / np.maximum(0.10, np.linalg.norm(E, axis=1, keepdims=True))); meio[:, 2] = 0.05; casco = _casco(np.concatenate([P + (P - m_) / R_ * 0.026, meio, barra]))
    cam = _manto(H, c, casco, lambda p, n: n.z < -0.6 and p.z < 0.05, 0.90, 18, folga=0.080, raio=(0.090, 0.088, 0.105), massa=0.30, dobra=0.10); hd = H.junta("head"); om = (H.junta("upperarm01.L") + H.junta("upperarm01.R")) / 2; q = hd + Vector((0, 0.0, 0.10))
    cz = funil((0, 0), [(om.z - 0.26, 0.330, 0.240, om.x, om.y + 0.005), (om.z - 0.14, 0.320, 0.222, om.x, om.y), (om.z - 0.02, 0.285, 0.190, om.x, om.y), (om.z + 0.045, 0.190, 0.150, om.x, (om.y + q.y) / 2), (q.z - 0.115, 0.126, 0.140, q.x, q.y + 0.01), (q.z + 0.01, 0.136, 0.158, q.x, q.y + 0.014), (q.z + 0.10, 0.116, 0.150, q.x, q.y + 0.034), (q.z + 0.160, 0.045, 0.085, q.x, q.y + 0.070)], 64, sobe=4, pregas=0.012); cz = volume([cz], 0.0125, "capuz", 4)
    recorta(cz, lambda p, n: (p.y < q.y - 0.045 and ((p.x - q.x) / 0.098) ** 2 + ((p.z - (q.z - 0.010)) / 0.145) ** 2 < 1) or (n.z < -0.6 and p.z < om.z - 0.20)); _alisa_beira(cz, 24); pv = Vector((q.x, q.y + 0.045, q.z - 0.13)); _tomba_topo(cz, pv, sobe, vira, om.z + 0.02, q.z - 0.06); veste(cam, ce, 0.004, 1, g); veste(cz, ce, 0.007, 1, g)
    cab = vazio(*pv, 0, "cab_lav", g); cab.rotation_euler = (rad(sobe), 0, rad(vira)); d = q - pv; bola(0.1, d.x, d.y + 0.034, d.z + 0.058, ce, 1.0, 1.32, 0.95, cab).name = "manto_alto"; ms = camisola_mat("mascara_lav", (0.50, 0.485, 0.44), 0.45); ln = liso("linha_m", (0.018, 0.016, 0.015), 0.7)

    def rosto(u, w, sai=0.0):
        a = (u - 0.5) * 2.5; b = (w - 0.5) * 2.45; x = math.sin(a) * math.cos(b) * 0.094; z = math.sin(b) * 0.150; y = -math.cos(a) * math.cos(b) * 0.112; nz = 0.017 * math.exp(-((x / 0.017) ** 2 + ((z + 0.012) / 0.035) ** 2)); ob = 0.012 * sum(math.exp(-(((x - s * 0.034) / 0.02) ** 2 + ((z - 0.026) / 0.017) ** 2)) for s in (-1, 1)); return (d.x + x, d.y - 0.018 + y - nz + ob - sai, d.z - 0.012 + z)
    grade("mascara", 40, 44, rosto, ms, cab, 0.003); vb = 0.5 + math.asin(-0.066 / 0.150) / 2.45; ub = lambda x: 0.5 + math.asin(max(-1, min(1, x / (0.094 * math.cos((vb - 0.5) * 2.45))))) / 2.5; tubo([rosto(ub(-0.043 + 0.086 * k / 12), vb + 0.006 * math.sin(k * 1.1), 0.003) for k in range(13)], 0.0040, ln, cab)
    for k in range(9): x = -0.040 + 0.010 * k; tubo([rosto(ub(x - 0.002), vb + 0.050, 0.003), rosto(ub(x), vb, 0.006), rosto(ub(x + 0.002), vb - 0.050, 0.003)], 0.0028, ln, cab, res=3)
    lu = pano("luva_clara", (0.56, 0.54, 0.48), 0.4, 120, 0.3); roupa(H, "luva", ("hand",), lu, 0.006, 0, 0.1, g, None, 1); bpy.data.objects.remove(c, do_unlink=True); return g
