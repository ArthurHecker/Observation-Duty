"""CAM 10 · Sótão: as aparições (rodada 7). Só existem na Noite 3. Cada uma é uma mudança na casa que comodo_sotao.monta() deixou parada."""
from comodo_sotao import *
import numpy as np
import comodo_sotao as S

FRENTE = (2.55, 1.85)                                                                  # o chão livre na frente da câmera
MEIO = (2.60, 2.75)                                                                    # onde a lua desenha a janela
FUNDO = (2.74, 4.12)                                                                   # debaixo da janela redonda


def suave(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def poe(m, nome, x, y, giro=0.0, z=0.0, v=0, luz=0.0, alvo=1.2, expo=1.0, rz=None):
    """Uma figura pronta, virada para a câmera (mais giro graus), com um pouco de claridade só nela."""
    f = figura(nome, x, y, z, olha_camera(CAM, x, y) + giro if rz is None else rz, v); m.novo(f)
    if luz: clareia(m, f, CAM, luz, expo, alvo=(x, y, alvo))
    return f


def leva(m, o, x, y, z=0.0, rz=None):
    """Tira a peça do lugar e põe noutro, no chão."""
    m.mover(o, (x, y, z), abs_=True)
    if rz is not None: o.rotation_euler[2] = rad(rz)


# ── o que abre ─────────────────────────────────────────────────────
def _alcapao(N, m, q=0):
    """A tampa sobe sozinha, até passar do prumo. Embaixo, a ponta da escada e o escuro."""
    k = suave(q); m.mover(N["tampa"], (0, 0, 0), (-104 * k, 0, 0)); m.luz(N["l_alc"], 1.4 * k)


def _janela(N, m, q=0):
    """A folha da janela redonda abre para dentro, e a cruz que ela desenha no chão vai embora junto."""
    m.mover(N["folha"], (0, 0, 0), (0, 0, -84 * suave(q)))


def _bau(N, m, q=0):
    """A tampa do baú sobe; o Olavo está lá dentro, e sobe também até os olhos passarem da beira."""
    x, y, a = 1.74, 3.48, 24; m.mover(N["bau"]["tampa"], (0, 0, 0), (-108 * suave(q * 1.35), 0, 0)); k = suave((q - 0.40) / 0.42)
    if q > 0.35: f = figura("olavo_bau", x, y, -0.27 * (1 - k), a, 1 if q > 0.88 else 0); m.novo(f); clareia(m, f, CAM, 0.12, 1.0, alvo=(x, y, 0.4))


CANELAS = [(l * x, y, 0, w, 0.18, h, 0, 0.040) for l in (-1, 1) for x, y, w, h in ((0.279, -0.900, 0.130, 0.305), (0.235, -0.731, 0.100, 0.180), (0.205, -0.571, 0.130, 0.190), (0.179, -0.411, 0.150, 0.220), (0.135, -0.251, 0.175, 0.242), (0.112, -0.091, 0.185, 0.245), (0.131, 0.069, 0.110, 0.250))]
SOB = (   # o corpo embaixo do pano: fatias do tronco (y, largura, altura), a cabeça (y, fundo, altura do alto), os braços e onde o pano começa a cair (y do meio, z)
    (((-0.033, 0.22, 0.260), (0.097, 0.313, 0.269), (0.227, 0.304, 0.267), (0.357, 0.337, 0.264), (0.487, 0.340, 0.225)), (0.67, 0.24, 0.290), ((0.28, 0.20, 0.10, 0.62, 0.17),), (0.18, 0.42)),
    (((-0.080, 0.22, 0.308), (0.050, 0.311, 0.413), (0.180, 0.319, 0.466), (0.310, 0.360, 0.505), (0.440, 0.330, 0.456)), (0.45, 0.25, 0.700), ((0.25, 0.30, 0.11, 0.18, 0.42), (0.31, -0.05, 0.09, 0.42, 0.16)), (0.10, 0.80)),
    (((-0.120, 0.274, 0.512), (0.010, 0.325, 0.623), (0.140, 0.336, 0.640)), (0.07, 0.24, 0.885), ((0.25, 0.05, 0.11, 0.18, 0.58), (0.31, -0.22, 0.09, 0.36, 0.16)), (-0.16, 0.98)),
    (((-0.160, 0.301, 0.624), (-0.030, 0.332, 0.662)), (-0.175, 0.22, 0.885), ((0.25, -0.09, 0.11, 0.18, 0.58), (0.31, -0.25, 0.09, 0.34, 0.18)), (-0.24, 0.98)))


def dobra_malha(P):
    """O dobro de linhas e de colunas, em curva macia: malha para o rosto marcar no pano."""
    for _ in (0, 1):
        A = np.concatenate([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]]); M = (9 * (A[1:-2] + A[2:-1]) - A[:-3] - A[3:]) / 16; Q = np.empty((2 * len(P) - 1, *P.shape[1:]), P.dtype); Q[::2] = P; Q[1::2] = M; P = Q.transpose(1, 0, 2)
    return P


def pano_no_corpo(i):
    """O lençol em cima de quem se senta (i de 0, deitado, a 3, sentado): nos dois últimos a boca puxa o pano para dentro. i = 4 é o lençol caído no colo."""
    tr, (yc, fc, hc), br, (y0, z0) = SOB[min(i, 3)]; c = CANELAS + [(0, y, 0, w, 0.19, h, 0, 0.07) for y, w, h in tr] + [(l * x, y, 0, w, d, h, 0, 0.04) for l in (-1, 1) for x, y, w, d, h in br]
    if i > 3: return dobra_malha(lencol(1.30, 1.50, 0, -0.50, 0.44, c, 90, sobra=0.50))
    P = dobra_malha(lencol(1.26, 1.80, 0, y0, z0, c + [(0, yc, 0, 0.18, fc, hc, 0, 0.075)], 3, 130, atrito=0.95, voltas=16))
    if i > 1:
        yf = yc - fc / 2
        for x, z, rx, rz_, fundo in ((0, hc - 0.185, 0.036, 0.055, 0.085), (-0.038, hc - 0.098, 0.024, 0.021, 0.032), (0.038, hc - 0.098, 0.024, 0.021, 0.032)):
            d = np.sqrt(((P[..., 0] - x) / (rx * 1.5)) ** 2 + ((P[..., 2] - z) / (rz_ * 1.5)) ** 2); w = np.where((d < 1) & (P[..., 1] < yf + 0.06), np.maximum(np.cos(np.minimum(d, 1) * math.pi / 2), 0) ** 1.3, 0); P[..., 1] += fundo * w
    return P


def _lencol(N, m, q=0):
    """Um corpo coberto no meio do sótão. Ele se senta devagar, com o lençol na cabeça e a boca marcada no pano; o lençol cai no colo, e a boca continua aberta."""
    x, y = 2.55, 2.40; i = min(5, int(q * 5 + 0.5)); f = figura("levanta_lencol", x, y, 0, -10, max(0, i - 3)); pano_de(pano_no_corpo(i), pano_velho(), "lencol", f); m.novo(f); clareia(m, f, CAM, 0.12, 1.0, alvo=(x, y, 0.5))


def _manequim(N, m, q=0):
    """O manequim saiu do canto e está no meio do sótão, de lado. A cabeça de cera vira devagar para a câmera."""
    g = N["manequim"]; x, y = 2.52, 2.42; a = olha_camera(CAM, x, y); leva(m, g["g"], x, y, 0, a + 58); m.mover(g["cabeca"]); g["cabeca"].rotation_euler[2] = rad(62 - 120 * suave(q)); g["cabeca"].rotation_euler[0] = rad(-17 * suave((q - 0.45) / 0.55)); clareia(m, g["cabeca"], CAM, 0.22, 1.0, alvo=(x, y, 1.6))


ELA = ((2.72, 4.10), (2.64, 2.70))


def _ela(N, m, q=0): x, y = ELA[int(q)]; poe(m, "ela_olha", x, y, 0, luz=0.18, alvo=1.2, expo=1.4)


# ── as malas ───────────────────────────────────────────────────────
def etiqueta_treze(M_):
    """Troca o cartão da mala pelo do número 13."""
    e = M_["etiqueta"]; [bpy.data.objects.remove(o, do_unlink=True) for o in list(e.children)]; w, h = 0.176, 0.206; malha("cartao", [(-w / 2, 0, -h + 0.022), (w / 2, 0, -h + 0.022), (w / 2, 0, 0.022), (-w / 2, 0, 0.022)], [(0, 1, 2, 3)], foto_mat("etiq13_sot", IMG("etiq13"), None, "UV", "FLAT", 0.95, 0.85, alfa="canal"), False, e, [(0, 0), (1, 0), (1, 1), (0, 1)])


