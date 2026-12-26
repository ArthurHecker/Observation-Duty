"""Quem aparece na Cozinha (rodada 7). Cada função é uma figura (build/figuras/<nome>.blend): a pose e o que é só dela; corpo, pele e roupa vêm de carne.py, trajes.py e dos outros gente*.py.
No esqueleto a frente é +X e a esquerda +Y; na cena a frente é −Y e os pés ficam em z = 0."""
from gente import *
from gente import _malha_grupo, _camisola
from gente2 import roupa, _cats, _alisa_beira
from gente3 import _leva, _olhos_ocos
from gente4 import sapatos
from gente5a import _rosto, _bv, _eixo
from gente5b import _mao, _segura, _ombro_em, _abre_dedos, _no_chao, _punho, _tomba_topo
from gente7_guarita import _na_cabeca, _barba, _corpo_vestido, _cesta, cara
import carne
import trajes as T_

FIGURAS = "padeiro_mesa lavador_pia gemea_terra braco_forno levanta_mesa dobrado_pia massa_rosto"
LR = (("L", 1), ("R", -1)); BRACO = ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02"); PERNA = ("upperleg01", "upperleg02", "lowerleg01", "lowerleg02")
sm = lambda t: (lambda q: q * q * (3 - 2 * q))(max(0.0, min(1.0, t)))
no_corpo = lambda p: R_BASE.T @ np.array(tuple(p), float)                               # da cena para o esqueleto
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)


def _boca(H, abre, estica=1.15):
    """A boca aberta com a cabeça em qualquer posição."""
    lat = H.M["head"][:3, :3] @ np.array([0, 1.0, 0]); H.alongar("jaw", estica); H.gira("jaw", tuple(lat / np.linalg.norm(lat)), abre)


def _peitilho(H, v, blusa, mat, z0, z1, m0=0.150, m1=0.100, folga=0.013):
    """O peito do avental por cima da roupa, de z0 (embaixo) a z1, com as duas alças até o ombro. O raio sai de dentro do peito para a frente: de fora ele batia no braço."""
    b = _bv(blusa); q = H.junta("spine02"); nk = H.junta("neck01"); NX, NZ = 19, 22; Z = np.linspace(z0, z1, NZ); X, Y = np.zeros((NZ, NX)), np.zeros((NZ, NX))

    def frente(x, z, falta): h = b.ray_cast(Vector((q.x + x, q.y, z)), Vector((0, -1, 0)), 0.40)[0]; return h.y if h else falta
    for i, z in enumerate(Z):
        w = m0 + (m1 - m0) * sm(i / (NZ - 1)); y0 = q.y - 0.11
        for j in range(NX): X[i, j] = w * (2 * j / (NX - 1) - 1); Y[i, j] = y0 = frente(X[i, j], z, y0)
    for _ in range(8): A = np.pad(Y, 1, "edge"); Y = np.minimum(Y, (A[:-2, 1:-1] + A[2:, 1:-1] + A[1:-1, :-2] + A[1:-1, 2:]) / 4)
    veste(malha("avental", [(q.x + X[i, j], Y[i, j] - folga, Z[i]) for i in range(NZ) for j in range(NX)], [(i * NX + j, i * NX + j + 1, (i + 1) * NX + j + 1, (i + 1) * NX + j) for i in range(NZ - 1) for j in range(NX - 1)], mat, True, v), mat, 0.004, 1, v)
    for s in (-1, 1):
        y = float(Y[-1, NX - 2 if s > 0 else 1]); p = []
        for k in range(11): t = k / 10; x = s * (m1 - 0.018 + (0.074 - m1 + 0.018) * t); z = z1 - 0.015 + (nk.z + 0.020 - z1 + 0.015) * t; y = min(y + 0.016, frente(x, z, y + 0.012)); p.append((q.x + x, y - folga, z))
        grade("avental_a", 2, 10, lambda u, w: (lambda a: (a[0] + (u - 0.5) * 0.032, a[1], a[2]))(p[min(10, round(w * 10))]), mat, v, 0.003)


