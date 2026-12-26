"""Quem aparece no jardim dos fundos (rodada 7). Cada função é uma figura (build/figuras/<nome>.blend): só a pose; corpo, pele e roupa vêm de carne.py, trajes.py e gente4.py.
No esqueleto a frente é +X e a esquerda +Y; na cena a frente é −Y e os pés ficam em z = 0. A roupa é a de foto, presa ao corpo (nada de pano simulado): cada pessoa monta em poucos segundos."""
FIGURAS = "jar_defunto jar_joaquim jar_enterrados jar_cava jar_tabuas jar_rede jar_moca jar_poleiro jar_chuva jar_celia jar_jogado jar_desce"
import copy
from gente import *
from gente import _braco_len
from gente2 import _topo, roupa
from gente3 import _leva, _centra, _piso, _grito, _olhos_ocos, _cats
from gente4 import sapatos, veste_olavo, olavo_corpo
from gente5a import _mao, _alguem, _punhado
import carne
import trajes as T_

TERNO, COMUM, BLUSA = "male_elegantsuit01", "male_casualsuit01", "female_elegantsuit01"


# ── ajudantes ──────────────────────────────────────────────────────
def _morta(): return pele_mat("pele_defunto", (0.60, 0.57, 0.54), 0.55, 0.45)
def _cinza(k): return cabelo_mat("cabelo_jar%d" % round(k * 100), (k, k * 0.96, k * 0.90), 0.3)


def _de_pe7(H, dist=0.17, abre=0.09, frente=0.03, k=0.30):
    junta_pes(H, dist)
    for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); H.braco(l, S + np.array([frente, s * abre, -0.985 * _braco_len(H, l)]), (-1.0, 0.25, 0)); H.dedos(l, k)
    H.assenta()


def _anda(H, a=22, b=16, joelho=24, frente="L"):
    """Um passo parado no meio: a perna da frente e a de trás, os dois pés no chão."""
    f, t = (frente, "R" if frente == "L" else "L"); H.gira(f"upperleg01.{f}", (0, 1, 0), -a); H.gira(f"lowerleg01.{f}", (0, 1, 0), 5); H.gira(f"foot.{f}", (0, 1, 0), a - 8); H.gira(f"upperleg01.{t}", (0, 1, 0), b); H.gira(f"lowerleg01.{t}", (0, 1, 0), joelho); H.gira(f"foot.{t}", (0, 1, 0), 10)


def chapeu_palha(H, v, inclina=6, cor=(0.60, 0.53, 0.38), nome="palha_ch", aba=0.165, tras=0.0):
    """Chapéu de palha na cabeça, inclinado com ela."""
    t = _topo(H); fr, la, ci = carne.eixos(H); g = vazio(0, 0, 0, 0, "chapeu", v); M_ = Matrix((tuple(la), tuple(-fr), tuple(ci))).transposed(); p = t - Vector(ci) * 0.088 + Vector(fr) * (0.004 - tras); g.matrix_local = Matrix.Translation(p) @ M_.to_4x4() @ Matrix.Rotation(rad(-inclina), 4, "X")
    f = pano(nome, cor, 0.9, 150, 0.35); torno([(aba + 0.002, 0.012), (aba + 0.010, 0.004), (aba - 0.01, -0.004), (0.098, 0.002), (0.100, 0.03), (0.096, 0.085), (0.072, 0.112), (0.030, 0.104), (0.001, 0.098)], 0, 0, 0, f, 34, g).scale = (0.92, 1.10, 1); torno([(0.1025, 0.006), (0.1020, 0.034), (0.099, 0.036)], 0, 0, 0, liso("fita_palha", (0.030, 0.027, 0.024), 0.6), 34, g).scale = (0.92, 1.10, 1); return g


