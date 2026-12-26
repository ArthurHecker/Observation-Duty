"""Quem aparece no Quarto da Vó (rodada 7). Cada função é uma figura (build/figuras/<nome>.blend): a pose e o que é só dela; corpo, pele e roupa vêm de carne.py, gente.py e gente4.py.
No esqueleto a frente é +X e a esquerda +Y; na cena a frente é −Y e os pés ficam em z = 0."""
from gente import *
from gente import _camisola, _braco_len, _alonga_ela
from gente2 import roupa, _cats
from gente3 import _leva, _sob_pano, _grito
from gente4 import _calcos
from gente5a import _deitada, _bv, DEITA
from gente5b import _mao, _bainha
import carne

FIGURAS = "vo_rosto vo_papel vo_comprida vo_cinco"


def _de(H, *partes):
    """Os pontos do corpo (n × 3, no esqueleto) dessas partes."""
    c = _cats(); return H.skin()[np.array([i for i in c if c[i] in partes])]


# ── o molde do rosto ────────────────────────────────────────────────
def vo_rosto():
    """Só a cabeça dela, de boca escancarada. Não aparece nunca: é o molde do rosto que empurra um pano (o do retrato e o da cúpula do abajur). O meio dos olhos na origem, de frente para −Y; a propriedade "boca" diz onde ficou a boca."""
    g = vazio(nome="vo_rosto"); v = vazio(nome="v0", pai=g); H = Corpo(VELHA, 1.66); _grito(H, 31, 1.30); ca = _cats(); c = corpo_malha(H, pele_mat(), v, sem={i for i in ca if ca[i] not in ("head", "neck")}); B = MH.base(); S = H.skin(); meio = lambda *q: np.mean([S[sorted({i for f in B["f"][k] for i in f})].mean(0) for k in q], 0)
    o = meio("helper-l-eye", "helper-r-eye"); Q = pontos(c) - R_BASE @ o; poe_pontos(c, Q); de = [k for k in B["f"] if "teeth" in k]; b = R_BASE @ (meio(*de) - o if de else np.array([0.0, 0.0, -0.10])); g["boca"] = [float(x) for x in b]
    print("ROSTO boca", np.round(b, 3), "nariz y %.3f" % float(Q[:, 1].min()), "topo %.3f" % float(Q[:, 2].max()), "dentes", de); return g