# ── o padeiro da madrugada ─────────────────────────────────────────
def padeiro_mesa():
    """Tião, o padeiro, sentado à mesa, de touca e avental, as duas mãos na cesta de pão que trouxe; só a cabeça virou, para quem filma. Assento a 0,45 m, tampo a 0,778 m; origem no quadril."""
    g = vazio(nome="padeiro_mesa"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=57, male=1.0, muscle=0.45, weight=0.62, height=0.45), 1.70); senta(H, 84, 80, 6); H.gira("spine05", (0, 1, 0), 4); H.gira("spine02", (0, 1, 0), 3); assento(H, 0.45); b = np.array([0.500, 0.0, 0.8545]); cam = (0.70, 0.56, 0.36)
    for l, s in LR: H.braco(l, b + np.array([-0.085, s * 0.225, 0.035]), (-0.6, 0.9, -0.5)); _mao(H, l, (0.93, -s * 0.10, -0.30), (0.0, -s * 1.0, 0.05), 0.22)
    mira(H, cam, -6); cara(H, MouthPullDown=0.5, InnerBrowUp=0.5, UpperLidOpen=0.5); _, ro = _corpo_vestido(H, v, "male_casualsuit01", (0.46, 0.45, 0.43), (0.10, 0.10, 0.11), ("pele_defunto", (0.60, 0.57, 0.54), 0.55, 0.45), jeito="morta", para=cam, suja=0.25); sapatos(H, v); _peitilho(H, v, ro[0], pano("avental_p7", (0.64, 0.63, 0.59), 0.3, 90, 0.30), 0.800, H.junta("neck01").z - 0.115, 0.155, 0.110)
    gr = cabelo_mat("cab_tiao", (0.42, 0.41, 0.39), 0.4); carne.curto(H, gr, v, comp=(0.010, 0.020)); carne.bigode(H, gr, v, n=1800); _barba(H, cabelo_mat("barba_tiao", (0.50, 0.49, 0.47), 0.35), v)
    P_ = [(1.0, 0.006, -0.004), (1.0, 0.008, 0.014), (1.0, 0.007, 0.030), (1.0, 0.018, 0.035), (1.0, 0.033, 0.046), (1.0, 0.040, 0.064), (1.0, 0.035, 0.082), (0.96, 0.022, 0.096), (0.84, 0.012, 0.105), (0.62, 0.0, 0.110), (0.36, 0.0, 0.111), (0.02, 0.0, 0.110)]; onda = lambda a, i: ((0.0060 * math.sin(19 * a) + 0.004 * math.sin(7 * a + 1.0)) * math.sin(math.pi * min(1.0, max(0.0, (i - 0.2) / 0.7))), 0.007 * math.sin(3 * a + 2) * max(0.0, i - 0.35))
    _na_cabeca(H, P_, "touca", pano("touca_p", (0.62, 0.60, 0.55), 0.35, 120, 0.25), v, 0.044, 9.0, 120, onda, 0.003); _cesta(R_BASE @ b, v); return g


# ── o Lavador da louça ─────────────────────────────────────────────
RASO = ((0.075, 0), (0.080, 0.003), (0.092, 0.006), (0.120, 0.016), (0.137, 0.021), (0.138, 0.0232), (0.135, 0.0238), (0.117, 0.0192), (0.088, 0.0090), (0.002, 0.0080))