# ── o corpo deitado que senta de uma vez ───────────────────────────
def jar_defunto():
    """Um homem de terno, morto, deitado de costas. v0 mãos cruzadas no peito, rosto para o céu · v1 só a cabeça virou · v2 a v5 o tronco sobe, a boca abre · v6 sentado, o rosto para a câmera, a boca aberta demais · v7 o braço esticado. Quadril na origem; com rz = 90 os pés apontam para +X e a câmera fica do lado direito dele."""
    g = vazio(nome="jar_defunto"); pl = _morta(); cam = np.array([0.16, -1.0, 0.50])
    for i, (p, s, tw, vira, boca, br) in enumerate([(0, 0, 0, 0, 0, 0), (0, 3, 0, 62, 3, 0), (6, 18, 4, 50, 14, 0), (15, 33, 14, None, 24, 1), (24, 46, 26, None, 32, 1), (30, 58, 38, None, 36, 1), (32, 66, 50, None, 38, 2), (32, 78, 58, None, 40, 3)]):
        v = vazio(nome=f"v{i}", pai=g); H = Corpo(dict(age=57, male=1.0, muscle=0.34, weight=0.30, height=0.5), 1.76); junta_pes(H, 0.17); r = H.joint("root")
        for l, q in (("L", 1), ("R", -1)): _mao(H, l, (0.185 + 0.018 * (q > 0), q * 0.058, float(r[2]) + 0.315 + 0.030 * q), (0.12, -q * 0.95, 0.22), (-1.0, 0, 0), 0.35, (-0.4, 0.9, -0.5))
        H.gira("root", (0, 1, 0), -88 + p); [H.gira("upperleg01." + l, (0, 1, 0), -p) for l in LADOS]; H.gira("foot.R", (1, 0, 0), 26); H.gira("foot.L", (1, 0, 0), -26); H.gira("upperleg01.L", (0, 0, 1), 4); H.gira("upperleg01.R", (0, 0, 1), -3)
        [H.gira(o, (0, 1, 0), s * k) for o, k in (("spine05", 0.30), ("spine04", 0.24), ("spine03", 0.24), ("spine02", 0.22))]
        if tw: [H.gira(o, (0, 0, 1), -tw * k) for o, k in (("spine04", 0.30), ("spine03", 0.35), ("spine02", 0.35))]
        _centra(H); _leva(H, 0, 0, 0.018 - _piso(H))
        if br:
            for l, q in (("L", 1), ("R", -1)):
                S = H.joint("upperarm01." + l); T = _braco_len(H, l)
                if br == 3 and l == "R": _mao(H, l, S + 0.90 * T * np.array([0.10, -0.96, 0.24]), (0.05, -1.0, 0.30), (0.1, 0.2, -1.0), 0.10, (-0.2, 0.6, -0.8)); continue
                if br == 2 and l == "R": _mao(H, l, S + 0.80 * T * np.array([0.35, -0.80, -0.35]), (0.20, -1.0, 0.0), (0.0, 0.1, -1.0), 0.25, (-0.2, 0.7, -0.8)); continue
                H.braco(l, np.array([S[0] + 0.16, S[1] + q * 0.10, max(0.060, S[2] - 0.985 * T)]), (-1.0, 0.45, 0.1)); H.dedos(l, 0.30)
        if vira is None: mira(H, cam, -9)
        elif vira: H.gira("neck01", (1, 0, 0), vira * 0.30); H.gira("head", (1, 0, 0), vira * 0.70)
        if boca: _grito(H, boca, 1.0 + 0.5 * min(1, boca / 34))
        arregala(H, 0.2 if i == 0 else 1.2); _alguem(H, v, pl, TERNO, "morta" if i == 0 else "ela", cor=0.30, suja=0.55); carne.curto(H, _cinza(0.13), v, 5200)
        if i: esconde(v)
    return g


# ── Joaquim Faria ──────────────────────────────────────────────────
def jar_joaquim():
    """O dono da chácara, de terno de linho claro e chapéu de palha (1920). v0 de pé, os braços caídos · v1 a cabeça tombada · v2 sem o chapéu, que segura no peito: o rosto para cima, a boca aberta."""
    g = vazio(nome="jar_joaquim"); pl = _morta()
    for i in range(3):
        v = vazio(nome=f"v{i}", pai=g); H = Corpo(dict(age=61, male=1.0, muscle=0.22, weight=0.12, height=0.75), 1.93); junta_pes(H, 0.18); H.gira("spine02", (0, 1, 0), 4)
        for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); H.braco(l, S + np.array([0.03, s * 0.07, -0.99 * _braco_len(H, l)]), (-1.0, 0.25, 0)); H.dedos(l, 0.12)
        H.assenta(); r = H.joint("root")
        if i == 2: _mao(H, "R", (0.235, -0.030, float(r[2]) + 0.285), (0.10, 0.92, 0.30), (-1.0, 0, 0.1), 0.45, (-0.3, 0.9, -0.6)); q = H.junta("finger3-1.R")
        mira(H, ((1.0, 0.0, 0.10), (1.0, 0.0, 0.16), (1.0, 0.0, 0.66))[i], (3, 24, -8)[i])
        if i == 2: _grito(H, 36, 1.5)
        arregala(H, 1.1); corpo_malha(H, pl, v, sem=T_.por_baixo(TERNO)); olhos(H, v, 0.0, jeito="ela", fundo=0.24); T_.traje(H, TERNO, v, cima=(0.50, 0.485, 0.44), baixo=(0.47, 0.455, 0.41), suja=0.55); sapatos(H, v); mt = _cinza(0.40); carne.curto(H, mt, v, 6000, careca=0.25); carne.bigode(H, mt, v, 1000)
        if i < 2: chapeu_palha(H, v, 5)
        else:
            c = vazio(q.x + 0.075, q.y - 0.070, q.z - 0.030, 0, "chapeu_mao", v); c.rotation_euler = (rad(82), 0, rad(8)); f = pano("palha_ch", (0.60, 0.53, 0.38), 0.9, 150, 0.35); torno([(0.167, 0.012), (0.175, 0.004), (0.155, -0.004), (0.098, 0.002), (0.100, 0.03), (0.096, 0.085), (0.072, 0.112), (0.030, 0.104), (0.001, 0.098)], 0, 0, 0, f, 34, c); torno([(0.1025, 0.006), (0.1020, 0.034), (0.099, 0.036)], 0, 0, 0, liso("fita_palha", (0.030, 0.027, 0.024), 0.6), 34, c)
        if i: esconde(v)
    return g


