"""Elenco da rodada 5: o ladrão (vivo e morto), quem toca o interfone e as aparições que ficam paradas.
Mesma regra de gente.py: frente −Y, pés em z = 0, uma figura por função, variantes v0, v1… No esqueleto a frente é +X, a esquerda é +Y."""
import copy
from gente import *
from gente import _malha_grupo, _braco_len, _camisola, _alonga_ela, _gola, _preso, _vestido_sentado, corta, recorta
import carne
import trajes as T_
from gente2 import fita, roupa, traje, tenis, cabelo_curto, bracos_baixos, aba_casaco, cinto, _homem_vestido, _cats, _breu, _palma_no_vidro, _dedos_beira, _topo, HOMEM, _alisa_beira


# ── o ladrão ───────────────────────────────────────────────────────
def _veste_ladrao(H, v, i=0, cara=False, pele=None, mochila=False, em_pe=False):
    """Jaqueta, calça, tênis e luva (o traje de gente2.py). cara = a touca subiu e o rosto aparece."""
    traje(H, v, i, pele, mochila, em_pe); sa = liso("tenis", (0.03, 0.03, 0.03), 0.6)
    B = MH.base(); V0 = H.V0; ez = np.mean([V0[sorted({k for f in B["f"][q] for k in f})].mean(0) for q in ("helper-l-eye", "helper-r-eye")], 0); la = liso("touca", (0.012, 0.012, 0.013), 0.95, brilho=0.05)
    if cara: roupa(H, "touca", ("head",), la, 0.012, 0.006, 0.03, v, lambda k: V0[k][2] > ez[2] + 0.035, 1)
    else: roupa(H, "touca", ("head", "neck"), la, 0.010, 0.004, 0.03, v, lambda k: not (abs(V0[k][2] - ez[2]) < 0.018 and V0[k][0] > ez[0] - 0.045), 1)
    roupa(H, "luva", ("hand",), sa, 0.006, 0, 0.1, v); return v


def _ladrao(i=0): return Corpo(dict(age=27, male=1.0, muscle=0.5 + 0.2 * i, weight=0.35 + 0.3 * i, height=0.5 + 0.2 * i), 1.74 + 0.08 * i)


def _leva(H, dx=0.0, dy=0.0, dz=0.0):
    T = np.eye(4); T[:3, 3] = (dx, dy, dz)
    for b in H.M: H.M[b] = T @ H.M[b]
    H._dirty = True


def _piso(H):
    """Altura mais baixa do tronco e das pernas. De bruços, a mão e a ponta do pé pendem abaixo dele: medir por elas deixava o corpo no ar."""
    c = _cats(); V = H.skin(); return float(min(V[i][2] for i in c if c[i] in ("torso", "hips", "uleg", "lleg")))


def _pele_morta(): return pele_mat("pele_defunto", (0.60, 0.57, 0.54), 0.55, 0.45)


def _centra(H, osso="root"): q = H.joint(osso); _leva(H, -q[0], -q[1])


def ladrao_carrega():
    """Andando com uma coisa pesada nos braços (a TV): origem entre os pés; o objeto vai a 0,42 m para a frente, com a base a 0,86 m."""
    g = vazio(nome="ladrao_carrega"); H = _ladrao(1); H.gira("spine05", (0, 1, 0), -7); H.gira("spine02", (0, 1, 0), -3)
    for l, s in (("L", 1), ("R", -1)): H.gira("upperleg01." + l, (0, 1, 0), -19 if s > 0 else 13); H.gira("lowerleg01." + l, (0, 1, 0), 9 if s > 0 else 15); H.gira("foot." + l, (0, 1, 0), 0 if s > 0 else 24); H.gira("upperleg01." + l, (1, 0, 0), s * 5)
    H.assenta(); r = H.joint("root")
    for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([r[0] + 0.40, r[1] + s * 0.27, 0.90]), (-0.5, s * 0.9, -0.5)); H.dedos(l, 0.55)
    H.gira("neck01", (0, 1, 0), 6); H.gira("head", (0, 0, 1), 26); v = vazio(nome="v0", pai=g); _veste_ladrao(H, v, 1, em_pe=True); return g


def ladrao_revira():
    """De joelhos, revirando uma gaveta: o tronco para a frente, um braço lá dentro e a lanterna na outra mão, apontada para o que ele remexe."""
    g = vazio(nome="ladrao_revira"); H = _ladrao(0); senta(H, 72, 158, 12); H.gira("spine05", (0, 1, 0), 16); H.gira("spine02", (0, 1, 0), 10)
    for l in LADOS: H.gira("foot." + l, (0, 1, 0), 46)
    H.assenta(); S, T = H.joint("upperarm01.L"), H.joint("upperarm01.R"); H.braco("L", S + np.array([0.46, -0.05, -0.20]), (-0.3, 0.9, -0.7)); H.braco("R", T + np.array([0.34, -0.02, 0.02]), (-0.5, -0.9, -0.6)); H.dedos("L", 0.5); H.dedos("R", 0.95)
    H.gira("neck01", (0, 1, 0), 12); H.gira("head", (0, 1, 0), 8); v = vazio(nome="v0", pai=g); _veste_ladrao(H, v, 0, mochila=True)
    m = H.junta("wrist.R"); d = Vector((0.10, -0.30, -0.22)).normalized(); tubo([tuple(m + d * 0.02), tuple(m + d * 0.23)], 0.02, M("breu"), v); q = m + d * 0.245; b = bola(0.026, q.x, q.y, q.z, luz_mat("lanterna_b", 26, (1, 1, 0.95)), pai=v, seg=14); b.lightgroup = "out"; b.visible_shadow = False; g["lan0"] = [*q, *d]; return g


def ladrao_morto():
    """No chão. v0 de costas, um braço para cima da cabeça, o joelho dobrado para fora, o rosto para o lado e os olhos abertos · v1 de bruços, um braço embaixo do corpo. Origem no quadril; com rz = 0 a cabeça aponta para +Y (v0) e para −Y (v1)."""
    g = vazio(nome="ladrao_morto")
    for i in range(2):
        H = _ladrao(i); c = -88 if i == 0 else 88; H.gira("root", (0, 1, 0), c)
        if i == 0:
            H.gira("upperleg01.L", (0, 0, 1), 26); H.gira("lowerleg01.L", (0, 0, 1), -58); H.gira("upperleg01.R", (0, 0, 1), -11); H.gira("foot.R", (1, 0, 0), 38); H.gira("foot.L", (1, 0, 0), -30)
            z0 = float(H.skin()[MH.B_body_idx()][:, 2].min()); S, T = H.joint("upperarm01.L"), H.joint("upperarm01.R")
            H.braco("L", np.array([S[0] - 0.34, S[1] + 0.40, z0 + 0.05]), (-0.2, 1.0, 0.1)); H.braco("R", np.array([T[0] + 0.22, T[1] - 0.46, z0 + 0.05]), (0.4, -0.9, 0.1)); [H.dedos(l, 0.45) for l in LADOS]
            H.gira("neck01", (1, 0, 0), 20); H.gira("head", (1, 0, 0), 44)
        else:
            H.gira("upperleg01.L", (0, 0, 1), 30); H.gira("lowerleg01.L", (0, 0, 1), -64); H.gira("upperleg01.R", (0, 0, 1), -7); [H.gira("foot." + l, (0, 1, 0), 58) for l in LADOS]
            z0 = _piso(H); S, T = H.joint("upperarm01.L"), H.joint("upperarm01.R")
            H.braco("L", np.array([S[0] + 0.36, S[1] + 0.34, z0 + 0.05]), (0.1, 1.0, 0.3)); H.braco("R", np.array([T[0] - 0.40, T[1] - 0.24, z0 + 0.06]), (-0.2, -0.9, 0.4)); [H.dedos(l, 0.5) for l in LADOS]
            H.gira("neck01", (0, 0, 1), 16); H.gira("head", (1, 0, 0), -52)
        _centra(H); H.assenta(); v = vazio(nome=f"v{i}", pai=g); _veste_ladrao(H, v, i, i == 0, _pele_morta() if i == 0 else None)
        if i: esconde(v)
    return g


def ladrao_sentado():
    """Sentado no chão, de costas na parede, as pernas esticadas e a cabeça caída no peito. v1: a cabeça caiu para trás, a boca aberta. Origem na parede, no chão; a frente (−Y) é para o cômodo."""
    g = vazio(nome="ladrao_sentado")
    for i in range(2):
        H = _ladrao(1 - i); senta(H, 88, 4, 13); H.gira("lowerleg01.R", (0, 1, 0), 22); H.gira("upperleg01.R", (0, 1, 0), -9); [H.gira("foot." + l, (1, 0, 0), s * 26) for l, s in (("L", -1), ("R", 1))]; H.gira("root", (0, 1, 0), -9); H.gira("spine05", (0, 1, 0), 10); H.gira("spine02", (0, 1, 0), 9); H.gira("spine02", (1, 0, 0), 7)
        H.assenta(); z0 = float(H.skin()[MH.B_body_idx()][:, 2].min()); r = H.joint("root")
        for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([r[0] + 0.10 + 0.08 * (s > 0), r[1] + s * 0.36, z0 + 0.05]), (-0.6, s * 0.8, -0.2)); H.dedos(l, 0.5)
        if i == 0: H.gira("neck01", (0, 1, 0), 30); H.gira("head", (0, 1, 0), 30); H.gira("neck02", (1, 0, 0), 12)
        else: H.gira("neck01", (0, 1, 0), -18); H.gira("head", (0, 1, 0), -20); H.gira("head", (1, 0, 0), -16); H.gira("jaw", (0, 1, 0), 24)
        V = H.skin()[MH.B_body_idx()]; _leva(H, -float(V[:, 0].min()) + 0.045, -float(H.joint("root")[1])); v = vazio(nome=f"v{i}", pai=g); _veste_ladrao(H, v, 1 - i, i == 1, _pele_morta() if i == 1 else None)
        if i: esconde(v)
    return g


def ladrao_dobrado():
    """Dobrado por cima de uma beira (o muro, a borda do baú, a boca do poço): o quadril na beira, o tronco e os braços pendurados para a frente (−Y), as pernas para trás. Origem no quadril, em cima da beira (z = 0)."""
    g = vazio(nome="ladrao_dobrado"); H = _ladrao(0); H.gira("root", (0, 1, 0), 96); H.gira("spine05", (0, 1, 0), 34); H.gira("spine03", (0, 1, 0), 22); H.gira("spine02", (0, 1, 0), 14); H.gira("neck01", (0, 1, 0), 10); H.gira("head", (0, 1, 0), 6)
    for l, s, k in (("L", 1, 0), ("R", -1, 9)): H.gira("upperleg01." + l, (0, 1, 0), -58 + k); H.gira("upperleg01." + l, (0, 0, 1), s * 5); H.gira("lowerleg01." + l, (0, 1, 0), 24 + k); H.gira("foot." + l, (0, 1, 0), 30)
    for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); T = _braco_len(H, l); H.braco(l, S + np.array([0.05 * (s > 0), s * 0.05, -0.96 * T]), (-0.4, s * 0.9, 0)); H.dedos(l, 0.5)
    q = H.joint("root"); _leva(H, -q[0], -q[1], 0.115 - q[2]); v = vazio(nome="v0", pai=g); _veste_ladrao(H, v, 0); return g


def ladrao_teto():
    """Colado no teto pelo peito, os braços e a cabeça pendurados: o rosto fica de cabeça para baixo, virado para +Y (com rz = 0). Origem no teto (z = 0), no quadril."""
    g = vazio(nome="ladrao_teto"); H = _ladrao(0); H.gira("root", (0, 1, 0), -90)
    for l, s, k in (("L", 1, 16), ("R", -1, 7)): H.gira("upperleg01." + l, (0, 0, 1), -s * k); H.gira("upperleg01." + l, (0, 1, 0), 7 if s > 0 else 2); H.gira("lowerleg01." + l, (0, 1, 0), -14 if s > 0 else -5); H.gira("foot." + l, (0, 1, 0), 34)
    H.gira("neck01", (0, 1, 0), -26); H.gira("neck02", (0, 1, 0), -12); H.gira("head", (0, 1, 0), -38); H.gira("head", (1, 0, 0), 9); _grito(H, 30, 1.35)
    for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); T = _braco_len(H, l); H.braco(l, S + np.array([-0.05 - 0.05 * (s > 0), s * 0.05, -0.965 * T]), (0.9, s * 0.4, 0)); H.dedos(l, 0.30)
    _centra(H); V = H.skin()[MH.B_body_idx()]; _leva(H, 0, 0, -float(V[:, 2].max()) - 0.030); v = vazio(nome="v0", pai=g); _veste_ladrao(H, v, 0, True, _pele_morta()); _olhos_ocos(H, v); return g