def lavador_pia():
    """Um Lavador em pé na frente da pia, feito para se ver de costas e do alto: a capa até o chão, o capuz inclinado para a cuba, a mão direita na água e a esquerda, para o lado, com um prato limpo virado para trás. Origem entre os pés; a beira da bancada fica a 0,315 m à frente e a 0,90 m de altura."""
    g = vazio(nome="lavador_pia"); H = Corpo(dict(age=45, male=1.0, muscle=0.45, weight=0.5, height=0.6), 1.80); junta_pes(H, 0.20); [H.gira(o, (0, 1, 0), a) for o, a in (("spine05", 8), ("spine03", 6), ("spine02", 8), ("neck01", 18), ("head", 8))]; H.assenta(); ce = camisola_mat("lona_lavador", (0.225, 0.225, 0.215), 0.85); pm = (-0.72, -0.15, 0.68); dd = (0.45, 0.30, 0.55)
    H.braco("R", np.array([0.50, -0.09, 1.03]), (-0.4, 0.9, -0.5)); _mao(H, "R", (0.72, 0.15, -0.68), (0.1, 0.5, -0.9), 0.5); H.braco("L", np.array([0.38, 0.35, 1.17]), (-0.4, 0.9, -0.7)); _mao(H, "L", dd, pm, 0.12); c = corpo_malha(H, pele_mat()); movel = caixa(1.8, 0.6, 0.93, 0, -0.325 - 0.3, 0, liso("tmp_v", 0.5), 0)
    cam = _camisola(H, 0.035, 0.5, 1.20, 22, c, fixos=[movel], massa=0.3, pregas=0.03); bpy.data.objects.remove(movel, do_unlink=True); hd = H.junta("head"); om = (H.junta("upperarm01.L") + H.junta("upperarm01.R")) / 2; q = hd + Vector((0, 0.0, 0.10))
    cz = volume([funil((0, 0), [(om.z - 0.30, 0.345, 0.245, om.x, om.y - 0.01), (om.z - 0.16, 0.330, 0.222, om.x, om.y - 0.005), (om.z - 0.03, 0.288, 0.188, om.x, om.y), (om.z + 0.045, 0.190, 0.150, om.x, (om.y + q.y) / 2), (q.z - 0.115, 0.126, 0.140, q.x, q.y + 0.01), (q.z + 0.01, 0.136, 0.158, q.x, q.y + 0.014), (q.z + 0.10, 0.116, 0.150, q.x, q.y + 0.034), (q.z + 0.160, 0.045, 0.085, q.x, q.y + 0.070)], 64, sobe=4, pregas=0.012)], 0.0125, "capuz", 4)
    recorta(cz, lambda p, n: (p.y < q.y - 0.045 and ((p.x - q.x) / 0.098) ** 2 + ((p.z - (q.z - 0.010)) / 0.145) ** 2 < 1) or (n.z < -0.6 and p.z < om.z - 0.24)); _alisa_beira(cz, 24); pv = Vector((q.x, q.y + 0.045, q.z - 0.13)); _tomba_topo(cz, pv, 18, 0, om.z + 0.02, q.z - 0.06); veste(cam, ce, 0.004, 1, g); veste(cz, ce, 0.007, 1, g)
    cab = vazio(*pv, 0, "cab_lav", g); cab.rotation_euler = (rad(18), 0, 0); d = q - pv; bola(0.1, d.x, d.y + 0.034, d.z + 0.058, ce, 1.0, 1.32, 0.95, cab).name = "manto_alto"; yo, yc = (abs(float(H.J[H.bones[b]["head"]][1])) for b in ("upperarm01.L", "lowerarm01.L")); roupa(H, "mangas", ("uarm", "larm"), ce, 0.030, 0.020, 0.08, g, lambda i: abs(H.V0[i][1]) > yo + 0.45 * (yc - yo), 0)
    lu = liso("luva_l", (0.045, 0.045, 0.045), 0.5, brilho=0.5); roupa(H, "luva", ("hand",), lu, 0.006, 0, 0.1, g, None, 1); roupa(H, "bota", ("foot",), lu, 0.012, 0, 0.1, g, None, 0); n = Vector(R_BASE @ unit(pm)); t = Vector(R_BASE @ unit(dd)); p = _punho(H, "L")[0] + n * 0.004 + t * 0.035
    torno(list(RASO), 0, 0, 0, liso("louca_p", (0.66, 0.65, 0.61), 0.30, brilho=0.5), 44, _eixo(g, p, n, (1, 0, 0), "prato_m"), "prato_m"); bpy.data.objects.remove(c, do_unlink=True); return g


