"""Quem aparece no Quarto do Davi (CAM 5) na rodada 7. Cada função é uma figura (build/figuras/<nome>.blend): só a pose; corpo, pele e roupa vêm de carne.py, trajes.py, gente3.py e gente4.py.
No esqueleto a frente é +X e a esquerda +Y; na cena a frente é −Y e os pés ficam em z = 0."""
from gente import *
from gente import _braco_len, _camisola
from gente2 import roupa, _cats
from gente3 import _leva, _listrado
from gente4 import olavo_corpo, veste_olavo
from gente5b import _mao, _segura, _so_braco, _magro, _ombro_em, _de_indio, _bainha, _u, GURI
import carne

FIGURAS = "davi_reza davi_mascara davi_montado davi_mao_fio"


# ── a mulher comprida que reza ─────────────────────────────────────
def _alto(H): c = _cats(); return float(H.skin()[np.array([i for i in c if c[i] == "head"])][:, 2].max())


def _de_joelhos(f):
    """De joelhos, o tronco f vezes mais comprido que o de uma pessoa; o pescoço e os braços crescem menos."""
    H = Corpo(dict(age=76, male=0.0, muscle=0.14, weight=0.12, height=0.5), 1.64); c = lambda k: 1 + (f - 1) * k
    for o, k in (("spine05", 1.0), ("spine04", 1.0), ("spine03", 1.0), ("spine02", 0.9), ("spine01", 0.8), ("neck01", 0.45), ("neck02", 0.45), ("neck03", 0.45)): H.alongar(o, c(k))
    [H.alongar(f"{o}.{l}", c(0.40)) for l in LADOS for o in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02")]; H.dedos_longos(1.18)
    senta(H, 14, 104, 3); [H.gira("foot." + l, (0, 1, 0), 58) for l in LADOS]; H.gira("spine01", (0, 1, 0), 3); H.assenta(); _leva(H, -float(H.joint("root")[0]), 0); return H


def davi_reza():
    """Uma velha comprida demais, de joelhos, de camisola até o chão e coque, o tronco reto, as mãos postas na frente do peito e a cabeça baixa a 2,4 m do chão, virada um pouco para a esquerda dela. Origem no quadril."""
    g = vazio(nome="davi_reza"); v = vazio(nome="v0", pai=g); a, b = _alto(_de_joelhos(1.0)), _alto(_de_joelhos(2.0)); f = 1 + (2.44 - a) / (b - a); print("reza: tronco ×%.2f" % f); H = _de_joelhos(f)
    for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); H.braco(l, np.array([S[0] + 0.32, s * 0.024, S[2] - 0.24]), (-0.15, 0.40, -1.0)); _mao(H, l, (0.38, -s * 0.03, 0.92), (0.0, -s * 1.0, 0.0), 0.03)
    H.gira("neck01", (0, 1, 0), 7); mira(H, (0.84, 0.26, -0.48), 0); arregala(H, 0.4); pl = pele_mat("pele_defunto", (0.64, 0.60, 0.55), 0.55); c = corpo_malha(H, pl, v); olhos(H, v, 0.0, jeito="morta")
    cam = _camisola(H, 0.02, 1.20, 1.0, 34, c, massa=0.22); veste(cam, camisola_mat("camisola_rz", (0.50, 0.48, 0.43), 0.38), 0.004, 1, v); _bainha(g, ("camisola",), 0.006, 0.0)
    carne.preso(H, cabelo_mat("cabelo_reza", (0.40, 0.395, 0.38), 0.25), v, raio=0.046); return g


# ── as crianças de máscara ─────────────────────────────────────────
def _mascara(H, v, larg=0.25, alto=0.32):
    """A máscara de papel, curva na frente do rosto, e o elástico em volta da cabeça."""
    c, ax, r = carne._cranio(H); F, E, U = ax[:, 0], ax[:, 1], ax[:, 2]; A = math.radians(52); R = larg / 2 / math.sin(A); mt = liso("mascara_p", (0.80, 0.76, 0.66), 0.85)                  # o desenho (r7_davi_mascara.png) entra na cena, para o caminho da imagem não ficar preso no arquivo da figura
    grade("mascara", 28, 28, lambda a, b: tuple(c + F * (r[0] + 0.016 - R * (1 - math.cos((2 * a - 1) * A)) - 0.030 * (2 * b - 1) ** 2) + E * (R * math.sin((2 * a - 1) * A)) + U * ((b - 0.5) * alto + 0.012)), mt, v)
    tubo([tuple(c + F * ((r[0] + 0.008) * math.cos(t)) + E * ((r[1] + 0.010) * math.sin(t)) + U * 0.015) for t in [math.radians(62 + 236 * k / 24) for k in range(25)]], 0.0022, liso("elastico", (0.10, 0.09, 0.08), 0.6), v, "elastico")