def ladrao_pernas():
    """De cabeça para baixo num buraco estreito: só as pernas para fora, abertas e moles. Origem no centro da boca (z = 0 na beira)."""
    g = vazio(nome="ladrao_pernas"); H = _ladrao(0); H.gira("root", (0, 1, 0), 172)
    for l, s, k, c in (("L", 1, 30, 62), ("R", -1, 12, 96)): H.gira("upperleg01." + l, (1, 0, 0), -s * 15); H.gira("upperleg01." + l, (0, 1, 0), k); H.gira("lowerleg01." + l, (0, 1, 0), c); H.gira("foot." + l, (0, 1, 0), 30)
    for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); T = _braco_len(H, l); H.braco(l, S + np.array([0.05, -s * 0.02, -0.97 * T]), (-0.4, s * 0.9, 0))
    q = H.joint("root"); _leva(H, -q[0], -q[1], -0.10 - q[2]); v = vazio(nome="v0", pai=g); _veste_ladrao(H, v, 0); return g


# ── quem toca o interfone ──────────────────────────────────────────
def onze():
    """A Vigia 11 no portão: baixa, capa de chuva até a canela, o capuz fundo na cabeça, botas de borracha e uma mala pequena na mão."""
    g = vazio(nome="onze"); H = Corpo(dict(age=63, male=0.15, muscle=0.35, weight=0.45, height=0.45), 1.60); junta_pes(H, 0.20); bracos_baixos(H, 0.13, 0.05, 0.96); H.dedos("R", 0.85); H.gira("spine02", (0, 1, 0), 5); H.gira("neck01", (0, 1, 0), 4); H.assenta(); v = vazio(nome="v0", pai=g)
    cor = (0.33, 0.32, 0.29); ca = pano("capa_onze", cor, 0.3, 40, 0.35); pl = pele_mat("pele_viva", (0.5, 0.42, 0.37), 0.15); c = corpo_malha(H, pl); ab = aba_casaco(H, v, ca, 0.40, c, rodada=0.75, massa=0.30, abre=0.03); bpy.data.objects.remove(c, do_unlink=True)
    peca = "male_casualsuit05"; corpo_malha(H, pl, v, sem=T_.por_baixo(peca)); olhos(H, v, 7.0); ro = T_.traje(H, peca, v, cima=cor, baixo=(0.05, 0.052, 0.06), suja=0.3, solta=0.008, liso_=0.75); from gente4 import _cos; _cos(ab, ro[0], 0.004, 0.05, 0.10)
    bo = liso("bota_o", (0.05, 0.048, 0.045), 0.35, brilho=0.4); tenis(H, v, bo, liso("sola_o", (0.03, 0.03, 0.028), 0.7)); roupa(H, "bota", ("lleg",), bo, 0.026, 0, 0.1, v, lambda k: 0.07 < H.V0[k][2] < 0.30)
    cabelo_curto(H, (0.34, 0.33, 0.31), v, 0.012); om = (H.junta("upperarm01.L") + H.junta("upperarm01.R")) / 2; q = H.junta("head") + Vector((0, 0, 0.10))
    cz = funil((0, 0), [(om.z - 0.010, 0.186, 0.152, om.x, om.y + 0.008), (om.z + 0.045, 0.134, 0.126, om.x, (om.y + q.y) / 2 + 0.004), (q.z - 0.115, 0.104, 0.124, q.x, q.y + 0.012), (q.z - 0.010, 0.114, 0.146, q.x, q.y + 0.012), (q.z + 0.072, 0.102, 0.140, q.x, q.y + 0.030), (q.z + 0.126, 0.045, 0.085, q.x, q.y + 0.062)], 96, "capuz", sobe=5, pregas=0.010)
    recorta(cz, lambda p, n: p.y < q.y - 0.035 and ((p.x - q.x) / 0.080) ** 2 + ((p.z - (q.z - 0.052)) / 0.116) ** 2 < 1); _alisa_beira(cz, 10); veste(cz, ca, 0.006, 1, v)      # o rosto fica na sombra, no fundo do capuz
    m = H.junta("finger3-1.R"); co = pano("mala_o", (0.090, 0.066, 0.045), 0.5, 70, 0.35); fe = liso("fecho_o", (0.30, 0.27, 0.20), 0.35, brilho=0.7); x, y, z = m.x - 0.005, m.y - 0.01, m.z - 0.035; caixa(0.115, 0.36, 0.245, x, y, z - 0.30, co, 0.018, pai=v)
    tubo([(x, y - 0.065, z - 0.060), (x, y - 0.055, z - 0.012), (x, y, z + 0.004), (x, y + 0.055, z - 0.012), (x, y + 0.065, z - 0.060)], 0.0085, co, v); [caixa(0.120, 0.022, 0.030, x, y + k * 0.115, z - 0.098, fe, 0.003, pai=v) for k in (-1, 1)]; [caixa(0.118, 0.026, 0.248, x, y + k * 0.115, z - 0.3015, liso("tira_o", (0.035, 0.026, 0.018), 0.5), 0.004, pai=v) for k in (-1, 1)]; return g


def avental(H, v, mat, alto, baixo, meia=0.215, folga=0.026, objs=None):
    """Avental de pano solto: esticado entre o peito e a barriga, e dali para baixo cai reto, sem entrar no meio das pernas."""
    c = _cats(); ix = np.array([i for i in c if c[i] in ("torso", "hips", "uleg", "lleg")]); V = (R_BASE @ H.skin().T).T[ix]; q = H.junta("root"); NX, NZ = 27, 34; X = np.linspace(-1, 1, NX); Z = np.linspace(alto, baixo, NZ); D = np.zeros((NZ, NX)); W = np.zeros(NZ)
    for i, z in enumerate(Z):
        t = i / (NZ - 1); W[i] = meia * (0.62 + 0.38 * min(1.0, t / 0.30)); p = V[np.abs(V[:, 2] - z) < 0.030]
        for j, x in enumerate(X * W[i]): k = p[np.abs(p[:, 0] - q.x - x) < 0.028]; D[i, j] = k[:, 1].min() if len(k) else q.y
    def estica(x, y):                                                                    # o fio esticado por fora dos pontos (a frente é −Y)
        h = []
        for p in zip(x, y):
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        return np.interp(x, [a for a, b in h], [b for a, b in h])
    for i in range(NZ): D[i] = estica(X * W[i], D[i])
    for j in range(NX):
        b = int(D[:, j].argmin()); D[:b + 1, j] = estica(np.arange(b + 1.0), D[:b + 1, j])
        for i in range(b + 1, NZ): D[i, j] = min(D[i, j], D[i - 1, j] + 0.0012)
    vs = [(q.x + X[j] * W[i], D[i, j] - folga + 0.045 * abs(X[j]) ** 3 + 0.011 * max(0, i / (NZ - 1) - 0.35) * math.sin(X[j] * 9 + 0.8 * math.sin(i * 0.15)), Z[i]) for i in range(NZ) for j in range(NX)]
    veste(malha("avental", vs, [(i * NX + j, (i + 1) * NX + j, (i + 1) * NX + j + 1, i * NX + j + 1) for i in range(NZ - 1) for j in range(NX - 1)], mat, True, v), mat, 0.004, 1, v)
    cinto(H, v, mat, alto - 0.012, 0.003, 0.030, objs, 0.042)


def padeiro():
    """Tião, o padeiro: boné, camisa clara e avental da cintura para baixo, com a cesta de pão coberta pendurada no braço."""
    g = vazio(nome="padeiro"); H = Corpo(dict(age=52, male=1.0, muscle=0.45, weight=0.72, height=0.45), 1.70); junta_pes(H, 0.22); bracos_baixos(H, 0.12, 0.03, 0.96); S = H.joint("upperarm01.L"); H.braco("L", S + np.array([0.30, 0.06, -0.24]), (-0.7, 0.8, -0.5)); H.dedos("L", 0.8); H.assenta(); v = vazio(nome="v0", pai=g)
    ro = _homem_vestido(H, v, pano("camisa_p", (0.60, 0.59, 0.56), 0.3, 120, 0.25), pano("calca_p", (0.10, 0.10, 0.11), 0.3, 90, 0.2), liso("sapato", (0.012, 0.011, 0.01), 0.3, brilho=0.6), (0.20, 0.19, 0.18), folga=0.026); avental(H, v, pano("avental_p", (0.78, 0.77, 0.73), 0.3, 90, 0.35), H.junta("spine05").z + 0.045, H.junta("lowerleg01.L").z + 0.04, objs=ro)
    q = _topo(H); bo = liso("bone", (0.055, 0.055, 0.06), 0.8); torno([(0.100, 0.0), (0.104, 0.03), (0.092, 0.070), (0.050, 0.092), (0.001, 0.097)], q.x, q.y + 0.008, q.z - 0.070, bo, 28, v).scale = (0.92, 1.12, 1); caixa(0.15, 0.10, 0.010, q.x, q.y - 0.150, q.z - 0.066, bo, 0.004, pai=v)
    e, w = H.junta("lowerarm01.L"), H.junta("wrist.L"); c = e * 0.40 + w * 0.60; x, y, z = c.x + 0.035, c.y, c.z - 0.335; m = modelo("wicker_basket_01", x, y, z, 90, larg=0.40, pai=v); bpy.context.view_layer.update(); topo = max(p.z for o in filhos(m) if o.type == "MESH" for p in [o.matrix_world @ Vector(b) for b in o.bound_box]) if m else z + 0.16
    t = torno([(0.001, 0.052), (0.07, 0.048), (0.125, 0.030), (0.160, 0.006), (0.176, -0.022)], x, y, topo - 0.004, pano("pano_pao", (0.80, 0.79, 0.76), 0.4, 80, 0.2), 30, v); t.scale = (0.80, 1.10, 1); vi = liso("alca_c", (0.16, 0.10, 0.055), 0.6)
    tubo([(x - 0.135, y, topo - 0.03), (x - 0.128, y, topo + 0.07), (x - 0.075, y, c.z + 0.040), (x, y, c.z + 0.058), (x + 0.075, y, c.z + 0.040), (x + 0.128, y, topo + 0.07), (x + 0.135, y, topo - 0.03)], 0.0095, vi, v); return g


# ── as que ficam paradas ───────────────────────────────────────────
def _sem_feicoes(H, o, dentro=0.012, aneis=22):
    """Alisa o rosto da malha do corpo: a frente da cabeça sai, e no lugar entra um ovo liso costurado na borda (sem olhos, nariz nem boca). A pele da cabeça inteira vem de um pedacinho limpo da testa."""
    B = MH.base(); V0 = H.V0; ez = np.mean([V0[sorted({i for f in B["f"][g] for i in f})].mean(0) for g in ("helper-l-eye", "helper-r-eye")], 0); c = _cats(); P0 = V0[np.array([i for i in c if c[i] == "head"])]
    M_ = H.M["head"][:3, :3]; M_ = M_ / np.linalg.norm(M_[:, 0]); eixo = np.stack([R_BASE @ (M_ @ np.array(e, float)) for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], 1); alto = P0[:, 2].max(); baixo = ez[2] - (alto - ez[2]) * 0.98; ce0 = np.array([(P0[:, 0].min() + P0[:, 0].max()) / 2, 0.0, (alto + baixo) / 2]); raio = np.array([(P0[:, 0].max() - P0[:, 0].min()) / 2 - dentro - 0.010, (P0[:, 1].max() - P0[:, 1].min()) / 2 - 0.018, (alto - baixo) / 2])
    J0 = H.J[H.bones["head"]["head"]]; pj = R_BASE @ H.joint("head"); esc = np.linalg.norm(H.M["head"][:3, 0]); mundo_ = lambda q: Vector(pj + eixo @ ((q - J0) * esc)); un = lambda k: k / np.linalg.norm(k)
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); q = o["pontos"]; rep = {w: V0[int(q[k])] for k, w in enumerate(bm.verts)}; fu, uv = bm.verts.layers.float.get("fundo"), bm.loops.layers.uv["UVMap"]; pesc = float(H.J[H.bones["neck01"]["head"]][2]) - 0.05; cab = {w for w, p in rep.items() if p[2] > pesc and abs(p[1]) < 0.11}; cheio = set()
    for w in cab:
        p = rep[w]; d = p - ce0; w[fu] = 0.0
        if d[0] < 0.004 or p[2] < baixo - 0.045: continue
        f = min(1.0, (d[0] - 0.004) / 0.040) * min(1.0, (p[2] - baixo + 0.045) / 0.040); w.co = mundo_(p * (1 - f) + (ce0 + d / max(np.linalg.norm(d / raio), 1e-6)) * f)
        if f > 0.999: cheio.add(w)
    t = min(cab, key=lambda w: np.linalg.norm(rep[w] - np.array([ce0[0] + raio[0], 0.0, ez[2] + 0.050]))); de = lambda w: np.array(w.link_loops[0][uv].uv); viz = [e.other_vert(t) for e in t.link_edges]; u0, r0 = de(t), rep[t]; k_ = float(np.median([np.linalg.norm(de(w) - u0) / np.linalg.norm(rep[w] - r0) for w in viz])) * 0.13
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(w in cheio for w in f.verts)], context="FACES"); vis, ilhas = set(), []
    for w in bm.verts:                                                                 # a boca por dentro, as pálpebras e as narinas ficam soltas: saem
        if w in vis: continue
        g, fila = [], [w]; vis.add(w)
        while fila:
            a = fila.pop(); g.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in vis: vis.add(b); fila.append(b)
        ilhas.append(g)
    ilhas = sorted((g for g in ilhas if all(w in cab for w in g[:40])), key=len); bmesh.ops.delete(bm, geom=[w for g in ilhas[:-1] for w in g], context="VERTS")
    for e in [e for e in bm.edges if e.is_boundary and all(w in cheio for w in e.verts)]:      # a malha do couro cabeludo é grossa: aresta comprida fazia uma cunha lisa na testa
        x, y = e.verts; p0, p1 = rep[x], rep[y]; k = int(e.calc_length() / 0.005)
        for s in range(1, k):
            e, w = bmesh.utils.edge_split(e, x, 1.0 / (k - s + 1)); x = w; d = p0 + (p1 - p0) * s / k - ce0; rep[w] = ce0 + d / np.linalg.norm(d / raio); w.co = mundo_(rep[w]); cab.add(w); cheio.add(w); e = next(q for q in w.link_edges if q.other_vert(w) is y or (q.is_boundary and rep.get(q.other_vert(w)) is p1))
    livres, voltas = {e for e in bm.edges if e.is_boundary and all(w in cheio for w in e.verts)}, []
    while livres:                                                                      # anda pela borda de face em face: não se perde onde dois furos se encostam
        l0 = l = next(iter(livres)).link_loops[0]; v = []
        while True:
            livres.discard(l.edge); v.append(l.vert); l = l.link_loop_next
            while not l.edge.is_boundary: l = l.link_loop_radial_next.link_loop_next
            if l == l0 or len(v) > 4000: break
        voltas.append(v)
    voltas.sort(key=len); v = voltas[-1]; [bm.faces.new(k) for k in voltas[:-1] if len(set(k)) == len(k) > 2]; d0 = [un((rep[w] - ce0) / raio) for w in v]; cd = un(np.mean(d0, 0)); an = [v]; n = len(v)
    for k in range(1, aneis):
        r = []
        for d in d0: a = math.acos(max(-1, min(1, d @ cd))); s = k / aneis; p = ce0 + ((d * math.sin(a * (1 - s)) + cd * math.sin(a * s)) / math.sin(a)) * raio; w = bm.verts.new(mundo_(p)); rep[w] = p; cab.add(w); r.append(w)
        an.append(r)
    m = bm.verts.new(mundo_(ce0 + cd * raio)); rep[m] = ce0 + cd * raio; cab.add(m); C = mundo_(ce0); novas = [bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])) for a, b in zip(an, an[1:]) for j in range(n)] + [bm.faces.new((an[-1][j], an[-1][(j + 1) % n], m)) for j in range(n)]
    for f in novas:
        f.smooth = True; f.normal_update()
        if f.normal.dot(f.calc_center_median() - C) < 0: f.normal_flip()
    for f in bm.faces:
        if all(w in cab for w in f.verts):
            for l in f.loops: w = rep[l.vert] - r0; l[uv].uv = (u0[0] + w[1] * k_, u0[1] + w[2] * k_)
    bm.to_mesh(o.data); bm.free(); o.data.update(); return o


