"""Quem aparece na Sala (CAM 2, rodada 7). Cada função é uma figura (build/figuras/<nome>.blend). As poses ficam em _pose_*, sem malha nenhuma; corpo, pele e roupa vêm de carne.py, trajes.py e gente4.py.
No esqueleto a frente é +X e a esquerda +Y; na cena a frente é −Y."""
from gente import *
from gente import _braco_len, _camisola
from gente2 import _cats, _dedos_beira
from gente3 import _leva, _camisola_pose, _passo
from gente4 import olavo_corpo, veste_olavo, sapatos, _tecido, _cos
from gente5a import _rosto
from gente5b import _mao, _abre_dedos, _finos_brancos, _no_chao
from gente7_guarita import cara
from base import pano
import copy
import carne
import trajes as T_

FIGURAS = "sala_rosto sala_casal sala_dobrada sala_velha sala_pernas"


def _so(H, *partes): c = _cats(); return {i for i in c if c[i] in partes}


def _cal(): return pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6)


# ── o rosto no mostrador ───────────────────────────────────────────
def _pose_rosto(t):
    """t = 0 olhos fechados, 1 bem abertos. O meio dos olhos fica na origem."""
    H = Corpo(dict(age=76, male=0.0, muscle=0.10, weight=0.24, height=0.5), 1.60); H.gira("head", (0, 1, 0), -13); k = 1 - 2.0 * t
    cara(H, JawDrop=0.30 * t, **(dict(UpperLidClosed=k, LowerLidUp=0.30 * k) if k > 0 else dict(UpperLidOpen=-1.7 * k, InnerBrowUp=-0.6 * k))); _leva(H, *(-_rosto(H)["meio"])); return H


def sala_rosto(n=6):
    """Só a frente de um rosto de velha, sem cabelo, que sai do mostrador do relógio de pé. Origem no meio dos olhos, a frente em −Y. v0 de olhos fechados; até v5 eles abrem e olham para a câmera, no alto."""
    g = vazio(nome="sala_rosto")
    for i in range(n):
        H = _pose_rosto(i / (n - 1)); v = vazio(nome=f"v{i}", pai=g); V = H.skin(); c = _cats(); corpo_malha(H, _cal(), v, sem={j for j in c if c[j] != "head" or V[j][0] < -0.085}); olhos(H, v, 0.0, jeito="ela", fundo=0.07, para=(0.88, 0.0, 0.47))
        if i: esconde(v)
    return g


# ── a dança ────────────────────────────────────────────────────────
ELA_ = (0.435, -0.122, 0.115)                                                          # onde ela fica no corpo dele: à frente, para a direita dele, e quanto os pés dela ficam mais altos


def _pose_casal():
    """(ele, ela), cada um no seu eixo: o quadril na origem e a ponta do sapato em z = 0."""
    O = olavo_corpo(1.76); A = Corpo(dict(age=56, male=0.0, muscle=0.25, weight=0.30, height=0.5), 1.62)
    for H, a, b in ((O, 7, -7), (A, -5, 6)):
        junta_pes(H, 0.12)
        for l, q in (("L", a), ("R", b)): H.gira("upperleg01." + l, (0, 1, 0), q); H.gira("lowerleg01." + l, (0, 1, 0), 5 + max(0, q) * 1.5); H.gira("foot." + l, (0, 1, 0), 48)
        H.gira("spine05", (0, 1, 0), 2 if H is O else 0); H.gira("spine02", (0, 1, 0), 5 if H is O else 2); H.gira("neck01", (0, 1, 0), 6); H.assenta(); r = H.joint("root"); _leva(H, -float(r[0]), -float(r[1]))
    dx, dy, dz = ELA_; nela = lambda p: np.array([dx - p[0], dy - p[1], p[2] - dz]); z = float(O.joint("upperarm01.L")[2])
    p = np.array([0.215, 0.470, z - 0.045]); O.braco("L", p - (0.035, 0, 0), (-0.5, 0.9, -1.0)); _mao(O, "L", (0.30, 0.42, 0.86), (0.93, -0.30, -0.10), 0.34)          # as mãos dadas, à esquerda dele
    A.braco("R", nela(p + (0.040, 0.0, 0.0)), (-0.4, 0.9, -1.0)); _mao(A, "R", (0.20, -0.46, 0.86), (0.93, 0.30, -0.10), 0.30)
    V = A.skin(); zc = z - 0.250; q = V[[i for i, k in _cats().items() if k == "torso"]]; q = q[(np.abs(q[:, 2] - (zc - dz)) < 0.03) & (np.abs(q[:, 1] - 0.05) < 0.04)]; costas = dx - float(q[:, 0].min())       # a mão direita dele nas costas dela
    O.braco("R", np.array([costas - 0.040, dy - 0.180, zc]), (-0.1, 1.0, -0.25)); _mao(O, "R", (0.34, 0.93, 0.10), (-0.93, 0.34, 0.0), 0.12)
    s = nela(O.joint("upperarm01.R")); A.braco("L", np.array([s[0] - 0.085, s[1] + 0.045, s[2] + 0.075]), (-0.2, 1.0, -0.15)); _mao(A, "L", (0.95, -0.12, -0.10), (0.0, 0.0, -1.0), 0.25)
    H = O; mira(H, (0.88, 0.10, 0.46), 7); mira(A, (0.97, -0.05, 0.12), 6); return O, A