# ── a comprida ──────────────────────────────────────────────────────
def vo_comprida():
    """Ela deitada de costas no assoalho, comprida demais (uns 2,6 m): a cabeça afundada num travesseiro, que vem junto, o cabelo grisalho espalhado nele, os braços ao longo do corpo, a camisola até as canelas, os pés descalços.
    A sola dos pés em y = 0 e a cabeça para +Y; as costas em z = 0. O rosto e os olhos virados para a câmera, à direita dela, atrás e no alto."""
    g = vazio(nome="vo_comprida"); v = vazio(nome="v0", pai=g); H = Corpo(VELHA, 1.74); _alonga_ela(H)
    for o, f in (("upperleg01", 1.34), ("upperleg02", 1.34), ("lowerleg01", 1.36), ("lowerleg02", 1.36), ("upperarm01", 1.26), ("upperarm02", 1.26), ("lowerarm01", 1.32), ("lowerarm02", 1.32)): [H.alongar(f"{o}.{l}", f) for l in LADOS]
    for o, f in (("spine04", 1.10), ("spine03", 1.12), ("spine02", 1.10), ("neck01", 1.15), ("neck02", 1.20)): H.alongar(o, f)
    junta_pes(H, 0.13)
    for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); H.braco(l, S + np.array([0.05, s * 0.095, -0.985 * _braco_len(H, l)]), (-1.0, 0.25, 0)); H.dedos(l, 0.14)
    H.assenta(); pl = pele_mat(); c = corpo_malha(H, pl); cam = _camisola(H, 0.44, 0.62, 0.42, 26, c, massa=0.24); bpy.data.objects.remove(c, do_unlink=True)
    P = pontos(cam) @ (R_BASE @ DEITA @ R_BASE.T).T; _deitada(H); d = np.array([0.0, -float(H.joint("root")[1]), 0.006 - float(_de(H, "torso", "hips")[:, 2].min())]); _leva(H, *d); P = P + R_BASE @ d
    q = (R_BASE @ _de(H, "uleg", "lleg").T).T                                           # a saia caiu com ela em pé: deitada, o sino murcha por cima das pernas
    for k in range(len(P)):
        if P[k, 1] < float(H.junta("upperleg01.L").y):
            w = q[(np.abs(q[:, 1] - P[k, 1]) < 0.05) & (np.abs(q[:, 0] - P[k, 0]) < 0.05)]; alto = float(w[:, 2].max()) + 0.012 if len(w) else 0.010; P[k, 2] = alto + max(0.0, P[k, 2] - alto) * 0.30 if P[k, 2] > alto else P[k, 2]
    P[:, 2] = np.maximum(P[:, 2], 0.004); poe_pontos(cam, P); veste(cam, camisola_mat(), 0.004, 1, v)
    H.gira("neck01", (0, 1, 0), 8); H.gira("neck02", (1, 0, 0), 8); H.gira("head", (0, 1, 0), -26); H.gira("head", (1, 0, 0), 15); H.gira("jaw", (0, 1, 0), 9)
    for _ in range(14):                                                                # a nuca não pode afundar no chão
        if float(_de(H, "head")[:, 2].min()) >= 0.026: break
        H.gira("neck01", (0, 1, 0), 2.0); H.gira("head", (0, 1, 0), -1.6)
    arregala(H, 1.35); c = corpo_malha(H, pl, v, sem=_sob_pano(H, 0.0, 0.5)); olhos(H, v, 0.0, jeito="ela", fundo=0.18, para=(-0.46, -0.34, 0.82)); cab = (R_BASE @ _de(H, "head").T).T; cx, cy = float(cab[:, 0].mean()), float((cab[:, 1].min() + cab[:, 1].max()) / 2); bv = _bv(c)

    def fronha(x, y): return 0.010 + 0.112 * (max(0.0, 1 - abs((x - cx) / 0.36) ** 3.4) * max(0.0, 1 - abs((y - cy - 0.03) / 0.245) ** 3.4)) ** 0.55 + 0.006 * math.sin(x * 23 + y * 9) * math.sin(y * 31)

    def trav(u, w):
        x, y = cx + (u - 0.5) * 0.72, cy + 0.03 + (w - 0.5) * 0.49; h = bv.ray_cast(Vector((x, y, -0.5)), Vector((0, 0, 1)))[0]; return x, y, min(fronha(x, y), max(0.006, h.z - 0.005)) if h else fronha(x, y)
    grade("travesseiro", 60, 44, trav, pano("fronha_v", (0.72, 0.70, 0.65), 0.4, 90, 0.25), v, 0.004)
    cabelo(H, cabelo_mat("grisalho", (0.17, 0.165, 0.155)), 1300, (0.50, 0.82), 0.0042, 26, False, 5, v, (), queda=0.95, volume_=0.008); rng = np.random.default_rng(4)
    for o in filhos(v):                                                                # o que cairia para dentro do travesseiro se espalha por cima dele
        if o.type != "CURVES": continue
        Q = pontos(o).astype(float); m = max(1, int(o.get("fio", 1))); fio = np.arange(len(Q)) // m; ang = np.arctan2(Q[:, 1] - cy, Q[:, 0] - cx) + rng.normal(0, 0.35, fio.max() + 1)[fio]; ch = np.array([fronha(a, b) for a, b in Q[:, :2]]); f = np.maximum(0.0, ch + 0.010 - Q[:, 2]); Q[:, 0] += np.cos(ang) * f * 0.85; Q[:, 1] += np.sin(ang) * f * 0.85
        ch = np.array([fronha(a, b) for a, b in Q[:, :2]]); s = 0.006 + 0.012 * np.abs(np.sin(fio * 1.7)); Q[:, 2] = np.where(f > 0, ch + s, np.maximum(Q[:, 2], ch + s)); poe_pontos(o, Q)
    print("COMPRIDA altura %.2f" % float(cab[:, 1].max()), "cabeça", round(cx, 3), round(cy, 3), "nuca %.3f" % float(cab[:, 2].min())); return g


# ── a do papel de parede ────────────────────────────────────────────
def vo_papel():
    """Uma mulher em pé, de costas para a parede: vestido até o chão, de gola alta e manga comprida, e um lenço que esconde o cabelo. Só o rosto e as mãos ficam de fora, as palmas para trás, encostadas na parede dos dois lados do quadril.
    A cena põe o papel de parede no pano (objetos que começam com papel_). A parede passa em y = 0,15."""
    g = vazio(nome="vo_papel"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=61, male=0.0, muscle=0.15, weight=0.28, height=0.5), 1.55); junta_pes(H, 0.14); H.assenta(); mt = pano("papel_pano", (0.45, 0.40, 0.30), 0.3, 120, 0.2)
    for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); H.braco(l, np.array([-0.075, s * 0.285, S[2] - 0.93 * _braco_len(H, l)]), (-0.6, 0.9, 0.0)); _mao(H, l, (-0.10, s * 0.30, -1.0), (-1.0, 0.0, 0.05), 0.06)
    pl = pele_mat("pele_defunto", (0.64, 0.60, 0.57), 0.5); c = corpo_malha(H, pl); pe = _calcos(H); d = _camisola(H, 0.02, 1.80, 0.62, 28, c, fixos=pe, massa=0.24, pregas=0.030, franzido=0.012); [bpy.data.objects.remove(o, do_unlink=True) for o in (c, *pe)]; d.name = "papel_vestido"; veste(d, mt, 0.003, 1, v); _bainha(g, ("papel_vestido",), 0.012)
    mira(H, (0.95, 0.03, 0.31), 7); arregala(H, 1.35); H.gira("jaw", (0, 1, 0), 2); V0 = H.V0; B = MH.base(); ca = _cats(); ez = np.mean([V0[sorted({i for f in B["f"][q] for i in f})].mean(0) for q in ("helper-l-eye", "helper-r-eye")], 0); hd = V0[[i for i in ca if ca[i] == "head"]]; alto = float(hd[:, 2].max() - ez[2]); xm = float(hd[:, 0].min() + hd[:, 0].max()) / 2
    roupa(H, "papel_gola", ("neck",), mt, 0.011, 0.002, 0.04, v); le = roupa(H, "papel_lenco", ("head", "neck"), mt, 0.014, 0.0, 0.05, v, lambda i: V0[i][0] < xm + 0.016 or V0[i][2] > ez[2] + alto * 0.52, 1); le.modifiers["lis"].iterations = 24
    corpo_malha(H, pl, v, sem={i for i in ca if ca[i] in ("torso", "hips", "uleg", "lleg", "foot", "uarm")}); olhos(H, v, 0.0, jeito="viva", fundo=0.12, para=(0.95, 0.03, 0.31)); print("PAPEL costas %.3f" % float(-_de(H, "torso", "hips")[:, 0].min()), "mão", np.round(H.joint("wrist.L"), 3), "topo %.2f" % float(_de(H, "head")[:, 2].max())); return g