def sem_rosto():
    """Um homem de terno escuro, em pé, de braços para baixo. Não tem rosto: a pele é lisa de orelha a orelha."""
    g = vazio(nome="sem_rosto"); H = Corpo(dict(age=45, male=1.0, muscle=0.35, weight=0.25, height=0.8), 1.92); H.alongar("neck02", 1.18); junta_pes(H, 0.17); bracos_baixos(H, 0.08, 0.02, 0.985); [H.alongar(f"{o}.{l}", 1.10) for l in LADOS for o in ("lowerarm01", "lowerarm02")]; H.dedos_longos(1.35); H.assenta(); v = vazio(nome="v0", pai=g); pl = pele_mat("pele_lisa", (0.66, 0.63, 0.60), 0.10, 0.42)
    o = corpo_malha(H, pl, v, sem=T_.por_baixo("male_elegantsuit01")); _sem_feicoes(H, o); T_.traje(H, "male_elegantsuit01", v, cor=0.2, suja=0.12, amassa=0.002); tenis(H, v, liso("sapato", (0.012, 0.011, 0.01), 0.3, brilho=0.6), liso("sola_p", (0.010, 0.009, 0.008), 0.6)); return g


def _grito(H, abre=34, estica=1.5):
    """A boca aberta além do que dá: o queixo desce e estica."""
    H.alongar("jaw", estica); H.gira("jaw", (0, 1, 0), abre)


def _olhos_ocos(H, v, brilho=0.0):
    """Os olhos no fundo das órbitas: a íris quase branca, a pupila do tamanho de um alfinete. Com brilho > 0, devolvem a luz do infravermelho."""
    olhos(H, v, brilho, jeito="ela", fundo=0.24)


def grita():
    """Uma mulher parada, de camisola, com o queixo caído até o peito e dois buracos no lugar dos olhos. A cabeça vem levantada para a câmera, que fica no alto, e o cabelo escorre para trás: o rosto aparece inteiro."""
    g = vazio(nome="grita"); H = Corpo(dict(age=60, male=0.0, muscle=0.05, weight=0.05, height=0.6), 1.74); _alonga_ela(H); junta_pes(H); H.gira("spine02", (0, 1, 0), 6)
    for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); T = _braco_len(H, l); H.braco(l, S + np.array([0.06, s * 0.13, -0.985 * T]), (-1.0, 0.25, 0)); H.dedos(l, 0.15)
    H.assenta(); c = corpo_malha(H, pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6)); cam = _camisola(H, 0.10, 0.92, 0.95, 36, c, massa=0.2); _gola(cam, H); veste(cam, camisola_mat(), 0.003, 1, g); bpy.data.objects.remove(c, do_unlink=True)
    H.gira("neck01", (0, 1, 0), -5); H.gira("neck02", (0, 1, 0), -9); H.gira("head", (1, 0, 0), 11); H.gira("head", (0, 1, 0), -25); _grito(H, 34, 1.5); arregala(H, 1.2); v = vazio(nome="v0", pai=g); corpo_malha(H, pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6), v); _olhos_ocos(H, v)
    omb = [tuple(H.junta("upperarm01." + l)) for l in LADOS]; cabelo(H, cabelo_mat("grisalho", (0.17, 0.165, 0.155)), 1100, (0.50, 0.80), 0.0042, 26, False, 5, v, [(omb[0], 0.08), (omb[1], 0.08)], queda=0.95, volume_=0.010); return g


def ela_olha():
    """Ela em pé, parada, de frente: os braços até o joelho, a cabeça caída para um lado e levantada para quem filma. O cabelo abre no meio e o rosto aparece inteiro."""
    g = vazio(nome="ela_olha"); H = Corpo(VELHA, 1.72); _alonga_ela(H); junta_pes(H); H.gira("spine02", (0, 1, 0), 7)
    for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); T = _braco_len(H, l); H.braco(l, S + np.array([0.05, s * 0.11, -0.985 * T]), (-1.0, 0.25, 0)); H.dedos(l, 0.12)
    H.assenta(); c = corpo_malha(H, pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6)); cam = _camisola(H, 0.12, 0.92, 0.9, 34, c, massa=0.2); veste(cam, camisola_mat("camisola_velha", (0.34, 0.32, 0.285), 0.9), 0.003, 1, g); bpy.data.objects.remove(c, do_unlink=True)
    H.gira("neck01", (0, 1, 0), -6); H.gira("neck02", (0, 1, 0), -8); H.gira("head", (1, 0, 0), 24); H.gira("head", (0, 1, 0), -26); _grito(H, 13, 1.05); arregala(H, 1.0); v = vazio(nome="v0", pai=g); corpo_malha(H, pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6), v); _olhos_ocos(H, v, 9.0)
    omb = [tuple(H.junta("upperarm01." + l)) for l in LADOS]; cabelo(H, cabelo_mat("cabelo_breu", (0.020, 0.019, 0.018)), 1100, (0.55, 0.85), 0.0042, 26, False, 5, v, [(omb[0], 0.08), (omb[1], 0.08)], queda=0.95, volume_=0.010); return g


def _ela(g, i, pose, rosto, boca=6, abre=0.6, cab=(1150, (0.50, 0.80), True, 0.45), alt=1.70, mangas=0.92):
    """Ela, inteira, numa pose: pose(H) mexe no corpo (a camisola cai em cima), rosto(H) só na cabeça. cab = (mechas, comprimento, se cai no rosto, quanto); mangas = até onde vai a manga, de 0 no ombro a 1 no cotovelo (de braço erguido ela escorrega)."""
    H = Corpo(VELHA, alt); _alonga_ela(H); pose(H); H.assenta(); pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6); v = vazio(nome=f"v{i}", pai=g); c = corpo_malha(H, pl); cam = _camisola(H, 0.11, mangas, 0.9, 34, c, massa=0.2); _gola(cam, H); veste(cam, camisola_mat("camisola_rua", (0.60, 0.575, 0.52), 0.75), 0.003, 1, v); bpy.data.objects.remove(c, do_unlink=True)
    rosto(H); _grito(H, boca, 1.0 + boca / 90); arregala(H, abre); corpo_malha(H, pl, v); _olhos_ocos(H, v, 9.0); omb = [tuple(H.junta("upperarm01." + l)) for l in LADOS]; pe = tuple(H.junta("spine01") + Vector((0, 0, 0.02)))
    cabelo(H, cabelo_mat("cabelo_breu", (0.020, 0.019, 0.018)), cab[0], cab[1], 0.0042, 26, cab[2], 5 + i, v, [(omb[0], 0.08), (omb[1], 0.08), (pe, 0.11)], queda=0.95, volume_=0.008, frente=cab[3])
    if i: esconde(v)
    return H


def _bracos(H, *q):
    """q: um por lado (frente, para fora, altura a partir do ombro; fração do braço), e a mão mais ou menos fechada."""
    for l, s, (x, y, z), k in (("L", 1, *q[0]), ("R", -1, *q[1])): S = H.joint("upperarm01." + l); T = _braco_len(H, l); d = np.array([x, s * y, z]); d = d / np.linalg.norm(d); H.braco(l, S + d * T * 0.985, (-1.0, 0.25, 0)); H.dedos(l, k)


def _passo(H, a=23, b=17, joelho=26):
    """No meio de um passo: a esquerda na frente, a direita ainda atrás, com o calcanhar no ar."""
    H.gira("upperleg01.L", (0, 1, 0), -a); H.gira("lowerleg01.L", (0, 1, 0), a * 0.45); H.gira("foot.L", (0, 1, 0), a * 0.5); H.gira("upperleg01.R", (0, 1, 0), b); H.gira("lowerleg01.R", (0, 1, 0), joelho); H.gira("foot.R", (0, 1, 0), -b * 0.3)


def ela_rua():
    """Ela na rua, chegando na janela da guarita. v0 parada longe, a cabeça caída; v1 no meio de um passo, o cabelo no rosto; v2 parada com o braço estendido; v3 colada no vidro, de boca fechada; v4 igual, a boca abrindo; v5 igual, com a cabeça virada para trás: é a câmera do poste que ela olha."""
    g = vazio(nome="ela_rua")
    def p0(H): junta_pes(H, 0.15); H.gira("spine02", (0, 1, 0), 5); _bracos(H, ((0.03, 0.10, -1), 0.22), ((0.05, 0.12, -1), 0.30))
    def r0(H): H.gira("neck01", (1, 0, 0), 12); H.gira("head", (1, 0, 0), 20); H.gira("head", (0, 1, 0), 4)
    def p1(H): junta_pes(H, 0.12); _passo(H); H.gira("spine05", (0, 1, 0), 5); H.gira("spine02", (0, 1, 0), 9); _bracos(H, ((-0.12, 0.12, -1), 0.30), ((0.20, 0.10, -1), 0.22))
    def r1(H): H.gira("neck01", (0, 1, 0), 14); H.gira("head", (0, 1, 0), 9); H.gira("head", (1, 0, 0), -9)
    def p2(H): junta_pes(H, 0.14); H.gira("spine02", (0, 1, 0), 6); _bracos(H, ((0.02, 0.10, -1), 0.25), ((0.93, -0.10, 0.02), 0.10)); w = "wrist.R"; H.rotate(w, MH._between(H.joint("finger3-1.R") - H.joint(w), (0.80, 0.0, 0.60)))
    def r2(H): H.gira("neck01", (0, 1, 0), 6); H.gira("head", (1, 0, 0), 13); H.gira("head", (0, 1, 0), 3)
    def p3(H):
        junta_pes(H, 0.18); H.gira("spine05", (0, 1, 0), 8); H.gira("spine02", (0, 1, 0), 8); H.gira("neck01", (0, 1, 0), -6); H.gira("head", (0, 1, 0), -8); H.assenta(); q = H.joint("head")
        _palma_no_vidro(H, "L", np.array([q[0] + 0.20, q[1] + 0.155, q[2] - 0.20]), 7.0, -5, (-0.45, 0.30, -1.0)); _palma_no_vidro(H, "R", np.array([q[0] + 0.20, q[1] - 0.17, q[2] - 0.11]), 8.0, 7, (-0.45, 0.30, -1.0))
    def r3(H): H.gira("head", (1, 0, 0), 9)
    _ela(g, 0, p0, r0, 5, 0.5, (1150, (0.50, 0.80), True, 0.35)); _ela(g, 1, p1, r1, 4, 0.4, (1250, (0.50, 0.80), True, 0.9)); _ela(g, 2, p2, r2, 9, 0.8, (1150, (0.50, 0.80), True, 0.22)); _ela(g, 3, p3, r3, 3, 0.9, (1150, (0.45, 0.75), True, 0.16), mangas=0.62); _ela(g, 4, p3, r3, 30, 1.3, (1150, (0.45, 0.75), True, 0.16), mangas=0.62)
    def r5(H): H.gira("neck01", (0, 0, 1), 36); H.gira("neck02", (0, 0, 1), 44); H.gira("neck03", (0, 0, 1), 34); H.gira("head", (0, 0, 1), 40); mira(H, (-0.98, 0.05, 0.17), 15)
    _ela(g, 5, p3, r5, 20, 1.25, (1150, (0.45, 0.75), False, 0.0), mangas=0.62); return g