# ── as três iguais ─────────────────────────────────────────────────
def gemea_terra():
    """Uma mulher de vestido escuro, avental claro e coque, sentada à mesa: a mão esquerda no tampo, a direita leva à boca uma colher de terra; terra nos lábios e no queixo. A cabeça virada para a câmera conforme o lugar: v0 a cadeira da esquerda (rz = 90), v1 e v2 as duas do fundo. Assento a 0,45 m; origem no quadril."""
    g = vazio(nome="gemea_terra"); peca = "female_elegantsuit01"; pl = pele_mat("pele_defunto", (0.60, 0.57, 0.54), 0.55, 0.45); te = textura("terra_c", "worn_plaster_wall", 0.25, (0.055, 0.042, 0.031), rel=1.8, rugos=1.0, mundo=False); pr = liso("prata_c", (0.42, 0.42, 0.42), 0.30, 0.5, brilho=0.7); av = pano("avental_g", (0.60, 0.585, 0.54), 0.35, 90, 0.35)
    for i, d in enumerate(((0.80, -0.43, 0.34), (0.66, 0.66, 0.34), (0.74, 0.55, 0.36))):
        v = vazio(nome=f"v{i}", pai=g); H = Corpo(dict(age=47, male=0.0, muscle=0.2, weight=0.35, height=0.5), 1.62); senta(H, 84, 80, 4); H.gira("spine05", (0, 1, 0), 5); H.gira("spine02", (0, 1, 0), 5); assento(H, 0.45); mira(H, d, 5); cara(H, JawDrop=0.55, UpperLidOpen=0.9)
        fr, la, ci = (Vector(q).normalized() for q in carne.eixos(H)); F = _rosto(H); pele = lambda y, z, sai=0.0: Vector(R_BASE @ F["pele"](y, z, 0.012, sai)); B = pele(0.0, -0.070) + fr * 0.030 - ci * 0.006; h = (fr * 0.50 - la * 0.62 - ci * 0.60).normalized(); a = no_corpo(-h); t0 = no_corpo(ci * 0.80 + la * 0.45 + fr * 0.10); t0 = unit(t0 - a * (t0 @ a))
        _segura(H, "R", B + h * 0.140, t0, np.cross(a, t0), 0.95, (-0.2, 0.9, -0.8)); H.braco("L", np.array([0.40, 0.22, 0.818]), (-0.5, 0.9, -0.4)); _mao(H, "L", (1.0, -0.25, -0.06), (0, 0, -1), 0.12)
        corpo_malha(H, pl, v, sem=T_.por_baixo(peca)); _olhos_ocos(H, v); tr = T_.traje(H, peca, v, cima=(0.105, 0.098, 0.092), baixo=(0.05, 0.05, 0.052), suja=0.3, solta=0.003); _peitilho(H, v, tr[0], av, 0.765, H.junta("neck01").z - 0.100, 0.140, 0.095, 0.015); sapatos(H, v); carne.preso(H, cabelo_mat("cabelo_gemea", (0.060, 0.054, 0.048), 0.4), v, n=9000, raio=0.046, alto=0.22, solto=160, cheio=1.6)
        e = _eixo(v, B, ci, h, "colher"); bola(1.0, 0, 0, 0, pr, 0.030, 0.021, 0.010, e, "concha", 18); tubo([(0.024, 0, 0.003), (0.070, 0, 0.010), (0.135, 0, 0.007), (0.190, 0, 0.0)], 0.0042, pr, e); bola(1.0, -0.002, 0, 0.007, te, 0.025, 0.018, 0.014, e, "terra", 14); rnd = random.Random(5)
        for k in range(8): bola(rnd.uniform(0.004, 0.007), rnd.uniform(-0.018, 0.016), rnd.uniform(-0.012, 0.012), 0.017, te, pai=e, seg=8, nome="terra")
        for k in range(34): y, z = rnd.gauss(0, 0.013), -0.074 + rnd.uniform(-0.034, 0.012); o = pele(y, z, 0.0004); bola(rnd.uniform(0.0022, 0.0052), o.x, o.y, o.z, te, pai=v, seg=7, nome="terra")
        if i: esconde(v)
    return g