def sala_casal():
    """Um casal antigo dançando de rosto colado, solto no ar, de ponta de pé: ele (Olavo, com o terno em que foi enterrado) de frente para −Y, olhando por cima do ombro dela para a câmera; ela de costas, de vestido claro. Origem no meio dos dois; a ponta mais baixa em z = 0."""
    g = vazio(nome="sala_casal"); v = vazio(nome="v0", pai=g); O, A = _pose_casal(); e, a = vazio(nome="ele", pai=v), vazio(nome="ela", pai=v); dx, dy, dz = ELA_
    veste_olavo(O, g, e, pele="pele_cal", cor=(0.68, 0.65, 0.61), boca=4, abre=1.3, olho="ela", terno=True)
    pl = pele_mat("pele_defunto", (0.60, 0.57, 0.54), 0.55, 0.45); c = corpo_malha(A, pl); cor = (0.46, 0.435, 0.385); mt = _tecido("vestido_dan", cor, 0.25); d = _camisola(A, 0.42, 0.5, 0.75, 26, c, massa=0.26, pregas=0.030, franzido=0.012); veste(d, mt, 0.003, 1, a); _cos(d, T_.traje(A, "female_elegantsuit01", a, cima=cor, pecas=("cima",), suja=0.25, solta=0.004, liso_=0.90, alisa=4)[0]); bpy.data.objects.remove(c, do_unlink=True)
    corpo_malha(A, pl, a, sem=T_.por_baixo("female_elegantsuit01")); olhos(A, a, 0.0, jeito="morta", fundo=0.2); carne.preso(A, cabelo_mat("cabelo_dan", (0.070, 0.058, 0.048), 0.45), a, cheio=3.0, raio=0.050, alto=0.10, mechas=0, solto=160); sapatos(A, a)
    a.location = (dy, -dx, dz); a.rotation_euler = (0, 0, math.pi); v.location = (-dy / 2, dx / 2, 0); return g


# ── dentro do armário de louça ─────────────────────────────────────
VIDRO = 0.186                                                                          # do meio do armário ao vidro, e ao fundo


def _pose_dobrada():
    """Sentada de lado, os joelhos no peito, o ombro esquerdo e as duas palmas no vidro (corpo +Y), o rosto virado para fora e para cima, o nariz encostado. Assento em z = 0."""
    H = Corpo(dict(age=46, male=0.0, muscle=0.05, weight=0.06, height=0.5), 1.58); _no_chao(H, 143, 0, 6); H.gira("spine05", (0, 1, 0), 1); H.gira("spine03", (0, 0, 1), 12); H.gira("spine02", (0, 1, 0), 4); H.gira("spine02", (1, 0, 0), -4); H.gira("neck01", (0, 1, 0), 0)
    mira(H, (0.20, 0.83, 0.52), 12); V = H.skin(); _leva(H, 0, VIDRO - float(V[list(_so(H, "head"))][:, 1].max()), 0)
    H.braco("L", np.array([0.225, VIDRO - 0.026, 0.350]), (-0.5, 0.0, -1.0)); _mao(H, "L", (0.22, 0.0, 0.97), (0.0, 1.0, 0.0), 0.0); _abre_dedos(H, "L", 10)
    H.braco("R", np.array([0.435, VIDRO - 0.026, 0.560]), (0.0, 0.8, -0.1)); _mao(H, "R", (0.05, 0.0, 1.0), (0.0, 1.0, 0.0), 0.0); _abre_dedos(H, "R", 10); return H