# ── só a cabeça para fora da terra ─────────────────────────────────
def jar_enterrados():
    """Cabeças: a base do pescoço em z = 0, o rosto virado para cima, para a câmera. v0 homem calado · v1 mulher de coque · v2 velho de boca aberta · v3 uma cabeça lisa e sem idade, olhando reto (a que passa por cima das árvores)."""
    g = vazio(nome="jar_enterrados")
    for i, (sp, alt, sobe, boca, tomba, pele) in enumerate([(dict(age=38, male=1.0, muscle=0.35, weight=0.35, height=0.5), 1.76, 0.74, 0, 6, ("pele_jb0", (0.56, 0.50, 0.45))), (dict(age=44, male=0.0, muscle=0.25, weight=0.30, height=0.5), 1.66, 0.80, 7, -9, ("pele_jb1", (0.60, 0.55, 0.50))), (dict(age=80, male=1.0, muscle=0.15, weight=0.12, height=0.5), 1.72, 0.72, 34, 10, ("pele_defunto", (0.60, 0.57, 0.54))), (dict(age=70, male=0.45, muscle=0.05, weight=0.0, height=0.5), 1.70, -0.10, 5, 5, ("pele_cal", (0.68, 0.65, 0.61)))]):
        v = vazio(nome=f"v{i}", pai=g); H = Corpo(sp, alt); zn = float(H.joint("neck01")[2]); mira(H, (1.0, 0.0, sobe), tomba)
        if boca: _grito(H, boca, 1.0 + 0.45 * min(1, boca / 34))
        arregala(H, 1.2); _leva(H, -float(H.joint("neck01")[0]), 0, -zn); sem = {k for k in range(len(H.V0)) if H.V0[k][2] < zn - 0.13}; corpo_malha(H, pele_mat(pele[0], pele[1], 0.5, 0.45), v, sem=sem); olhos(H, v, 0.0, jeito=("viva", "viva", "morta", "ela")[i], fundo=0.22)
        if i == 1: carne.preso(H, _cinza(0.07), v, 9000, cheio=1.4, mechas=2)
        elif i < 3: carne.curto(H, _cinza((0.06, 0, 0.55)[i]), v, 6500, careca=(0.0, 0, 0.5)[i])
        if i: esconde(v)
    return g


# ── alguém cavando ─────────────────────────────────────────────────
def _pa(v, a, b):
    """Pá de cavar: o punho em a, a ponta da lâmina em b (pontos da cena)."""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); L = (b - a).length; g = vazio(*a, 0, "pa", v); g.rotation_euler = (-d).to_track_quat("Z", "Y").to_euler(); ca = madeira("cabo_pa", (0.40, 0.31, 0.20), (0.25, 0.19, 0.12), rugos=0.6); fe = liso("ferro_pa", (0.30, 0.30, 0.29), 0.45, 0.25, brilho=0.5)
    tubo([(0, 0, 0.0), (0, 0, -L + 0.26)], 0.0165, ca, g, "cabo", res=2); tubo([(-0.055, 0, 0.012), (0.055, 0, 0.012)], 0.0165, ca, g, "punho", res=2); w = 0.105; malha("lamina", [(-0.030, 0.0, -L + 0.30), (0.030, 0.0, -L + 0.30), (w, 0.012, -L + 0.24), (w, 0.016, -L + 0.07), (0, 0.0, -L), (-w, 0.016, -L + 0.07), (-w, 0.012, -L + 0.24)], [(0, 1, 2, 3, 4, 5, 6)], fe, False, g).modifiers.new("e", "SOLIDIFY").thickness = 0.007; return g


def jar_cava():
    """Um homem de camisa clara cavando: v0 a pá enterrada, o peso em cima · v1 forçando · v2 a terra sobe · v3 no alto · v4 jogou para o lado, e olha para a câmera. Frente −Y; joga a terra para +X."""
    g = vazio(nome="jar_cava"); pl = pele_mat("pele_jb0", (0.56, 0.50, 0.45), 0.5, 0.45); te = textura("terra_pa", "excavated_soil_wall", 0.5, (0.92, 0.88, 0.84), rel=2.0, rugos=1.0, mundo=False)
    for i, (cu, tw, jo, A, B) in enumerate([(30, 0, 20, (0.34, -0.10, 1.00), (0.66, 0.02, -0.16)), (42, 0, 30, (0.26, -0.13, 0.82), (0.88, 0.04, -0.05)), (36, 5, 26, (0.26, -0.20, 0.76), (1.04, 0.10, 0.36)), (20, 14, 14, (0.24, -0.24, 0.86), (0.98, 0.34, 0.80)), (10, 32, 8, (0.18, -0.16, 0.98), (0.66, 0.80, 0.98))]):
        v = vazio(nome=f"v{i}", pai=g); H = Corpo(dict(age=46, male=1.0, muscle=0.45, weight=0.35, height=0.5), 1.75); junta_pes(H, 0.26)
        for l, s in (("L", 1), ("R", -1)): k = jo + (8 if l == "L" else 0); H.gira("upperleg01." + l, (0, 1, 0), -k - (10 if l == "L" else -8)); H.gira("lowerleg01." + l, (0, 1, 0), 2 * k); H.gira("foot." + l, (0, 1, 0), -k + (10 if l == "L" else -8))
        [H.gira(o, (0, 1, 0), cu * k) for o, k in (("spine05", 0.40), ("spine03", 0.35), ("spine02", 0.25))]; [H.gira(o, (0, 0, 1), tw * k) for o, k in (("spine05", 0.3), ("spine03", 0.35), ("spine02", 0.35))] if tw else None
        _centra(H); H.assenta(); a, b = np.array(A), np.array(B); d = (b - a) / np.linalg.norm(b - a); m = a + (b - a) * 0.44
        _mao(H, "R", a - d * 0.01 + np.array([-0.055, 0, 0.055]), d + np.array([0.3, 0.0, -0.2]), (0.2, 0.2, -1.0), 0.85, (-0.6, 0.8, 0.1)); _mao(H, "L", m + np.array([-0.050, 0.045, 0.050]), (0.55, -0.80, -0.15), (0.2, 0.1, -1.0), 0.80, (-0.3, 0.9, -0.5))
        mira(H, (0.55, 0.05, -0.85) if i < 3 else ((0.75, 0.35, -0.55) if i == 3 else (0.72, -0.68, 0.42)), 0); arregala(H, 1.0 if i == 4 else 0.3); _alguem(H, v, pl, COMUM, "viva" if i < 4 else "ela", cima=(0.56, 0.54, 0.48), baixo=(0.090, 0.082, 0.074), suja=0.6); carne.curto(H, _cinza(0.05), v, 5200)
        p = [Vector(R_BASE @ q) for q in (a, b)]; q = _pa(v, *p)
        if i in (1, 2, 3): u = (p[1] - p[0]).normalized(); c = p[1] - u * 0.13 + Vector((0, 0, 0.045)); o = bola(0.092, *c, te, sz=0.55, pai=v, seg=14, nome="torrao"); o.rotation_euler[2] = 0.4
        if i: esconde(v)
    return g


