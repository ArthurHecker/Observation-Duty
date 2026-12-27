"""Rodada 8: quem mais para na porta da guarita (CAM 0). Seis são gente, cada um com a roupa e a ferramenta do trabalho; o Jair não é."""
from gente7_guarita import *
from gente7_guarita import _na_cabeca, _aneis, _barba, _penteado, _corpo_vestido, _tx
from gente7_jardim import _pa, chapeu_palha
from gente2 import _cats
from gente3 import _grito, _olhos_ocos
from gente import _camisola, _braco_len
from gente5a import _eixo, _rosto
from gente4 import sapatos
from gente5b import _mao as _mao5, _punho, _segura, _peito, _bone, _uniforme

FIGURAS = "vis_coveiro vis_medico vis_eletricista vis_padre vis_motorista vis_carteiro vis_jair"
GORRO = [(1.0, 0.010, -0.020), (1.0, 0.014, -0.012), (1.0, 0.014, 0.014), (1.0, 0.009, 0.018), (0.99, 0.009, 0.040), (0.93, 0.008, 0.070), (0.78, 0.006, 0.096), (0.52, 0.003, 0.114), (0.24, 0.0, 0.121), (0.02, 0.0, 0.122)]
BOINA = [(1.0, 0.006, -0.008), (1.0, 0.008, 0.010), (1.0, 0.022, 0.018), (1.0, 0.036, 0.030), (1.0, 0.034, 0.044), (0.94, 0.020, 0.056), (0.74, 0.006, 0.066), (0.44, 0.0, 0.071), (0.02, 0.0, 0.072)]
CAPACETE = [(1.0, 0.034, -0.010), (1.0, 0.030, -0.004), (1.0, 0.013, 0.002), (1.0, 0.016, 0.026), (0.99, 0.015, 0.052), (0.93, 0.013, 0.080), (0.78, 0.010, 0.104), (0.55, 0.006, 0.120), (0.28, 0.0, 0.128), (0.02, 0.0, 0.130)]


def _pessoa(nome, m, alt, pes=0.21, curva=(4, 6)):
    g = vazio(nome=nome); v = vazio(nome="v0", pai=g); H = Corpo(m, alt); junta_pes(H, pes); bracos_baixos(H, 0.13, 0.05, 0.97); H.gira("spine05", (0, 1, 0), curva[0]); H.gira("spine02", (0, 1, 0), curva[1]); H.assenta(); return g, v, H


def _aba(H, mat, v, tras=0.0, comp=0.055, z0=0.0):
    """Pala na frente da boina."""
    ce, ax, ra = carne._cranio(H); f, l, u = ax.T; t = rad(tras); f, u = f * math.cos(t) + u * math.sin(t), u * math.cos(t) - f * math.sin(t)
    def p(a, w): k = (a - 0.5) * 2.2; s = comp * max(0.0, 1 - abs(a * 2 - 1) ** 2.4) ** 0.5; q = ce + f * (ra[0] + 0.010 + w * s) * math.cos(k) + l * (ra[1] + 0.010 + 0.3 * w * s) * math.sin(k) + u * (z0 - 0.022 * w); return tuple(q)
    return grade("aba", 26, 7, p, mat, v, 0.005)


def _oculos(H, v, r=0.021):
    """Óculos redondos de aro de metal."""
    R = _rosto(H); ex, m = R["eixos"], np.array(R["meio"], float); la = liso("aro", (0.10, 0.10, 0.10), 0.3, 0.6, brilho=0.6); P = lambda q: tuple(R_BASE @ (m + ex @ np.array(q, float)))
    for s in (-1, 1): tubo([P((0.026, s * 0.032 + r * math.cos(k * math.pi / 12), -0.004 + r * 0.94 * math.sin(k * math.pi / 12))) for k in range(24)], 0.0013, la, v, "aro", ciclico=True, res=3); tubo([P((0.024, s * (0.032 + r), 0.0)), P((-0.012, s * 0.071, 0.002)), P((-0.075, s * 0.077, -0.004))], 0.0012, la, v, "haste", res=3)
    tubo([P((0.026, -0.011, 0.002)), P((0.031, 0.0, 0.006)), P((0.026, 0.011, 0.002))], 0.0013, la, v, "ponte", res=3)


