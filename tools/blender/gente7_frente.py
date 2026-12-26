"""Quem aparece na frente da casa (rodada 7). Cada função é uma figura (build/figuras/<nome>.blend): só a pose; corpo, pele, cabelo e roupa vêm de carne.py, trajes.py e gente*.py.
No esqueleto a frente é +X e a esquerda +Y; na cena a frente é −Y. As poses (_pose_*) só usam contas do corpo."""
FIGURAS = "fr_varre fr_homem fr_moca fr_crianca"
import copy
from gente import *
from gente import _braco_len, _camisola, _vestido_sentado
from gente2 import roupa
from gente3 import _leva, _cats
from gente4 import sapatos, _cos
from gente5a import _mao, _bv
from gente7_jardim import _boca
import carne
import trajes as T_

COMUM, BLUSA = "male_casualsuit01", "female_elegantsuit01"


# ── ajudantes ──────────────────────────────────────────────────────
def _un(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-9)


def _segura7(H, l, p, dedos, palma, k, polo):
    """A mão em volta de um cabo que passa por p (no corpo)."""
    _mao(H, l, np.asarray(p, float) - _un(dedos) * 0.085 - _un(palma) * 0.028, dedos, palma, k, polo)


def _perna(H, l, tornozelo, joelho, pe=None):
    """O tornozelo no ponto, o joelho apontado para onde se diz (y = para fora) e a ponta do pé na direção pe, com a sola virada para baixo."""
    s = 1 if l == "L" else -1; up, lo, ft = "upperleg01." + l, "lowerleg01." + l, "foot." + l; n = np.linalg.norm
    H.gira(lo, tuple(_un(H.M["root"][:3, :3] @ np.array([0, 1.0, 0]))), 25); S, E, W = H.joint(up), H.joint(lo), H.joint(ft); a, b = n(E - S), n(W - E); t = np.asarray(tornozelo, float) - S; d = min(max(n(t), abs(a - b) + 1e-4), a + b - 1e-4); th = _un(t); ca = (a * a + d * d - b * b) / (2 * a * d); sa = math.sqrt(max(0.0, 1 - ca * ca)); p = np.array([joelho[0], s * joelho[1], joelho[2]], float); p = _un(p - th * (p @ th)); Et = S + th * a * ca + p * a * sa; Wt = S + th * d
    H.rotate(up, MH._between(E - S, Et - S), S); u = (Et - S) / a; f = H.joint(ft) - H.joint(lo); g = Wt - Et; fp = f - u * (f @ u); gp = g - u * (g @ u)
    if n(fp) > 1e-6 and n(gp) > 1e-6: H.rotate(up, MH._rot(tuple(u), math.atan2(float(np.cross(fp, gp) @ u), float(fp @ gp))), S)
    E2 = H.joint(lo); H.rotate(lo, MH._between(H.joint(ft) - E2, Wt - E2), E2)
    if pe is not None:
        W2 = H.joint(ft); t = _un([pe[0], s * pe[1], pe[2]]); H.rotate(ft, MH._between(H.joint("toe3-1." + l) - W2, t), W2); c = H.M[ft][:3, :3] @ np.array([0, 0, 1.0]); a_, b_ = c - t * (c @ t), np.array([0, 0, 1.0]) - t * t[2]; H.rotate(ft, MH._rot(tuple(t), math.atan2(float(np.cross(a_, b_) @ t), float(a_ @ b_))), W2)