# ── Olavo com as tábuas ────────────────────────────────────────────
def jar_tabuas():
    """Olavo leva no ombro as tábuas que arrancou da cerca (1975). Andando, de camisa clara e suspensório; o rosto virado para a câmera."""
    g = vazio(nome="jar_tabuas"); v = vazio(nome="v0", pai=g); H = olavo_corpo(1.74); junta_pes(H, 0.16); _anda(H, 20, 14, 20); H.gira("spine05", (0, 1, 0), 5); H.gira("spine02", (1, 0, 0), -4); _centra(H); H.assenta(); S = H.joint("upperarm01.L"); z = float(S[2]) + 0.075; y = float(S[1]) + 0.015
    _mao(H, "L", (0.30, y + 0.035, z - 0.045), (0.25, -0.85, 0.45), (-0.2, 0.0, 1.0), 0.55, (0.5, 0.9, -0.9)); S = H.joint("upperarm01.R"); H.braco("R", S + np.array([0.14, -0.10, -0.95 * _braco_len(H, "R")]), (-1.0, 0.3, 0)); H.dedos("R", 0.45); mira(H, (0.90, -0.42, 0.20), -4); arregala(H, 0.9); veste_olavo(H, g, v)
    rnd = random.Random(3)
    for k in range(4): c = Vector(R_BASE @ np.array([0.16 + rnd.uniform(-0.10, 0.10), y + rnd.uniform(-0.012, 0.012), z + 0.030 * k])); caixa(0.150, 2.15 + rnd.uniform(-0.15, 0.1), 0.024, c.x, c.y, c.z - 0.010, madeira("tab_ol%d" % (k % 2), ((0.36, 0.31, 0.24), (0.28, 0.24, 0.19))[k % 2], ((0.20, 0.17, 0.13), (0.15, 0.125, 0.10))[k % 2], 1, 0.9), 0.004, rz=rnd.uniform(-1.6, 1.6), rx=3, pai=v)
    return g


# ── o enterro na rede ──────────────────────────────────────────────
def jar_rede():
    """Dois homens de chapéu andando com uma vara no ombro (a rede é da cena). v0 o da frente, v1 o de trás: os dois à mostra. Andam para −Y; a vara passa em x = +0.17, z = 1.46."""
    g = vazio(nome="jar_rede")
    for i, (sp, alt, pas) in enumerate([(dict(age=52, male=1.0, muscle=0.40, weight=0.25, height=0.5), 1.72, "L"), (dict(age=35, male=1.0, muscle=0.45, weight=0.30, height=0.5), 1.72, "R")]):
        v = vazio(nome=f"v{i}", pai=g); H = Corpo(sp, alt); junta_pes(H, 0.16); _anda(H, 19, 14, 22, pas); H.gira("spine05", (0, 1, 0), 7); _centra(H); H.assenta(); S = H.joint("upperarm01.L"); zv = float(S[2]) + 0.078; g[f"vara{i}"] = zv
        _mao(H, "L", (float(S[0]) + 0.225, float(S[1]) + 0.030, zv - 0.055), (0.25, -0.75, 0.55), (-0.2, 0.0, 1.0), 0.75, (0.4, 0.9, -1.0)); S = H.joint("upperarm01.R"); H.braco("R", S + np.array([-0.10 if i else 0.14, -0.09, -0.96 * _braco_len(H, "R")]), (-1.0, 0.3, 0)); H.dedos("R", 0.4)
        H.gira("neck01", (0, 1, 0), 8); mira(H, (0.92, -0.10, -0.34) if i == 0 else (0.86, -0.50, 0.10), 0); arregala(H, 0.8); _alguem(H, v, pele_mat("pele_jr%d" % i, ((0.44, 0.36, 0.30), (0.40, 0.32, 0.27))[i], 0.4), COMUM, "morta", cima=((0.52, 0.50, 0.44), (0.38, 0.36, 0.31))[i], baixo=((0.10, 0.092, 0.082), (0.20, 0.185, 0.16))[i], suja=0.65); carne.curto(H, _cinza((0.30, 0.05)[i]), v, 4500); chapeu_palha(H, v, 4)
    return g