def _mala_treze(N, m, q=0):
    """Uma mala que não estava ali, sozinha no meio do assoalho, com o número 13 na etiqueta."""
    x, y = 2.55, 2.02; M_ = mala(1, x, y, 0, olha_camera(CAM, x, y) - 8, 2.2, "02", 2); m.novo(M_["g"]); etiqueta_treze(M_); clareia(m, M_["g"], CAM, 0.10, 1.0, alvo=(x, y, 0.1))


def _torre(N, m, q=0):
    """As doze malas numa pilha só, da 1 embaixo à 12 encostada na cumeeira."""
    x, y = 2.75, 3.62; rnd = random.Random(12); a = olha_camera(CAM, x, y)
    for i, M_ in enumerate(N["malas"]): leva(m, M_["g"], x + rnd.uniform(-0.028, 0.028), y + rnd.uniform(-0.02, 0.02), 0.2022 * i, a + rnd.uniform(-9, 9))


def _malas_sumiram(N, m, q=0): m.esconder(*[N["malas"][i]["g"] for i in range(4)])


# ── brinquedo e coisa velha ────────────────────────────────────────
def _gramofone(N, m, q=0):
    """O disco gira, o braço está em cima dele, e a corneta vira devagar de um lado para o outro, como uma cabeça que procura (q = graus)."""
    g = N["gramofone"]; m.mover(g["disco"], (0, 0, 0), (0, 0, -23 * q)); m.mover(g["manivela"], (0, 0, 0), (23 * q, 0, 0)); m.mover(g["braco"], (0, 0, -0.004), (0, 0, -9)); m.mover(g["corneta"], (0, 0, 0), (0, 0, q))


def _gaiola(N, m, q=0):
    """A gaiola vazia balança no gancho, com a portinha aberta."""
    g = N["gaiola"]; m.mover(g["g"], (0, 0, 0), (0.35 * q, q, 0)); m.mover(g["porta"], (0, 0, 0), (0, 0, -100))


def _cabeca_gaiola(N, m, q=0):
    """A cabeça de cera do manequim está dentro da gaiola, olhando para a câmera. O vestido ficou em pé sem ela."""
    m.esconder(N["manequim"]["cabeca"]); c = cabeca_cera(N["gaiola"]["corpo"], 0.030); m.novo(c); g = N["gaiola"]["g"].location; c.rotation_euler = (rad(-14), 0, rad(olha_camera(CAM, g.x, g.y)) - N["gaiola"]["g"].rotation_euler[2]); c.scale = (1.06,) * 3; clareia(m, c, CAM, 0.30, 1.0, alvo=(g.x, g.y, 1.15))


BONECAS_CHAO = ((1.93, 1.86, 2), (2.30, 1.64, 0), (2.68, 1.62, 1), (3.03, 1.80, 3))


def _bonecas(N, m, q=0):
    """As quatro bonecas saíram da prateleira e estão sentadas no chão, na frente da câmera, de costas uma para a outra. Uma depois da outra, viram a cabeça."""
    m.esconder(*[b["g"] for b in N["bonecas"]])
    for i, (x, y, k) in enumerate(BONECAS_CHAO):
        a = olha_camera(CAM, x, y); b = boneca(k, x, y, 0.0, a + (-9, 6, -5, 10)[i], True); m.novo(b["g"]); b["g"].scale = (1.42,) * 3; t = suave((q - (0.02, 0.38, 0.20, 0.56)[i]) / 0.36); b["cabeca"].rotation_euler = (rad(-24 * t), rad((7, -9, 6, -12)[i] * t), rad((178, -172, 176, -180)[i] * (1 - t))); clareia(m, b["g"], CAM, 0.12, 1.0, alvo=(x, y, 0.3))


def _boneca_grande(N, m, q=0):
    """Uma boneca de porcelana do tamanho de uma pessoa, sentada no assoalho, as pernas esticadas."""
    x, y = 2.62, 2.62; b = boneca(4, x, y, 0.0, olha_camera(CAM, x, y) + 7, True); m.novo(b["g"]); b["cabeca"].rotation_euler = (rad(-17), rad(13), rad(-6)); clareia(m, b["g"], CAM, 0.10, 1.0, alvo=(x, y, 0.8))


# ── o Natal de 1979 ────────────────────────────────────────────────
def _papai_noel(N, m, q=0):
    """O lençol saiu da poltrona, e quem estava embaixo é um Papai Noel. A máscara sorri para a câmera."""
    p = N["poltrona"]; m.esconder(p["lencol"]); g = p["g"]; x, y, r = g.location.x, g.location.y, g.rotation_euler[2]; f = figura("papai_noel", x - math.sin(r) * 0.05, y + math.cos(r) * 0.05, 0, math.degrees(r)); m.novo(f); clareia(m, f, CAM, 0.16, 1.0, alvo=(x, y, 0.9))


def laco(pai, x, y, z, e, mat, rz=0):
    """Laço de presente: duas alças, duas pontas e o nó. e = o comprimento de cada alça."""
    g = vazio(x, y, z, rz, "laco", pai)
    for s in (-1, 1):
        grade("alca", 28, 3, lambda u, v, s=s: (s * e * (0.5 - 0.5 * math.cos(2 * math.pi * u)), (v - 0.5) * e * (0.20 + 0.34 * math.sin(math.pi * u)), e * (0.10 + 0.25 * math.sin(math.pi * u) ** 2 + 0.22 * math.sin(2 * math.pi * u))), mat, g, 0.0016)
        grade("ponta_l", 16, 3, lambda u, v, s=s: (s * e * (0.05 + 0.72 * u) + (v - 0.5) * e * 0.18, -e * 0.62 * u + (v - 0.5) * e * 0.20, e * (0.12 * (1 - u) ** 2 + 0.035 * math.sin(u * 8)) + 0.004), mat, g, 0.0016)
    bola(e * 0.15, 0, 0, e * 0.12, mat, 1, 1.15, 0.8, g, "no", 18); return g


PRESENTE = ((-0.66, .118, .066), (-0.60, .124, .078), (-0.45, .134, .094), (-0.28, .146, .102), (-0.10, .178, .122), (0.04, .200, .132), (0.20, .204, .132), (0.36, .232, .138), (0.46, .234, .130), (0.55, .152, .112), (0.62, .114, .112), (0.72, .124, .126), (0.80, .106, .110), (0.86, .060, .062), (0.90, .030, .032), (0.94, .050, .044), (1.00, .110, .075), (1.05, .140, .092))


def presente_gente(x, y, rz):
    """Uma pessoa deitada, embrulhada para presente: papel de Natal amassado, três fitas em volta e uma de comprido, um laço grande, o papel torcido em cima da cabeça e os pés descalços de fora. Origem no meio do corpo, a cabeça para +Y."""
    g = vazio(x, y, 0, rz, "presente"); pp = foto_mat("embrulho_sot", IMG("embrulho"), None, "UV", "FLAT", 1.0, 0.5); ce = liso("cetim_pres", (0.075, 0.016, 0.018), 0.32, brilho=0.7); ys, aa, bb = (np.array(c) for c in zip(*PRESENTE)); rnd = random.Random(24); nu, nv = 46, 78; R = [[rnd.uniform(-1, 1) for _ in range(nu)] for _ in range(nv + 1)]
    def pele_(yy, th, fora): a, b = float(np.interp(yy, ys, aa)), float(np.interp(yy, ys, bb)); return ((a + fora) * math.cos(th), yy, max(0.004, b + (b + fora) * math.sin(th) + 0.004))
    V = [pele_(-0.66 + 1.71 * j / nv, -math.pi / 2 + 2 * math.pi * i / nu, 0.0075 * R[j][i]) for j in range(nv + 1) for i in range(nu)] ; F = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]
    o = malha("embrulho", V, F, pp, False, g); uv = o.data.uv_layers.new(name="UVMap")
    for pl in o.data.polygons:
        for k, l in enumerate(pl.loop_indices): j, i = pl.index // nu + (1 if k > 1 else 0), pl.index % nu + (1 if k in (1, 2) else 0); uv.data[l].uv = (i / nu * 1.25, j / nv * 2.3)
    for y0, larg in ((-0.33, 0.050), (0.10, 0.060), (0.41, 0.055)): grade("fita_v", 72, 3, lambda u, v, y0=y0, larg=larg: (lambda q: (q[0], q[1], max(q[2], 0.005)))(pele_(y0 + (v - 0.5) * larg, -math.pi / 2 + 2 * math.pi * u, 0.0125)), ce, g, 0.0015)
    grade("fita_c", 3, 90, lambda u, v: (lambda yy: ((u - 0.5) * 0.055, yy, 2 * float(np.interp(yy, ys, bb)) + 0.0165))(-0.64 + 1.48 * v), ce, g, 0.0015); laco(g, 0, 0.10, 2 * 0.132 + 0.014, 0.25, ce, 90); laco(g, 0, 0.885, 0.075, 0.10, ce)
    p = figura("pes", 0, -0.80, 0.072, 0, 0, g); p.rotation_euler = (rad(-90), 0, 0); return g