# ── a velha que varre ──────────────────────────────────────────────
def _pose_varre(t):
    """(H, alto do cabo, ponta da palha), no corpo. t de 0 (vassoura perto do pé) a 1 (varrida para a direita dela)."""
    H = Corpo(dict(age=78, male=0.0, muscle=0.12, weight=0.40, height=0.5), 1.56); junta_pes(H, 0.22); H.gira("upperleg01.L", (0, 1, 0), -9); H.gira("lowerleg01.L", (0, 1, 0), 9); H.gira("upperleg01.R", (0, 1, 0), 5)
    H.gira("spine05", (0, 1, 0), 10); H.assenta(); H.gira("spine03", (0, 1, 0), 9); H.gira("spine02", (0, 0, 1), -5 - 9 * t); H.gira("spine02", (0, 1, 0), 9); H.gira("spine01", (0, 0, 1), -4 - 7 * t)
    A, B = np.array([0.36, 0.03 - 0.13 * t, 1.00]), np.array([0.44 + 0.02 * t, -0.30 - 0.50 * t, 0.0]); c = _un(B - A); L = float(np.linalg.norm(B - A))
    _segura7(H, "L", A + c * 0.05, (0.30, -0.93, -0.10), (-0.55, -0.10, -0.80), 0.95, (-0.2, 0.9, -0.5)); _segura7(H, "R", A + c * 0.31 * L, (0.62, 0.62, 0.10), (-0.10, 0.60, -0.10), 0.95, (-0.6, 0.8, -0.4))
    H.gira("neck01", (0, 1, 0), 12); H.gira("head", (0, 1, 0), 10); H.gira("head", (0, 0, 1), -8 - 10 * t); return H, A, B


def _avental(g, roupas, z, cx):
    """O laço do avental nas costas: a tira na cintura, duas alças e duas pontas."""
    bv = _bv(*roupas); mt = pano("avental", (0.66, 0.64, 0.59), 0.4, 120, 0.25); pts = []
    for k in range(25):
        a = rad(-100 + 200 * k / 24); d = Vector((-math.sin(a), -math.cos(a), 0)); q = bv.ray_cast(Vector((cx, 0.0, z)) - d * 0.6, d)[0]; pts.append(tuple((q if q is not None else Vector((cx, 0.0, z)) - d * 0.15) - d * 0.013))
    for h in (-0.011, 0.0, 0.011): tubo([(p[0], p[1], p[2] + h) for p in pts], 0.0065, mt, g, "tira", res=4)
    p = Vector(pts[12])
    for s in (-1, 1): grade("laco_av", 18, 4, lambda u, v: (p.x + s * (0.012 + 0.085 * math.sin(math.pi * u)), p.y + 0.014 + 0.016 * math.cos(math.pi * u), p.z + (v - 0.5) * 0.050 * (0.5 + 0.7 * math.sin(math.pi * u)) - 0.030 * math.sin(math.pi * u)), mt, g, 0.004); grade("ponta_av", 4, 14, lambda u, v: (p.x + s * (0.012 + 0.060 * v) + (u - 0.5) * 0.044, p.y + 0.016 + 0.020 * v, p.z - 0.33 * v), mt, g, 0.003)
    bola(0.022, p.x, p.y + 0.016, p.z, mt, sy=0.7, pai=g, nome="no_av", seg=16)


def fr_varre(n=5):
    """Uma velha varrendo: blusa clara, saia escura até a canela, avental amarrado nas costas, coque branco. v0 a v4 levam a vassoura do pé para a direita dela. v["vas"] = o alto do cabo e a ponta da palha, na cena."""
    g = vazio(nome="fr_varre"); H, _, _ = _pose_varre(0.5); c = corpo_malha(H, pele_mat("pele_varre", (0.47, 0.39, 0.34), 0.5)); d = _camisola(H, 0.27, 0.4, 0.95, 26, c, massa=0.26, pregas=0.032, franzido=0.012); veste(d, camisola_mat("saia_varre", (0.135, 0.125, 0.118), 0.45), 0.003, 1, g); bpy.data.objects.remove(c, do_unlink=True); tapa = T_.por_baixo(BLUSA)
    for i in range(n):
        H, A, B = _pose_varre(i / (n - 1)); v = vazio(nome=f"v{i}", pai=g); corpo_malha(H, pele_mat("pele_varre"), v, sem={k for k in tapa if H.V0[k][2] > 0.62}); bl = T_.traje(H, BLUSA, v, cima=(0.50, 0.475, 0.44), pecas=("cima",), suja=0.4, solta=0.004, liso_=0.9)[0]
        if i == n // 2: _cos(d, bl); q = H.junta("spine05"); _avental(g, (d, bl), q.z + 0.075, q.x)
        carne.preso(H, cabelo_mat("cabelo_varre", (0.62, 0.61, 0.58), 0.25), v, cheio=1.9, mechas=2); sapatos(H, v); v["vas"] = [*R_BASE @ A, *R_BASE @ B]
        if i: esconde(v)
    return g


