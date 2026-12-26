"""Quem aparece no Banheiro (CAM 8). Cada função é uma figura (build/figuras/<nome>.blend): só a pose; corpo, pele e roupa vêm de carne.py, trajes.py, gente3.py e gente4.py.
No esqueleto a frente é +X e a esquerda +Y; na cena a frente é −Y e os pés ficam em z = 0. As que saem de dentro da água são feitas só do quadril para cima, com a origem no quadril."""
from gente import *
from gente import _braco_len, _camisola, _alonga_ela, _gola, _malha_grupo, _vestido_sentado
from gente2 import roupa, bracos_baixos, _cats, HOMEM, cabelo_curto, _palma_no_vidro
from gente3 import _leva, _centra, _grito, _olhos_ocos
from gente5a import _faixa, _deitada, _eixo, _punhado, _rosto, _antebraco
from gente4 import olavo_corpo, veste_olavo, olho_no_fundo, sapatos, _tecido
from gente5b import _mao, _de_pe, _no_chao, _uniforme, _finos_brancos, _u
import carne
import trajes as T_

FIGURAS = "afogada molhada cabeca_vaso velha_agua espia penteia barba doze_faixa lavada empoleirado braco_porta"


def _molha(mt, rugos=0.34, brilho=0.45):
    """Pano encharcado: gruda e devolve a luz."""
    for n in mt.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED": n.inputs["Roughness"].default_value = rugos; n.inputs["Specular IOR Level"].default_value = brilho
    return mt


def _abaixo(H, z): return {i for i, p in enumerate(H.skin()) if p[2] < z}                  # o que fica debaixo da água não se desenha


def _para_origem(H): r = H.joint("root"); _leva(H, -float(r[0]), -float(r[1]), -float(r[2]))


def afogada():
    """Uma mulher de camisola molhada, do quadril para cima. v0 boiando: olhos e boca fechados, as mãos juntas na barriga. v1 sentada de repente: a boca aberta demais, uma mão em cada borda da banheira (0,31 m para cada lado, 0,30 m acima do quadril), o rosto virado para a câmera, à direita dela e no alto."""
    g = vazio(nome="afogada"); pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6)
    for i in (0, 1):
        v = vazio(nome=f"v{i}", pai=g); H = Corpo(dict(age=52, male=0.0, muscle=0.05, weight=0.05, height=0.55), 1.68); _para_origem(H); H.alongar("neck01", 1.12); H.alongar("neck02", 1.12)
        if i:
            H.gira("spine05", (0, 1, 0), 4); H.gira("spine03", (0, 0, 1), -8); H.gira("spine02", (0, 0, 1), -10)
            for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([0.10, s * 0.315, 0.345]), (-0.8, s * 0.9, 0.1)); _mao(H, l, (0.25, s * 0.80, -0.52), (0.0, -s * 0.45, -0.9), 0.55)
        else:
            for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([0.150, s * 0.060, 0.115 + 0.012 * s]), (-0.5, s * 0.9, -0.3)); _mao(H, l, (0.05, -s * 1.0, -0.18), (-1.0, 0, 0), 0.25)
        c = corpo_malha(H, pl); cam = _camisola(H, -0.13, 1.55, 0.35, 26, c, massa=0.34, pregas=0.020, franzido=0.009); _gola(cam, H); veste(cam, _molha(camisola_mat("camisola_agua", (0.44, 0.42, 0.38), 0.75)), 0.003, 1, v); bpy.data.objects.remove(c, do_unlink=True)
        if i: mira(H, (0.62, -0.62, 0.52), 9); _grito(H, 37, 1.55); arregala(H, 1.3)
        else: H.gira("neck01", (0, 1, 0), -4); H.gira("head", (0, 1, 0), -8); arregala(H, -1.2); H.gira("jaw", (0, 1, 0), 3)
        corpo_malha(H, pl, v, sem=_abaixo(H, -0.10)); _olhos_ocos(H, v) if i else olho_no_fundo(H, v); omb = [tuple(H.junta("upperarm01." + l)) for l in LADOS]
        cabelo(H, cabelo_mat("cabelo_breu", (0.020, 0.019, 0.018)), 1100, (0.42, 0.62), 0.0044, 26, False, 5, v, [(omb[0], 0.074), (omb[1], 0.074)], queda=0.98, volume_=0.004)
    return g