def _presente(N, m, q=0):
    """Um presente do tamanho de uma pessoa, deitado na frente da câmera. Os pés ficaram de fora."""
    g = presente_gente(2.46, 1.80, -83); m.novo(g); clareia(m, g, CAM, 0.05, 1.0, alvo=(2.6, 1.8, 0.1))


def projetor(x, y, z, rz):
    """Projetor de slides: corpo claro, carrossel redondo em cima, a lente acesa na frente (−Y) e as frestas de luz atrás."""
    g = vazio(x, y, z, rz, "projetor"); cl = liso("proj_claro", (0.40, 0.39, 0.36), 0.45, brilho=0.5); es = liso("proj_esc", (0.030, 0.029, 0.029), 0.5, brilho=0.4); caixa(0.30, 0.32, 0.120, 0, 0, 0.018, cl, 0.014, pai=g); caixa(0.27, 0.010, 0.088, 0, -0.162, 0.032, es, 0.004, pai=g); [cil(0.016, 0.02, sx * 0.12, sy * 0.13, 0.010, es, pai=g, lados=14) for sx in (-1, 1) for sy in (-1, 1)]
    cil(0.040, 0.11, 0, -0.215, 0.080, es, "Y", 30, pai=g); cil(0.031, 0.004, 0, -0.271, 0.080, luz_mat("lente_proj", 30, (1.0, 0.96, 0.88)), "Y", 26, pai=g); torno([(0.124, 0), (0.128, 0.004), (0.128, 0.050), (0.122, 0.054), (0.052, 0.054), (0.046, 0.044), (0.001, 0.044)], 0, 0.012, 0.139, es, 52, g)
    [caixa(0.0035, 0.052, 0.020, 0.093 * math.sin(a), 0.012 + 0.093 * math.cos(a), 0.180, cl, 0, rz=-math.degrees(a), pai=g) for a in [2 * math.pi * k / 40 for k in range(40)]]; [caixa(0.19, 0.004, 0.0065, 0, 0.161, 0.040 + 0.017 * k, luz_mat("fresta_proj", 5, (1.0, 0.80, 0.55)), 0, pai=g) for k in range(5)]; return g


def _projetor(N, m, q=0):
    """O lampião se apagou. Num lençol esticado entre as vigas, um projetor passa os slides do Natal de 1979: a foto inteira, a cadeira, a janela atrás dela, e quem está na janela."""
    m.luz(N["luz"], 0.0); m.esconder(N["bulbo"]); x0, x1, y, z1, h = 1.90, 3.60, 3.05, 1.80, 1.19; g = vazio(nome="tela_lencol"); onda = lambda u, w: 0.014 * math.sin(u * 15 + 0.8 * w) * (0.35 + w) + 0.010 * math.sin(u * 37 + 2 * w) * w
    t = grade("lencol_t", 90, 40, lambda u, w: (x0 + (x1 - x0) * u, y + onda(u, 1 - w), z1 - h * (1 - w) - 0.035 * math.sin(math.pi * u) - 0.012 * abs(math.sin(math.pi * u * 5)) * w ** 6), tela_acesa("r7_sotao_slide%d.png" % int(q), 0.55), g); t.lightgroup = "out"; tubo([(1.86, y, z1 + 0.012)] + [(x0 + (x1 - x0) * k / 10, y, z1 - 0.035 * math.sin(math.pi * k / 10) + 0.004) for k in range(11)] + [(3.64, y, z1 + 0.012)], 0.004, M("breu"), g)
    [caixa(0.014, 0.024, 0.060, x0 + (x1 - x0) * k / 5, y, z1 - 0.035 * math.sin(math.pi * k / 5) - 0.038, M("media"), 0.002, pai=g) for k in range(6)]; m.novo(g); c = caixote(2.62, 1.62, -5, 0.44, 0.44, 0.24, 0.8); m.novo(c); pr = projetor(2.62, 1.62, 0.241, 176); m.novo(pr)
    l = area(2.75, y - 0.05, 1.2, 26, (0.0, -1.0, -0.35), 1.2, "out", (1.0, 0.96, 0.88)); l.visible_camera = False; l.visible_glossy = False; m.novo(l)


# ── quem veio buscar ───────────────────────────────────────────────
def chita(x, y, z0, larg, comp, rz=0):
    """Pano de chita pendurado numa beira: metade para dentro, metade para fora."""
    g = vazio(x, y, 0, rz, "chita"); return grade("chita_p", 40, 40, lambda u, w: ((u - 0.5) * larg * (1 + 0.05 * w), (0.055 - 0.11 * min(1, max(0, (w - 0.36) / 0.10))) - 0.022 * w * math.sin(u * 21) - (0.03 * (w - 0.46) if w > 0.46 else 0), z0 + 0.012 - comp * (0.42 * max(0, 1 - w / 0.38) if w < 0.38 else max(0, w - 0.45) * 1.05) - 0.010 * math.sin(u * 9) * w), foto_mat("chita_sot", IMG("chita"), None, "UV", "FLAT", 1.0, 0.9), g, 0.003) and g


def _folia(N, m, q=0):
    """O berço está no meio do sótão, forrado de chita, e três mascarados da Folia de Reis estão de joelhos em volta. Nenhum olha para o berço."""
    g = N["berco"]["g"]; leva(m, g, 2.72, 2.38, 0, 0); m.novo(chita(2.66, 2.38 - 0.232, 0.476, 0.60, 0.44))
    for v, (x, y, r) in enumerate(((2.76, 3.17, 0), (2.09, 2.97, -4), (3.38, 3.34, -22))): f = figura("folia", x, y, 0, r, v); m.novo(f); clareia(m, f, CAM, 0.16, 1.0, alvo=(x, y, 0.9))


def amassado(pai, x, y, z, r, rnd):
    """Bola de jornal amassado."""
    n, k = 9, 6; P = [[rnd.uniform(0.62, 1.08) for _ in range(n)] for _ in range(k + 1)]; a0 = rnd.uniform(0, 6); return malha("jornal_a", [(x + r * P[j][i] * math.sin(math.pi * j / k) * math.cos(a0 + 2 * math.pi * i / n), y + r * P[j][i] * math.sin(math.pi * j / k) * math.sin(a0 + 2 * math.pi * i / n), z + r * P[j][i] * math.cos(math.pi * j / k)) for j in range(k + 1) for i in range(n)], [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(k) for i in range(n)], foto_mat("jornal_am", IMG("jornal"), None, "UV", "FLAT", 1.0, 0.95), False, pai, [(i / n * 0.6 + 0.1, j / k * 0.5 + 0.2) for j in range(k + 1) for i in range(n)])


def caixa_aberta(x, y, rz, w=0.46, d=0.46, h=0.30):
    """Caixa de papelão com as quatro abas abertas."""
    g = vazio(x, y, 0, rz, "caixa_aberta"); pp = pano("papelao_d", (0.44, 0.35, 0.235), 0.35, 50, 0.35); [caixa(*k, pp, 0.002, pai=g) for k in ((w, 0.007, h, 0, -d / 2, 0), (w, 0.007, h, 0, d / 2, 0), (0.007, d, h, -w / 2, 0, 0), (0.007, d, h, w / 2, 0, 0), (w, d, 0.007, 0, 0, 0))]; c, s = math.cos(rad(34)), math.sin(rad(34)); b = 0.20
    for sx, sy in ((0, -1), (0, 1), (-1, 0), (1, 0)): a = vazio(sx * w / 2, sy * d / 2, h, 0, "aba", g); caixa(w - 0.012, b, 0.006, 0, sy * b / 2, 0, pp, 0.002, pai=a) if sy else caixa(b, d - 0.012, 0.006, sx * b / 2, 0, 0, pp, 0.002, pai=a); a.rotation_euler = (rad(-34 * sy), rad(34 * sx), 0)
    return g