# ── o forno ────────────────────────────────────────────────────────
def braco_forno():
    """Um braço comprido demais, coberto de cinza, que sai pela boca do forno e vai até a fruteira da mesa. Origem no meio da boca (z = 0,51 m do chão), eixos do cômodo; na cena ele entra com escala 1,35. v0 os dedos na beira · v1 o antebraço esticado para fora · v2 o cotovelo embaixo, a mão erguida · v3 aberta em cima da fruteira · v4 fechada nela."""
    g = vazio(nome="braco_forno"); c = _cats(); pl = textura("cinza_b", "worn_plaster_wall", 0.30, (0.62, 0.59, 0.55), rel=3.0, sujeira=0.50, suj_esc=13.0, rugos=0.95, mundo=False, contraste=1.3); baixo = (0.0, 0.0, -1.0)
    for i, (S, W, polo, dedos, palma, k, leque) in enumerate((((-1.15, 0.03, 0.00), (-0.045, 0.0, -0.030), (0.0, 0.0, 1.0), (0.95, -0.03, -0.25), baixo, 0.50, 4), ((-0.825, 0.00, 0.02), (0.30, 0.02, 0.03), baixo, (0.90, 0.15, -0.42), (-0.4, 0.0, -0.9), 0.22, 7), ((-0.42, -0.04, 0.03), (0.50, 0.08, 0.36), baixo, (0.45, 0.10, 0.88), (0.85, 0.0, -0.5), 0.15, 10), ((-0.24, -0.05, -0.04), (0.640, 0.170, 0.440), baixo, (0.93, 0.02, -0.28), (-0.28, 0.0, -0.95), 0.05, 12), ((-0.24, -0.05, -0.04), (0.663, 0.178, 0.378), baixo, (0.95, 0.0, -0.30), (-0.30, 0.0, -0.95), 0.45, 8))):
        H = Corpo(dict(age=66, male=0.8, muscle=0.05, weight=0.0, height=0.7), 1.86); [H.alongar(o + ".L", 2.15) for o in BRACO]; H.dedos_longos(1.42); _ombro_em(H, "L", S); H.braco("L", np.array(W), polo); _mao(H, "L", dedos, palma, k); _abre_dedos(H, "L", leque); v = vazio(nome=f"v{i}", pai=g)
        o = _malha_grupo(H, ["body"], "braco_q", pl, lambda j: c.get(j) in ("uarm", "larm", "hand") and H.V0[j][1] > 0, pai=v); o.modifiers.new("sub", "SUBSURF").render_levels = 2; o.modifiers["sub"].levels = 2; t = bpy.data.textures.new("crosta", "CLOUDS"); t.noise_scale = 0.018; t.noise_depth = 2; m = o.modifiers.new("cr", "DISPLACE"); m.texture = t; m.texture_coords = "LOCAL"; m.strength = 0.009; m.mid_level = 0.55
        e, w, d = H.joint("lowerarm01.L"), H.joint("wrist.L"), H.joint("finger3-3.L", "tail"); q = np.array(S) + (e - np.array(S)) * (-S[0] / max(1e-3, e[0] - S[0])) if e[0] > 0 else e + (w - e) * (-e[0] / max(1e-3, w[0] - e[0])); print("FIGURA braco_forno v%d cotovelo %s punho %s ponta %s | passa na boca em y %.3f z %.3f" % (i, np.round(e, 2), np.round(w, 2), np.round(d, 2), q[1], q[2]))
        if i: esconde(v)
    return g


# ── quem está embaixo da mesa ──────────────────────────────────────
def levanta_mesa(n=8):
    """Um homem de camisa branca que se levanta com a mesa nas costas: v0 agachado, as mãos no chão, até v7 quase em pé, dobrado, as mãos nos joelhos; a cabeça sai para a frente, olha para a câmera e a boca abre. Origem entre os pés; a frente (−Y) é para onde sai a cabeça.
    v["mesa"] = (altura, graus): o plano de baixo do tampo passa por (0, 0, altura) e sobe para a frente nesse ângulo, encostado nas costas dele."""
    g = vazio(nome="levanta_mesa"); peca = "male_casualsuit01"; pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6); c = _cats(); pe = [k for k in c if c[k] == "foot"]; tr = [k for k in c if c[k] in ("torso", "hips")]; cb = [k for k in c if c[k] == "head"]
    for i in range(n):
        u = i / (n - 1); s = sm(u); v = vazio(nome=f"v{i}", pai=g); H = Corpo(dict(age=61, male=1.0, muscle=0.25, weight=0.15, height=0.6), 1.80); [H.alongar(f"{o}.{l}", 1.10) for l in LADOS for o in PERNA]; [H.alongar(f"{o}.{l}", 1.15) for l in LADOS for o in BRACO]; [H.alongar(o, 1.35) for o in ("neck01", "neck02")]
        cx, cn, ba = 100 - 68 * s, 38 - 34 * s, 42 + 24 * s; senta(H, cx + ba, cx + cn, 10 - 5 * s); H.gira("root", (0, 1, 0), ba); [H.gira("foot." + l, (0, 1, 0), -ba) for l in LADOS]; [H.gira(o, (0, 1, 0), a) for o, a in (("spine05", 10 - 5 * s), ("spine03", 9 - 5 * s), ("spine02", 9 - 6 * s), ("neck01", -24), ("neck02", -16))]; H.assenta(); _leva(H, -float(H.skin()[pe][:, 0].mean()), 0, 0); j = sm((s - 0.12) / 0.50)
        for l, q in LR:
            K, A = H.joint("lowerleg01." + l), H.joint("upperleg01." + l); d = K - A; d[1] = 0; d = unit(d); nt = np.array([-d[2], 0.0, d[0]]); joelho = K - d * 0.085 + nt * 0.095; piso = np.array([float(H.joint("upperarm01." + l)[0]) + 0.07, q * 0.30, 0.105]); H.braco(l, piso * (1 - j) + joelho * j, (-0.2, 1.0, 0.15)); _mao(H, l, unit(np.array([0.85, q * 0.25, -0.45]) * (1 - j) + (d + np.array([0, -q * 0.30, 0])) * j), unit(np.array([-0.3, 0, -0.95]) * (1 - j) - nt * j), 0.25 + 0.20 * j)
        mira(H, (0.72, 0.50, 0.24 + 0.12 * s), 4 + 12 * s); b = sm((u - 0.35) / 0.60); _boca(H, 34 * b, 1 + 0.45 * b) if b > 0.02 else None; arregala(H, 1.2); ang = 3 + 8 * s; V = H.skin(); z0 = float((V[tr][:, 2] - math.tan(rad(ang)) * V[tr][:, 0]).max()) + 0.022; v["mesa"] = [z0, ang]; h = V[cb]; nk = H.joint("neck01"); print("FIGURA levanta_mesa v%d tampo %.3f a %.0f graus, cabeça x %.2f a %.2f z %.2f a %.2f, pescoço %s" % (i, z0, ang, h[:, 0].min(), h[:, 0].max(), h[:, 2].min(), h[:, 2].max(), np.round(nk, 2)))
        corpo_malha(H, pl, v, sem=T_.por_baixo(peca)); _olhos_ocos(H, v); T_.traje(H, peca, v, cima=(0.50, 0.485, 0.45), baixo=(0.060, 0.058, 0.056), suja=0.4); sapatos(H, v); carne.curto(H, cabelo_mat("cab_mesa7", (0.050, 0.045, 0.040), 0.4), v, n=5000, careca=0.35)
        if i: esconde(v)
    return g