# ── o homem comprido ───────────────────────────────────────────────
def _homem7(bracos=1.40, pernas=1.30, tronco=1.10):
    H = Corpo(dict(age=46, male=1.0, muscle=0.30, weight=0.14, height=0.6), 1.78)
    for l in LADOS:
        for o, f in (("upperarm01", bracos), ("upperarm02", bracos), ("lowerarm01", bracos), ("lowerarm02", bracos), ("upperleg01", pernas), ("upperleg02", pernas), ("lowerleg01", pernas), ("lowerleg02", pernas)): H.alongar(f"{o}.{l}", f)
    for o in ("spine05", "spine04", "spine03", "spine02"): H.alongar(o, tronco)
    for o in ("neck01", "neck02", "neck03"): H.alongar(o, 1.25)
    H.dedos_longos(1.25); return H


OLHO7 = (38, 0.56)                                                                      # a câmera fica a 38 graus para o lado e meio corpo para cima


def _pose_quatro(k):
    """De quatro, baixo, cotovelos e joelhos mais altos que as costas. k = 0 parado, 1 o passo trocado, 2 a mão esticada para a frente e a boca aberta."""
    H = _homem7(); H.gira("root", (0, 1, 0), 79); r = H.joint("root"); _leva(H, -r[0], -r[1], 0.47 - r[2]); H.gira("spine03", (0, 1, 0), -5); H.gira("spine01", (0, 1, 0), -10)
    f, t = ("R", "L") if k == 1 else ("L", "R"); mf, mt_ = ((0.98, 0.30), (0.62, 0.47)) if k < 2 else ((1.10, 0.25), (0.70, 0.46)); s = lambda l: 1 if l == "L" else -1
    _perna(H, t, (-0.66, s(t) * 0.36, 0.105), (0.25, 0.75, 0.9), (0.80, 0.42, -0.45)); _perna(H, f, (-0.16, s(f) * 0.47, 0.095), (0.15, 0.65, 1.0), (0.80, 0.45, -0.41))
    _mao(H, f, (mf[0], s(f) * mf[1], 0.30 if k == 2 else 0.066), (0.95, s(f) * 0.10, 0.10 if k == 2 else -0.09), (0.25 if k == 2 else 0, 0, -1.0), 0.10 if k == 2 else 0.0, (-0.30, 0.80, 0.9)); _mao(H, t, (mt_[0], s(t) * mt_[1], 0.066), (0.88, s(t) * 0.42, -0.09), (0, 0, -1.0), 0.0, (-0.45, 0.75, 1.0))
    for o, a in (("neck01", -24), ("neck02", -18), ("neck03", -14)): H.gira(o, (0, 1, 0), a)
    a, z = rad(OLHO7[0]) * (-1 if k == 1 else 1), OLHO7[1]; mira(H, (math.cos(a), math.sin(a), z), (10, -12, 16)[k]); return H


def _pose_poste(zr=1.86, raio=0.052):
    """Agarrado num poste (o eixo Z do corpo), de peito nele; a cabeça passa pelo lado esquerdo e olha para baixo."""
    H = _homem7(1.22, 1.16, 1.06); H.gira("spine05", (0, 1, 0), 6); r = H.joint("root"); c = _cats(); V = H.skin(); tr = np.array([i for i, q in c.items() if q in ("torso", "hips") and abs(V[i][1]) < 0.05]); _leva(H, -raio + 0.062 - float(V[tr, 0].max()), -float(r[1]), zr - float(r[2]))
    for l, a, z in (("L", 1, -0.50), ("R", -1, -0.63)): _perna(H, l, (0.135, -a * 0.060, zr + z), (0.50, 1.0, 0.22), (0.55, -0.62, -0.50))
    z = float(H.joint("upperarm01.L")[2]); _mao(H, "L", (0.092, 0.080, z + 0.02), (-0.16, -0.97, 0.12), (-0.97, 0.16, 0.0), 0.42, (0.15, 0.95, -0.35)); _mao(H, "R", (0.092, -0.080, z - 0.17), (-0.16, 0.97, 0.12), (-0.97, -0.16, 0.0), 0.42, (0.15, 0.95, -0.35))
    H.gira("spine01", (0, 1, 0), -5); H.gira("neck01", (1, 0, 0), -20); H.gira("neck02", (1, 0, 0), -14); mira(H, (math.cos(rad(52)), math.sin(rad(52)), -0.20), -8); return H