def _caixa_rosto(N, m, q=0):
    """A caixa de papelão está no meio do chão, aberta. Entre os jornais amassados tem um rosto, e ele olha para cima."""
    m.esconder(N["papelao"], N["chapeus"][1]); x, y = 2.46, 1.76; a = olha_camera(CAM, x, y); g = caixa_aberta(x, y, a - 9); m.novo(g); rnd = random.Random(8)
    for k in range(26): t = 2 * math.pi * k / 26 * 2; r = (0.185 if k < 13 else 0.125) + rnd.uniform(-0.012, 0.012); amassado(g, r * math.cos(t) * 1.02, r * math.sin(t) * 1.02 + 0.01, 0.225 + (0.03 if k < 13 else -0.03) + rnd.uniform(-0.015, 0.015), rnd.uniform(0.050, 0.066), rnd)
    f = figura("cara_caixa", x, y, 0.262, a + 4); f.scale = (1.34,) * 3; f.rotation_euler = (rad(24), 0, rad(a + 4)); m.novo(f); clareia(m, f, CAM, 0.24, 1.0, alvo=(x, y, 0.25))


def _corneta(N, m, q=0):
    """De dentro da corneta do gramofone sai um braço comprido, que escolheu uma bola na caixa de Natal."""
    m.esconder(N["bolas"]["bolas"][0]); f = figura("braco_corneta", 4.674, 1.585, 0.732, 0); m.novo(f); clareia(m, f, CAM, 0.16, 1.0, alvo=(4.2, 1.5, 0.6))


def _berco_mao(N, m, q=0):
    """A janela redonda está aberta. Um braço comprido demais entra por ela, desce até o berço da Célia, e balança."""
    m.mover(N["folha"], (0, 0, 0), (0, 0, -84)); m.mover(N["berco"]["balanca"], (0, 0, 0), (q, 0, 0)); f = figura("braco_janela", 2.80, 5.30, 1.60, 0); m.novo(f); f.rotation_euler = (rad(-0.12 * q), 0, 0); clareia(m, f, CAM, 0.12, 1.0, alvo=(2.9, 4.6, 1.1))


def vestido_valsa(torce=0.95):
    """O vestido de noiva dançando sem ninguém: as mangas erguidas como quem segura um par, a saia torcida e aberta pelo giro. Origem no chão, embaixo da cintura."""
    g = vazio(nome="vestido_valsa"); ce = pano("cetim_noiva", (0.60, 0.585, 0.53), 0.25, 60, 0.38); rnd = random.Random(4); F = [(rnd.uniform(0.7, 1.25), rnd.uniform(-0.12, 0.12)) for _ in range(17)]

    def prega(a, t): k = max(0.0, (t - 0.40) / 0.60); s_ = (a / (2 * math.pi) * 17) % 17; i = int(s_); u = s_ - i; am, d = F[i]; return (0.060 * k ** 0.8 * am * (math.sin(math.pi * min(1, max(0, u + d * math.sin(math.pi * u)))) ** 0.75 - 0.55)) + 0.0035 * math.sin(a * 41) * max(0.0, 1 - abs(t - 0.44) / 0.10)
    o = saia("vestido_v", [(1.492, .059, .058, 0, 0), (1.452, .068, .065, 0, 0), (1.424, .112, .081, 0, .004), (1.380, .172, .098, 0, .002), (1.240, .160, .122, 0, -.016), (1.130, .132, .106, 0, -.006), (1.045, .118, .097, 0, 0), (0.955, .172, .142, 0, .004), (0.700, .238, .215, 0, .010), (0.400, .300, .290, 0, .020), (0.150, .350, .350, 0, .030), (0.012, .385, .395, 0, .040)], ce, g, 170, prega, 64)
    P_ = pontos(o).astype(float); k = np.clip((1.02 - P_[:, 2]) / 1.01, 0, 1); a = -torce * k ** 1.25; r = 1 + 0.40 * k ** 1.5; x, y = P_[:, 0] * r, P_[:, 1] * r; poe_pontos(o, np.c_[x * np.cos(a) - y * np.sin(a) + 0.05 * k ** 2, x * np.sin(a) + y * np.cos(a), P_[:, 2] + 0.15 * k ** 2]); bola(0.054, 0, 0, 1.462, M("breu"), 1, 0.96, 0.25, g, "vao_gola", 20); torno([(0.123, 0), (0.126, 0.020), (0.121, 0.040)], 0, 0, 1.030, pano("faixa_noiva", (0.42, 0.405, 0.36), 0.4, 60, 0.3), 40, g).scale = (1.0, 0.83, 1)
    for pts in (((.150, .004, 1.372, .052), (.212, -.030, 1.372, .066), (.290, -.110, 1.352, .055), (.330, -.230, 1.350, .043), (.318, -.350, 1.392, .036), (.300, -.420, 1.420, .043)), ((-.150, .004, 1.372, .052), (-.225, -.020, 1.380, .066), (-.330, -.060, 1.360, .055), (-.440, -.130, 1.380, .043), (-.530, -.220, 1.440, .036), (-.580, -.280, 1.480, .043))): tromba("manga_v", pts, ce, g, 26, 18, lambda a, t: 1 + 0.07 * math.sin(a * 5 + t * 9), 0.003)
    return g


def _valsa(N, m, q=0):
    """O vestido de noiva saiu do manequim e valsa sozinho em cima da luz da lua, as mangas em volta de ninguém. A barra não encosta no chão."""
    m.esconder(N["manequim"]["vestido"]); a = rad(45 * q); g = vestido_valsa(); g.location = (2.56 + 0.13 * math.cos(a), 2.66 + 0.13 * math.sin(a), 0.05); g.rotation_euler = (rad(3.5 * math.cos(a)), rad(3.5 * math.sin(a)), rad(20 - 45 * q)); m.novo(g); escurece(g, 0.42); clareia(m, g, CAM, 0.22, 1.0, alvo=(2.56, 2.66, 0.9))


def _maquina(N, m, q=0):
    """A máquina de escrever está no meio do chão e escreve sozinha. A tira de papel já atravessou o sótão inteiro."""
    k = int(q); x, y = 2.36, 1.56; a = olha_camera(CAM, x, y) - 14; leva(m, N["caixote_m"], x, y, 0, a); M_ = N["maquina"]; leva(m, M_["g"], x, y, 0.301, a); m.mover(M_["carro"], (0.055 - 0.037 * k, 0, 0)); m.esconder(M_["folha"]); r = rad(a); L_ = lambda u, v, z: (x + math.cos(r) * u - math.sin(r) * v, y + math.sin(r) * u + math.cos(r) * v, z); dx = 0.055 - 0.037 * k
    pts = [L_(dx, 0.098, 0.485), L_(dx, 0.120, 0.590 + 0.012 * k), L_(dx, 0.190, 0.660 + 0.012 * k), L_(dx * 0.8, 0.290, 0.600), L_(dx * 0.5, 0.350, 0.380), L_(0, 0.385, 0.120), L_(0, 0.460, 0.010)] + [(2.26, 2.30, 0.006), (2.52, 2.62, 0.022), (2.96, 2.62, 0.006), (3.10, 3.30, 0.006), (2.80, 3.62, 0.026), (2.42, 3.72, 0.006), (2.44, 4.10, 0.006), (2.80, 4.20, 0.022), (3.06, 4.62, 0.006)]
    q_ = S._liso_por(pts, 260); q_[:, 2] = np.maximum(q_[:, 2], 0.005); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q_, axis=0), axis=1))]; V, U = [], []; tg = np.gradient(q_, axis=0); f_ = np.array([math.cos(r), math.sin(r), 0.0])
    for i in range(261): d = np.cross(tg[i], (0, 0, 1.0)); d[2] = 0; n_ = np.linalg.norm(d); d = d / n_ if n_ > 0.006 and s_[i] > 0.62 else f_; w = min(1.0, max(0.0, (s_[i] - 0.45) / 0.5)); d = f_ * (1 - w) + d * w; d /= np.linalg.norm(d); V += [tuple(q_[i] - d * 0.1025), tuple(q_[i] + d * 0.1025)]; U += [(0, -s_[i] / 1.367), (1, -s_[i] / 1.367)]
    o = malha("tira_papel", V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(260)], foto_mat("tira_sot", IMG("tira"), None, "UV", "FLAT", 0.95, 0.9), True, None, U); m.novo(o)