def _maleta(v, p, larg=0.36, alto=0.23, fundo=0.15, cor=(0.020, 0.016, 0.013), rz=90):
    """Maleta de couro pendurada na mão: p = o meio da alça."""
    e = vazio(*p, rz, "maleta", v); co = liso("couro_mal", cor, 0.42, brilho=0.5); la = M("latao"); tubo([(-0.065, 0, -0.050), (-0.055, 0, -0.012), (0, 0, 0), (0.055, 0, -0.012), (0.065, 0, -0.050)], 0.008, co, e, "alca", res=4)
    m = caixa(larg, fundo, alto, 0, 0, -0.050 - alto, co, 0.022, pai=e); caixa(larg * 0.98, 0.030, 0.022, 0, 0, -0.056, co, 0.008, pai=e); [caixa(0.030, 0.010, 0.034, s * larg * 0.28, -fundo / 2 - 0.004, -0.105, la, 0.003, pai=e) for s in (-1, 1)]; return e


# ── os seis que são gente ──────────────────────────────────────────
def vis_coveiro():
    """Anselmo, o coveiro, 64 anos: chapéu de aba, encardido, paletó sujo de terra, a barba por fazer, a pá em pé do lado, presa na mão direita."""
    g, v, H = _pessoa("vis_coveiro", dict(age=64, male=1.0, muscle=0.52, weight=0.40, height=0.45), 1.72, 0.25, (4, 8)); a, b = Vector((-0.40, -0.235, 1.36)), Vector((-0.47, -0.30, 0.012)); _segura(H, "R", a.lerp(b, 0.20), (0.92, 0.36, 0.05), (-0.30, 0.95, 0.02), 0.86, (-0.5, 0.85, -0.6)); mira(H, CIMA, -5); cara(H, MouthPullDown=0.35, UpperLidClosed=0.18, NasolabialDeepener=0.45)
    _corpo_vestido(H, v, "male_casualsuit05", (0.105, 0.088, 0.066), (0.070, 0.062, 0.052), ("pele_velho_c", (0.47, 0.37, 0.30), 0.55), partes={2: (0.30, 0.28, 0.24), 3: (0.05, 0.045, 0.04)}, suja=0.75); gr = cabelo_mat("cab_ans", (0.34, 0.33, 0.31), 0.4); carne.curto(H, gr, v, comp=(0.010, 0.020)); _barba(H, gr, v, comp=(0.004, 0.009)); chapeu_palha(H, v, 6, (0.115, 0.098, 0.078), "chapeu_ans", 0.150); _pa(v, a, b); return g


def vis_medico():
    """O doutor Amadeu, 74 anos: terno escuro, óculos de aro, o cabelo branco ralo penteado para trás, a maleta de couro na mão."""
    g, v, H = _pessoa("vis_medico", dict(age=76, male=1.0, muscle=0.22, weight=0.22, height=0.5), 1.70, 0.18, (6, 9)); H.dedos("R", 0.92); p, _ = _punho(H, "R"); mira(H, CIMA, 6); cara(H, InnerBrowUp=0.8, MouthPullDown=0.55, UpperLidClosed=0.15, NasolabialDeepener=0.5)
    _corpo_vestido(H, v, "male_elegantsuit01", None, None, ("pele_velho_m", (0.58, 0.50, 0.44), 0.25), cor=0.55, suja=0.12, amassa=0.003); br = cabelo_mat("cab_ama", (0.66, 0.65, 0.63), 0.25); _penteado(H, br, v, n=5200, comp=(0.30, 0.50), alto=0.006); _oculos(H, v); _maleta(v, tuple(p)); return g