# ── a moça do tanque ───────────────────────────────────────────────
def _boca(H, abre, estica=1.15):
    """A boca aberta com a cabeça em qualquer posição (deitada, de ponta-cabeça, virada)."""
    lat = H.M["head"][:3, :3] @ np.array([0, 1.0, 0]); H.alongar("jaw", estica); H.gira("jaw", tuple(lat / np.linalg.norm(lat)), abre)


def _cabeca(H, k):
    """A cabeça k vezes maior, para o rosto se ler de longe; vale também para quem está deitado."""
    p = H.joint("head"); M_ = np.eye(4); M_[:3, :3] *= k; M_[:3, 3] = p - p * k; H.apply("head", M_)


def _chita(nome="chita_moca", fundo=(0.050, 0.047, 0.045), bola_=(0.52, 0.50, 0.46), n=24.0):
    """Pano escuro de bolinhas claras, preso ao desenho da roupa: de longe se lê como vestido, nunca como pele."""
    if nome in base_mats(): return base_mats()[nome]
    m, nt, N, L, b = novo_mat(nome); tc = N.new("ShaderNodeTexCoord"); vo = N.new("ShaderNodeTexVoronoi"); vo.voronoi_dimensions = "2D"; vo.inputs["Scale"].default_value = n; vo.inputs["Randomness"].default_value = 0.30; r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[1].position = 0.24, 0.30; e[0].color, e[1].color = (*bola_, 1), (*fundo, 1)
    L.new(tc.outputs["UV"], vo.inputs["Vector"]); L.new(vo.outputs["Distance"], r.inputs[0]); L.new(r.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.8; base_mats()[nome] = m; return m


def _xadrez(nome="xadrez_jg", claro=(0.36, 0.345, 0.315), escuro=(0.050, 0.047, 0.044), n=8.0):
    """Camisa xadrez, presa ao desenho da roupa: ninguém confunde com o peito nu."""
    if nome in base_mats(): return base_mats()[nome]
    m, nt, N, L, b = novo_mat(nome); tc = N.new("ShaderNodeTexCoord"); mx = N.new("ShaderNodeMath"); mx.operation = "ADD"
    for i, eixo in enumerate(("X", "Y")): w = N.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.bands_direction = eixo; w.inputs["Scale"].default_value = n; w.inputs["Distortion"].default_value = 0.0; L.new(tc.outputs["UV"], w.inputs["Vector"]); L.new(w.outputs["Fac"], mx.inputs[i])
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; d = N.new("ShaderNodeMath"); d.operation = "MULTIPLY"; d.inputs[1].default_value = 0.5; e[0].position, e[1].position = 0.30, 0.72; e[0].color, e[1].color = (*escuro, 1), (*claro, 1)
    L.new(mx.outputs[0], d.inputs[0]); L.new(d.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.85; base_mats()[nome] = m; return m


def jar_moca():
    """Uma moça de vestido escuro de bolinhas e gola branca, o cabelo comprido, molhado, sobe de dentro do tanque: a beira passa em z = 0 e a da frente fica em y = -0,20. v0 o corpo reto, os braços dentro da água (a cena abaixa) · v1 as mãos agarram a beira, a cabeça pendida · v2 a cabeça sobe · v3 o rosto para a câmera · v4 debruçada, a boca aberta demais. Da cintura para baixo não há corpo."""
    g = vazio(nome="jar_moca"); pl = pele_mat("pele_afogada", (0.36, 0.35, 0.34), 0.65, 0.35)
    for i, (zs, a, b, d, tb, bo, fr) in enumerate([(0.34, 4, 2, (1.0, 0.02, 0.24), 0, 0, 0.16), (0.22, 20, 16, (1.0, 0.0, -0.95), 4, 0, 0.40), (0.28, 17, 13, (1.0, 0.04, -0.25), -6, 0, 0.20), (0.33, 12, 9, (1.0, 0.06, 0.34), 8, 4, 0.08), (0.37, 18, 13, (1.0, 0.08, 0.42), 17, 21, 0.08)]):
        v = vazio(nome=f"v{i}", pai=g); H = Corpo(dict(age=27, male=0.0, muscle=0.10, weight=0.05, height=0.5), 1.62); H.gira("spine03", (0, 1, 0), a); H.gira("spine02", (0, 1, 0), b); S = (H.joint("upperarm01.L") + H.joint("upperarm01.R")) / 2; _leva(H, (0.0 if i == 0 else 0.03) - float(S[0]), -float(S[1]), zs - float(S[2]))
        for l, q in (("L", 1), ("R", -1)):
            if i: _mao(H, l, (0.205, 0.175, 0.050) if q > 0 else (0.105, -0.190, 0.050), (0.95, q * 0.06, -0.38), (0.15, 0, -1.0), 0.45, (-0.3, 0.9, 0.35))
            else: S = H.joint("upperarm01." + l); H.braco(l, S + np.array([0.03, q * 0.02, -0.97 * _braco_len(H, l)]), (-1.0, 0.2, 0)); H.dedos(l, 0.3)
        _cabeca(H, 1.07); H.gira("neck01", (0, 1, 0), 5); mira(H, d, tb); _boca(H, bo, 1.0 + bo / 90) if bo else None; arregala(H, 1.15); zq = float(H.J[H.bones["root"]["head"]][2]) - 0.02
        sem = {k for k in range(len(H.V0)) if H.V0[k][2] < zq and abs(H.V0[k][1]) < 0.20}; corpo_malha(H, pl, v, sem=T_.por_baixo(BLUSA) | sem); olhos(H, v, 0.0, jeito="ela", fundo=0.24); T_.traje(H, BLUSA, v, cima=(0.10, 0.095, 0.09), pecas=("cima",), suja=0.35, solta=0.011, amassa=0.009, liso_=0.90, so=lambda p: p[2] > zq)[0].data.materials[0] = _chita()
        roupa(H, "gola_moca", ("torso", "neck"), pano("gola_moca", (0.66, 0.64, 0.59), 0.5, 160, 0.2), 0.012, 0.004, 0.02, v, lambda i: abs(H.V0[i][1]) < 0.105, 1, float(H.J[H.bones["neck01"]["head"]][2]) - 0.055); omb = [tuple(H.junta("upperarm01." + l)) for l in LADOS]
        cabelo(H, cabelo_mat("cabelo_molhado", (0.016, 0.014, 0.013), 0.2), 1500, (0.42, 0.62), 0.0052, 26, True, 9, v, [(omb[0], 0.085), (omb[1], 0.085)], queda=1.1, volume_=0.004, frente=fr)
        if i: esconde(v)
    return g


# ── gente no poleiro ───────────────────────────────────────────────
def jar_poleiro():
    """Três pessoas agachadas numa vara, nas poses das três galinhas: v0 atenta, v1 encolhida dormindo, v2 de pescoço esticado. As mãos escondidas debaixo dos braços, como asas. Todas à mostra; pés em z = 0."""
    g = vazio(nome="jar_poleiro")
    for i, (sp, alt, pele, ci, ba, olha, tomba) in enumerate([(dict(age=50, male=1.0, muscle=0.25, weight=0.25, height=0.4), 1.62, (0.56, 0.50, 0.45), (0.21, 0.20, 0.175), (0.36, 0.34, 0.30), (0.72, -0.62, 0.34), 18), (dict(age=68, male=0.0, muscle=0.15, weight=0.30, height=0.4), 1.52, (0.60, 0.56, 0.52), (0.115, 0.110, 0.105), (0.27, 0.25, 0.23), (0.62, 0.55, -0.62), 24), (dict(age=29, male=1.0, muscle=0.25, weight=0.15, height=0.4), 1.64, (0.58, 0.51, 0.46), (0.31, 0.295, 0.26), (0.090, 0.085, 0.078), (0.85, 0.10, 0.52), -12)]):
        v = vazio(nome=f"v{i}", pai=g); H = Corpo(sp, alt); junta_pes(H, 0.20); senta(H, 122, 142, 15); [H.gira("foot." + l, (0, 1, 0), 8) for l in LADOS]; [H.gira(o, (0, 1, 0), a) for o, a in (("spine05", (22, 26, 16)[i]), ("spine03", (12, 20, 8)[i]), ("spine02", (8, 18, 4)[i]))]
        H.assenta(); f = [H.joint("foot." + l) for l in LADOS]; _leva(H, -float(f[0][0] + f[1][0]) / 2 - 0.05, 0)
        for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); _mao(H, l, S + np.array([0.125, -s * 0.085, -0.150]), (-0.15, -s * 0.95, -0.25), (-1.0, 0, 0.1), 0.65, (-0.15, 1.0, -0.30))
        if i == 2: H.alongar("neck01", 1.35); H.alongar("neck02", 1.35)
        mira(H, olha, tomba); arregala(H, (1.1, 0, 1.3)[i]); pc = BLUSA if i == 1 else COMUM; _alguem(H, v, pele_mat("pele_jp%d" % i, pele, 0.5, 0.45), pc, ("ela", "morta", "ela")[i], cima=ci, baixo=ba, suja=0.6)
        carne.preso(H, _cinza(0.36), v, 9000, cheio=1.8, mechas=2) if i == 1 else carne.curto(H, _cinza((0.09, 0, 0.05)[i]), v, 5200)
    return g


# ── o homem do guarda-chuva ────────────────────────────────────────
def jar_chuva():
    """De sobretudo escuro e guarda-chuva aberto, o cabo encostado no ombro: de cima só se vê o pano preto e o corpo do peito para baixo. A ponta fica em (−0.10, −0.13, 2.20); o pano tem 0.60 de raio."""
    g = vazio(nome="jar_chuva"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=52, male=1.0, muscle=0.35, weight=0.40, height=0.55), 1.80); junta_pes(H, 0.17); H.assenta(); r = H.joint("root"); zr = float(r[2])
    _mao(H, "R", (0.215, -0.115, zr + 0.330), (0.30, 0.55, 0.75), (-0.9, 0.35, 0.1), 0.85, (-0.3, 0.7, -0.9)); S = H.joint("upperarm01.L"); H.braco("L", S + np.array([0.03, 0.09, -0.985 * _braco_len(H, "L")]), (-1.0, 0.25, 0)); H.dedos("L", 0.35); mira(H, (1.0, 0.0, 0.05), 0); arregala(H, 0.9)
    _alguem(H, v, _morta(), TERNO, "ela", cor=0.18, suja=0.2); carne.curto(H, _cinza(0.06), v, 5200); q = _punhado(H, "R", 3); fe = liso("haste_gc", (0.34, 0.34, 0.33), 0.35, 0.4, brilho=0.6); pa = liso("pano_gc", (0.026, 0.026, 0.028), 0.42, brilho=0.55); cb = madeira("cabo_gc", (0.20, 0.12, 0.07), (0.12, 0.07, 0.04), rugos=0.4)
    u = vazio(q.x, q.y, q.z, 0, "guarda_chuva", v); u.rotation_euler = (rad(4), rad(3), 0); top = 2.20 - q.z; tubo([(0, 0, -0.10), (0, 0, top)], 0.0075, fe, u, "haste", res=2); tubo([(0, 0, 0.05), (0, 0, -0.12), (0, 0.012, -0.155), (0, 0.040, -0.165), (0, 0.062, -0.140)], 0.0135, cb, u, "cabo", res=5); R_, n = 0.60, 8

    def copa(a, w):
        k = a * n; f = k - math.floor(k); t = 2 * math.pi * a; barriga = 1 - 0.085 * math.sin(math.pi * f) * w; r_ = R_ * math.sin(w * 1.12) / math.sin(1.12) * barriga; return (r_ * math.cos(t), r_ * math.sin(t), top - 0.02 - 0.30 * (1 - math.cos(w * 1.12)) / (1 - math.cos(1.12)) + 0.022 * math.sin(math.pi * f) * w * w)
    grade("pano_gc", n * 10, 16, copa, pa, u, 0.002)
    for k in range(n): P = [copa(k / n, w) for w in (0.03, 0.3, 0.6, 0.85, 1.0)]; tubo([(x * 1.0, y * 1.0, z - 0.008) for x, y, z in P], 0.0038, fe, u, "vareta", res=3); x, y, z = copa(k / n, 0.52); tubo([(0, 0, top - 0.36), (x, y, z - 0.012)], 0.0030, fe, u, "escora", res=2); x, y, z = P[-1]; bola(0.0075, x * 1.008, y * 1.008, z - 0.008, fe, pai=u, seg=8)
    torno([(0.010, 0.0), (0.009, 0.035), (0.003, 0.055)], 0, 0, top - 0.015, fe, 10, u); return g