# ── quem já passou por aqui ────────────────────────────────────────
def _embala(N, m, q=0):
    """Rosa, a primeira que vigiou, de pé no meio do sótão, com um embrulho no colo. Dele pende um braço comprido, até o joelho dela."""
    poe(m, "rosa_embala", 2.60, 3.05, 5, luz=0.22, alvo=1.1, expo=1.0)


def _lavador(N, m, q=0):
    """Um Lavador sentado em cima das malas de quatro vigias, esperando. Do lado dele, aberta e vazia, a mala 13."""
    x, y = 2.36, 2.52; a = olha_camera(CAM, x, y) - 4; r = rad(a); L_ = lambda u, v: (x + math.cos(r) * u - math.sin(r) * v, y + math.sin(r) * u + math.cos(r) * v)
    for i, (u, z) in enumerate(((-0.392, 0), (-0.392, 0.203), (0.392, 0), (0.392, 0.203))): leva(m, N["malas"][i]["g"], *L_(u, 0.215), z, a + (1.5, -2, -1, 2)[i])
    mt = caixa(1.30, 0.40, 0.030, *L_(0, 0.225), 0.408, pano("manta_l", (0.20, 0.19, 0.175), 0.5, 90, 0.3), 0.010, rz=a); m.novo(mt); f = figura("lavador_banco", x, y, 0.0, a, 1); m.novo(f); clareia(m, f, CAM, 0.12, 1.0, alvo=(x, y, 0.9))
    x, y = 2.98, 1.70; M_ = mala(1, x, y, 0, olha_camera(CAM, x, y) - 12, 2.3, "02", 2); m.novo(M_["g"]); etiqueta_treze(M_); M_["tampa"].rotation_euler[0] = rad(-104); clareia(m, M_["g"], CAM, 0.08, 1.0, alvo=(x, y, 0.1))


def _farda(N, m, q=0):
    """A farda do Vigia 12 estendida no assoalho como se ele estivesse dentro, com um contorno de sal em volta. Não tem ninguém dentro."""
    x, y = 2.60, 2.62; f = figura("farda_vazia", x, y, 0.0, -10); m.novo(f); clareia(m, f, CAM, 0.10, 1.0, alvo=(x, y, 0.0))


def repete(g, x, y, z, rz, e=1.0):
    """Outra vez a mesma figura, sem carregar de novo."""
    n = vazio(x, y, z, rz, g.name); n.scale = (e,) * 3; par = {g: n}
    for o in filhos(g):
        if o.hide_render and not o.name.startswith("estrela"): continue
        c = o.copy(); bpy.context.scene.collection.objects.link(c); par[o] = c
    for o, c in par.items():
        if o is not g: c.parent = par.get(o.parent, n); c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    return n