# ── quem está dentro da pia ────────────────────────────────────────
O_PIA = (3.93, 3.24, 0.085)                                                            # onde a figura se põe na cozinha, com rz = 0: a boca do armário, no piso dele
PORTA_PIA = (4.29, 3.222, 0.60)                                                        # a dobradiça e a largura da porta do armário


def _encara(H, d):
    """Vira a cabeça para a direção d (no corpo) pelo caminho mais curto. Para quem está deitado: mira() supõe o corpo em pé."""
    f, d = unit(H.M["head"][:3, :3] @ np.array([1.0, 0, 0])), unit(d); e = np.cross(f, d); a = math.degrees(math.atan2(np.linalg.norm(e), f @ d))
    for o, k in (("neck01", 0.25), ("neck02", 0.30), ("head", 0.45)): H.gira(o, tuple(unit(e)), a * k)


def dobrado_pia():
    """Alguém deitado de lado dentro do armário da pia: a cabeça para a direita, o rosto virado para a câmera, a boca aberta. Da cintura para baixo ele não existe (fica no escuro, atrás das gavetas). v0 o braço recolhido; v1 a v4 ele sai por baixo do rosto e segura a beira da porta aberta a 78, 72, 66 e 62 graus. Origem em O_PIA; a frente (−Y) é para fora do armário."""
    g = vazio(nome="dobrado_pia"); peca = "male_casualsuit01"; pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6); c = _cats(); sem = set(T_.por_baixo(peca)) | {i for i in c if c[i] not in ("head", "neck", "torso", "uarm", "larm", "hand")}; cb = [i for i in c if c[i] == "head"]; tr = [i for i in c if c[i] in ("torso", "neck")]
    for i, ang in enumerate((None, 78, 72, 66, 62)):
        v = vazio(nome=f"v{i}", pai=g); H = Corpo(dict(age=60, male=0.8, muscle=0.05, weight=0.0, height=0.4), 1.62); H.dedos_longos(1.25); H.gira("root", (1, 0, 0), -90); H.gira("root", (0, 1, 0), -24); H.gira("root", (0, 0, 1), -12); _encara(H, (0.777, 0.116, 0.619)); _boca(H, 13, 1.15); arregala(H, 1.4)
        V = H.skin()[cb]; _leva(H, *(np.array([-0.09, 0.0, 0.30]) - (V.min(0) + V.max(0)) / 2)); H.braco("R", np.array([-0.28, -0.54, 0.33]), (-0.6, 0.6, 0.5)); _mao(H, "R", (0.6, -0.5, -0.5), (-0.3, 0.3, -0.9), 0.4)
        if ang is None: H.braco("L", np.array([-0.25, 0.02, 0.06]), (-0.6, 0.2, -0.3)); _mao(H, "L", (0.1, 0.95, -0.1), (0.0, 0.0, -1.0), 0.35)
        else:
            a = rad(ang); dd, pm = np.array([math.cos(a), math.sin(a), 0.0]), np.array([-math.sin(a), math.cos(a), 0.0]); q = np.array([O_PIA[1] - PORTA_PIA[1] + PORTA_PIA[2] * math.sin(a), PORTA_PIA[0] - PORTA_PIA[2] * math.cos(a) - O_PIA[0], 0.36 - O_PIA[2]]) + pm * 0.012; S, E, W = H.joint("upperarm01.L"), H.joint("lowerarm01.L"), H.joint("wrist.L"); f = (np.linalg.norm(q - dd * 0.085 - pm * 0.028 - S) + 0.05) / (np.linalg.norm(E - S) + np.linalg.norm(W - E))
            [H.alongar(o + ".L", f) for o in BRACO]; _segura(H, "L", R_BASE @ q, tuple(dd), tuple(pm), 0.62, (0.2, 0.3, -1.0))
        V = H.skin(); h, t = V[cb], V[tr]; z = H.M["head"][:3, :3]; print("FIGURA dobrado_pia v%d tronco x %.2f a %.2f y %.2f a %.2f z %.2f a %.2f, cabeça x %.2f a %.2f y %.2f a %.2f z %.2f a %.2f, rosto para %s, alto da cabeça para %s, ombro %s cotovelo %s punho %s" % (i, *[w for q_ in (t, h) for k in range(3) for w in (q_[:, k].min(), q_[:, k].max())], np.round(z @ np.array([1.0, 0, 0]), 2), np.round(z @ np.array([0, 0, 1.0]), 2), *[np.round(H.joint(o), 2) for o in ("upperarm01.L", "lowerarm01.L", "wrist.L")]))
        corpo_malha(H, pl, v, sem=sem); _olhos_ocos(H, v); T_.traje(H, peca, v, cima=(0.50, 0.485, 0.45), suja=0.45, pecas=("cima",)); carne.curto(H, cabelo_mat("cab_pia", (0.050, 0.045, 0.040), 0.4), v, n=5000, careca=0.45)
        if i: esconde(v)
    return g