def vis_eletricista():
    """Valdir, da companhia de luz, 42 anos: capacete claro, camisa de trabalho cinza, um rolo de fio atravessado no peito, a caixa de ferramentas na mão."""
    g, v, H = _pessoa("vis_eletricista", dict(age=42, male=1.0, muscle=0.55, weight=0.45, height=0.55), 1.75, 0.24, (2, 4)); H.dedos("L", 0.92); p, _ = _punho(H, "L"); S = H.joint("upperarm01.R"); H.braco("R", S + np.array([0.27, 0.03, -0.20]), (-0.4, 0.85, -0.8)); _mao5(H, "R", (0.35, 0.45, 0.82), (-0.75, 0.55, 0.05), 0.75); mira(H, CIMA, 3); cara(H, MouthPullDown=0.2, InnerBrowUp=0.3, UpperLidOpen=0.2)
    _corpo_vestido(H, v, "male_casualsuit01", (0.215, 0.215, 0.225), (0.085, 0.088, 0.100), ("pele_vald", (0.45, 0.34, 0.27), 0.18), suja=0.35); pr = cabelo_mat("cab_val", (0.030, 0.024, 0.020), 0.35); carne.curto(H, pr, v, comp=(0.012, 0.022)); carne.bigode(H, pr, v, n=2600)
    _na_cabeca(H, CAPACETE, "capacete", liso("capacete_v", (0.70, 0.69, 0.64), 0.35, brilho=0.5), v, 0.044, 4.0, 96, None, 0.003); o, z = H.junta("upperarm01.L"), H.junta("spine05").z; c0 = (Vector((o.x - 0.045, o.y, o.z + 0.085)), Vector((-0.235, o.y - 0.01, z - 0.02))); fi = liso("fio_rolo", (0.030, 0.029, 0.030), 0.45); q = _punho(H, "R")[0]; la = vazio(*q, 0, "lanterna_e", v)
    for k in range(7):                                                                  # o rolo: do ombro esquerdo ao quadril direito, pela frente e pelas costas
        a, b = c0; m = (a + b) / 2; e = (a - b) / 2 * (1 + 0.012 * k); w = 0.168 + 0.006 * (k % 3); tubo([tuple(m + e * math.cos(t) + Vector((0.010 * (k - 3) * 0.6, -w * math.sin(t) - 0.010, 0.012 * (k - 3) * 0.5))) for t in [j * math.pi / 16 for j in range(32)]], 0.0062, fi, v, "fio", ciclico=True, res=4)
    cr = liso("lan_c", (0.32, 0.32, 0.32), 0.3, 0.4); la.rotation_euler = (rad(68), 0, rad(6)); cil(0.017, 0.16, 0, 0, -0.08, liso("lan_p", (0.03, 0.03, 0.03), 0.4), pai=la, lados=18); torno([(0.017, 0.078), (0.029, 0.100), (0.030, 0.128), (0.001, 0.126)], 0, 0, 0, cr, 24, la); e = _maleta(v, tuple(p), 0.40, 0.17, 0.17, (0.16, 0.055, 0.045)); return g


def vis_padre():
    """O padre Olímpio, 80 anos: batina preta até o pé, o colarinho branco, careca, o crucifixo no peito, um livro preto seguro com as duas mãos na frente."""
    g, v, H = _pessoa("vis_padre", dict(age=82, male=1.0, muscle=0.18, weight=0.34, height=0.5), 1.71, 0.17, (8, 11)); r = H.joint("root")
    for l, s, z in (("L", 1, 0.150), ("R", -1, 0.135)): H.braco(l, np.array([r[0] + 0.275, s * 0.085, r[2] + z]), (-0.6, 0.9, -0.5)); _mao5(H, l, (0.30, -s * 0.95, 0.05), (-0.95, -s * 0.2, -0.10), 0.50)
    mira(H, CIMA, 4); cara(H, InnerBrowUp=0.6, MouthPullDown=0.5, UpperLidClosed=0.22, NasolabialDeepener=0.6); pl = pele_mat("pele_velho_p", (0.58, 0.49, 0.43), 0.35); c = corpo_malha(H, pl, v); olhos(H, v, 0.0, jeito="viva", para=CIMA); ve = _camisola(H, 0.05, 1.45, 0.62, 24, c, massa=0.34, pregas=0.016, franzido=0.0); veste(ve, pano("batina", (0.020, 0.019, 0.021), 0.35, 150, 0.25), 0.004, 1, v); sapatos(H, v)
    carne.curto(H, cabelo_mat("cab_oli", (0.62, 0.61, 0.59), 0.25), v, n=4200, comp=(0.008, 0.018), careca=0.62); k, h = H.junta("neck01"), H.junta("neck02"); _aneis("colarinho", [(k.z + 0.012, 0.077, 0.076, k.x, k.y - 0.006), (k.z + 0.030, 0.071, 0.071, (k.x + h.x) / 2, (k.y * 2 + h.y) / 3 - 0.004), (k.z + 0.048, 0.068, 0.069, h.x, (k.y + h.y) / 2 - 0.002)], liso("colarinho", (0.80, 0.79, 0.75), 0.6), v, 64, None, 0.003)
    co = [p.co for p in ve.data.vertices]; frente = lambda x, z: min([(ve.matrix_world @ p).y for p in co if abs(p.x - x) < 0.02 and abs(p.z - z) < 0.02] or [k.y - 0.14]); z1 = k.z - 0.27; y1 = frente(0.0, z1) - 0.008; la = M("latao")
    for s in (-1, 1): tubo([(s * 0.070, k.y - 0.03, k.z + 0.010), (s * 0.052, frente(s * 0.05, k.z - 0.08) - 0.006, k.z - 0.080), (s * 0.004, y1, z1)], 0.0022, la, v, "cordao")
    caixa(0.010, 0.006, 0.090, 0, y1 - 0.002, z1 - 0.090, la, 0.002, pai=v); caixa(0.052, 0.006, 0.010, 0, y1 - 0.002, z1 - 0.036, la, 0.002, pai=v); a, b = _punho(H, "L")[0], _punho(H, "R")[0]; m = (a + b) / 2; e = vazio(m.x, m.y - 0.030, m.z + 0.040, 0, "livro", v); e.rotation_euler = (rad(-14), 0, 0); caixa(0.135, 0.034, 0.190, 0, 0, -0.075, liso("capa_livro", (0.022, 0.020, 0.020), 0.5), 0.004, pai=e); caixa(0.128, 0.028, 0.184, 0.004, 0, -0.072, liso("folhas_l", (0.62, 0.58, 0.48), 0.9), 0.002, pai=e); return g