def _cabecas(N, m, q=0):
    """Doze cabeças de homem saindo do assoalho até o nariz, em três fileiras de quatro. Todas de olho aberto."""
    pai = vazio(nome="os_doze"); rnd = random.Random(13); fig = [figura("cabecas_chao", 0, 0, 0, 0, v) for v in range(4)]; ordem = (1, 0, 3, 2, 2, 3, 0, 1, 3, 1, 2, 0)
    for k in range(12):
        x, y = 2.02 + 0.40 * (k % 4) + (0.0, 0.03, 0.06)[k // 4] + rnd.uniform(-0.025, 0.025), (1.50, 2.04, 2.62)[k // 4] + rnd.uniform(-0.03, 0.03); c = repete(fig[ordem[k]], x, y, 0.0, olha_camera(CAM, x, y) + rnd.uniform(-7, 7), 1.36); c.parent = pai
    for f in fig: [bpy.data.objects.remove(o, do_unlink=True) for o in filhos(f) + [f]]
    m.novo(pai); clareia(m, pai, CAM, 0.16, 1.0, alvo=(2.62, 2.05, 0.1))


# ── o que se mexe embaixo do pano, das tábuas e do vidro ───────────
CADEIRA = [(0, -0.04, 0, 0.64, 0.62, 0.45, 0, 0.06), (0, 0.27, 0, 0.70, 0.20, 1.01, 0, 0.08), (-0.345, -0.03, 0, 0.13, 0.62, 0.665, 0, 0.05), (0.345, -0.03, 0, 0.13, 0.62, 0.665, 0, 0.05)]


def pano_da_poltrona(q):
    """O lençol da poltrona em cima de quem se levanta: q = 0, sentado; 1, em pé, um passo à frente dela, com a cara marcada no pano. Devolve o pano e onde ficam os pés."""
    s, p = suave(q / 0.66), suave((q - 0.48) / 0.52); yb, hh = 0.05 - 0.40 * s - 0.38 * p, 1.03 + 0.37 * s; c = CADEIRA + [(0, yb, 0, 0.43, 0.20, hh - 0.31, 0, 0.095), (0, yb, 0, 0.33, 0.20, hh - 0.255, 0, 0.095), (0, yb - 0.02, 0, 0.235, 0.19, hh - 0.20, 0, 0.090), (0, yb - 0.045, 0, 0.175, 0.210, hh, 0, 0.083)]
    P = dobra_malha(lencol(1.46, 1.96, 0, 0.12 + (yb - 0.05) * 1.10, hh + 0.02, c, 4, 125, atrito=0.96, voltas=20)); f = suave((q - 0.35) / 0.4); yf = yb - 0.15
    for x, z, rx, rz_, fundo in ((0, hh - 0.185, 0.036, 0.052, 0.080), (-0.037, hh - 0.098, 0.024, 0.021, 0.030), (0.037, hh - 0.098, 0.024, 0.021, 0.030)):
        d = np.sqrt(((P[..., 0] - x) / (rx * 1.5)) ** 2 + ((P[..., 2] - z) / (rz_ * 1.5)) ** 2); w = np.where((d < 1) & (P[..., 1] < yf + 0.06), np.maximum(np.cos(np.minimum(d, 1) * math.pi / 2), 0) ** 1.3, 0); P[..., 1] += fundo * f * w
    return P, -0.44 - 0.29 * p


def _poltrona(N, m, q=0):
    """O lençol da poltrona sobe devagar: tem alguém embaixo dele. Fica em pé, dá um passo, e o pano marca os olhos e a boca aberta. Os pés aparecem na barra."""
    p = N["poltrona"]; g = p["g"]; m.esconder(p["lencol"]); P, yp = pano_da_poltrona(q); l = pano_de(P, pano_velho(), "lencol", g); m.novo(l); f = figura("pes", 0, yp, 0.0, 0, 0, g); m.novo(f); clareia(m, f, CAM, 0.10, 1.0, alvo=(4.6, 3.1, 0.2))


# ── embaixo do assoalho ────────────────────────────────────────────
CORTE, SOBEM = 1.50, (12, 13, 14)                                                      # onde se soltam as pontas, e as três tábuas que se levantam
BOCA = 13.5 * TAB                                                                      # o meio delas


def altura_viva(q):
    """O que passa por baixo do assoalho: alt(k, y) → (altura, giro de lado) de cada tábua. Ele vem do fundo, para, e as três tábuas da frente se levantam (t de 0 a 1)."""
    k_, t = suave(q / 0.66), suave((q - 0.60) / 0.38); cx, cy = 2.72 + (BOCA - 2.72) * k_ - 0.09 * math.sin(6.3 * k_), 3.46 - 0.96 * k_; A = 0.22 + 0.08 * math.sin(math.pi * k_) - 0.06 * t; sx, sy = 0.255, 0.44; no = lambda k: math.exp(-(((k + 0.5) * TAB - cx) / sx) ** 2) * (1 + 0.15 * math.sin(k * 2.7 + 1))

    def alt(k, y):
        d = (k + 0.5) * TAB - cx; f = A * no(k) * math.exp(-abs((y - cy) / sy) ** 2.4); g = 0.42 * math.atan(-2 * d / sx ** 2 * f) + 0.45 * f * math.sin(k * 4.1)
        if k in SOBEM and CORTE < y < cy and t > 0: z1 = A * no(k); f += (z1 + ((0.50, 0.54, 0.46)[k - 12] - z1) * (cy - y) / (cy - CORTE) - f) * t; g += ((-0.09, 0.05, 0.11)[k - 12] - g) * t
        return f, g
    return alt, t


def tabuas_vivas(co, uv, ks, alt):
    """As tábuas ks do assoalho refeitas em tiras de 3,5 cm, para poderem sair do plano. Devolve onde estavam as peças trocadas e a malha nova (pontos, faces, uv)."""
    V, F, U, feitas = [], [], [], []; e = 0.028
    for i in range(0, len(co), 8):
        q = co[i:i + 8]; a, b, ya, yb = q[0][0], q[1][0], q[0][1], q[2][1]; k = round((a - 0.0035) / TAB)
        if k not in ks: continue
        feitas.append(i); xc, hw, t_ = (a + b) / 2, (b - a) / 2, uv[i:i + 4]
        for y0, y1 in (((ya, CORTE - 0.002), (CORTE + 0.002, yb)) if k in SOBEM and ya < CORTE < yb else ((ya, yb),)):
            n = max(2, math.ceil((y1 - y0) / 0.035)); b0 = len(V)
            for j in range(n + 1):
                y = y0 + (y1 - y0) * j / n; s = (y - ya) / (yb - ya); h, g = alt(k, y); c_, s_ = math.cos(g), math.sin(g); u0, u1 = (tuple(t_[m_] + (t_[n_] - t_[m_]) * s) for m_, n_ in ((0, 3), (1, 2)))
                V += [(xc - hw * c_, y, h - hw * s_), (xc + hw * c_, y, h + hw * s_), (xc + hw * c_ + e * s_, y, h + hw * s_ - e * c_), (xc - hw * c_ + e * s_, y, h - hw * s_ - e * c_)]; U += [u0, u1, u1, u0]
            F += [(b0 + 4 * j + m_, b0 + 4 * j + (m_ + 1) % 4, b0 + 4 * j + 4 + (m_ + 1) % 4, b0 + 4 * j + 4 + m_) for j in range(n) for m_ in range(4)] + [(b0 + 3, b0 + 2, b0 + 1, b0), tuple(b0 + 4 * n + m_ for m_ in range(4))]
    return feitas, V, F, U


def _assoalho(N, m, q=0):
    """Alguém vem do fundo engatinhando por baixo do assoalho: as tábuas sobem em cima dele e descem atrás. Na frente da câmera ele para, segura na beira, levanta três tábuas com a testa e olha."""
    o = bpy.data.objects["assoalho"]; me = o.data; co = pontos(o).astype(np.float32); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); u_ = np.empty(len(li) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", u_); uv = np.zeros((len(co), 2)); uv[li] = u_.reshape(-1, 2)
    alt, t = altura_viva(q); feitas, V, F, U = tabuas_vivas(co, uv, range(9, 17), alt); fora = co.copy()
    for i in feitas: fora[i:i + 8, 2] -= 0.30                                          # as tábuas de antes descem para baixo do piso preto; as novas ficam no lugar delas
    m._g(lambda: poe_pontos(o, co)); poe_pontos(o, fora); m.novo(malha("tabuas_vivas", V, F, me.materials[0], False, None, U))
    if t > 0.03:
        g = vazio(nome="embaixo"); y = CORTE + 0.145; f = figura("cabecas_chao", BOCA, y, 0.012 - 0.30 * (1 - t), olha_camera(CAM, BOCA, y), 0, g); f.scale = (1.36,) * 3
        for s_ in (-1, 1): d = figura("dedos_fresta", BOCA + s_ * 0.212, CORTE, 0.004, 0, 0, g); d.rotation_euler = (rad(-90), 0, rad(-7 * s_)); d.scale = (1.28 * s_, 1.28, 1.28)
        m.novo(g); clareia(m, g, CAM, 0.20, 1.0, alvo=(BOCA, CORTE + 0.08, 0.05))


def _espelho(N, m, q=0):
    """O espelho saiu do pé e está deitado no meio do chão, preto como um poço. Ela sai de dentro dele, com as mãos na moldura."""
    E = N["espelho"]; g, b = E["g"], E["bascula"]; m.esconder(E["lencol"]); x, y = 2.50, 2.16; a = olha_camera(CAM, x, y) - 8; r = g.rotation_euler[2]; dx, dy = x - g.location.x, y - g.location.y; m.mover(b, (math.cos(r) * dx + math.sin(r) * dy, -math.sin(r) * dx + math.cos(r) * dy, 0.030), abs_=True); b.rotation_euler = (rad(-90), 0, rad(a) - r)
    m.material(next(o for o in filhos(b) if o.name.startswith("vidro_esp")), liso("vidro_poco", (0.0062, 0.0060, 0.0058), 0.14, brilho=0.5)); poe(m, "sai_espelho", x, y, -8, 0.035, min(2, int(q * 2 + 0.5)), 0.22, 0.4)


# ── bicho ──────────────────────────────────────────────────────────
def enxame(lista, pai):
    """Marimbondos numa malha só: lista de (ponto, normal, direção, tamanho)."""
    V, F, A, G_ = [], [], [], []

    def gomo(c, ex, r, base_):
        n, k = 7, 5; b = len(V)
        for j in range(k + 1):
            for i in range(n): f, h = math.pi * j / k, 2 * math.pi * i / n; V.append(tuple(c + ex[0] * r[0] * math.cos(f) + ex[1] * r[1] * math.sin(f) * math.cos(h) + ex[2] * r[2] * math.sin(f) * math.sin(h)))
        F.extend([(b + j * n + i, b + j * n + (i + 1) % n, b + (j + 1) * n + (i + 1) % n, b + (j + 1) * n + i) for j in range(k) for i in range(n)])
    for p_, no, di, e in lista:
        no = Vector(no).normalized(); di = Vector(di); di = (di - no * di.dot(no)).normalized(); la = no.cross(di); p_ = Vector(p_) + no * e * 0.24; ex = (di, la, no); gomo(p_ - di * e * 0.62, ex, (e * 0.56, e * 0.25, e * 0.25), 0); gomo(p_ + di * e * 0.12, ex, (e * 0.27, e * 0.21, e * 0.22), 0); gomo(p_ + di * e * 0.47, ex, (e * 0.15, e * 0.18, e * 0.16), 0)
        for s_ in (-1, 1): b = len(A); q0 = p_ + di * e * 0.16 + no * e * 0.20 + la * s_ * e * 0.08; f_ = (-di + la * s_ * 0.55 + no * 0.20).normalized(); w = la * s_; A.extend(tuple(v) for v in (q0, q0 + f_ * e * 0.55 + w * e * 0.20, q0 + f_ * e * 1.15 + w * e * 0.10, q0 + f_ * e * 1.05 - w * e * 0.10, q0 + f_ * e * 0.40 - w * e * 0.06)); G_.append(tuple(range(b, b + 5)))
    malha("vespas", V, F, liso("vespa_c", (0.022, 0.017, 0.012), 0.35, brilho=0.6), True, pai); return malha("vespas_asa", A, G_, liso("vespa_a", (0.30, 0.24, 0.15), 0.4, alfa=0.75, brilho=0.5), False, pai)


def _marimbondo(N, m, q=0):
    """A casa de marimbondo tem quase um metro e desceu até o meio do sótão. De dentro dela pende um braço, e os marimbondos andam nele."""
    m.esconder(N["marimbondo"]); x, y, e = 2.34, 2.92, 3.05; z = forro(x) + 0.02; g = vazio(nome="ninho"); n = marimbondo(x, y, z, e); n.rotation_euler[2] = rad(-14); n.parent = g; rnd = random.Random(31); f = figura("mao", x + 0.05, y - 0.06, z - 0.915 - 0.30, 0, 0); f.rotation_euler = (rad(90), 0, rad(28)); f.scale = (1.22,) * 3; m.novo(f); L_ = []
    for k in range(34): t_ = rnd.uniform(0.16, 0.95); a = rnd.uniform(-math.pi * 1.02, 0.08); r = (0.128 * math.sin(math.pi * min(1, t_ * 0.93 + 0.055)) ** 0.62 * (0.72 + 0.42 * t_) + 0.007) * e; L_.append(((x + r * math.cos(a), y + r * math.sin(a), z - 0.30 * t_ * e), (math.cos(a), math.sin(a), 0.35 - 0.9 * t_), (rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)), rnd.uniform(0.026, 0.034)))
    for k in range(9): L_.append(((x + 0.05 + rnd.uniform(-0.025, 0.025), y - 0.06 - 0.052, z - 0.95 - 0.045 * k), (rnd.uniform(-0.5, 0.5), -1, 0.1), (rnd.uniform(-0.6, 0.6), 0, rnd.choice((-1, 1))), 0.027))
    for k in range(9): L_.append(((x + rnd.uniform(-0.85, 0.85), y - rnd.uniform(0.25, 0.65), z - rnd.uniform(0.25, 1.25)), (rnd.uniform(-0.4, 0.4), -0.5, 1), (rnd.uniform(-1, 1), rnd.uniform(-1, 0.4), 0), 0.030))
    escurece(n, 0.42); escurece(f, 0.55); enxame(L_, g); m.novo(g); clareia(m, g, CAM, 0.20, 1.0, alvo=(x, y, z - 0.45)); clareia(m, f, CAM, 0.34, 1.0, alvo=(x, y, z - 1.1))