# ── Célia indo embora ──────────────────────────────────────────────
def jar_celia():
    """Célia aos vinte anos, de mala na mão (1980). v0 andando, para se ver de costas · v1 parada, o rosto virado por cima do ombro. Anda para −Y."""
    g = vazio(nome="jar_celia")
    for i in range(2):
        v = vazio(nome=f"v{i}", pai=g); H = Corpo(dict(age=20, male=0.0, muscle=0.30, weight=0.32, height=0.5), 1.63)
        if i == 0: junta_pes(H, 0.13); _anda(H, 19, 15, 24)
        else: junta_pes(H, 0.16)
        H.gira("spine02", (1, 0, 0), 3); _centra(H); H.assenta(); S = H.joint("upperarm01.R"); T = _braco_len(H, "R"); H.braco("R", S + np.array([0.02, -0.055, -0.99 * T]), (-1.0, 0.2, 0)); H.dedos("R", 0.85); S = H.joint("upperarm01.L"); H.braco("L", S + np.array([0.14 if i == 0 else 0.03, 0.10, -0.96 * _braco_len(H, "L")]), (-1.0, 0.3, 0)); H.dedos("L", 0.35)
        if i: [H.gira(o, (0, 0, 1), a) for o, a in (("spine03", 14), ("spine02", 18), ("neck01", 18), ("neck02", 24))]; mira(H, (-0.62, 0.78, 0.22), 6)
        arregala(H, 0.7); _alguem(H, v, pele_mat("pele_jc", (0.60, 0.52, 0.46), 0.15), BLUSA, "viva", cima=(0.120, 0.112, 0.118), baixo=(0.40, 0.385, 0.345), suja=0.15, liso_=0.7); carne.preso(H, _cinza(0.045), v, 12000, cheio=1.6, mechas=1); q = _punhado(H, "R", 3); m = vazio(q.x, q.y, q.z, 90, "mala_c", v); co = liso("mala_couro", (0.215, 0.150, 0.095), 0.55); fe = liso("mala_metal", (0.40, 0.38, 0.32), 0.35, 0.4, brilho=0.6)
        caixa(0.50, 0.165, 0.350, 0, 0, -0.405, co, 0.022, pai=m); [caixa(0.030, 0.172, 0.356, s * 0.150, 0, -0.408, liso("mala_cinta", (0.090, 0.060, 0.038), 0.5), 0.006, pai=m) for s in (-1, 1)]; [caixa(0.045, 0.012, 0.040, s * 0.150, -0.088, -0.130, fe, 0.003, pai=m) for s in (-1, 1)]; tubo([(-0.075, 0, -0.055), (-0.060, 0, -0.010), (0.060, 0, -0.010), (0.075, 0, -0.055)], 0.011, liso("mala_cinta", (0.090, 0.060, 0.038), 0.5), m, "alca", res=4)
        if i: esconde(v)
    return g