def vis_motorista():
    """Lourival, que dirige a van, 50 anos: jaqueta de couro, boina, bigode grosso, a mão direita levantada mostrando as chaves."""
    g, v, H = _pessoa("vis_motorista", dict(age=50, male=1.0, muscle=0.45, weight=0.68, height=0.5), 1.73, 0.24, (0, 3)); S = H.joint("upperarm01.R"); H.braco("R", S + np.array([0.33, 0.02, 0.035]), (-0.3, 0.80, -1.0)); _mao5(H, "R", (0.10, 0.25, 0.95), (0.80, 0.55, -0.10), 0.80); mira(H, CIMA, -4); cara(H, InnerBrowUp=0.75, UpperLidOpen=0.6, MouthPullSide=0.25, JawDrop=0.10)
    _corpo_vestido(H, v, "male_casualsuit05", (0.034, 0.028, 0.024), (0.095, 0.105, 0.135), ("pele_lou", (0.52, 0.41, 0.34), 0.22), partes={2: (0.45, 0.44, 0.41), 3: (0.12, 0.05, 0.045)}, suja=0.15); pr = cabelo_mat("cab_lou", (0.060, 0.050, 0.044), 0.35); carne.curto(H, pr, v, comp=(0.014, 0.026)); carne.bigode(H, pr, v, n=3400)
    mt = pano("boina_l", (0.115, 0.105, 0.090), 0.5, 190, 0.4); _na_cabeca(H, BOINA, "boina", mt, v, 0.046, 6.0, 96, lambda a, i: (0.004 * math.sin(2 * a + 1) * (i > 0.3), 0.010 * math.cos(a) * (i > 0.35) * -1), 0.003, 0.004); _aba(H, mt, v, 4.0, 0.050, 0.044); p, d = _punho(H, "R"); la = liso("chave_m", (0.55, 0.54, 0.50), 0.3, 0.7, brilho=0.7); e = vazio(p.x, p.y - 0.030, p.z - 0.035, 0, "chaves", v)
    tubo([(0.022 * math.cos(t), 0, 0.022 * math.sin(t)) for t in [k * math.pi / 10 for k in range(20)]], 0.0016, la, e, "argola", ciclico=True, res=3)
    for k, a in enumerate((-26, -9, 7, 22)): q = vazio(0.022 * math.sin(rad(a)), -0.002 * k, -0.022, 0, "chave", e); q.rotation_euler = (rad(4 * k - 6), rad(-a), 0); torno([(0.012, -0.0012), (0.012, 0.0012)], 0, 0, 0, la, 16, q).rotation_euler = (rad(90), 0, 0); caixa(0.0065, 0.0022, 0.054, 0, 0, -0.064, la, 0.0006, pai=q); caixa(0.013, 0.0022, 0.012, 0.004, 0, -0.063, la, 0.0006, pai=q)
    return g