def urubu(x, y, z, rz, e, aberto=False, olha=0.0):
    """Urubu: corpo curvado, colarinho, pescoço pelado, bico em gancho. aberto = as duas asas esticadas, como quando se aquece. Frente −Y; de pé tem 0,60 × e."""
    g = vazio(x, y, z, rz, "urubu"); g.scale = (e,) * 3; pn = pano("pena_u", (0.026, 0.025, 0.026), 0.7, 60, 0.2); pl = liso("pele_u", (0.150, 0.135, 0.130), 0.7, brilho=0.3); bi = liso("bico_u", (0.36, 0.32, 0.25), 0.4, brilho=0.5); tromba("corpo_u", [(0, 0.205, 0.165, 0.030), (0, 0.105, 0.235, 0.086), (0, -0.010, 0.315, 0.114), (0, -0.085, 0.395, 0.090), (0, -0.118, 0.460, 0.046)], pn, g, 26, 22, lambda a, t: 1 + 0.05 * math.sin(a * 7 + t * 19)); bola(0.064, 0, -0.112, 0.446, pn, 1.12, 1.0, 0.55, g, "gola_u", 18)
    c = vazio(0, -0.118, 0.460, olha, "cabeca_u", g); tromba("pescoco_u", [(0, 0, -0.015, 0.036), (0, -0.026, 0.048, 0.026), (0, -0.050, 0.086, 0.027)], pl, c, 12, 14); bola(0.037, 0, -0.068, 0.100, pl, 0.84, 1.28, 0.94, c, "cab_u", 18); tromba("bico_u", [(0, -0.100, 0.100, 0.0180), (0, -0.136, 0.096, 0.0140), (0, -0.160, 0.080, 0.0085), (0, -0.163, 0.060, 0.0025)], bi, c, 12, 12); [bola(0.0075, s_ * 0.0265, -0.085, 0.110, liso("olho_u", (0.62, 0.58, 0.48), 0.15, brilho=0.9), pai=c, seg=10) for s_ in (-1, 1)]
    grade("cauda_u", 10, 8, lambda u, v: ((u - 0.5) * (0.075 + 0.13 * v), 0.185 + 0.20 * v, 0.175 - 0.135 * v - 0.02 * abs(u - 0.5) + 0.004 * math.sin(u * 31)), pn, g, 0.008)
    for s_ in (-1, 1):
        vara((s_ * 0.046, -0.020, 0.235), (s_ * 0.052, -0.035, 0.018), 0.0105, pl, g, 10); [vara((s_ * 0.052, -0.035, 0.012), (s_ * 0.052 + dx, -0.035 + dy, 0.006), 0.0070, pl, g, 8) for dx, dy in ((0, -0.075), (-0.038, -0.060), (0.038, -0.060), (0, 0.045))]
        if aberto:
            def asa(u, v, s_=s_): d = max(0.0, (u - 0.42) / 0.58); c_ = (0.23 + 0.13 * math.sin(math.pi * min(1, u * 0.9 + 0.12))) * (1 - 0.30 * d ** 2); c_ *= 1 - (0.10 + 0.42 * d) * abs(math.sin(math.pi * u * 11)) ** 0.7 * (1 if v > 0 else 0); zb = 0.425 + 0.150 * math.sin(math.pi * min(1, u * 0.80 + 0.05)) - 0.05 * u; return s_ * (0.070 + 0.56 * u + 0.07 * v * d), -0.075 + 0.035 * u + 0.055 * v + 0.012 * math.sin(u * 34) * v, zb - c_ * v
            grade("asa_u", 88, 10, asa, pn, g, 0.007); tromba("ombro_u", [(s_ * 0.06, -0.075, 0.425, 0.045), (s_ * 0.24, -0.070, 0.520, 0.030), (s_ * 0.44, -0.058, 0.565, 0.020), (s_ * 0.63, -0.040, 0.500, 0.007)], pn, g, 20, 12)
        else: tromba("asa_f", [(s_ * 0.070, -0.105, 0.425, 0.034), (s_ * 0.112, -0.020, 0.355, 0.080), (s_ * 0.108, 0.100, 0.250, 0.064), (s_ * 0.068, 0.240, 0.140, 0.032), (s_ * 0.048, 0.330, 0.085, 0.007)], pn, g, 22, 16, lambda a, t: 1 + 0.07 * math.sin(a * 5 + t * 23))
    return g


def _urubus(N, m, q=0):
    """Cinco urubus dentro do sótão. O do meio está de asas abertas em cima da luz da lua."""
    for x, y, z, giro, e, ab, ol in ((2.60, 2.78, 0, 0, 1.55, True, 12), (4.70, 3.28, 0.480, 10, 1.18, False, -20), (1.74, 3.46, 0.350, 34, 1.30, False, -34), (2.02, 1.72, 0, 55, 1.30, False, -40), (3.14, 1.58, 0, -62, 1.36, False, 44)): g = urubu(x, y, z, olha_camera(CAM, x, y) + giro, e, ab, ol); m.novo(g); clareia(m, g, CAM, 0.22, 1.0, alvo=(x, y, z + 0.5))


def morcego(x, y, z, rz, e, aberto, pai):
    """Morcego de cabeça para baixo: os pés na viga (z), as orelhas para o chão."""
    g = vazio(x, y, z, rz, "morcego", pai); g.scale = (e,) * 3; pe = liso("pelo_m", (0.050, 0.040, 0.034), 0.9, brilho=0.2); as_ = liso("asa_m", (0.030, 0.026, 0.025), 0.5, brilho=0.5); bola(0.036, 0, 0, -0.105, pe, 0.92, 0.85, 1.75, g, "corpo_m", 16); bola(0.027, 0, -0.008, -0.186, pe, 1, 1, 1, g, "cab_m", 14); bola(0.012, 0, -0.033, -0.192, pe, 1, 1, 0.9, g, "foc_m", 10)
    for s_ in (-1, 1):
        vara((s_ * 0.012, 0, -0.050), (s_ * 0.014, 0, 0.002), 0.0040, pe, g, 6); torno([(0.013, 0), (0.010, 0.022), (0.001, 0.040)], s_ * 0.016, -0.004, -0.198, as_, 10, g, "orelha_m", rx=180); bola(0.0035, s_ * 0.011, -0.032, -0.184, liso("olho_m", (0.55, 0.52, 0.45), 0.1, brilho=1.0), pai=g, seg=8)
        if aberto: P_ = [(0.026, -0.150), (0.085, -0.095), (0.165, -0.180), (0.245, -0.150), (0.315, -0.085), (0.262, -0.070), (0.262, 0.010), (0.205, -0.022), (0.172, 0.026), (0.130, -0.018), (0.090, 0.004), (0.050, -0.030), (0.024, -0.045)]; malha("asa_ab", [(0.030 * s_, 0.004, -0.095)] + [(s_ * a, 0.012 * math.sin(a * 17), b) for a, b in P_], [(0, k, k + 1) for k in range(1, len(P_))], as_, False, g); [vara((s_ * a[0], 0.0, a[1]), (s_ * b[0], 0.002, b[1]), 0.0032, pe, g, 6) for a, b in ((P_[0], P_[1]), (P_[1], P_[2]), (P_[2], P_[4]), (P_[2], P_[6]), (P_[2], P_[8]))]
        else: bola(0.030, s_ * 0.027, -0.006, -0.098, as_, 0.62, 1.05, 2.7, g, "asa_fe", 14)
    return g


def _morcegos(N, m, q=0):
    """Treze morcegos pendurados nas duas vigas do meio. Uns abrem as asas, os outros olham."""
    pai = vazio(nome="morcegos"); rnd = random.Random(7); PO = [(x, CAIBROS[3] + 0.063, 1.18) for x in (2.27, 2.47, 2.70, 2.91, 3.10, 3.27)] + [(x, CAIBROS[5] + 0.063, 1.15) for x in (2.24, 2.42, 2.60, 2.79, 2.96, 3.12, 3.28)]
    for i, (x, y, e) in enumerate(PO): morcego(x, y, 2.268, olha_camera(CAM, x, y) + rnd.uniform(-22, 22), e, (i * 3 + int(q)) % 4 == 0, pai)
    m.novo(pai); clareia(m, pai, CAM, 0.10, 1.0, alvo=(2.75, 2.4, 2.1))


