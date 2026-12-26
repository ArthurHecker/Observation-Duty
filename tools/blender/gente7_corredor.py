"""Quem aparece no Corredor (rodada 7). Cada função é uma figura (build/figuras/<nome>.blend): a pose e o que é só dela; corpo, pele e roupa vêm de carne.py, trajes.py e gente4.py.
No esqueleto a frente é +X e a esquerda +Y; na cena a frente é −Y e os pés ficam em z = 0."""
from gente import *
from gente import _malha_grupo, _braco_len
from gente2 import _cats
from gente3 import _leva
from gente4 import rosa_corpo, veste_rosa
from gente5b import _mao, _bainha

FIGURAS = "noiva_fundo rosa_moldura mao_porta"


def noiva_fundo():
    """Noiva em pé, feita para se ver de costas, com as mãos juntas na frente: vestido claro de manga comprida até o chão, coque. O véu quem faz é a cena."""
    g = vazio(nome="noiva_fundo"); v = vazio(nome="v0", pai=g); H = rosa_corpo(1.66); H.gira("spine02", (0, 1, 0), 3); junta_pes(H, 0.13); H.assenta(); r = H.joint("root"); _leva(H, -float(r[0]), -float(r[1])); z = float(H.joint("upperarm01.L")[2])
    for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([0.240, s * 0.060, z - 0.390]), (-0.3, 0.9, -0.8)); _mao(H, l, (0.35, -s * 0.8, 0.35), (-0.9, 0.0, 0.1), 0.45)
    veste_rosa(H, g, v, lambda h: h.gira("neck01", (0, 1, 0), 8), False, barra=0.015, pele="pele_cal", cor=(0.66, 0.62, 0.58), boca=0, vestido=(0.62, 0.605, 0.57)); _bainha(g, ("camisola", "vestido"), 0.006, 0.0); return g


# ── a mulher que sai do retrato ────────────────────────────────────
MOLD = ((0, 0, -14, 0, 0, 0.8), (8, -26, 2, 0, 2, 1.0), (18, -56, 14, -4, 4, 1.2), (28, -82, 24, -8, 7, 1.35))                          # torção do tronco; para onde o rosto aponta (lado, altura); quanto a cabeça tomba; boca; olhos


def _busto(v, zb):
    """Fica só do peito para cima, com a origem na frente do vestido, na altura zb: é ali que a figura gira por cima da moldura."""
    bpy.context.view_layer.update(); yf = 0.0; ms = [o for o in filhos(v) if o.type == "MESH"]
    for o in ms: W = o.matrix_world; yf = min([yf] + [p.y for p in (W @ q.co for q in o.data.vertices) if abs(p.x) < 0.07 and abs(p.z - zb) < 0.03])
    for o in ms: W = o.matrix_world.copy(); recorta(o, lambda p, n, W=W: (W @ p).z < zb - 0.14)
    for o in v.children: o.location.y -= yf; o.location.z -= zb


def rosa_moldura():
    """Rosa como no retrato (vestido escuro, gola clara, coque), do peito para cima, com os braços para trás. v0 olha para a frente, de queixo baixo · v1 a v3 o tronco torce e o rosto vira para a direita dela e para cima, onde fica a câmera."""
    g = vazio(nome="rosa_moldura")
    for k, (tw, lado, alto, tb, bo, ab) in enumerate(MOLD):
        v = vazio(nome="v%d" % k, pai=g); H = rosa_corpo(1.62); [H.gira(o, (0, 0, 1), -tw / 3) for o in ("spine05", "spine03", "spine02")]; junta_pes(H, 0.13); H.assenta(); r = H.joint("root"); _leva(H, -float(r[0]), -float(r[1])); zb = float(H.joint("upperarm01.L")[2]) - 0.275
        for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); H.braco(l, S + np.array([-0.14, -s * 0.015, -0.965 * _braco_len(H, l)]), (-1.0, 0.2, 0.0))
        d = (math.cos(rad(lado)) * math.cos(rad(alto)), math.sin(rad(lado)) * math.cos(rad(alto)), math.sin(rad(alto))); veste_rosa(H, g, v, lambda h, d=d, tb=tb: mira(h, d, tb), False, barra=0.30, pele="pele_cal", cor=(0.64, 0.60, 0.56), boca=bo, abre=ab, quadros=12); _busto(v, zb)
        if k: esconde(v)
    return g


# ── a mão do fundo ─────────────────────────────────────────────────
def _dobra(H, d, angs, abre=0.0):
    """Dobra um dedo para a palma, junta por junta. abre = graus para o lado do indicador (negativo = para o do mindinho)."""
    n = np.asarray(H._palm("L"), float)
    if abre: b = "finger%d-1.L" % d; t = H.joint(b, "tail") - H.joint(b); s = 1 if np.cross(n, t) @ (H.joint("finger2-1.L") - H.joint("finger5-1.L")) > 0 else -1; H.rotate(b, MH._rot(n, math.radians(abre) * s))
    for seg, a in zip((1, 2, 3), angs): b = "finger%d-%d.L" % (d, seg); t = H.joint(b, "tail") - H.joint(b); H.rotate(b, MH._rot(np.cross(t, n), math.radians(a)))


def mao_porta():
    """Antebraço e mão de velha para a cena aumentar oito vezes: punho na origem, dedos para −Y, a palma arqueada e as pontas dos dedos no chão.
    v0 os quatro dedos pousados · v1 indicador e anelar no ar · v2 médio e mindinho no ar · v3 a mão espalmada, apertando o chão."""
    g = vazio(nome="mao_porta"); c = _cats(); BASE = {1: (8, 12, 14), 2: (36, 38, 20), 3: (38, 40, 20), 4: (38, 40, 20), 5: (34, 38, 20)}
    for k, muda in enumerate(({}, {2: (2, 30, 14), 4: (6, 34, 16)}, {3: (0, 28, 12), 5: (2, 30, 14)}, {1: (2, 6, 6), 2: (18, 20, 10), 3: (20, 20, 10), 4: (20, 20, 10), 5: (16, 20, 10)})):
        v = vazio(nome="v%d" % k, pai=g); H = Corpo(VELHA, 1.72); H.alongar("lowerarm01.L", 1.5); H.alongar("lowerarm02.L", 1.5); H.dedos_longos(1.35); S = H.joint("upperarm01.L"); H.braco("L", S + np.array([0.985 * _braco_len(H, "L"), 0.0, 0.0]), (0, 0.6, 0.8)); e = 0.30 if k < 3 else 0.16; _mao(H, "L", (0.955, 0.0, e), (e, 0.0, -0.955), None)
        for d, ab in ((1, 0), (2, 11), (3, 3), (4, -5), (5, -14)): _dobra(H, d, muda.get(d, BASE[d]), ab)
        o = _malha_grupo(H, ["body"], "mao_g", pele_mat("pele_mao_g", (0.54, 0.50, 0.46), 0.7, 0.4), lambda i: c.get(i) in ("larm", "hand") and H.V0[i][1] > 0, 0, v); w = H.junta("wrist.L"); mn = min(q.co.z for q in o.data.vertices); o.location = (-w.x, -w.y, -mn); o.modifiers.new("sub", "SUBSURF").render_levels = 2; o.modifiers["sub"].levels = 1
        if k: esconde(v)
    return g