def molhada():
    """Uma mulher de vestido preto, encharcada, em pé: o cabelo comprido colado. v0 de cabeça baixa, o cabelo na frente do rosto. v1 levantou a cabeça para a câmera: o rosto branco, a boca aberta."""
    g = vazio(nome="molhada"); H = Corpo(dict(age=48, male=0.0, muscle=0.08, weight=0.08, height=0.6), 1.70); junta_pes(H, 0.12); H.gira("spine02", (0, 1, 0), 5); pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6); T = _braco_len(H, "L")
    for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); H.braco(l, S + np.array([0.09, s * 0.12, -0.975 * T]), (-1.0, 0.25, 0)); H.dedos(l, 0.30)
    H.assenta(); c = corpo_malha(H, pl); ve = _camisola(H, 0.10, 1.80, 0.40, 32, c, massa=0.34, pregas=0.026, franzido=0.008); veste(ve, _molha(camisola_mat("vestido_agua", (0.026, 0.025, 0.027), 0.3), 0.26, 0.6), 0.003, 1, g); bpy.data.objects.remove(c, do_unlink=True); M0 = {b: H.M[b].copy() for b in H.M}
    for i in (0, 1):
        for b in M0: H.M[b] = M0[b].copy()
        H._dirty = True; v = vazio(nome=f"v{i}", pai=g)
        if i: mira(H, (1.0, 0.0, 0.62), 12); _grito(H, 30, 1.35); arregala(H, 1.3)
        else: H.gira("neck01", (0, 1, 0), 14); H.gira("neck02", (0, 1, 0), 12); H.gira("head", (0, 1, 0), 18)
        corpo_malha(H, pl, v); _olhos_ocos(H, v); omb = [tuple(H.junta("upperarm01." + l)) for l in LADOS]; pe = tuple(H.junta("spine02") + Vector((0, -0.05, 0.02)))
        cabelo(H, cabelo_mat("cabelo_breu", (0.020, 0.019, 0.018)), 1200, (0.58, 0.82), 0.0044, 28, not i, 5, v, [(omb[0], 0.080), (omb[1], 0.080), (pe, 0.115)], queda=0.96, volume_=0.005)
    return g


def cabeca_vaso():
    """Só a cabeça e o pescoço de uma mulher, o cabelo molhado grudado: para sair de dentro do vaso. Origem na base do pescoço; o rosto olha para −Y e para o alto, os olhos muito abertos."""
    g = vazio(nome="cabeca_vaso"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=38, male=0.0, muscle=0.05, weight=0.05, height=0.5), 1.60); r = H.joint("neck01"); _leva(H, -float(r[0]), -float(r[1]), -float(r[2])); mira(H, (0.84, 0.0, 0.54), 10); arregala(H, 1.4); pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6)
    corpo_malha(H, pl, v, sem=_abaixo(H, -0.015)); _olhos_ocos(H, v); cabelo(H, cabelo_mat("cabelo_breu", (0.020, 0.019, 0.018)), 1200, (0.17, 0.30), 0.0046, 22, False, 9, v, (), queda=1.0, volume_=0.003); return g