# ── na janela ──────────────────────────────────────────────────────
def _ladrao(N, m, q=0):
    """Um homem de roupa escura dobrado por cima da beira da janela redonda: a metade de cima dele está para dentro."""
    m.mover(N["folha"], (0, 0, 0), (0, 0, -84)); f = figura("ladrao_dobrado", 2.74, 4.965, 1.315, 3); m.novo(f); clareia(m, f, CAM, 0.42, 1.0, alvo=(2.74, 4.7, 1.0))


def _sombra_lua(N, m, q=0):
    """Na luz que a lua joga no assoalho passa a sombra de alguém, alto, de braços compridos. Na janela não tem ninguém."""
    f = figura("vulto", 2.79 + 0.64 * q, 5.62, 0.44, 8 * q); m.novo(f)
    for o in filhos(f): o.visible_camera = False; o.visible_glossy = False


def _terra(N, m, q=0):
    """A janela redonda dá para terra: o sótão está enterrado. A terra já entrou e fez um monte embaixo dela. A lua sumiu."""
    m.luz(N["lua"], 0.0); m.luz(N["ceu"], 0.0); m.mover(N["folha"], (0, 0, 0), (0, 0, -84)); m.esconder(N["noite"]); cx, cz, r = OCULO; te = foto_mat("terra_sot", IMG("terra"), None, "UV", "FLAT", 1.25, 0.95); g = vazio(nome="terra_g"); rnd = random.Random(12); fa = [rnd.uniform(0, 6) for _ in range(6)]; on = lambda a, b: math.sin(a * 13 + fa[0]) * math.sin(b * 11 + fa[1]) + 0.6 * math.sin(a * 29 + fa[2]) * math.sin(b * 31 + fa[3]) + 0.4 * math.sin(a * 57 + fa[4]) * math.sin(b * 61 + fa[5])
    grade("terra_p", 50, 50, lambda u, v: (cx + (u - 0.5) * 1.02, P + 0.105 - 0.085 * max(0, 0.45 - v) + 0.014 * on(u, v), cz + (v - 0.5) * 1.02), te, g)

    def monte(u, v): x = cx + (u - 0.5) * 1.70; d = v ** 1.3 * 1.05; h = (1.02 * math.exp(-((x - cx) / 0.185) ** 2 / 2) * math.exp(-(d / 0.20) ** 1.4) + 0.40 * math.exp(-((x - cx) / 0.33) ** 2 / 2) * math.exp(-(d / 0.42) ** 1.7)) ; return (x + 0.02 * on(v, u), P - 0.004 - d + 0.02 * on(u * 1.3, v), max(-0.012, h + 0.020 * on(u * 1.7, v * 1.4) * min(1, h * 9) - 0.010))
    grade("terra_m", 90, 70, monte, te, g); [bola(rnd.uniform(0.012, 0.034), cx + rnd.gauss(0, 0.30), P - 0.45 - abs(rnd.gauss(0, 0.32)), 0.008, te, 1.2, 1, 0.8, g, "torrao", 8) for _ in range(34)]; m.novo(g)


# ── o que anda sozinho ─────────────────────────────────────────────
def _bolas_ar(N, m, q=0):
    """As doze bolas saíram da caixa e estão paradas no ar, na forma da árvore, com a estrela na ponta."""
    B = N["bolas"]["bolas"]; m.esconder(*B); m.esconder(N["natal"]["estrela"]); x, y = 2.52, 2.36; a = rad(olha_camera(CAM, x, y)); g = vazio(nome="arvore_ar"); cor = [liso("bola_clara", (0.60, 0.60, 0.58), 0.16, 0.25, brilho=0.8), liso("bola_escura", (0.075, 0.018, 0.020), 0.14, 0.1, brilho=0.9), liso("bola_media", (0.27, 0.20, 0.075), 0.16, 0.2, brilho=0.8)]; i = 0
    for z, us in ((1.52, (0,)), (1.22, (-0.17, 0.17)), (0.90, (-0.405, -0.135, 0.135, 0.405)), (0.56, (-0.60, -0.30, 0, 0.30, 0.60))):
        for u in us: b = vazio(x + math.cos(a) * u, y + math.sin(a) * u + 0.05 * math.sin(i * 2.1), z + 0.022 * math.sin(2 * math.pi * q / 3 + i * 1.7), 0, "bola_ar", g); bola(0.096, 0, 0, 0, cor[(0, 1, 2, 0, 2, 1, 0, 1, 2, 0, 1, 2)[i]], pai=b, seg=32); torno([(0.026, 0), (0.026, 0.026), (0.001, 0.028)], 0, 0, 0.091, M("latao"), 16, b); b.rotation_euler = (rad((i * 37) % 24 - 12), rad((i * 61) % 24 - 12), 0); i += 1
    es = repete(N["natal"]["estrela"], x, y, 1.84 + 0.022 * math.sin(2 * math.pi * q / 3), math.degrees(a), 2.2); [setattr(o, "hide_render", False) for o in [es] + filhos(es)]; es.parent = g; m.novo(g)


def _tv(N, m, q=0):
    """Uma televisão ligada na frente da câmera. Ela mostra este sótão visto daqui, agora, com alguém em pé no meio. No sótão não tem ninguém."""
    x, y = 2.50, 1.98; T = televisao(x, y, olha_camera(CAM, x, y)); m.novo(T["g"]); liga_tv(m, T, "r7_sotao_tv.png", 10, 1.0)


ANOM = {"sot_alcapao": _alcapao, "sot_janela": _janela, "sot_bau": _bau, "sot_lencol": _lencol, "sot_manequim": _manequim, "ela_sotao": _ela, "sot_mala_treze": _mala_treze, "sot_torre": _torre, "sot_malas_sumiram": _malas_sumiram,
        "sot_gramofone": _gramofone, "sot_gaiola": _gaiola, "sot_cabeca_gaiola": _cabeca_gaiola, "sot_bonecas": _bonecas, "sot_boneca_grande": _boneca_grande,
        "sot_papai_noel": _papai_noel, "sot_presente": _presente, "sot_projetor": _projetor, "sot_folia": _folia, "sot_caixa_rosto": _caixa_rosto, "sot_corneta": _corneta, "sot_berco_mao": _berco_mao, "sot_valsa": _valsa, "sot_maquina": _maquina,
        "sot_embala": _embala, "sot_lavador": _lavador, "sot_farda": _farda, "sot_cabecas": _cabecas,
        "sot_poltrona": _poltrona, "sot_assoalho": _assoalho, "sot_espelho": _espelho, "sot_marimbondo": _marimbondo, "sot_urubus": _urubus, "sot_morcegos": _morcegos, "sot_sombra_lua": _sombra_lua, "sot_terra": _terra,
        "sot_bolas_ar": _bolas_ar, "sot_tv": _tv}
NOITES = {k: [3] for k in ANOM}
Q = lambda n: [round(k / (n - 1), 3) for k in range(n)]
QUADROS = {"sot_alcapao": Q(10), "sot_janela": Q(9), "sot_bau": Q(10), "sot_lencol": Q(6), "sot_manequim": Q(9), "ela_sotao": [0, 1], "sot_gramofone": [-38, -28, -19, -9, 0, 9, 19, 28, 38], "sot_gaiola": [-9, -7, -5, -3, -1, 1, 3, 5, 7, 9], "sot_bonecas": Q(9),
           "sot_projetor": [0, 1, 2, 3], "sot_berco_mao": [-7, -4.2, -1.4, 1.4, 4.2, 7], "sot_valsa": [0, 1, 2, 3, 4, 5, 6, 7], "sot_maquina": [0, 1, 2, 3],
           "sot_poltrona": Q(8), "sot_assoalho": Q(10), "sot_espelho": [0, 0.5, 1], "sot_sombra_lua": [-1, -0.7, -0.4, -0.1, 0.2, 0.5, 0.8], "sot_bolas_ar": [0, 1, 2], "sot_morcegos": [0, 1, 2, 3]}
PODE = [("bau", "olavo_bau"), ("cabeca_m", "gaiola")]