# ── pernas para fora do carrinho ───────────────────────────────────
def jar_jogado():
    """Um homem morto largado de costas em cima do carrinho: os joelhos dobram na beira de trás, os ombros passam da beira da frente, a cabeça pende de ponta-cabeça, virada para o lado direito dele, de boca aberta, e os braços caem quase até o chão. A beira do carrinho passa em z = 0 e o meio dele em y = 0; os pés para -Y, a cabeça para +Y."""
    g = vazio(nome="jar_jogado"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=46, male=1.0, muscle=0.30, weight=0.26, height=0.5), 1.74); junta_pes(H, 0.22); H.gira("root", (0, 1, 0), -84)
    for l, a, b, c in (("L", 3, 60, 4), ("R", 9, 72, -3)): H.gira("upperleg01." + l, (0, 1, 0), a); H.gira("lowerleg01." + l, (0, 1, 0), b); H.gira("upperleg01." + l, (0, 0, 1), c); H.gira("foot." + l, (0, 1, 0), 24)
    [H.gira(o, (0, 1, 0), -k) for o, k in (("spine05", 3), ("spine04", 6), ("spine03", 10), ("spine02", 12))]; j = (H.joint("lowerleg01.L") + H.joint("lowerleg01.R")) / 2; r = H.joint("root"); _leva(H, 0.37 - float(j[0]), -float(r[1]), 0.0); c = _cats(); V = H.skin(); z = min(V[i][2] for i in c if c[i] in ("torso", "hips") and -0.40 < V[i][0] < 0.28); _leva(H, 0, 0, 0.028 - float(z))
    for l, d, dd, pm, k, po in (("R", (-0.06, -0.19, -0.98), (-0.25, -0.20, -0.95), (-1.0, 0.0, 0.2), 0.40, (-0.3, 0.9, 0.1)), ("L", (-0.74, 0.34, -0.58), (-0.55, 0.10, -0.83), (0.3, 0.1, -1.0), 0.35, (0.1, 0.9, 0.3))): S = H.joint("upperarm01." + l); _mao(H, l, S + (0.84 if l == "R" else 0.94) * _braco_len(H, l) * np.array(d), dd, pm, k, po)
    _cabeca(H, 1.08); [H.gira(o, (0, 1, 0), -k) for o, k in (("neck01", 16), ("neck02", 14), ("head", 10))]; n = H.joint("head") - H.joint("neck01"); n = tuple(n / np.linalg.norm(n)); [H.gira(o, n, -k) for o, k in (("neck01", 14), ("neck02", 16), ("head", 26))]; _boca(H, 20, 1.18); arregala(H, 1.2)
    tr = _alguem(H, v, _morta(), COMUM, "ela", cima=(0.18, 0.17, 0.155), baixo=(0.085, 0.078, 0.070), suja=0.6); [o.data.materials.__setitem__(0, _xadrez()) for o in tr if o.name.startswith("traje_cima")]; carne.curto(H, _cinza(0.07), v, 5200); return g