def velha_agua():
    """Uma velha de camisola encharcada, do quadril para cima, os braços para baixo da água, o cabelo branco escorrido. Olha para a câmera, no alto. v1 de boca aberta."""
    g = vazio(nome="velha_agua"); H = Corpo(dict(age=82, male=0.0, muscle=0.10, weight=0.16, height=0.4), 1.60); _para_origem(H); H.gira("spine05", (0, 1, 0), 5); H.gira("spine02", (0, 1, 0), 9); pl = pele_mat("pele_defunto", (0.62, 0.59, 0.56), 0.6); T = _braco_len(H, "L")
    for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); H.braco(l, S + np.array([0.16, s * 0.02, -0.94 * T]), (-1.0, 0.35, 0)); H.dedos(l, 0.3)
    c = corpo_malha(H, pl); cam = _camisola(H, -0.13, 1.30, 0.30, 26, c, massa=0.34, pregas=0.018, franzido=0.009); veste(cam, _molha(camisola_mat("camisola_agua", (0.44, 0.42, 0.38), 0.75)), 0.003, 1, g); bpy.data.objects.remove(c, do_unlink=True); M0 = {b: H.M[b].copy() for b in H.M}
    for i in (0, 1):
        for b in M0: H.M[b] = M0[b].copy()
        H._dirty = True; v = vazio(nome=f"v{i}", pai=g); mira(H, (0.84, 0.0, 0.54), 0); arregala(H, 1.1)
        if i: _grito(H, 30, 1.3)
        corpo_malha(H, pl, v, sem=_abaixo(H, -0.10)); _olhos_ocos(H, v); omb = [tuple(H.junta("upperarm01." + l)) for l in LADOS]; cabelo(H, _finos_brancos(), 1000, (0.30, 0.44), 0.0042, 24, False, 6, v, [(omb[0], 0.074), (omb[1], 0.074)], queda=0.98, volume_=0.003)
    return g


def espia():
    """Um velho comprido e careca de cara colada num vidro: as palmas abertas dos dois lados do rosto, a cabeça deitada para o lado. Origem nos olhos (z = 0); o vidro fica em y = −0,115. Só do peito para cima."""
    g = vazio(nome="espia"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=84, male=1.0, muscle=0.05, weight=0.0, height=0.8), 1.94); H.alongar("neck01", 1.25); H.alongar("neck02", 1.25); mira(H, (0.93, 0.0, -0.36), 24); arregala(H, 1.5); H.gira("jaw", (0, 1, 0), 9); m = (np.array(_rosto(H)["meio"], float)); _leva(H, -float(m[0]), -float(m[1]), -float(m[2]))
    for l, s in (("L", 1), ("R", -1)): _palma_no_vidro(H, l, np.array([0.092, s * 0.205, -0.085 - 0.030 * s]), 8, s * 9, (-0.6, 0.9, -1.0))
    pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6); corpo_malha(H, pl, v, sem=_abaixo(H, -0.75)); _olhos_ocos(H, v); roupa(H, "paleto_e", ("torso", "uarm", "larm"), pano("paleto_e", (0.030, 0.029, 0.032), 0.4, 90, 0.3), 0.026, 0.008, 0.06, v, lambda i: H.V0[i][2] > 1.05, 1); return g


PENTE = (0.0, 0.34, 0.68, 1.0)                                                          # quanto a mão já desceu pelo cabelo em cada quadro