def sala_dobrada():
    """Uma mulher de camisola dobrada dentro do armário de louça (1,00 × 0,37 m), sentada de lado: a frente do corpo em −Y, a esquerda dela (+X) encostada no vidro, que fica em x = 0,186. O que passaria do vidro achata nele. Origem no quadril, z = 0 no assento."""
    g = vazio(nome="sala_dobrada"); v = vazio(nome="v0", pai=g); H = _pose_dobrada(); c = corpo_malha(H, _cal()); cam = _camisola_pose(H, c, 0.90, 1.45, 0.022, 26, 0.24); veste(cam, camisola_mat("camisola_arm", (0.60, 0.58, 0.53), 0.45), 0.003, 1, v); bpy.data.objects.remove(c, do_unlink=True); cara(H, JawDrop=0.75, UpperLidOpen=1.5, InnerBrowUp=0.9, LowerLidUp=-0.3)
    corpo_malha(H, _cal(), v); carne.olhos(H, v, 0.0, jeito="viva", fundo=0.20, para=(0.12, 0.80, 0.58)); P_, F_ = _lenco(H); malha("lenco", [tuple(float(c) for c in R_BASE @ p) for p in P_], F_, pano("lenco_v", (0.030, 0.027, 0.026), 0.35, 120, 0.2), True, v)
    for o in filhos(v):
        if o.type == "MESH" and not o.name.startswith(("olhos", "pupila")): aplica(o)
        if o.type in CORPO: P = pontos(o); P[:, 0] = np.clip(P[:, 0], -VIDRO, VIDRO - 0.0015); poe_pontos(o, P)
    return g


# ── a velha atrás da poltrona ──────────────────────────────────────
def _lenco(H, nf=56, nt=20):
    """Lenço amarrado embaixo do queixo, preso à cabeça: (pontos no eixo do corpo, faces). O cabelo solto, deste tamanho, virava chuvisco em cima do rosto."""
    r = _rosto(H); M_ = r["eixos"]; ca = _cats(); P = (H.skin()[np.array([i for i in ca if ca[i] == "head"])] - r["meio"]) @ M_; tr, al, ba = float(P[:, 0].min()) - 0.010, float(P[:, 2].max()) + 0.009, 0.128; la = float(np.abs(P[:, 1]).max()) + 0.005; ce = tr + 0.108; v, f = [], []
    for j in range(-1, nt + 1):
        for i in range(nf):
            fi = 2 * math.pi * i / nf; c0 = 51 - 20 * math.cos(fi); te = rad(c0 + (180 - c0) * max(j, 0) / nt); q = 1 + 0.030 * math.cos(9 * fi + 0.6) * math.sin(te) ** 2 * (0.4 - 0.6 * math.cos(fi)) - (0.085 if j < 0 else 0.0); x, y, z = 0.108 * math.cos(te), la * math.sin(te) * math.sin(fi) * q, (al if math.cos(fi) > 0 else ba) * math.sin(te) * math.cos(fi) * q
            v.append(r["meio"] + M_ @ np.array([ce + x - (0.006 if j < 0 else 0.0), y, z]))
    for j in range(nt + 1): f += [(j * nf + i, j * nf + (i + 1) % nf, (j + 1) * nf + (i + 1) % nf, (j + 1) * nf + i) for i in range(nf)]
    return np.array(v), f