# ── a massa ────────────────────────────────────────────────────────
def _borra(a, s):
    k = int(3 * s + 1); g = np.exp(-0.5 * (np.arange(-k, k + 1) / s) ** 2); g /= g.sum()
    for e in (0, 1): a = np.apply_along_axis(lambda r: np.convolve(np.pad(r, k, "edge"), g, "valid"), e, a)
    return a


def massa_rosto(n=8):
    """A massa do pão: v0 uma bola lisa; cresce até v7, larga e alta, com um rosto que sai de dentro dela e abre a boca. O relevo é o de uma cabeça de verdade, amolecido. Origem no meio da base (z = 0 na tábua); o rosto olha para −Y e para o alto."""
    g = vazio(nome="massa_rosto"); mt = pano("massa_pao", (0.44, 0.405, 0.335), 0.10, 34, 0.10); fu = liso("massa_funda", (0.075, 0.064, 0.050), 0.9, brilho=0.1); el = rad(46); N_, E2 = np.array([0, -math.cos(el), math.sin(el)]), np.array([0, math.sin(el), math.cos(el)]); ps = 0.0022; ga, gb = np.arange(-0.118, 0.1181, ps), np.arange(-0.180, 0.1381, ps); NU, NV = 240, 140
    for i in range(n):
        u = i / (n - 1); s = sm(u); H = Corpo(dict(age=58, male=0.8, muscle=0.2, weight=0.35, height=0.5), 1.72); b = 27 * sm((u - 0.42) / 0.58); _boca(H, b, 1 + b / 60) if b > 0.5 else None; arregala(H, 1.0 + 0.8 * u); c = corpo_malha(H, pele_mat()); o = R_BASE @ _rosto(H)["meio"]; bv = _bv(c); bpy.data.objects.remove(c, do_unlink=True); R = np.zeros((len(gb), len(ga)))
        for j, zb in enumerate(gb):
            for k, xa in enumerate(ga): h = bv.ray_cast(Vector((o[0] + xa, -1.5, o[2] + zb)), Vector((0, 1, 0)))[0]; R[j, k] = max(0.0, o[1] + 0.060 - h.y) if h else 0.0
        X, Y = np.meshgrid(ga, gb); w = 1 - np.vectorize(sm)((np.sqrt((X / 0.114) ** 2 + ((Y + 0.020) / 0.158) ** 2) - 0.80) / 0.20); macio = _borra(R, 9); R = np.maximum(R, macio - 0.034); fundo = _borra(np.clip(macio - R, 0, 1), 1.2) * w; R = _borra(R, 1.5) * w; A, Hh, esc = 0.125 + 0.155 * s, 0.108 + 0.112 * s, 0.74 + 0.66 * s; forca = 0.84 * sm((u - 0.08) / 0.55)
        F0 = np.array([0, -A * A * math.cos(el), Hh * Hh * math.sin(el)]) / math.sqrt((A * math.cos(el)) ** 2 + (Hh * math.sin(el)) ** 2); q = np.linspace(-1, 1, NU + 1)[:-1]; fi = -math.pi / 2 + math.pi * q * (0.55 + 0.45 * q * q); al = np.linspace(0.012, 1, NV) * math.pi / 2; AL, FI = np.meshgrid(al, fi, indexing="ij"); r = A * np.sin(AL) ** 0.92 * (1 + 0.05 * (AL / (math.pi / 2)) ** 8) * (1 + 0.020 * np.sin(3 * FI + 0.7) + 0.012 * np.sin(5 * FI + 2 + i * 0.12))
        P0 = np.stack([r * np.cos(FI), r * np.sin(FI), Hh * np.cos(AL) ** 0.96], -1); n0 = P0 / np.array([A * A, A * A, Hh * Hh]); n0 /= np.linalg.norm(n0, axis=-1, keepdims=True); a, bb = P0[..., 0] / esc, ((P0 - F0) @ E2) / esc - 0.016; ia, ib = np.clip((a - ga[0]) / ps, 0, len(ga) - 1.001), np.clip((bb - gb[0]) / ps, 0, len(gb) - 1.001); a0, b0 = ia.astype(int), ib.astype(int); ta, tb = ia - a0, ib - b0
        le = lambda M_: (M_[b0, a0] * (1 - ta) + M_[b0, a0 + 1] * ta) * (1 - tb) + (M_[b0 + 1, a0] * (1 - ta) + M_[b0 + 1, a0 + 1] * ta) * tb; frente = np.vectorize(sm)((n0 @ N_ - 0.10) / 0.35); bolha = 0.0022 * np.sin(31 * P0[..., 0] + 2) * np.sin(27 * P0[..., 1] + 17 * P0[..., 2] + 1); Pt = P0 + N_ * (le(R) * esc * forca * frente)[..., None] + n0 * bolha[..., None]; Pt[..., 2] = np.maximum(Pt[..., 2], 0.0); Pt[-1, :, 2] = 0.0
        v = vazio(nome=f"v{i}", pai=g); topo_ = Pt[0].mean(0); vs = [tuple(p) for p in Pt.reshape(-1, 3)] + [tuple(topo_)]; fs = [(k * NU + j, (k + 1) * NU + j, (k + 1) * NU + (j + 1) % NU, k * NU + (j + 1) % NU) for k in range(NV - 1) for j in range(NU)] + [(NV * NU, j, (j + 1) % NU) for j in range(NU)]; m = malha("massa", vs, fs, mt, True, v); m.data.materials.append(fu); f_ = (le(fundo) * forca * frente).reshape(-1); esc_ = np.zeros(len(fs), np.int32); esc_[:(NV - 1) * NU] = (f_[:(NV - 1) * NU] > 0.0115); m.data.polygons.foreach_set("material_index", esc_); m.data.update(); print("FIGURA massa_rosto v%d larga %.2f alta %.2f escuro %d" % (i, float(np.ptp(Pt[..., 0])), float(Pt[..., 2].max()), int(esc_.sum())))
        if i: esconde(v)
    return g