def fr_homem():
    """O homem comprido de camisa clara. v0 a v2 de quatro (o passo, o passo trocado, a mão esticada com a boca aberta), v3 agarrado num poste."""
    g = vazio(nome="fr_homem"); pl = pele_mat("pele_defunto", (0.60, 0.57, 0.54), 0.55, 0.45)
    for i in range(4):
        H = _pose_quatro(i) if i < 3 else _pose_poste(); v = vazio(nome=f"v{i}", pai=g)
        if i == 2: _boca(H, 30, 1.35)
        arregala(H, 1.3); corpo_malha(H, pl, v, sem=T_.por_baixo(COMUM)); olhos(H, v, 0.0, jeito="ela" if i < 3 else "viva", fundo=0.20); T_.traje(H, COMUM, v, cima=(0.56, 0.54, 0.49), baixo=(0.085, 0.080, 0.075), suja=0.6); carne.curto(H, cabelo_mat("cabelo_fr", (0.045, 0.040, 0.036), 0.35), v, comp=(0.018, 0.045), careca=0.15)
        if i: esconde(v)
    return g


# ── a moça do pneu ─────────────────────────────────────────────────
def _pose_moca():
    """Sentada no alto de um pneu pendurado: a corda é o eixo Z (à direita dela) e z = 0 é o alto do pneu. As duas mãos na corda."""
    H = Corpo(dict(age=27, male=0.0, muscle=0.25, weight=0.26, height=0.55), 1.64); senta(H, 76, 58, 4); H.gira("spine05", (0, 1, 0), 2); H.gira("spine03", (0, 1, 0), 5); H.gira("spine02", (1, 0, 0), 5); q = H.skin(); c = _cats(); hp = np.array([i for i, k in c.items() if k == "hips"]); _leva(H, -0.03 - float(H.joint("root")[0]), 0.235 - float(H.joint("root")[1]), -0.062 - float(np.quantile(q[hp, 2], 0.03)))
    z = float(H.joint("upperarm01.R")[2]); _segura7(H, "R", (0, 0, z + 0.17), (0.80, 0.10, 0.50), (0.10, 1.0, 0.0), 0.98, (-0.25, 0.9, -0.7)); _segura7(H, "L", (0, 0, z - 0.07), (-0.10, -0.98, 0.15), (-1.0, 0.10, 0.0), 0.98, (0.55, 0.45, -0.8))
    H.gira("neck01", (0, 1, 0), 14); H.gira("neck02", (0, 1, 0), 8); H.gira("head", (0, 1, 0), 9); H.gira("head", (1, 0, 0), 9); return H