def lencol():
    """Alguém parado embaixo de um lençol de casal que caiu por cima de verdade: a cabeça, os ombros e, abaixo da barra, as canelas e os pés descalços. v0 adulto, a cabeça tombada; v1 adulto com um braço erguido por baixo do pano;
    v2 pequeno, com o lençol arrastando no chão. Quem põe na cena é mobilia.alguem_no_lencol."""
    g = vazio(nome="lencol"); solo = plano(6, 6, 0, 0, 0.0, liso("solo_tmp", (0.5, 0.5, 0.5), 1.0), 0); mt = pano("lencol_velho", (0.66, 0.64, 0.58), 0.5, 70, 0.35)
    def p0(H): junta_pes(H, 0.17); H.gira("spine02", (0, 1, 0), 6); _bracos(H, ((0.05, 0.12, -1), 0.25), ((0.03, 0.10, -1), 0.30)); H.gira("neck01", (0, 1, 0), 10); H.gira("head", (1, 0, 0), 15)
    def p1(H): junta_pes(H, 0.15); _bracos(H, ((0.04, 0.10, -1), 0.25), ((0.86, 0.04, -0.16), 0.12)); H.gira("head", (1, 0, 0), -6)
    def p2(H): junta_pes(H, 0.12); _bracos(H, ((0.05, 0.13, -1), 0.25), ((0.05, 0.13, -1), 0.25)); H.gira("head", (0, 1, 0), 5)
    for i, (sp, alt, pose, W, L, dy) in enumerate(((dict(age=50, male=0.6, muscle=0.3, weight=0.4, height=0.6), 1.74, p0, 2.30, 2.60, 0.06), (dict(age=45, male=0.2, muscle=0.3, weight=0.4, height=0.5), 1.60, p1, 2.20, 2.50, -0.16), (dict(age=9, male=0.5, muscle=0.3, weight=0.4, height=0.5), 1.18, p2, 1.90, 2.20, 0.10))):
        H = Corpo(sp, alt); pose(H); H.assenta(); v = vazio(nome=f"v{i}", pai=g); pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6); ct = _cats(); c = corpo_malha(H, pl, sem={q for q in ct if ct[q] == "hand"}); topo = max((c.matrix_world @ q.co).z for q in c.data.vertices); hd = H.junta("head"); om = (H.junta("upperarm01.L") + H.junta("upperarm01.R")) / 2; k = alt / 1.74; cr = c.data.vertices[max(range(len(c.data.vertices)), key=lambda q: c.data.vertices[q].co.z)].co
        ar = [(om.z - 0.03 * k, 0.200 * k, 0.118 * k, om.x, om.y), (om.z + 0.045 * k, 0.176 * k, 0.120 * k, om.x, om.y), ((om.z + 0.045 * k + hd.z + 0.02) / 2, 0.124, 0.116, (om.x + hd.x) / 2, (om.y + hd.y) / 2 - 0.012), (hd.z + 0.025, 0.084, 0.106, (hd.x + cr.x) / 2, hd.y - 0.020), (hd.z + 0.09, 0.050, 0.060, (hd.x + cr.x) / 2, hd.y - 0.01)]
        for q in range(1, len(ar)): ar[q] = (max(ar[q][0], ar[q - 1][0] + 0.02), *ar[q][1:])
        mo = [funil((0, 0), ar, 40, "molde_tmp", sobe=3), *[segmento(H.junta("lowerarm01." + l), H.junta("finger3-1." + l), 0.044, 0.046) for l in ("L", "R")]]                            # um molde do queixo aos ombros: lençol de algodão desce da cabeça em barraca, não gruda no pescoço
        t = grade("lencol_p", 100, 112, lambda a, b: (hd.x + (a - 0.5) * W, hd.y + dy + (b - 0.5) * L, topo + 0.035 + 0.006 * math.sin(a * 31 + i) * math.sin(b * 27)), mt); simula(t, [c, solo, *mo], 78, None, massa=0.28, tensao=30, dobra=0.8, qualidade=8, folga=0.008, atrito=14.0)
        for o in (c, *mo): bpy.data.objects.remove(o, do_unlink=True)
        corpo_malha(H, pl, v, sem={q for q in ct if ct[q] not in ("uleg", "lleg", "foot", "hips")}); veste(t, mt, 0.003, 1, v)
        if i: esconde(v)
    bpy.data.objects.remove(solo, do_unlink=True); return g


def _capuz_solto(H, vira, capa=None):
    """O capuz com a murça, num pano só, cortado na frente do rosto e torcido para onde a cabeça aponta (vira, em graus, no plano do chão). A murça assenta por fora da capa que já caiu."""
    hd = H.junta("head"); om = (H.junta("upperarm01.L") + H.junta("upperarm01.R")) / 2; q = hd + Vector((0, 0.0, 0.10)); zo = om.z
    an = [(zo - 0.24, 0.330, 0.235, om.x, om.y - 0.01), (zo - 0.10, 0.310, 0.205, om.x, om.y - 0.005), (zo + 0.03, 0.262, 0.172, om.x, om.y), (zo + 0.085, 0.180, 0.150, om.x, (om.y + q.y) / 2), (q.z - 0.115, 0.134, 0.146, q.x, q.y + 0.006), (q.z + 0.01, 0.134, 0.156, q.x, q.y + 0.012), (q.z + 0.11, 0.112, 0.146, q.x, q.y + 0.030), (q.z + 0.165, 0.060, 0.092, q.x, q.y + 0.058), (q.z + 0.185, 0.003, 0.004, q.x, q.y + 0.070)]
    for i in range(1, len(an)): an[i] = (max(an[i][0], an[i - 1][0] + 0.014), *an[i][1:])      # de cabeça baixa, o anel do queixo não pode passar para baixo do anel do ombro
    o = funil((0, 0), an, 88, "capuz", sobe=6, pregas=0.012)
    recorta(o, lambda p, n: p.y < q.y - 0.040 and ((p.x - q.x) / 0.104) ** 2 + ((p.z - (q.z - 0.012)) / 0.150) ** 2 < 1); a = rad(vira)
    for w in o.data.vertices:
        t = max(0.0, min(1.0, (w.co.z - (zo + 0.02)) / max(0.02, q.z - 0.10 - zo - 0.02))); t = t * t * (3 - 2 * t) * a; dx, dy = w.co.x - q.x, w.co.y - q.y; w.co.x, w.co.y = q.x + dx * math.cos(t) - dy * math.sin(t), q.y + dx * math.sin(t) + dy * math.cos(t)
    if capa is not None:
        from mathutils.bvhtree import BVHTree
        bm = bmesh.new(); bm.from_mesh(capa.data); bv = BVHTree.FromBMesh(bm); bm.free()
        for w in o.data.vertices:
            if w.co.z > zo + 0.075: continue
            e = Vector((om.x, om.y, w.co.z)); d = w.co - e; r = d.length; d = d / max(r, 1e-6); h = bv.ray_cast(e + d * 0.62, -d, 0.60)
            if h[0] is not None and 0.62 - h[3] + 0.012 > r: w.co = e + d * (0.62 - h[3] + 0.012)
    for k in range(3):                                                                 # as dobras do pano: ondas que descem do alto da cabeça e se juntam no pescoço
        for w in o.data.vertices: a_ = math.atan2(w.co.x - q.x, w.co.y - q.y); f = 0.0042 * math.sin(a_ * (5 + 3 * k) + 9.0 * w.co.z + 1.7 * k) * (1.0 if w.co.z < zo + 0.10 else 0.45); w.co.x += f * math.sin(a_); w.co.y += f * math.cos(a_)
    s = o.modifiers.new("lis", "SMOOTH"); s.factor = 0.5; s.iterations = 4; return o


def lavador_fila():
    """Os que vão lado a lado no banco da van: os joelhos e os pés juntos, as solas no piso (z = 0), para quatro caberem sem uma perna atravessar a outra."""
    return lavador_banco("lavador_fila", True)


def lavador_banco(nome="lavador_banco", fila=False):
    """Um Lavador esperando no banco da van, para ver de perto pela janela da guarita: a capa aberta na frente e o capuz caíram de verdade por cima dele, a máscara é um pano esticado no rosto, e por baixo ainda está a farda de vigia.
    v0 virou só a cabeça para a guarita; v1 olha para a frente, a cabeça baixa. Origem no chão da van, embaixo do quadril."""
    g = vazio(nome=nome); solo = plano(5, 5, 0, 0, 0.0, liso("solo_tmp", (0.5, 0.5, 0.5), 1.0), 0); banco = [caixa(2.0, 0.44, 0.10, 0, 0.20, 0.34, liso("solo_tmp", (0.5, 0.5, 0.5), 1.0), 0)]
    import time; t0 = time.time(); mt = camisola_mat("lona_lavador", (0.225, 0.225, 0.215), 0.85); ms = camisola_mat("mascara_lav", (0.50, 0.485, 0.44), 0.45); lu = liso("luva_l", (0.028, 0.028, 0.028), 0.42, brilho=0.5); peca = "male_casualsuit05"; pl = pele_mat("pele_defunto", (0.60, 0.57, 0.54), 0.55, 0.45)
    for i, (sp, alt, olhar, cai, vira) in enumerate(((dict(age=45, male=1.0, muscle=0.45, weight=0.45, height=0.6), 1.80, (0.46, -0.888, 0.02), 7, -62), (dict(age=52, male=1.0, muscle=0.35, weight=0.65, height=0.5), 1.72, (0.93, 0.05, -0.37), -4, 3))):
        H = Corpo(sp, alt); senta(H, 86 if fila else 83, 86 if fila else 81, 1 if fila else 8 + 3 * i); H.gira("spine05", (0, 1, 0), 5); H.gira("spine02", (0, 1, 0), 9)
        if not i: H.gira("spine03", (0, 0, 1), -12)
        assento(H, 0.45)
        if fila:                                                                       # joelhos juntos, a sola do tênis no piso; o banco de apoio do pano sobe para o quadril de cada um
            for l, s in (("L", 1), ("R", -1)):
                q, k = H.joint("upperleg01." + l), H.joint("lowerleg01." + l); H.gira("upperleg01." + l, (0, 0, 1), math.degrees(math.atan2(s * (0.105 + 0.015 * i) - q[1], k[0] - q[0]) - math.atan2(k[1] - q[1], k[0] - q[0])))
                k, t = H.joint("lowerleg01." + l), H.joint("foot." + l); d_ = math.degrees(math.atan2(s * (0.085 + 0.02 * i) - k[1], k[2] - t[2]) - math.atan2(t[1] - k[1], k[2] - t[2])); H.gira("lowerleg01." + l, (1, 0, 0), d_); H.gira("foot." + l, (1, 0, 0), -d_)
            zq = np.quantile(H.skin()[MH.B_body_idx()][:, 2], 0.002); H.assenta(0.030); banco[0].location.z += 0.030 - float(zq) - (banco[0].get("dz", 0.0)); banco[0]["dz"] = 0.030 - float(zq); print("FILA", i, "sobe %.3f" % (0.030 - float(zq)), flush=True)
        for l, s in (("L", 1), ("R", -1)): q = H.joint("lowerleg01." + l); H.braco(l, np.array([q[0] - 0.085, q[1] - s * 0.005, q[2] + 0.082]), (-0.55, s * 0.95, -0.35)); H.dedos(l, 0.55 + 0.1 * i)
        mira(H, olhar, cai); v = vazio(nome=f"v{i}", pai=g); c = corpo_malha(H, pl, v, sem=T_.por_baixo(peca)); fd = T_.traje(H, peca, v, cima=(0.060, 0.062, 0.068), baixo=(0.050, 0.052, 0.060), suja=0.6); tenis(H, v, liso("couro_p", (0.014, 0.011, 0.009), 0.32, brilho=0.6), liso("sola_p", (0.010, 0.009, 0.008), 0.6))
        roupa(H, "mascara", ("head", "neck"), ms, 0.007, 0.0015, 0.06, v, None, 1); roupa(H, "luva", ("hand",), lu, 0.005, 0, 0.1, v, None, 1)
        nk = H.junta("neck01"); topo = max((o.matrix_world @ q.co).z for o in fd for q in o.data.vertices if (o.matrix_world @ q.co - nk).to_2d().length < 0.17); W, F, T = 1.62, 1.30, 0.58; cc = corpo_malha(H, pl)      # o pano bate só no corpo nu, com folga para a farda: bater na roupa levava vinte minutos
        def abre(p, n):                                                                # o buraco do pescoço e a frente aberta, cada vez mais larga até os joelhos
            d = p.y - nk.y; return ((p.x - nk.x) / 0.092) ** 2 + (d / 0.098) ** 2 < 1 or (d < 0 and abs(p.x - nk.x) < 0.010 + 0.235 * max(0.0, min(1.0, (-d - 0.16) / 0.42)))
        print("BANCO", i, "corpo %.0f s" % (time.time() - t0), flush=True); cp = grade("capa_l", 66, 80, lambda a, b: (nk.x + (a - 0.5) * W, nk.y + T - b * (F + T), topo + 0.020 + 0.004 * math.sin(a * 37 + i) * math.sin(b * 29)), mt); recorta(cp, abre)
        simula(cp, [cc, solo, *banco], 40, lambda p: 1.0 if ((p.x - nk.x) / 0.120) ** 2 + ((p.y - nk.y) / 0.126) ** 2 < 1 else 0.0, massa=0.34, tensao=16, dobra=0.18, qualidade=5, folga=0.017, atrito=12.0); print("BANCO", i, "capa %.0f s" % (time.time() - t0), flush=True)
        cz = _capuz_solto(H, vira, cp); [cp.modifiers.remove(m) for m in list(cp.modifiers) if m.type == "COLLISION"]; bpy.data.objects.remove(cc, do_unlink=True); veste(cp, mt, 0.0035, 1, v); veste(cz, mt, 0.005, 1, v)
        if i: esconde(v)
    [bpy.data.objects.remove(o, do_unlink=True) for o in [solo, *banco]]; return g