def penteia():
    """Uma mulher de camisola sentada na beira da banheira (assento a 0,585 m), de costas, penteando o cabelo molhado, que chega ao chão. v0 a v3: a mão direita desce com o pente. Origem no quadril, no chão; a frente (−Y) é para dentro da banheira."""
    g = vazio(nome="penteia"); H = Corpo(dict(age=30, male=0.0, muscle=0.12, weight=0.12, height=0.6), 1.68); senta(H, 80, 62, 4); H.gira("spine05", (0, 1, 0), 3); assento(H, 0.585); r = H.joint("root"); _leva(H, -float(r[0]), -float(r[1])); H.gira("neck01", (0, 1, 0), 8); H.gira("head", (1, 0, 0), -12); pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6)
    j = H.joint("lowerleg01.L"); H.braco("L", np.array([float(j[0]) - 0.14, 0.10, float(j[2]) + 0.075]), (-0.4, 0.9, -0.4)); H.dedos("L", 0.2); c = corpo_malha(H, pl); ve = _vestido_sentado(H, c, 0.34, 26, mangas=0.30, massa=0.28); veste(ve, _molha(camisola_mat("camisola_agua", (0.44, 0.42, 0.38), 0.75)), 0.003, 1, g); bpy.data.objects.remove(c, do_unlink=True)
    M0 = {b: H.M[b].copy() for b in H.M}; h = H.joint("head"); os_ = liso("pente_osso", (0.72, 0.68, 0.58), 0.35, brilho=0.6)
    for i, k in enumerate(PENTE):
        for b in M0: H.M[b] = M0[b].copy()
        H._dirty = True; v = vazio(nome=f"v{i}", pai=g); p = np.array([float(h[0]) - 0.06 - 0.13 * math.sin(math.pi * min(1, k * 0.9)), -0.150 - 0.055 * k, float(h[2]) + 0.215 - 0.50 * k]); H.braco("R", p, (-0.55, 1.0, -0.15 - 0.5 * k)); _mao(H, "R", (-0.45, 0.75, -0.25 - 0.45 * k), (0.25, 0.55, -0.45), 0.55); corpo_malha(H, pl, v)
        a, b = _punhado(H, "R", 2), _punhado(H, "R", 4); e = _eixo(v, (a + b) / 2, (b - a), (0, 1, 0), "pente"); caixa(0.016, 0.006, 0.150, 0, 0, -0.075, os_, 0.002, pai=e); [caixa(0.045, 0.003, 0.0035, 0.028, 0, -0.072 + 0.0092 * n, os_, 0, pai=e) for n in range(16)]
        if i: esconde(v)
    omb = [tuple(H.junta("upperarm01." + l)) for l in LADOS]; co = [(tuple(H.junta("spine02") + Vector((0, 0.0, 0.0))), 0.135), (tuple(H.junta("spine04") + Vector((0, 0.0, 0.0))), 0.140), (tuple(H.junta("root") + Vector((0, 0.01, 0.02))), 0.185)]
    cabelo(H, cabelo_mat("cabelo_breu", (0.020, 0.019, 0.018)), 1300, (1.02, 1.32), 0.0046, 40, False, 5, g, [(omb[0], 0.076), (omb[1], 0.076), *co], queda=0.97, volume_=0.006)
    for o in filhos(g):
        if o.type == "CURVES": P = pontos(o); P[:, 2] = np.maximum(P[:, 2], 0.008 + 0.010 * np.abs(np.sin(np.arange(len(P)) * 0.37))); poe_pontos(o, P)
    return g


def barba():
    """Olavo fazendo a barba em pé: camisa clara, suspensório, espuma no queixo, a navalha na mão direita encostada no rosto, a esquerda apoiada na pia (0,83 m). v0 olha para baixo, para a pia. v1, que só o espelho mostra: levanta o rosto e encara."""
    g = vazio(nome="barba"); H = olavo_corpo(1.74); junta_pes(H, 0.24); H.gira("spine05", (0, 1, 0), 6); H.gira("spine02", (0, 1, 0), 8); H.assenta(); H.braco("L", np.array([0.42, 0.20, 0.900]), (-0.5, 0.9, -0.3)); _mao(H, "L", (0.75, -0.25, -0.35), (0.05, 0, -1.0), 0.30); M0 = {b: H.M[b].copy() for b in H.M}
    for i in (0, 1):
        for b in M0: H.M[b] = M0[b].copy()
        H._dirty = True; v = vazio(nome=f"v{i}", pai=g); mira(H, (0.90, 0.05, -0.42) if i == 0 else (0.90, 0.10, 0.44), 6 if i == 0 else -4); F = _rosto(H); fr, la, ci = F["eixos"].T; te = F["meio"] - la * 0.062 - ci * 0.060 + fr * 0.010
        H.braco("R", te - la * 0.135 - ci * 0.085 + fr * 0.035, (-0.1, 1.0, -0.6)); _mao(H, "R", la * 0.55 + ci * 0.80 + fr * 0.10, -fr * 0.55 + la * 0.55, 0.62); roupa(H, "espuma", ("head",), liso("espuma_b", (0.86, 0.85, 0.82), 0.7, brilho=0.2), 0.006, 0.006, 0.02, v, lambda k, e=_olho_z(H): e - 0.135 < H.V0[k][2] < e - 0.052 and H.V0[k][0] > _frente_x(H) - 0.085, 1)
        veste_olavo(H, g, v, pele="pele_olavo", cor=(0.47, 0.385, 0.32), olho="viva" if i == 0 else "ela", abre=0.3 if i == 0 else 1.3); a, b = _punhado(H, "R", 2), _punhado(H, "R", 5); e = _eixo(v, (a + b) / 2, a - b, tuple(R_BASE @ -fr), "navalha_o"); caixa(0.010, 0.014, 0.13, 0, 0, -0.07, liso("chifre", (0.020, 0.016, 0.013), 0.3, brilho=0.6), 0.003, pai=e); caixa(0.003, 0.024, 0.090, 0, 0.004, 0.055, liso("ban_aco", (0.62, 0.62, 0.61), 0.22, 0.5, brilho=0.7), 0.001, pai=e)
        if i: esconde(v)
    return g