def vis_carteiro():
    """Geraldo, o carteiro, 58 anos: quepe, camisa clara, a bolsa de couro atravessada, um maço de cartas amarradas na mão esquerda, na altura do peito."""
    g, v, H = _pessoa("vis_carteiro", dict(age=58, male=1.0, muscle=0.34, weight=0.36, height=0.5), 1.72, 0.20, (4, 7)); S = H.joint("upperarm01.L"); H.braco("L", S + np.array([0.31, -0.07, -0.16]), (-0.4, 0.85, -0.9)); _mao5(H, "L", (0.62, -0.45, 0.60), (-0.45, -0.80, 0.30), 0.62); mira(H, CIMA, 5); cara(H, InnerBrowUp=0.65, MouthPullUp=0.35, UpperLidClosed=0.08)
    _corpo_vestido(H, v, "male_casualsuit01", (0.40, 0.395, 0.36), (0.080, 0.085, 0.105), ("pele_ger", (0.47, 0.36, 0.29), 0.28), suja=0.25); gr = cabelo_mat("cab_ger", (0.22, 0.21, 0.20), 0.4); carne.curto(H, gr, v, comp=(0.012, 0.022)); _bone(H, v, (0.070, 0.074, 0.092)); co = liso("couro_bolsa", (0.115, 0.062, 0.032), 0.5, brilho=0.4); o = H.junta("upperarm01.L"); z = H.junta("root").z; V = (R_BASE @ H.skin()[MH.B_body_idx()].T).T
    qx = float(V[np.abs(V[:, 2] - z) < 0.04][:, 0].min()); e = vazio(-0.245, -0.045, z - 0.03, 82, "bolsa", v); caixa(0.34, 0.115, 0.255, 0, 0, -0.17, co, 0.020, pai=e); caixa(0.350, 0.130, 0.150, 0, 0, -0.055, liso("couro_aba", (0.095, 0.050, 0.026), 0.5, brilho=0.4), 0.016, pai=e); [caixa(0.024, 0.012, 0.030, s * 0.09, -0.066, -0.060, M("latao"), 0.003, pai=e) for s in (-1, 1)]
    fr = lambda x, zz: float(V[(np.abs(V[:, 0] - x) < 0.03) & (np.abs(V[:, 2] - zz) < 0.03)][:, 1].min()) - 0.030; at = lambda x, zz: float(V[(np.abs(V[:, 0] - x) < 0.03) & (np.abs(V[:, 2] - zz) < 0.03)][:, 1].max()) + 0.030; P = [(-0.225, -0.11, z + 0.06)] + [(x, fr(x, zz), zz) for x, zz in ((-0.13, z + 0.17), (-0.04, z + 0.29), (0.055, z + 0.41))] + [(o.x - 0.055, o.y - 0.01, o.z + 0.075)] + [(x, at(x, zz), zz) for x, zz in ((0.055, z + 0.41), (-0.04, z + 0.29), (-0.13, z + 0.17))] + [(-0.225, 0.06, z + 0.06)]
    for k in range(-2, 3): tubo([(x + 0.0052 * k, y, zz + 0.0070 * k) for x, y, zz in P], 0.0042, co, v, "correia", res=6)
    p = _punho(H, "L")[0]; e = vazio(p.x, p.y - 0.012, p.z + 0.030, 16, "cartas", v); e.rotation_euler[0] = rad(-24); rnd = random.Random(4)
    for k in range(9): c = caixa(0.150, 0.0026, 0.098, 0, 0.0045 * (k - 4), -0.040, liso("carta_%d" % (k % 3), ((0.72, 0.69, 0.60), (0.64, 0.61, 0.52), (0.76, 0.74, 0.68))[k % 3], 0.9), 0.0006, pai=e); c.rotation_euler = (0, rad(rnd.uniform(-5, 5)), rad(rnd.uniform(-1.5, 1.5)))
    [caixa(a, 0.046, b, 0, 0, z_, liso("barb_c", (0.45, 0.37, 0.22), 0.9), 0.001, pai=e) for a, b, z_ in ((0.006, 0.102, -0.042), (0.154, 0.005, 0.008))]; return g


# ── o que não é ────────────────────────────────────────────────────
def vis_jair():
    """O Vigia 12, com o uniforme dele. Os braços ficaram compridos demais e as mãos arrastam no chão; a boca está aberta até o peito e os olhos são dois buracos. O número na jaqueta é 12."""
    g = vazio(nome="vis_jair"); v = vazio(nome="v0", pai=g); H = Corpo(dict(age=40, male=1.0, muscle=0.35, weight=0.18, height=0.6), 1.80); [H.alongar(f"{o}.{l}", 1.78) for l in LADOS for o in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02")]; H.dedos_longos(1.45); [H.alongar(o, 1.22) for o in ("neck01", "neck02")]; junta_pes(H, 0.16); H.gira("spine05", (0, 1, 0), 9); H.gira("spine02", (0, 1, 0), 15); H.assenta()
    for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); H.braco(l, np.array([S[0] + (0.16 if s > 0 else 0.05), s * 0.33, 0.13]), (-1.0, 0.25, 0)); _mao5(H, l, (0.35, -s * 0.05, -0.93), (-0.2, -s * 0.95, 0.0), 0.30)
    mira(H, CIMA, -13); _grito(H, 33, 1.45); peca = "male_casualsuit05"; pl = pele_mat("pele_jair", (0.62, 0.59, 0.56), 0.5); corpo_malha(H, pl, v, sem=T_.por_baixo(peca)); _olhos_ocos(H, v); T_.traje(H, peca, v, cima=(0.060, 0.062, 0.068), baixo=(0.050, 0.052, 0.060), suja=0.5); sapatos(H, v); _peito(H, v); return g