def ela_espelho():
    """Ela rente ao espelho do corredor, os braços soltos e o rosto erguido para quem filma lá de cima. No corredor não há ninguém: só o reflexo a enxerga (comodo_corredor._espelho)."""
    g = vazio(nome="ela_espelho")
    def p(H): junta_pes(H, 0.14); H.gira("spine02", (0, 1, 0), -4); _bracos(H, ((0.05, 0.12, -1), 0.25), ((0.03, 0.10, -1), 0.32))
    def r(H): mira(H, (0.661, 0.0, 0.750), 9)
    _ela(g, 0, p, r, 12, 1.1, (1150, (0.50, 0.80), True, 0.10)); return g


def ela_fim():
    """Ela dentro da guarita, atrás e à direita de quem está sentado (comodo_fim.py: LUGAR), para os dois caberem no quadro da câmera de trás. v0 parada, olhando para ele de cima; v1 debruçada, um braço por
    trás do pescoço dele, as mãos nos dois ombros e a boca no ouvido; v2 já meio erguida, a mão ainda no ombro dele e o rosto inteiro virado para a câmera; v3 igual à v1, olhando para a frente (o reflexo na tela apagada); v4 no meio do passo, entrando."""
    g = vazio(nome="ela_fim"); DIR, ESQ = (0.452, -0.132, 1.085), (0.582, 0.225, 1.085)                # os ombros dele, medidos do corpo dela
    def mao(H, l, p): H.braco(l, np.array(p), (-0.55, 0.75, -0.30)); w = "wrist." + l; H.rotate(w, MH._between(H.joint("finger3-1." + l) - H.joint(w), (0.86, 0.0, -0.50))); H.dedos(l, 0.42)
    def p0(H): junta_pes(H, 0.15); H.gira("spine05", (0, 1, 0), 6); H.gira("spine02", (0, 1, 0), 11); _bracos(H, ((0.10, 0.08, -1), 0.30), ((0.16, 0.10, -1), 0.22))
    def r0(H): mira(H, (0.86, 0.14, -0.48), -9)
    def p1(H): junta_pes(H, 0.20); H.gira("spine05", (0, 1, 0), 34); H.gira("spine03", (0, 1, 0), 12); H.gira("spine02", (0, 1, 0), 12); H.assenta(); mao(H, "R", DIR); mao(H, "L", ESQ)
    def r1(H): mira(H, (0.80, 0.55, -0.24), -12)
    def p2(H):                                                                           # a volta repartida pela coluna: o peito já está de lado, e o pescoço faz o resto
        junta_pes(H, 0.20)
        for o, a, b in (("spine05", 13, 17), ("spine03", 6, 16), ("spine02", 5, 14)): H.gira(o, (0, 1, 0), a); H.gira(o, (0, 0, 1), b)
        H.assenta(); mao(H, "R", DIR); S = H.joint("upperarm01.L"); H.braco("L", S + np.array([-0.05, 0.13, -0.98 * _braco_len(H, "L")]), (-1.0, 0.25, 0)); H.dedos("L", 0.12)
    def r2(H): [H.gira(o, (0, 0, 1), a) for o, a in (("neck01", 26), ("neck02", 28), ("neck03", 24), ("head", 18))]; mira(H, (-0.877, 0.436, 0.17), 11)
    def r3(H): mira(H, (0.93, -0.37, 0.04), -12)
    def p4(H): junta_pes(H, 0.12); _passo(H, 20, 15, 22); H.gira("spine05", (0, 1, 0), 5); H.gira("spine02", (0, 1, 0), 10); _bracos(H, ((-0.10, 0.12, -1), 0.30), ((0.22, 0.10, -1), 0.22))
    def r4(H): H.gira("neck01", (0, 1, 0), 12); H.gira("head", (0, 0, 1), -34); H.gira("head", (0, 1, 0), 8)
    cab = lambda q: (1250, (0.55, 0.85), True, q)
    _ela(g, 0, p0, r0, 4, 0.4, cab(0.22)); _ela(g, 1, p1, r1, 14, 0.8, cab(0.30)); _ela(g, 2, p2, r2, 15, 1.25, (1200, (0.45, 0.75), True, 0.05)); _ela(g, 3, p1, r3, 11, 1.25, (1200, (0.50, 0.80), True, 0.05)); _ela(g, 4, p4, r4, 5, 0.5, cab(0.20)); return g


def comprida(teto=3.0, encara=False, nome="comprida"):
    """Alta demais para o cômodo: as costas encostam no teto (z = teto) e a cabeça desce para olhar. Pernas e braços sem fim; as mãos na altura do joelho.
    encara: o pescoço dobra para trás e o rosto fica de frente, olhando quem olha."""
    g = vazio(nome=nome); H = Corpo(VELHA, 1.74); _alonga_ela(H)
    for o, f in (("upperarm01", 1.75), ("upperarm02", 1.75), ("lowerarm01", 1.90), ("lowerarm02", 1.90)): [H.alongar(f"{o}.{l}", f) for l in LADOS]
    junta_pes(H, 0.20); H.gira("spine05", (0, 1, 0), 12); H.gira("spine03", (0, 1, 0), 18); H.gira("spine02", (0, 1, 0), 22)
    if encara: H.gira("neck01", (0, 1, 0), -12); H.gira("neck02", (0, 1, 0), -18); H.gira("head", (0, 1, 0), -34); H.gira("head", (1, 0, 0), 14)      # antes de medir: quem chega ao teto é a cabeça
    H.assenta()
    for _ in range(2):                                                                 # estica as pernas até as costas (ou a cabeça) chegarem ao teto
        V = H.skin()[MH.B_body_idx()]; dz = teto - 0.02 - float(V[:, 2].max()); q = float(H.joint("upperleg01.L")[2]); k = (q + dz) / q; [H.alongar(f"{o}.{l}", k) for l in LADOS for o in ("upperleg01", "upperleg02", "lowerleg01", "lowerleg02")]; H.assenta()
    for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); T = _braco_len(H, l); H.braco(l, S + np.array([0.10, s * 0.12, -0.98 * T]), (-1.0, 0.25, 0)); H.dedos(l, 0.18)
    if not encara: H.gira("neck01", (0, 1, 0), 30); H.gira("neck02", (0, 1, 0), 18)
    c = corpo_malha(H, pele_mat()); cam = _camisola(H, 1.02, 0.36, 0.7, 26, c, massa=0.2); veste(cam, camisola_mat(), 0.004, 1, g); bpy.data.objects.remove(c, do_unlink=True)
    if not encara: H.gira("head", (0, 1, 0), -38); H.gira("head", (1, 0, 0), 14)
    v = vazio(nome="v0", pai=g); corpo_malha(H, pele_mat(), v); olhos(H, v, 9.0); omb = [tuple(H.junta("upperarm01." + l)) for l in LADOS]; cabelo(H, cabelo_mat("grisalho", (0.17, 0.165, 0.155)), 1000, (0.50, 0.85), 0.0042, 26, False, 5, v, [(omb[0], 0.08), (omb[1], 0.08)], queda=0.95, volume_=0.008); return g


def comprida_olha():
    """A mesma mulher comprida, com o rosto levantado para a câmera."""
    return comprida(encara=True, nome="comprida_olha")


def pendente():
    """Uma mulher saindo do teto da cintura para cima, de cabeça para baixo: os braços e o cabelo pendurados. Origem no teto (z = 0); o rosto olha para −Y."""
    g = vazio(nome="pendente"); H = Corpo(VELHA, 1.72); _alonga_ela(H); H.gira("root", (0, 1, 0), 180); H.gira("root", (0, 0, 1), 180); H.gira("spine03", (0, 1, 0), -7); H.gira("neck01", (0, 1, 0), -8); H.gira("head", (0, 1, 0), -16); H.gira("head", (1, 0, 0), 10)
    for l in LADOS: S = H.joint("upperarm01." + l); T = _braco_len(H, l); s = math.copysign(1, S[1]); H.braco(l, S + np.array([0.10, s * 0.10, -0.97 * T]), (-0.5, s * 0.8, 0)); H.dedos(l, 0.22)
    q = H.joint("spine05"); _leva(H, -q[0], -q[1], 0.05 - q[2]); v = vazio(nome="v0", pai=g); pl = pele_mat(); c = corpo_malha(H, pl); r = _camisola_pose(H, c, 0, 1.30, preso=lambda p: max(0.0, min(1.0, (p.z + 0.03) / 0.04))); bpy.data.objects.remove(c, do_unlink=True); r.name = "trapo"; veste(r, camisola_mat("trapo_m", (0.70, 0.67, 0.60), 0.7), 0.003, 1, v); corpo_malha(H, pl, v, sem=_sob_pano(H)); olhos(H, v, 9.0); cabelo(H, cabelo_mat("grisalho", (0.17, 0.165, 0.155)), 1300, (0.55, 0.85), 0.0042, 24, False, 5, v, (), queda=0.95, volume_=0.010)
    for o in filhos(v):                                                                # o que passaria do teto não existe
        if o.type == "MESH" and o.name.split(".")[0] in ("corpo", "trapo"): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z > 0.10], context="FACES"); bm.to_mesh(o.data); bm.free()
    return g


def pelo_joelho():
    """De cabeça para baixo, presa pelos joelhos num galho que vem na direção de quem olha: as canelas deitadas nele, os braços e o cabelo pendurados. Origem no alto do galho; o rosto olha para −Y."""
    g = vazio(nome="pelo_joelho"); H = Corpo(VELHA, 1.72); _alonga_ela(H)
    for l, s in (("L", 1), ("R", -1)): H.gira("upperleg01." + l, (0, 0, 1), s * 4); H.gira("lowerleg01." + l, (0, 1, 0), 88 + 5 * s); H.gira("foot." + l, (0, 1, 0), 34)
    H.gira("root", (0, 1, 0), 180); H.gira("root", (0, 0, 1), 180); H.gira("spine03", (0, 1, 0), -7); H.gira("neck01", (0, 1, 0), -8); H.gira("head", (0, 1, 0), -16); H.gira("head", (1, 0, 0), 10)
    for l in LADOS: S = H.joint("upperarm01." + l); T = _braco_len(H, l); s = math.copysign(1, S[1]); H.braco(l, S + np.array([0.10, s * 0.10, -0.97 * T]), (-0.5, s * 0.8, 0)); H.dedos(l, 0.22)
    q = (H.joint("lowerleg01.L") + H.joint("lowerleg01.R")) / 2; _leva(H, -q[0], -q[1], 0.05 - q[2]); v = vazio(nome="v0", pai=g); pl = pele_mat(); peca = "male_casualsuit01"; corpo_malha(H, pl, v, sem=T_.por_baixo(peca)); olhos(H, v, 9.0); T_.traje(H, peca, v, cima=(0.60, 0.575, 0.515), baixo=(0.30, 0.285, 0.255), suja=0.8); cabelo(H, cabelo_mat("grisalho", (0.17, 0.165, 0.155)), 1300, (0.55, 0.85), 0.0042, 24, False, 5, v, (), queda=0.95, volume_=0.010)
    return g