def _pose_velha(t=1.0):
    """De joelhos no assento, do lado de dentro da poltrona, os dedos por cima do encosto. Origem no alto do encosto (z = 0), a frente para fora. t = 0 escondida; 1 = o queixo passou do encosto. As mãos não saem do lugar."""
    H = Corpo(dict(age=84, male=0.0, muscle=0.08, weight=0.16, height=0.4), 1.58); H.gira("spine05", (0, 1, 0), 3 + 9 * (1 - t)); H.gira("spine02", (0, 1, 0), 9); H.gira("neck01", (0, 1, 0), 8 + 32 * (1 - t)); mira(H, (0.74, 0.03 * t, 0.62 * t), 8 * t); m = _rosto(H)["meio"]; _leva(H, -0.085 - 0.045 * (1 - t) - float(m[0]), 0.010 - float(m[1]), 0.132 - 0.305 * (1 - t) - float(m[2]))
    for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([-0.052, s * 0.190, 0.026]), (-0.8, 0.25, -1.0)); _mao(H, l, (1.0, -s * 0.06, 0.02), (0, 0, -1), None); _dedos_beira(H, l, -0.10)
    return H


def sala_velha(n=8):
    """Uma velha de lenço preto, do peito para cima, as mãos no encosto da poltrona. Origem no alto do encosto, a frente (−Y) para fora. v0 só os dedos aparecem; até v7 ela sobe, abre um sorriso e o queixo passa do encosto. O rosto olha para o alto, para a câmera."""
    g = vazio(nome="sala_velha"); pl = pele_mat("pele_velha", (0.60, 0.555, 0.515), 0.75); peca = "female_elegantsuit01"
    for i in range(n):
        t = i / (n - 1); v = vazio(nome=f"v{i}", pai=g); H = _pose_velha(t); alto = float(H.J[H.bones["spine03"]["head"]][2]); k = max(0.0, (t - 0.35) / 0.65); cara(H, MouthPullUp=1.05 * k, MouthPullSide=1.40 * k, UpperLipUp=1.0 * k, lowerLipDown=1.0 * k, JawDrop=0.42 * k, CheekUp=0.7 * k, UpperLidOpen=1.0); corpo_malha(H, pl, v, sem=T_.por_baixo(peca) | _so(H, "hips", "uleg", "lleg", "foot"))
        T_.traje(H, peca, v, cima=(0.105, 0.098, 0.094), pecas=("cima",), suja=0.35, so=lambda p: p[2] > alto); olhos(H, v, 0.0, jeito="viva", fundo=0.14, para=(0.67, 0.0, 0.74)); omb = [tuple(H.junta("upperarm01." + l)) for l in LADOS]; cabelo(H, _finos_brancos(), 900, (0.24, 0.36), 0.0042, 22, False, 6, v, [(omb[0], 0.085), (omb[1], 0.085)], queda=0.92, volume_=0.010)
        if i: esconde(v)
    return g


# ── embaixo do boi ─────────────────────────────────────────────────
def _pose_pernas():
    r = []
    for i, sp in enumerate((dict(age=40, male=1.0, muscle=0.5, weight=0.35, height=0.5), dict(age=26, male=1.0, muscle=0.45, weight=0.25, height=0.55))): H = Corpo(sp, 1.70); _passo(H, 15 + 4 * i, 11 + 3 * i, 20); H.assenta(); q = H.joint("root"); _leva(H, (0.33, -0.36)[i] - float(q[0]), -float(q[1])); r.append(H)
    return r


def sala_pernas():
    """As quatro pernas de quem carrega o boi: dois homens descalços, um atrás do outro (0,69 m), andando para −Y, de calça clara arregaçada. Só até 0,85 m: dali para cima é o boi. Origem no meio dos dois."""
    g = vazio(nome="sala_pernas"); v = vazio(nome="v0", pai=g); pl = pele_mat("pele_homem", (0.50, 0.40, 0.33), 0.12)
    for H in _pose_pernas():
        corpo_malha(H, pl, v, sem={i for i, p in enumerate(H.V0) if p[2] > 0.40 or abs(p[1]) > 0.42}); o = T_.traje(H, "male_casualsuit01", v, baixo=(0.56, 0.54, 0.48), pecas=("baixo",), suja=0.4, amassa=0.007, so=lambda p: 0.20 < p[2] < 1.0)[0]; W = o.matrix_world.copy(); recorta(o, lambda p, n: (W @ p).z > 0.85)
    return g