def davi_mascara():
    """Três crianças de pijama, sentadas de pernas cruzadas, as mãos nos joelhos, o rosto erguido para a câmera atrás da mesma máscara de papel. v0 menino, v1 menina de cabelo comprido, v2 o menor."""
    g = vazio(nome="davi_mascara"); esp = ((GURI, 1.28, 46, 0), (dict(age=9, male=0.0, muscle=0.4, weight=0.4, height=0.5), 1.31, 50, 9), (dict(age=6, male=0.6, muscle=0.4, weight=0.5, height=0.5), 1.16, 44, -11)); mats = (_listrado(), pano("pijama_az", (0.035, 0.045, 0.075), 0.4, 110, 0.35), _listrado()); me = pano("meia_k", (0.60, 0.58, 0.52), 0.3, 110, 0.3)      # listra e pano escuro: em preto e branco, pijama claro e liso parece pele
    for i, (sp, alt, ab, tb) in enumerate(esp):
        v = vazio(nome=f"v{i}", pai=g); H = Corpo(sp, alt); _de_indio(H, ab); H.gira("spine05", (0, 1, 0), 4); H.gira("spine02", (0, 1, 0), 5)
        for l, s in (("L", 1), ("R", -1)): q = H.joint("lowerleg01." + l); H.braco(l, np.array([q[0] - 0.045, q[1] * 0.84, q[2] + 0.085]), (-0.55, 0.8, -0.3)); _mao(H, l, (0.78, s * 0.20, -0.42), (0.1, 0.0, -1.0), 0.28)
        mira(H, (0.80, 0.0, 0.56), tb); pj = mats[i]; corpo_malha(H, pele_mat("pele_celia", (0.55, 0.44, 0.37), 0.04), v); olhos(H, v, 0.0, jeito="viva")
        zc = float(H.J[H.bones["root"]["head"]][2]); roupa(H, "pijama_c", ("torso", "hips", "uarm", "larm"), pj, 0.024, 0.008, 0.06, v, None, 1, zc - 0.05); roupa(H, "pijama_p", ("hips", "uleg", "lleg"), pj, 0.021, 0.008, 0.07, v); roupa(H, "meia", ("foot",), me, 0.007, 0.002, 0.08, v)
        if i == 1: cabelo(H, cabelo_mat("escuro", (0.030, 0.026, 0.023)), 1300, (0.32, 0.44), 0.0036, 24, False, 6, v, [(tuple(H.junta("upperarm01." + l)), 0.050) for l in LADOS], queda=0.95, volume_=0.008)
        else: carne.curto(H, cabelo_mat("cabelo_k%d" % i, ((0.055, 0.036, 0.024), None, (0.16, 0.105, 0.058))[i], 0.4), v)
        _mascara(H, v)
        if i: esconde(v)
    return g


# ── o homem no cavalinho ───────────────────────────────────────────
def _perna_em(H, l, A, polo, bico):
    """Leva o tornozelo ao ponto A, com o joelho para o lado de polo e o bico do pé na direção pedida (tudo no corpo)."""
    u, c, f = "upperleg01." + l, "lowerleg01." + l, "foot." + l; q, k, t = H.joint(u), H.joint(c), H.joint(f); a, b = np.linalg.norm(k - q), np.linalg.norm(t - k); D = A - q; d = min(np.linalg.norm(D), (a + b) * 0.998); e = _u(D); x = (a * a - b * b + d * d) / (2 * d); p = np.asarray(polo, float); p = _u(p - e * (p @ e)); K = q + e * x + p * math.sqrt(max(0.0, a * a - x * x))
    H.rotate(u, MH._between(k - q, K - q)); k = H.joint(c); H.rotate(c, MH._between(H.joint(f) - k, A - k)); H.rotate(f, MH._between(H.joint(f, "tail") - H.joint(f), _u(bico)))


def davi_montado():
    """Olavo, grande demais, montado no cavalinho de balanço: os pés nos estribos, os joelhos abertos e mais altos que o selim, o tronco reto, as mãos no pegador, o rosto virado para a esquerda e para cima, para a câmera. Camisa, suspensório, calça e sapato. Origem no pivô do cavalinho (selim a 0,68 m); a frente dele é a do cavalo."""
    g = vazio(nome="davi_montado"); v = vazio(nome="v0", pai=g); H = olavo_corpo(2.04); H.gira("spine05", (0, 1, 0), 2); H.gira("spine03", (0, 1, 0), 3); H.gira("spine02", (0, 1, 0), 3); assento(H, 0.690, -0.05)
    for l, s in (("L", 1), ("R", -1)): _perna_em(H, l, np.array([0.13, s * 0.215, 0.475]), (0.95, s * 0.70, 0.60), (0.96, s * 0.26, -0.10))
    for l, s in (("L", 1), ("R", -1)): _segura(H, l, (s * 0.150, -0.262, 0.778), (0.80, -s * 0.06, -0.50), (-0.45, 0.0, -0.89), 0.95, (-0.25, 0.9, -0.15))
    H.gira("neck01", (0, 1, 0), 4); mira(H, (0.28, 0.80, 0.46), -4); veste_olavo(H, g, v, pele="pele_defunto", cor=(0.62, 0.57, 0.52), boca=5, abre=0.9, olho="ela", camisa=(0.30, 0.29, 0.26)); return g


# ── a mão que segura os fios ───────────────────────────────────────
def davi_mao_fio():
    """Só um braço esquerdo, comprido e magro, pendurado: a mão fechada numa trave que corre para a frente do corpo (−Y). Origem no oco da mão; o ombro fica 1,3 m acima, fora do quadro."""
    g = vazio(nome="davi_mao_fio"); v = vazio(nome="v0", pai=g); H = _magro(1.80, 2.15, 2.15, 1.45); T = _braco_len(H, "L"); _ombro_em(H, "L", (0.0, 0.02, 0.09 + 0.985 * T)); print("mão dos fios: ombro a %.2f m da trave" % (0.09 + 0.985 * T))
    _segura(H, "L", (0.0, 0.0, 0.0), (0.10, 0.0, -1.0), (0.0, -1.0, -0.05), 0.95, (-0.35, 0.6, -0.2)); _so_braco(H, pele_mat("pele_cal", (0.80, 0.78, 0.74), 0.5), v); return g