# ── os que não voltaram ─────────────────────────────────────────────
CINCO = [(dict(age=33, male=1.0, muscle=0.40, weight=0.38, height=0.5), 1.76, (0.045, 0.036, 0.028), 0.0, 4, -7), (dict(age=58, male=1.0, muscle=0.35, weight=0.52, height=0.5), 1.74, (0.30, 0.29, 0.27), 0.45, -5, 6), (dict(age=60, male=0.0, muscle=0.25, weight=0.34, height=0.5), 1.62, (0.34, 0.33, 0.31), 0.0, 2, 3), (dict(age=45, male=1.0, muscle=0.45, weight=0.30, height=0.5), 1.78, (0.060, 0.048, 0.036), 0.15, -3, -5), (dict(age=71, male=1.0, muscle=0.25, weight=0.22, height=0.5), 1.70, (0.55, 0.54, 0.51), 0.55, 6, 8)]
PASSO5 = 0.31                                                                          # de um rosto ao outro


def vo_cinco():
    """Cinco vigias deitados de costas, um ao lado do outro: só a cabeça, o pescoço e a gola do uniforme (o resto fica debaixo da colcha, que é da cena). A base do pescoço em y = 0, a cabeça para +Y, a nuca em z = 0; de x = −0,62 a +0,62, um a cada 0,31 m.
    v0 = todos à mostra. Os olhos bem abertos, virados para a câmera do quarto (com rz = −90 e origem em (1.20, 1.52))."""
    g = vazio(nome="vo_cinco"); v = vazio(nome="v0", pai=g); un = pano("gola_uniforme", (0.060, 0.062, 0.068), 0.35, 110, 0.25)
    for k, (sp, alt, cor, careca, tomba, vira) in enumerate(CINCO):
        H = Corpo(sp, alt); x = (k - 2) * PASSO5; ca = _cats(); V0 = H.V0; zn = float(H.J[H.bones["neck01"]["head"]][2]); _deitada(H); n = H.joint("neck01"); _leva(H, -float(n[0]), x - float(n[1]), 0)
        H.gira("neck01", (0, 1, 0), 5); H.gira("head", (0, 0, 1), tomba); H.gira("head", (1, 0, 0), vira); H.gira("jaw", (0, 1, 0), (2, 5, 1, 6, 4)[k]); _leva(H, 0, 0, -float(_de(H, "head")[:, 2].min())); arregala(H, 1.55)
        p = Vector((1.38, 1.52 - x, 0.80)); w = Vector((0.32, 0.30, 2.90)) - p; w = w.normalized(); para = (-w.x, -w.y, w.z)                        # do quarto para o esqueleto: rz = −90 na cena e depois R_BASE
        sem = {i for i in ca if V0[i][2] < zn - 0.10 or abs(V0[i][1]) > 0.135 and ca[i] != "head"}; pl = pele_mat("pele_defunto", (0.64, 0.60, 0.57), 0.55); corpo_malha(H, pl, v, sem=sem); olhos(H, v, 0.0, jeito="viva", fundo=0.10, para=para)
        go = roupa(H, "gola_v", ("neck", "torso"), un, 0.013, 0.003, 0.05, v, lambda i: abs(V0[i][1]) < 0.13 and zn - 0.10 < V0[i][2] < zn + 0.035, 1); go.modifiers["lis"].iterations = 12; mc = cabelo_mat("cab_cinco%d" % k, cor, 0.4)
        carne.preso(H, mc, v, 9000, cheio=1.4) if sp["male"] < 0.5 else carne.curto(H, mc, v, 7000, careca=careca, semente=4 + k)
    return g