def _olho_z(H): B = MH.base(); return float(np.mean([H.V0[sorted({i for f in B["f"][q] for i in f})].mean(0)[2] for q in ("helper-l-eye", "helper-r-eye")]))
def _frente_x(H): B = MH.base(); return float(max(H.V0[i][0] for i in MH.B_body_idx() if MH._cat(B["dom"][i]) == "head"))


def doze_faixa():
    """O Vigia 12 sentado no chão, de uniforme e boné, as costas numa parede baixa atrás dele (0,20 m), uma perna esticada, os olhos vendados com uma faixa branca de papel; as mãos no chão. O rosto virado para o alto, como quem escuta."""
    g = vazio(nome="doze_faixa"); v = vazio(nome="v0", pai=g); H = Corpo(HOMEM, 1.76); _no_chao(H, 96, 9, 34); H.gira("spine05", (0, 1, 0), -9); r = H.joint("root")
    for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([float(r[0]) + 0.02, s * 0.30, 0.075]), (-0.7, 0.8, 0.1)); _mao(H, l, (0.80, s * 0.42, -0.30), (0, 0, -1.0), 0.18)
    mira(H, (0.90, 0.0, 0.42), 6); H.gira("jaw", (0, 1, 0), 7); c = corpo_malha(H, pele_mat("pele_homem", (0.50, 0.40, 0.33), 0.12)); _uniforme(H, v, tom=1.7); _faixa(H, c, pano("papel_faixa", (0.90, 0.89, 0.86), 0.3, 120, 0.05), v, "cima", 0.074, 0.008, 0.010, 0.002, nome="venda", k=7); bpy.data.objects.remove(c, do_unlink=True); return g


def lavada():
    """Albertina morta, deitada de costas (cabeça para +Y, a 0,80 m da origem), um lençol molhado do peito aos pés, caído de verdade por cima dela e da tábua (0,46 m de largura), o cabelo branco solto; os olhos abertos, a cabeça virada para a esquerda dela, para a câmera. As costas em z = 0."""
    g = vazio(nome="lavada"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=80, male=0.0, muscle=0.2, weight=0.24, height=0.4), 1.56); junta_pes(H, 0.11); T = _braco_len(H, "L")
    for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); H.braco(l, S + np.array([0.04, -s * 0.004, -0.97 * T]), (-1.0, 0.25, 0)); H.dedos(l, 0.3)
    H.assenta(); [H.gira("foot." + l, (0, 1, 0), 20) for l in LADOS]; _deitada(H); V = H.skin(); ca = _cats(); cab = V[np.array([i for i in ca if ca[i] == "head"])]; tr = V[np.array([i for i in ca if ca[i] in ("torso", "hips")])]; _leva(H, -(0.80 + float(cab[:, 0].min())), -float(H.joint("root")[1]), 0.006 - float(tr[:, 2].min()))
    H.gira("neck01", (0, 0, 1), 0); f = H.M["head"][:3, :3] @ np.array([1.0, 0, 0]); mira(H, (0.20, 0.62, 0.76), 0, 0.85); arregala(H, 0.9); H.gira("jaw", (0, 1, 0), 0); pl = pele_mat("pele_defunto", (0.64, 0.61, 0.58), 0.6); c = corpo_malha(H, pl, v); olho_no_fundo(H, v)
    tb = caixa(0.46, 1.64, 0.02, 0, -0.02, -0.021, liso("tabua_tmp", (0.5, 0.5, 0.5)), 0); y1 = float(H.junta("upperarm01.L").y) - 0.075; W, Lc = 0.96, y1 + 0.86; mt = _molha(pano("lencol_l", (0.72, 0.70, 0.66), 0.35, 110, 0.25), 0.40, 0.35)
    t = grade("lencol_l", 84, 120, lambda a, b: ((a - 0.5) * W, y1 - b * Lc, 0.30 + 0.004 * math.sin(a * 37) * math.sin(b * 29)), mt); simula(t, [c, tb], 56, None, massa=0.36, tensao=22, dobra=0.12, qualidade=7, folga=0.006, atrito=18.0); veste(t, mt, 0.003, 1, v); bpy.data.objects.remove(tb, do_unlink=True); c.modifiers.remove(c.modifiers["col"]) if "col" in c.modifiers else None
    br = cabelo_mat("cabelo_morta", (0.62, 0.61, 0.58), 0.18); cabelo(H, br, 1000, (0.34, 0.52), 0.0042, 26, False, 5, v, (), queda=0.95, volume_=0.006); return g