# ── quem desce a parede da casinha ─────────────────────────────────
def jar_desce():
    """De bruços, braços e pernas abertos como os de uma aranha, a cabeça virada para trás até olhar quem está atrás dela. No chão a frente é −Y; na parede, gira 90 em X e desce de cabeça para baixo."""
    g = vazio(nome="jar_desce"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=49, male=1.0, muscle=0.22, weight=0.08, height=0.6), 1.80); H.gira("root", (0, 1, 0), 86)
    for l, s, a, b in (("L", 1, 66, 82), ("R", -1, 44, 60)): H.gira("upperleg01." + l, (0, 0, 1), -s * a); H.gira("lowerleg01." + l, (0, 0, 1), s * b); H.gira("foot." + l, (0, 1, 0), 48)
    z0 = _piso(H); [H.gira(o, (0, 1, 0), -k) for o, k in (("spine03", 7), ("spine02", 8), ("spine01", 6))]
    for l, s, x, y in (("L", 1, 0.44, 0.24), ("R", -1, 0.14, 0.40)): S = H.joint("upperarm01." + l); H.braco(l, np.array([S[0] + x, S[1] + s * y, z0 + 0.045]), (-0.35, 0.9, 1.0)); H.dedos(l, 0.10)
    H.gira("neck01", (0, 1, 0), -24); H.gira("neck02", (0, 1, 0), -14); mira(H, (0.42, -0.22, 0.90), 9); arregala(H, 1.2); r = H.joint("root"); _leva(H, -float(r[0]) - 0.30, -float(r[1]), 0.016 - z0)
    _alguem(H, v, _morta(), COMUM, "ela", cima=(0.46, 0.44, 0.39), baixo=(0.105, 0.096, 0.086), suja=0.65); carne.curto(H, _cinza(0.05), v, 6000); return g