def fr_moca():
    """Moça de vestido comprido claro e cabelo preto no rosto, sentada no pneu do balanço, as mãos na corda. Origem: o alto do pneu, no pé da corda."""
    g = vazio(nome="fr_moca"); v = vazio(nome="v0", pai=g); H = _pose_moca(); pl = pele_mat("pele_moca", (0.60, 0.56, 0.52), 0.4); c = corpo_malha(H, pl); pz = min(H.junta("foot." + l).z for l in LADOS)
    pn = grade("pneu_tmp", 40, 14, lambda a, b: (math.cos(a * 6.2832) * (0.305 + 0.100 * math.cos(b * 6.2832)), 0.088 * math.sin(b * 6.2832), -0.41 + math.sin(a * 6.2832) * (0.305 + 0.100 * math.cos(b * 6.2832))), liso("tmp_p", (0.5, 0.5, 0.5), 1.0))      # o pneu, só para o pano cair por cima dele
    d = _vestido_sentado(H, c, pz + 0.05, 26, [pn], folga=0.030, mangas=0.55, voxel=0.013, solto=0.045); [bpy.data.objects.remove(o, do_unlink=True) for o in (c, pn)]; veste(d, camisola_mat("vestido_moca", (0.58, 0.56, 0.52), 0.45), 0.003, 1, v)
    corpo_malha(H, pl, v); olhos(H, v, 0.0, jeito="ela", fundo=0.22); o = [tuple(H.junta("upperarm01." + l)) for l in LADOS]; p = tuple(H.junta("spine01") + Vector((0, 0, 0.02))); cabelo(H, cabelo_mat("cabelo_moca", (0.018, 0.016, 0.015), 0.3), 1700, (0.46, 0.66), 0.0045, 22, True, 7, v, [(o[0], 0.080), (o[1], 0.080), (p, 0.125)], queda=0.95, volume_=0.010, frente=1.25); return g


# ── a roda ─────────────────────────────────────────────────────────
RODA7 = 0.50                                                                            # do meio da roda ao pé de cada criança


def _pose_crianca(k):
    """De costas para o meio da roda (o meio fica em −X), as mãos para trás e para os lados, dadas às vizinhas. k = 0 a 3: o passo de lado."""
    H = Corpo(dict(age=8, male=0.0, muscle=0.30, weight=0.35, height=0.5), 1.26); junta_pes(H, 0.13); H.assenta(); R = RODA7
    for l, s, z in (("L", 1, 0.03), ("R", -1, -0.03)): _mao(H, l, (-R / 2 + 0.035, s * (R / 2 - 0.045), 0.70 + z), (-0.62, s * 0.62, -0.30), (s * 0.55, 0.55, 0.0) if l == "L" else (-0.55, -0.55, 0.0), 0.45, (-0.9, 0.5, -0.3))
    H.gira("spine02", (0, 1, 0), 5); H.gira("neck01", (0, 1, 0), 15); H.gira("head", (0, 1, 0), 16)
    ab, no_ar = ((0.055, None), (0.105, "L"), (0.150, None), (0.105, "R"))[k]
    for l, s in (("L", 1), ("R", -1)): z = float(H.joint("foot." + l)[2]); _perna(H, l, (-0.01, s * ab, z + (0.055 if no_ar == l else 0.0)), (1.0, 0.15, 0.1), (0.90, 0.10, -0.42 if no_ar != l else -0.60))
    return H


def fr_crianca():
    """Uma criança de vestido claro e cabelo no rosto, de costas para o meio da roda. v0 a v3 = os pés no passo de lado; o resto é igual."""
    g = vazio(nome="fr_crianca"); pl = pele_mat("pele_roda", (0.58, 0.53, 0.48), 0.25); H = _pose_crianca(1); c = corpo_malha(H, pl); d = _camisola(H, 0.40, 0.34, 1.25, 24, c, massa=0.22, pregas=0.030, franzido=0.012); bpy.data.objects.remove(c, do_unlink=True); veste(d, camisola_mat("vestido_roda", (0.62, 0.60, 0.55), 0.40), 0.003, 1, g)
    o = [tuple(H.junta("upperarm01." + l)) for l in LADOS]; p = tuple(H.junta("spine01") + Vector((0, 0, 0.02))); cabelo(H, cabelo_mat("cabelo_roda", (0.030, 0.026, 0.023), 0.35), 1300, (0.26, 0.40), 0.0045, 18, True, 9, g, [(o[0], 0.066), (o[1], 0.066), (p, 0.098)], queda=0.95, volume_=0.010, frente=0.9)
    for k in range(4):
        H = _pose_crianca(k); v = vazio(nome=f"v{k}", pai=g); corpo_malha(H, pl, v); roupa(H, "meia_roda", ("foot", "lleg"), pano("meia_roda", (0.60, 0.58, 0.54), 0.3, 160, 0.3), 0.004, 0.002, 0.02, v, lambda i: H.V0[i][2] < 0.24); sapatos(H, v)
        if k: esconde(v)
    return g