def empoleirado():
    """Um homem magro de terno preto, descalço, de cócoras em cima de uma coisa estreita, como um bicho: os joelhos abertos na altura dos ombros, as mãos agarradas na beira entre os pés, a cabeça para a frente e reta para quem olha. Cabelo comprido e ralo. Cabe em 0,84 m de altura. Origem entre os pés."""
    g = vazio(nome="empoleirado"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=70, male=1.0, muscle=0.05, weight=0.0, height=0.5), 1.62); [H.alongar(f"{o}.{l}", 1.12) for l in LADOS for o in ("lowerarm01", "lowerarm02")]; H.dedos_longos(1.3); senta(H, 126, 146, 24); H.gira("spine05", (0, 1, 0), 24); H.gira("spine03", (0, 1, 0), 17); H.gira("spine01", (0, 1, 0), 15); H.assenta(); q = (H.joint("foot.L") + H.joint("foot.R")) / 2; _leva(H, -float(q[0]) - 0.04, -float(q[1]))
    for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([0.095, s * 0.050, 0.060]), (0.3, s * 1.0, 0.2)); _mao(H, l, (0.62, -s * 0.06, -0.78), (-0.75, 0, -0.65), 0.42)
    mira(H, (1.0, 0.0, 0.02), 13); _grito(H, 9, 1.05); arregala(H, 1.45); peca = "male_elegantsuit01"; pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6); corpo_malha(H, pl, v, sem=T_.por_baixo(peca)); _olhos_ocos(H, v); T_.traje(H, peca, v, cor=0.16, suja=0.25, amassa=0.004); omb = [tuple(H.junta("upperarm01." + l)) for l in LADOS]
    cabelo(H, cabelo_mat("cabelo_ralo", (0.05, 0.047, 0.044)), 420, (0.24, 0.38), 0.0040, 22, False, 8, v, [(omb[0], 0.085), (omb[1], 0.085)], queda=0.95, volume_=0.004); return g


def braco_porta():
    """Um braço comprido demais, do ombro à ponta dos dedos (1,45 m), que entra pela fresta da porta e desce tateando a folha. Origem no ombro; a porta é o plano y = 0 e o braço corre na frente dela (−Y), para −X e para baixo. v0 a v4: a mão vai e vem."""
    g = vazio(nome="braco_porta"); c = _cats(); pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6)
    for i, (dy, z, cot) in enumerate(((-0.62, -0.74, 0.10), (-0.52, -0.86, 0.13), (-0.38, -0.95, 0.17), (-0.24, -1.02, 0.21), (-0.10, -1.06, 0.25))):
        H = Corpo(dict(age=66, male=0.6, muscle=0.05, weight=0.0, height=0.7), 1.86); [H.alongar(o + ".L", f) for o, f in (("upperarm01", 1.95), ("upperarm02", 1.95), ("lowerarm01", 1.95), ("lowerarm02", 1.95), ("wrist", 1.15))]; H.dedos_longos(1.55); S = H.joint("upperarm01.L"); _leva(H, -float(S[0]), -float(S[1]), -float(S[2])); v = vazio(nome=f"v{i}", pai=g)
        H.braco("L", np.array([0.085, dy, z]), (0.55, 1.0, 0.35 + cot)); _mao(H, "L", (0.02, -0.30 - 0.12 * i + 0.30 * (i > 2), -0.95), (-1.0, 0.0, 0.0), 0.16); _malha_grupo(H, ["body"], "braco_p", pl, lambda k: c.get(k) in ("uarm", "larm", "hand") and H.V0[k][1] > 0, pai=v)
        if i: esconde(v)
    return g