def _deita_cabelo(v, z):
    """O cabelo que chegaria embaixo do piso deita nele."""
    for o in filhos(v):
        if o.type in CORPO and o.name.startswith("cabelo"): P = pontos(o); P[:, 2] = np.maximum(P[:, 2], z + 0.003 + 0.006 * np.abs(np.sin(np.arange(len(P)) // max(1, int(o.get("fio", 1))) * 1.7))); poe_pontos(o, P)


def debaixo():
    """Saindo de debaixo da cama, de bruços: o peito erguido nos braços e o rosto virado para a câmera (à direita dela e no alto). Origem no peito, no chão; a frente (−Y) é para onde ela vem."""
    g = vazio(nome="debaixo"); H = Corpo(VELHA, 1.70); _alonga_ela(H); H.gira("root", (0, 1, 0), 88); [H.gira("foot." + l, (0, 1, 0), 58) for l in LADOS]; z0 = _piso(H); [H.gira(o, (0, 1, 0), -k) for o, k in (("spine04", 9), ("spine03", 11), ("spine02", 11), ("spine01", 8))]
    for l, s, x, y in (("L", 1, 0.74, 0.20), ("R", -1, 0.40, 0.30)): S = H.joint("upperarm01." + l); H.braco(l, np.array([S[0] + x, S[1] + s * y, z0 + 0.05]), (-0.3, s * 0.9, 0.9)); H.dedos(l, 0.35)
    H.gira("neck01", (0, 1, 0), -16); mira(H, (0.52, -0.46, 0.72), 12); q = H.joint("spine02"); _leva(H, -q[0], -q[1], 0.012 - z0); v = vazio(nome="v0", pai=g); corpo_malha(H, pele_mat(), v); olhos(H, v, 9.0)
    r = roupa(H, "trapo", ("torso", "hips", "uleg", "uarm", "larm"), camisola_mat("trapo_m", (0.42, 0.40, 0.36), 0.7), 0.040, 0.026, 0.09, v); r.modifiers["lis"].iterations = 20
    cabelo(H, cabelo_mat("grisalho", (0.17, 0.165, 0.155)), 1300, (0.45, 0.80), 0.0042, 26, True, 5, v, (), queda=0.9, volume_=0.012, frente=0.5); _deita_cabelo(v, 0.0); return g


def ponte():
    """Arqueada para trás, apoiada nas mãos e nos pés, a barriga para cima e a cabeça pendurada, de cabeça para baixo, virada para quem olha (−Y)."""
    g = vazio(nome="ponte"); H = Corpo(VELHA, 1.70); _alonga_ela(H); H.gira("root", (0, 1, 0), -96)
    for o, k in (("spine05", 18), ("spine03", 18), ("spine02", 17)): H.gira(o, (0, 1, 0), -k)
    for l, s in (("L", 1), ("R", -1)): H.gira("upperleg01." + l, (0, 1, 0), 22); H.gira("upperleg01." + l, (1, 0, 0), s * 7); H.gira("lowerleg01." + l, (0, 1, 0), 80); H.gira("foot." + l, (0, 1, 0), -6)
    for l in LADOS:                                                                    # os joelhos para fora e para o alto, como uma aranha: de frente, sem isso, a câmera só via o tronco
        q = H.joint("upperleg01." + l); s = math.copysign(1, q[1]); j0 = abs(H.joint("lowerleg01." + l)[1]); H.gira("upperleg01." + l, (0, 0, 1), 40 * s)
        if abs(H.joint("lowerleg01." + l)[1]) < j0: H.gira("upperleg01." + l, (0, 0, 1), -80 * s)
    H.gira("neck01", (0, 1, 0), -14); H.gira("head", (0, 1, 0), -20); H.gira("root", (0, 0, 1), 180); H.assenta(); _centra(H)
    for l in LADOS:                                                                    # as mãos chapadas no piso, adiante da cabeça
        S = H.joint("upperarm01." + l); s = math.copysign(1, S[1]); T = _braco_len(H, l) * 0.97; alto_ = S[2] - 0.05; H.braco(l, np.array([S[0] + math.sqrt(max(0.02, T * T - alto_ ** 2 - 0.0144)), S[1] + s * 0.12, 0.05]), (-0.2, s * 0.9, 0.5)); w = "wrist." + l; H.rotate(w, MH._between(H.joint("finger3-1." + l) - H.joint(w), (1.0, s * 0.25, -0.10))); n = H._palm(l); H.rotate(w, MH._rot((1, 0, 0), math.atan2(-n[1], -n[2]) if abs(n[2]) + abs(n[1]) > 1e-6 else 0)); H.dedos(l, 0.05)
    v = vazio(nome="v0", pai=g); c = _molde_liso(corpo_malha(H, pele_mat()), H); r = _camisola_pose(H, c, 1.04, 1.45, folga=0.066, quadros=44, massa=0.30, dobra=0.35, listra=0.042); bpy.data.objects.remove(c, do_unlink=True); veste(r, _pano_listrado("camisola_l", (0.58, 0.55, 0.49), (0.19, 0.18, 0.17)), 0.003, 1, v); corpo_malha(H, pele_mat(), v, sem=_sob_pano(H, 0.38)); olhos(H, v, 9.0); cabelo(H, cabelo_mat("grisalho", (0.17, 0.165, 0.155)), 1200, (0.35, 0.60), 0.0042, 24, False, 5, v, (), queda=0.95, volume_=0.010); _deita_cabelo(v, 0.0); return g


# ── roupa larga: pano que cai de verdade ───────────────────────────
def _molde_liso(c, H, voltas=90):
    """O corpo em que o pano cai, sem o relevo do peito: com a barriga para cima, a camisola marcava tudo e parecia pele."""
    us = sorted({i for f in MH.base()["f"]["body"] for i in f}); ca = _cats(); V0 = np.asarray(H.V0); z0, z1 = (float(H.J[H.bones[b]["head"]][2]) for b in ("spine04", "neck01")); bm = bmesh.new(); bm.from_mesh(c.data); bm.verts.ensure_lookup_table()
    vs = [w for w in bm.verts if ca.get(us[w.index]) == "torso" and V0[us[w.index]][0] > 0.015 and z0 < V0[us[w.index]][2] < z1 - 0.05]
    for _ in range(voltas): bmesh.ops.smooth_vert(bm, verts=vs, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(c.data); bm.free(); return c


def _sob_pano(H, perna=0.0, manga=1.0):
    """Os pontos do corpo que a roupa larga cobre: não se desenham, e nada fura o pano. perna = quanto da coxa, acima do joelho, fica de fora (short). manga = até onde do braço a manga vai (1 = cotovelo)."""
    c = _cats(); z = float(H.J[H.bones["neck01"]["head"]][2]) - 0.085; j = float(H.J[H.bones["lowerleg01.L"]["head"]][2]) + perna; o, e = (np.abs(np.array(H.J[H.bones[b + ".L"]["head"]], float)[1]) for b in ("upperarm01", "lowerarm01"))
    return {i for i in c if c[i] == "hips" or (c[i] == "uarm" and (manga >= 1 or abs(H.V0[i][1]) < o + (e - o) * (manga - 0.22))) or (c[i] == "torso" and H.V0[i][2] < z) or (c[i] == "uleg" and (not perna or H.V0[i][2] > j))}


def _listras(o, eixos, passo=0.034):
    """Guarda em cada ponto do pano a volta que ele dá em torno da sua peça (atributo "listra": cosseno, seno, número de listras). Feito antes de o pano cair: depois a listra acompanha a dobra."""
    P = np.array([tuple(v.co) for v in o.data.vertices]); perto = np.full(len(P), 1e9); f = np.zeros((len(P), 3))
    for a, b, r in eixos:
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d = d / L; w = P - a; t = np.clip(w @ d, 0, L); q = w - np.outer(t, d); k = np.linalg.norm(q, axis=1); u = np.cross(d, (0.0, 1.0, 0.0)); u /= np.linalg.norm(u); n = np.cross(d, u)
        m = k / r < perto; perto[m] = (k / r)[m]; f[m] = np.stack([q @ u, q @ n, np.full(len(P), 1.0 * round(2 * math.pi * r / passo))], 1)[m] / np.stack([np.maximum(k, 1e-6), np.maximum(k, 1e-6), np.ones(len(P))], 1)[m]
    o.data.attributes.new("listra", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", f.astype(np.float32).ravel()); return o


def _pano_listrado(nome="pijama_l", claro=(0.52, 0.50, 0.46), escuro=(0.15, 0.15, 0.16)):
    """Flanela de pijama com as listras que _listras() marcou no pano."""
    if nome in base_mats(): return base_mats()[nome]
    m, nt, N, L, b = novo_mat(nome); at = N.new("ShaderNodeAttribute"); at.attribute_name = "listra"; s = N.new("ShaderNodeSeparateXYZ"); L.new(at.outputs["Vector"], s.inputs[0]); mt = []
    for op in ("ARCTAN2", "MULTIPLY", "SINE"): k = N.new("ShaderNodeMath"); k.operation = op; mt.append(k)
    L.new(s.outputs[1], mt[0].inputs[0]); L.new(s.outputs[0], mt[0].inputs[1]); L.new(mt[0].outputs[0], mt[1].inputs[0]); L.new(s.outputs[2], mt[1].inputs[1]); L.new(mt[1].outputs[0], mt[2].inputs[0]); v = coord(nt, "Object")
    c = rampa(nt, mt[2].outputs[0], 0.42, 0.58, claro, escuro); c = mistura(nt, c, rampa(nt, ruido(nt, v, 5, 6, 0.6), 0.34, 0.62, (0.62, 0.58, 0.52), (1, 1, 1)), 0.6); L.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.92; b.inputs["Specular IOR Level"].default_value = 0.1; base_mats()[nome] = m; return m


def _calca_larga(H, c, ate="tornozelo", folga=0.024, quadros=24, massa=0.24, alto=0.12, listra=0.0):
    """Calça de pano mole (pijama, short): quadril e pernas num volume só, preso na cintura, que cai de verdade. ate = tornozelo ou joelho. Deixa o "col" no pano, para a blusa bater nele."""
    q = H.junta("root"); zc = q.z + alto; an = []; V = (R_BASE @ H.skin().T).T; ca = _cats()
    for z in (q.z - 0.09, q.z - 0.03, q.z + 0.04, zc): r = contorno(H, z, folga if z < zc else 0.012, ("torso", "hips", "uleg")); an.append((z, r[1][0], r[1][1], r[0][0], r[0][1]))
    def raio(a, b, parte, t0, t1, s):
        P = V[[i for i in ca if ca[i] == parte and H.V0[i][1] * s > 0]]; d = np.array(b - a); L = np.linalg.norm(d); d = d / L; w = P - np.array(a); t = w @ d / L; k = np.linalg.norm(w - np.outer(w @ d, d), axis=1)[(t > t0) & (t < t1)]; return float(np.percentile(k, 80)) if len(k) > 3 else 0.055
    pe, bar, ex = [funil((0, 0), an, 64, sobe=4)], [], []; meio = lambda n: (H.junta(n + ".L") + H.junta(n + ".R")) / 2
    def fora(p, n, r): m = meio(n); d = p.x - m.x; return p + Vector((math.copysign(max(0.0, r + 0.005 - abs(d)), d), 0, 0))      # o pano sobra para o lado de fora: por dentro as duas pernas não se juntam num saco só
    for l, s in (("L", 1), ("R", -1)):
        a, b, f = H.junta("upperleg01." + l), H.junta("lowerleg01." + l), H.junta("foot." + l); ra, rb = raio(a, b, "uleg", 0.15, 0.40, s), raio(a, b, "uleg", 0.75, 1.0, s)
        if ate == "joelho": pe.append(segmento(fora(a, "upperleg01", ra + folga * 0.7), fora(b, "lowerleg01", rb + folga * 0.9), ra + folga * 0.7, rb + folga * 0.9)); bar.append((len(pe) - 1, a + (b - a) * 0.84, b - a)); ex.append((a, b, ra))
        else: rc, rd = raio(b, f, "lleg", 0.2, 0.5, s), raio(b, f, "lleg", 0.75, 0.95, s); rk = max(rb, rc) + folga; k = b + (f - b) * 1.04; pe += [segmento(fora(a, "upperleg01", ra + folga), fora(b, "lowerleg01", rk), ra + folga, rk), segmento(fora(b, "lowerleg01", rk), fora(k, "foot", rd + folga + 0.012), rk, rd + folga + 0.012)]; bar.append((len(pe) - 1, b + (f - b) * 0.95, f - b)); ex += [(a, b, ra), (b, f, ra)]
    o = volume(pe, 0.0115, "calca_l", 1); corta(o, (0, 0, zc), (0, 0, 1), 0); [corta(o, p, n, k) for k, p, n in bar]
    if listra: _listras(o, ex, listra)
    simula(o, [c], quadros, lambda p: max(0.0, min(1.0, (p.z - zc + 0.045) / 0.025)), massa=massa, tensao=13, dobra=0.08, folga=0.006); return o


def _blusa_larga(H, c, calca, barra=-0.13, mangas=1.88, rodada=0.25, quadros=26, massa=0.24, listra=0.0, gola=None):
    """Blusa de pano mole por cima da calça. barra = altura da barra contada do quadril; mangas > 1 passa do cotovelo; gola = (largura, fundura) do decote."""
    q = H.junta("root"); sL, sR = H.junta("upperarm01.L"), H.junta("upperarm01.R"); nk = H.junta("neck01"); zt = max(sL.z, sR.z); o = _camisola(H, q.z + barra, mangas, rodada, 0, c, pregas=0.008, franzido=0.0)
    if listra: _listras(o, [(q, (sL + sR) / 2, 0.165)] + [e for l in LADOS for e in ((H.junta("upperarm01." + l), H.junta("lowerarm01." + l), 0.062), (H.junta("lowerarm01." + l), H.junta("wrist." + l), 0.062))], listra)
    simula(o, [c, calca], quadros, _preso(nk, zt), massa=massa, tensao=13, dobra=0.06, folga=0.007); return _gola(o, H, *gola) if gola else o


def _larga(H, v, mat_blusa, mat_calca, ate="tornozelo", listra=0.0, **k):
    """Veste blusa e calça largas em H, já na pose. Devolve as duas peças."""
    c = corpo_malha(H, pele_mat()); ca = _calca_larga(H, c, ate, listra=listra); bl = _blusa_larga(H, c, ca, listra=listra, **k); ca.modifiers.remove(ca.modifiers["col"]); bpy.data.objects.remove(c, do_unlink=True); ca.name, bl.name = "calca_larga", "blusa_larga"; return veste(bl, mat_blusa, 0.003, 1, v), veste(ca, mat_calca, 0.003, 1, v)


def _camisola_pose(H, c, saia=0.86, mangas=1.35, folga=0.030, quadros=28, massa=0.22, preso=None, voxel=0.0125, fim=None, punhos=False, dobra=0.06, listra=0.0):
    """A camisola em qualquer pose (arqueada no chão, no teto, de cabeça para baixo): o tronco nasce em volta da coluna e a saia em volta das duas coxas; dali o pano cai de verdade. Vale para o corpo com a esquerda em ±X.
    saia = até onde da coxa a barra vai (0 = sem saia); preso(p) = o que segura o pano (sem ele, a gola); fim(p) = o que se corta depois de cair; punhos = a barra e os punhos também seguram, do lado de cima (para quem está no teto)."""
    V = (R_BASE @ H.skin().T).T; ca = _cats(); X = np.array([1.0, 0, 0]); j = lambda n: np.array(H.junta(n), float); m2 = lambda n: (j(n + ".L") + j(n + ".R")) / 2; un = lambda a: a / np.linalg.norm(a)
    tr, cx = (V[[i for i in ca if ca[i] in k]] for k in (("torso", "hips"), ("uleg", "hips")))
    def corte(p, t, f, P):
        e = un(np.cross(t, X)); w = P - p; q = w[(np.abs(w @ t) < 0.035) & (np.linalg.norm(w, axis=1) < 0.55)]; a, b = q @ X, q @ e; return Vector(p + X * (a.min() + a.max()) / 2 + e * (b.min() + b.max()) / 2), Vector(t), (a.max() - a.min()) / 2 + f, (b.max() - b.min()) / 2 + f
    nk, sh = j("neck01"), m2("upperarm01"); T = un(nk - j("spine02")); larg = abs(j("upperarm01.L")[0] - j("upperarm01.R")[0]) / 2; pts = [j(n) for n in ("spine05", "spine04", "spine03", "spine02")]; pts = [p for p in pts if (sh - T * 0.07 - p) @ T > 0.05]
    mh, mk = m2("upperleg01"), m2("lowerleg01"); d = un(mk - mh); L = np.linalg.norm(mk - mh); baixo = pts[0] - un(pts[1] - pts[0]) * 0.05; col = [baixo] + pts + [sh - T * 0.07]
    sec = [corte(p, un(col[min(i + 1, len(col) - 1)] - col[max(i - 1, 0)]), folga, tr) for i, p in enumerate(col)]
    eixo = nk + T * ((sh + T * 0.085 - nk) @ T); sec += [(Vector(sh + T * 0.035), Vector(T), larg * 0.75, 0.085), (Vector(eixo), Vector(T), 0.085, 0.075)]; pe = [loft(sec, 60, 5, "tronco_c")]; fins = []
    for l in LADOS:
        a, b, w = (H.junta(n + "." + l) for n in ("upperarm01", "lowerarm01", "wrist")); pe.append(segmento(a, a + (b - a) * min(1.0, mangas), 0.070, 0.074)); q, dd = a + (b - a) * min(1.0, mangas), b - a
        if mangas > 1: q = b + (w - b) * (mangas - 1); pe.append(segmento(b, q, 0.064, 0.078)); dd = w - b
        fins.append((len(pe) - 1, q, dd))
    if saia: pe.append(loft([corte(mh - d * 0.06, d, -0.015, cx), *[corte(mh + d * L * u, d, folga + 0.018 * u, cx) for u in (0.18, 0.5, saia + 0.06)]], 60, 6, "saia_c")); fins.append((len(pe) - 1, Vector(mh + d * L * saia), Vector(d)))
    o = volume(pe, voxel, "camisola", 1); corta(o, Vector(sh + T * 0.078), Vector(T), 0); [corta(o, p, n, k) for k, p, n in fins]; ck, st = Vector(eixo), Vector(sh)
    gola = lambda p: max(0.0, min(1.0, (1.45 - ((p - ck) - Vector(T) * (p - ck).dot(Vector(T))).length / 0.100) / 0.55)) if (p - st).dot(Vector(T)) > 0 else 0.0
    def rede(p):
        w = gola(p)
        for k, q, dd in fins:
            dd = Vector(dd).normalized(); e = p - Vector(q); a = e.dot(dd); e = e - dd * a
            if -0.07 < a < 0.03 and e.length < (0.42 if saia and k == fins[-1][0] else 0.13): w = max(w, max(0.0, min(1.0, 0.5 + e.z / 0.05)) * min(1.0, (a + 0.07) / 0.035))
        return w
    if listra:                                                                         # listras ao comprido, guardadas no pano antes de ele cair (as mesmas três contas de _listras)
        P = np.array([tuple(w.co) for w in o.data.vertices]); f = 2 * math.pi * P[:, 0] / (listra * 40); A = np.stack([np.cos(f), np.sin(f), np.full(len(P), 40.0)], 1)
        for l in LADOS:
            a, b, w = (j(q + "." + l) for q in ("upperarm01", "lowerarm01", "wrist"))
            for p, q, m0 in ((a, b, 0.10), (b, w, 0.0)):
                dd = un(q - p); u = un(X - dd * (X @ dd)); m = np.cross(dd, u); e = P - p; t = e @ dd; e = e - np.outer(t, dd); k = np.maximum(np.linalg.norm(e, axis=1), 1e-6); s = (t > m0) & (k < 0.115); A[s] = np.stack([e @ u / k, e @ m / k, np.full(len(P), 2.0 * round(math.pi * 0.074 / listra))], 1)[s]
        o.data.attributes.new("listra", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", A.astype(np.float32).ravel())
    simula(o, [c], quadros, preso or (rede if punhos else gola), massa=massa, tensao=13, dobra=dobra, folga=0.007)
    if fim: recorta(o, lambda p, m: fim(p))
    return o


def _molde_cabeca(c, n, baixo=0.17, raio=0.40, faces=1100, ax=None, roupa_=0.0):
    """A cabeça, o pescoço e o alto dos ombros em poucas faces: em cima do corpo inteiro, com pálpebra e orelha, o mesmo pano levava dez vezes mais para cair."""
    m = c.copy(); m.data = c.data.copy(); m.name = "molde"; m.modifiers.clear(); bpy.context.scene.collection.objects.link(m); bm = bmesh.new(); bm.from_mesh(m.data); bmesh.ops.delete(bm, geom=[w for w in bm.verts if w.co.z < n.z - baixo or (w.co - n).length > raio], context="VERTS"); q = len(bm.faces); bm.to_mesh(m.data); bm.free()
    d = m.modifiers.new("menos", "DECIMATE"); d.ratio = min(1.0, faces / max(1, 2 * q)); aplica(m)
    if ax is not None:                                                                 # abaixo do nó há camisa por cima da pele
        no = [w.normal.copy() for w in m.data.vertices]
        for w, k in zip(m.data.vertices, no): h = (w.co - n).dot(Vector(ax)); w.co += k * roupa_ * max(0.0, min(1.0, (-h - 0.006) / 0.02))
    return m


def _saco(H, v, c, mat, dobra=20.0, massa=0.25, quadros=10, lisa=4, tensao=40, franze=0.008):
    """Saco de pano enfiado na cabeça e amarrado onde o pescoço é mais fino: o nó segue a inclinação do pescoço, o fundo assenta no alto do crânio, e o pano cai de verdade em cima do nariz e do queixo."""
    a, b = (np.array(H.junta(q), float) for q in ("neck01", "head")); L = np.linalg.norm(b - a); ax = (b - a) / L; X = np.array([1.0, 0, 0]); Z = np.array([0, 0, 1.0]); P = np.array([tuple(w.co) for w in c.data.vertices]); un = lambda k: k / np.linalg.norm(k)
    def mede(q, p, t): n = un(np.cross(t, X)); x, y = (q - p) @ X, (q - p) @ n; return p + X * (x.min() + x.max()) / 2 + n * (y.min() + y.max()) / 2, t, np.ptp(x) / 2, np.ptp(y) / 2
    fatia = lambda p, r, e: mede(P[(np.abs((P - p) @ ax) < e) & (np.linalg.norm(P - p, axis=1) < r)], p, ax)
    no = min((fatia(a + ax * L * k, 0.13, 0.008) for k in np.linspace(0.15, 1.0, 18)), key=lambda s: s[2] + s[3]); p = no[0]; om = fatia(p - ax * 0.048, 0.14, 0.012); cab = P[((P - p) @ ax > 0.006) & (np.linalg.norm(P - b, axis=1) < 0.30)]; alto = cab[:, 2].max()
    qx = mede(cab, p + ax * 0.034, un(ax * 0.7 + Z * 0.3)); meio, cima = (mede(cab, np.array([p[0], p[1], z]), Z) for z in (p[2] + (alto - p[2]) * 0.55, alto - 0.050)); f = lambda s, k, m=1.0: (Vector(s[0]), Vector(s[1]), s[2] * m + k, s[3] * m + k); e = Vector((cima[0][0], cima[0][1], alto))
    o = loft([f(om, 0.014), (Vector(p - ax * 0.022), Vector(ax), max(no[2] + 0.030, (no[2] + om[2]) / 2 + 0.014), max(no[3] + 0.030, (no[3] + om[3]) / 2 + 0.014)), f(no, 0.016), f(qx, 0.014, 0.97), f(meio, 0.020), f(cima, 0.018), (e + Vector((0, 0, 0.020)), Vector(Z), cima[2] * 0.84, cima[3] * 0.84), (e + Vector((0, 0, 0.026)), Vector(Z), 0.004, 0.004)], 84, 5, "saco_cab", 2.2)
    recorta(o, lambda q, m: (q - Vector(om[0])).dot(Vector(ax)) < 0.002 and abs(m.dot(Vector(ax))) > 0.9); W = np.array([tuple(w.co) for w in o.data.vertices]); n = un(np.cross(ax, X)); h = (W - p) @ ax; r = W - p - np.outer(h, ax); q = np.arctan2(r @ n, r @ X); d = np.linalg.norm(r, axis=1); W += r / np.maximum(d, 1e-6)[:, None] * (franze * np.where(h > 0, np.exp(-(h / 0.075) ** 2), np.exp(-(h / 0.040) ** 2)) * (d > 0.03) * (0.55 * np.sin(13 * q + 0.7) + 0.45 * np.sin(21 * q + 2.1) + 0.35))[:, None]      # o franzido que nasce debaixo da corda
    o.data.vertices.foreach_set("co", W.astype(np.float32).ravel()); o.data.update(); m = _molde_cabeca(c, Vector(p), ax=ax, roupa_=0.013); simula(o, [m], quadros, lambda q: 1.0 if abs((np.array(q) - p) @ ax) < 0.009 else 0.0, massa=massa, tensao=tensao, dobra=dobra, folga=0.010, atrito=14.0); bpy.data.objects.remove(m, do_unlink=True)
    if lisa: s = o.modifiers.new("lis", "SMOOTH"); s.iterations = lisa; s.factor = 0.5; aplica(o)
    bpy.context.view_layer.update(); n = un(np.cross(ax, X)); e = om[0] - p
    for q in list(filhos(v)):                                                          # debaixo do saco não há rosto (o nariz furava o pano) nem gola
        if q.type != "MESH" or not len(q.data.vertices): continue
        W = np.array([tuple(q.matrix_world @ w.co) for w in q.data.vertices]) - p
        if (W @ ax).min() > -0.02 and np.linalg.norm(W, axis=1).max() < 0.36: bpy.data.objects.remove(q, do_unlink=True); continue
        pele = q.name.startswith("corpo"); bm = bmesh.new(); bm.from_mesh(q.data); bm.verts.ensure_lookup_table(); fora = []
        for f in bm.faces:
            k = W[[w.index for w in f.verts]].mean(0); h = k @ ax
            if np.linalg.norm(k) < 0.36 and (h > 0.004 if pele else -0.036 < h and (((k - e) @ X) / (om[2] - 0.004)) ** 2 + (((k - e) @ n) / (om[3] - 0.004)) ** 2 < 1): fora.append(f)
        bmesh.ops.delete(bm, geom=fora, context="FACES"); bm.to_mesh(q.data); bm.free()
    veste(o, mat, 0.003, 1, v); tubo([tuple(no[0] + X * (no[2] + 0.021) * math.cos(t) + n * (no[3] + 0.021) * math.sin(t) + ax * 0.004 * math.sin(3 * t)) for t in [2 * math.pi * k / 24 for k in range(25)]], 0.008, pano("corda_e", (0.30, 0.26, 0.20), 0.8, 60, 0.2), v); return o


def encapuzado():
    """Gente em pé com um saco de pano amarrado na cabeça, de braços para baixo. v0 homem de camisa, v1 mulher de vestido, v2 homem alto e magro, v3 um menino não: um velho curvado."""
    g = vazio(nome="encapuzado"); sc = pano("saco_c", (0.50, 0.46, 0.38), 0.6, 60, 0.5); co = M("ferro")
    esp = ((HOMEM, 1.74, 0), (dict(age=50, male=0.0, muscle=0.3, weight=0.45, height=0.5), 1.62, 0), (dict(age=35, male=1.0, muscle=0.2, weight=0.05, height=0.9), 1.94, 0), (dict(age=78, male=1.0, muscle=0.2, weight=0.3, height=0.4), 1.66, 20))
    for i, (sp, alt, curva) in enumerate(esp):
        H = Corpo(sp, alt); junta_pes(H, 0.18); H.gira("spine05", (0, 1, 0), curva * 0.6); H.gira("spine02", (0, 1, 0), curva); bracos_baixos(H, 0.13 if i == 1 else 0.08, 0.02 + curva * 0.006, 0.985); H.gira("head", (1, 0, 0), (6, -9, 4, 0)[i]); H.gira("neck01", (0, 1, 0), (8, 12, 6, 4)[i]); H.assenta(); v = vazio(nome=f"v{i}", pai=g); pl = pele_mat("pele_defunto", (0.60, 0.57, 0.54), 0.55, 0.45); sa, so = liso("sapato", (0.012, 0.011, 0.01), 0.3, brilho=0.6), liso("sola_p", (0.010, 0.009, 0.008), 0.6); c = corpo_malha(H, pl)
        if i == 1:                                                                     # o vestido cai com os antebraços para a frente: de braço para baixo, as mãos seguravam a saia
            A = copy.deepcopy(H); [A.gira("lowerarm01." + l, (0, 1, 0), -95) for l in LADOS]; ca = corpo_malha(A, pl); ve = _camisola(A, 0.36, 0.5, 0.45, 26, ca, massa=0.24, pregas=0.026, franzido=0.008); bpy.data.objects.remove(ca, do_unlink=True); veste(ve, pano("vestido_e", (0.20, 0.19, 0.18), 0.4, 80, 0.3), 0.003, 1, v); corpo_malha(H, pl, v, sem=_sob_pano(H, 0.16, 0.5)); tenis(H, v, sa, so)
        else: _homem_vestido(H, v, pano(("camisa_e0", "", "camisa_e2", "camisa_e3")[i], ((0.46, 0.44, 0.40), 0, (0.08, 0.08, 0.085), (0.30, 0.28, 0.25))[i], 0.4, 110, 0.3), pano("calca_v", (0.05, 0.052, 0.06), 0.3, 90, 0.2), sa, None, pl)
        _saco(H, v, c, sc); bpy.data.objects.remove(c, do_unlink=True)
        if i: esconde(v)
    return g


def no_canto():
    """Um velho de pijama listrado, descalço, com a testa encostada na quina. v1: o mesmo corpo, de frente para a parede, e o rosto virado inteiro para trás."""
    g = vazio(nome="no_canto"); H0 = Corpo(dict(age=80, male=1.0, muscle=0.15, weight=0.2, height=0.5), 1.72); junta_pes(H0, 0.15); bracos_baixos(H0, 0.06, 0.02, 0.99); H0.gira("spine02", (0, 1, 0), 7); H0.assenta(); pj = _pano_listrado(); par = None
    for i in range(2):
        H = copy.deepcopy(H0); v = vazio(nome=f"v{i}", pai=g)
        if i == 0: H.gira("neck01", (0, 1, 0), 16)
        else: [H.gira(o, (0, 0, 1), 174 * k) for o, k in (("neck01", 0.2), ("neck02", 0.25), ("neck03", 0.2), ("head", 0.35))]; H.gira("head", (0, 1, 0), -10); _grito(H, 14, 1.15)
        pl = pele_mat("pele_defunto", (0.60, 0.57, 0.54), 0.55, 0.45); corpo_malha(H, pl, v, sem=_sob_pano(H)); olhos(H, v, 9.0); cabelo_curto(H, (0.40, 0.39, 0.37), v, 0.010, 0.55)
        if par is None: par = _larga(H0, v, pj, pj, listra=0.034)                          # o corpo é o mesmo nas duas: o pano cai uma vez só
        else:
            for o in par: k = o.copy(); bpy.context.scene.collection.objects.link(k); k.parent = v
        if i: esconde(v)
    return g


def _listrado():
    """Pano de pijama: listras escuras na vertical."""
    if "pijama" in base_mats(): return base_mats()["pijama"]
    m, nt, N, L, b = novo_mat("pijama"); v = coord(nt, "Object"); s = N.new("ShaderNodeSeparateXYZ"); L.new(v, s.inputs[0]); a = N.new("ShaderNodeMath"); a.operation = "ARCTAN2"; L.new(s.outputs[0], a.inputs[0]); L.new(s.outputs[1], a.inputs[1]); k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 26.0; L.new(a.outputs[0], k.inputs[0]); w = N.new("ShaderNodeMath"); w.operation = "SINE"; L.new(k.outputs[0], w.inputs[0])
    c = rampa(nt, w.outputs[0], 0.35, 0.55, (0.52, 0.50, 0.46), (0.13, 0.13, 0.14)); c = mistura(nt, c, rampa(nt, ruido(nt, v, 5, 6, 0.6), 0.34, 0.62, (0.62, 0.58, 0.52), (1, 1, 1)), 0.6); L.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.92; b.inputs["Specular IOR Level"].default_value = 0.1; base_mats()["pijama"] = m; return m


def meninas():
    """Duas meninas de vestido claro, de costas, de mãos dadas e com o cabelo até a cintura."""
    g = vazio(nome="meninas"); v = vazio(nome="v0", pai=g)
    for k, s0 in enumerate((1, -1)):
        H = Corpo(dict(age=9, male=0.0, muscle=0.4, weight=0.4, height=0.5), 1.30 - 0.03 * k); junta_pes(H, 0.12); bracos_baixos(H, 0.10, 0.02, 0.97); l = "L" if s0 > 0 else "R"; o = "R" if s0 > 0 else "L"; S = H.joint("upperarm01." + o); H.braco(o, S + np.array([0.02, -s0 * 0.13, -0.93 * _braco_len(H, o)]), (-1.0, 0.25, 0)); H.assenta(); _leva(H, 0, s0 * 0.27); H.gira("head", (1, 0, 0), -s0 * 8)
        pl = pele_mat("pele_defunto", (0.60, 0.57, 0.54), 0.55, 0.45); c = corpo_malha(H, pl, v); cam = _camisola(H, 0.42, 0.34, 1.25, 26, c, massa=0.2); veste(cam, camisola_mat("vestido_m", (0.74, 0.72, 0.67), 0.35), 0.004, 1, v); roupa(H, "meia", ("foot", "lleg"), pano("meia_m", (0.62, 0.60, 0.56), 0.3, 110, 0.2), 0.006, 0.003, 0.08, v, lambda i, H=H: H.V0[i][2] < 0.26); roupa(H, "sapatinho", ("foot",), liso("sapato", (0.012, 0.011, 0.01), 0.3, brilho=0.6), 0.010, 0, 0.1, v, lambda i, H=H: H.V0[i][2] < 0.055)
        omb = [tuple(H.junta("upperarm01." + q)) for q in LADOS]; cabelo(H, cabelo_mat("escuro", (0.030, 0.026, 0.023)), 1300, (0.42, 0.52), 0.0036, 24, False, 5 + k, v, [(omb[0], 0.055), (omb[1], 0.055)], queda=0.95, volume_=0.008)
    return g


def jantar():
    """Sentados à mesa, com o saco na cabeça e as duas mãos espalmadas no tampo (0,79 m). Assento a 0,45 m; origem no quadril. v0 homem, v1 mulher, v2 alto, v3 de cabeça tombada."""
    g = vazio(nome="jantar"); sc = pano("saco_c", (0.50, 0.46, 0.38), 0.6, 60, 0.5)
    esp = ((HOMEM, 1.72), (dict(age=50, male=0.0, muscle=0.3, weight=0.45, height=0.5), 1.62), (dict(age=35, male=1.0, muscle=0.2, weight=0.05, height=0.9), 1.88), (dict(age=70, male=0.0, muscle=0.2, weight=0.3, height=0.4), 1.60))
    for i, (sp, alt) in enumerate(esp):
        H = Corpo(sp, alt); senta(H, 84, 80, 5); H.gira("spine05", (0, 1, 0), 5); assento(H, 0.45); r = H.joint("root")
        for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([r[0] + 0.40, r[1] + s * 0.17, 0.815]), (-0.5, s * 0.9, -0.5)); w = "wrist." + l; H.rotate(w, MH._between(H.joint("finger3-1." + l) - H.joint(w), (1.0, -s * 0.12, -0.05))); n = H._palm(l); H.rotate(w, MH._rot((1, 0, 0), math.atan2(-n[1], -n[2]) if abs(n[2]) + abs(n[1]) > 1e-6 else 0)); H.dedos(l, 0.06)
        H.gira("neck01", (0, 1, 0), (4, 12, 2, 10)[i]); H.gira("head", (1, 0, 0), (5, -8, 0, 26)[i]); v = vazio(nome=f"v{i}", pai=g); pl = pele_mat("pele_defunto", (0.60, 0.57, 0.54), 0.55, 0.45); c = corpo_malha(H, pl)
        if i in (1, 3): ve = _vestido_sentado(H, c, 0.30, 20, mangas=0.55); c.modifiers.remove(c.modifiers["col"]); veste(ve, pano("vestido_e", (0.20, 0.19, 0.18), 0.4, 80, 0.3), 0.003, 1, v); corpo_malha(H, pl, v, sem=_sob_pano(H, 0.16, 0.55)); tenis(H, v, liso("sapato", (0.012, 0.011, 0.01), 0.3, brilho=0.6), liso("sola_p", (0.010, 0.009, 0.008), 0.6))
        else: _homem_vestido(H, v, pano("camisa_e0" if i == 0 else "camisa_e2", (0.46, 0.44, 0.40) if i == 0 else (0.08, 0.08, 0.085), 0.4, 110, 0.3), pano("calca_v", (0.05, 0.052, 0.06), 0.3, 90, 0.2), liso("sapato", (0.012, 0.011, 0.01), 0.3, brilho=0.6), None, pl)
        _saco(H, v, c, sc); bpy.data.objects.remove(c, do_unlink=True)
        if i: esconde(v)
    return g


def ladrao_sofa():
    """Largado no sofá, morto: a cabeça para trás no encosto, a boca aberta, um braço caído para fora do assento. Assento a 0,42 m; origem no quadril."""
    g = vazio(nome="ladrao_sofa"); H = _ladrao(1); senta(H, 80, 72, 12); H.gira("spine05", (0, 1, 0), -16); H.gira("spine02", (0, 1, 0), -4); assento(H, 0.42); r = H.joint("root")
    H.braco("L", np.array([r[0] + 0.22, r[1] + 0.20, 0.60]), (-0.5, 0.9, -0.4)); S = H.joint("upperarm01.R"); H.braco("R", S + np.array([0.12, -0.24, -0.90 * _braco_len(H, "R")]), (-0.6, -0.8, 0)); [H.dedos(l, 0.45) for l in LADOS]
    H.gira("neck01", (0, 1, 0), -20); H.gira("head", (0, 1, 0), -16); H.gira("head", (1, 0, 0), -14); H.gira("jaw", (0, 1, 0), 26); v = vazio(nome="v0", pai=g); _veste_ladrao(H, v, 1, True, _pele_morta()); return g


FIG3 = {n: globals()[n] for n in ("ladrao_carrega", "ladrao_revira", "ladrao_morto", "ladrao_sentado", "ladrao_dobrado", "ladrao_teto", "ladrao_pernas", "onze", "padeiro", "sem_rosto", "grita", "comprida", "comprida_olha", "pendente", "pelo_joelho", "debaixo", "ponte", "encapuzado", "no_canto", "meninas", "jantar", "ladrao_sofa", "ela_olha")}
