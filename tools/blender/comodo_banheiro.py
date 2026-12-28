"""CAM 6 · Banheiro. 3,0 × 3,4 × 3,1 m. Feito em 1920, mexido nos anos 50 e usado pela Dona Albertina até novembro de 1998.
A porta (parede do fundo, à direita) dá no fim do Corredor, embaixo da câmera dele: por ela se vê o Corredor inteiro, em profundidade.
Parede da esquerda, de perto para longe: pia com o armarinho, três toalhas e cinco vidros, vaso com a caixa alta. Fundo: banheira com a janela em cima, roupão, porta."""
from medo import *

L, P, H = 3.0, 3.4, 3.1
CAM = dict(pos=(2.8, 0.2, 2.9), alvo=(0.8, 2.5), lente=16, inclina=37, ir=42)
PIVO = 0.29
LOCAL = dict(amb=1.0, k=0.18, suave=1.22)
DIA = dict(out=11, media=122)
AZ, FX = 1.35, 1.425                                                                   # onde acaba o azulejo e onde acaba a faixa escura
PORTA = (2.43, 0.74)                                                                   # centro do vão (x) e largura
JAN = (0.68, 0.80, 1.50, 0.92)                                                         # centro (x), largura, peitoril e altura da janela
BAN = (0.80, 3.0)                                                                      # centro da banheira
VAR = (1.61, 2.585, 1.97)                                                              # varão: até que x vai, y, altura
VASO_Y, PIA_Y, PRAT_Y = 2.22, 0.71, 1.46                                               # na parede da esquerda
tx = lambda nome: os.path.join(TEX, "r7_banheiro_%s.png" % nome)


# ── formas ──────────────────────────────────────────────────────────
def oval(a, b, z, cx=0.0, cy=0.0, n=2.0, N=48):
    """Anel oval (superelipse). n = quanto é quadrado (2 = elipse); pode ser uma função dos sinais de x e y, para um lado ser mais quadrado que o outro."""
    o = []
    for k in range(N):
        t = 2 * math.pi * k / N; c, s = math.cos(t), math.sin(t); e = 2 / (n(c, s) if callable(n) else n); o.append((cx + math.copysign(abs(c) ** e, c) * a, cy + math.copysign(abs(s) ** e, s) * b, z))
    return o


def aneis(lista, mat, pai=None, nome="aneis", fecha=(True, True), quina=50):
    """Pele por uma fila de anéis com o mesmo número de pontos."""
    n = len(lista[0]); v = [p for a in lista for p in a]; f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(lista) - 1) for k in range(n)]
    if fecha[0]: f.append(tuple(range(n))[::-1])
    if fecha[1]: f.append(tuple((len(lista) - 1) * n + k for k in range(n)))
    o = malha(nome, v, f, mat, True, pai)
    if quina: e = o.modifiers.new("q", "EDGE_SPLIT"); e.split_angle = rad(quina)
    return o


def metal(): return liso("ban_metal", (0.40, 0.385, 0.35), 0.28, 0.75, brilho=0.6)         # niquelado gasto
def louca(): return liso("ban_louca", (0.76, 0.75, 0.72), 0.16, brilho=0.6)


def volante(pai, x, y, z, eixo="Z", r=0.036, nome="volante"):
    """Torneira de cruzeta: quatro braços com bolinha e o botão de louça no meio. Gira no próprio eixo."""
    g = vazio(x, y, z, 0, nome, pai); c = vazio(0, 0, 0, 0, "cruz", g); c.rotation_euler[0] = rad(90) if eixo == "Y" else 0; m = metal()
    for k in range(4): a = math.pi / 2 * k + math.pi / 4; vara((0, 0, 0), (math.cos(a) * r, math.sin(a) * r, 0), 0.0066, m, c); bola(0.0105, math.cos(a) * r, math.sin(a) * r, 0, m, pai=c, seg=10)
    torno([(0.014, -0.014), (0.016, 0.006), (0.010, 0.012)], 0, 0, 0, m, 14, c); torno([(0.0105, 0.010), (0.009, 0.016), (0.001, 0.018)], 0, 0, 0, louca(), 12, c); return g


# ── a banheira ──────────────────────────────────────────────────────
def banheira(x, y, rz):
    """Banheira de ferro esmaltado de quatro pés: por fora pintada de escuro, por dentro branca, a borda enrolada. A cabeceira redonda é −X; o ralo e as torneiras, +X. Frente = −Y (o lado aberto do cômodo)."""
    g = vazio(x, y, 0, rz, "banheira"); fe = liso("ban_fora", (0.070, 0.078, 0.076), 0.36, brilho=0.5); es = louca(); pe = liso("ban_pes", (0.46, 0.45, 0.42), 0.35, 0.4); A, B = 0.745, 0.365; n = lambda c, s: 3.3 if c > 0 else 2.2
    anel = lambda d, z: oval(A - d, B - d, z, 0.085 * max(0.0, (0.55 - z) / 0.42), 0, n, 72)
    aneis([anel(d, z) for d, z in ((0.036, 0.556), (0.046, 0.51), (0.053, 0.43), (0.072, 0.34), (0.105, 0.26), (0.155, 0.195), (0.23, 0.155), (0.33, 0.140))], fe, g, "casco", (False, True))
    aneis([anel(d, z) for d, z in ((0.034, 0.578), (0.046, 0.560), (0.056, 0.51), (0.066, 0.43), (0.086, 0.34), (0.122, 0.262), (0.175, 0.212), (0.25, 0.186), (0.34, 0.180))], es, g, "cuba", (False, True))
    tubo(oval(A - 0.020, B - 0.020, 0.562, 0, 0, n, 72), 0.024, es, g, "borda", True)
    for sx in (-1, 1):
        for sy in (-1, 1): px, py = 0.045 + sx * 0.50, sy * 0.235; tubo([(px * 0.94, py * 0.90, 0.235), (px * 1.02, py * 1.04, 0.165), (px * 1.05, py * 1.14, 0.095), (px * 1.055, py * 1.18, 0.030)], 0.021, pe, g, "pe"); bola(0.036, px * 1.06, py * 1.20, 0.030, pe, sz=0.80, pai=g, seg=16)
    torno([(0.036, 0), (0.036, 0.003), (0.027, 0.004), (0.026, 0.001)], 0.46, 0, 0.181, metal(), 22, g); torno([(0.025, 0), (0.001, 0.0002)], 0.46, 0, 0.1825, liso("ban_furo", 0.008, 0.9), 18, g)
    return g


def torneiras_banheira(x, z, larg=0.23):
    """As duas torneiras e a bica na parede do fundo, e o cano que sobe para o chuveiro."""
    g = vazio(x, P - 0.012, z, 0, "torneiras_b"); m = metal(); vara((-larg / 2, -0.055, 0), (larg / 2, -0.055, 0), 0.013, m, g, 14); vol = []
    for s in (-1, 1): torno([(0.034, 0), (0.030, 0.008), (0.017, 0.012), (0.017, 0.095)], s * larg / 2, 0, 0, m, 18, g, rx=90); vol.append(volante(g, s * larg / 2, -0.112, 0, "Y", 0.040))
    tubo([(0, -0.055, 0), (0, -0.13, 0.012), (0, -0.205, 0.004), (0, -0.222, -0.050)], 0.0155, m, g, "bica")
    top = 1.96 - z; vara((0, -0.052, 0), (0, -0.052, top - 0.08), 0.0105, m, g, 12); tubo([(0, -0.052, top - 0.09), (0, -0.056, top + 0.045), (0, -0.11, top + 0.07), (0, -0.19, top + 0.055), (0, -0.21, top - 0.01)], 0.0105, m, g)
    ch = vazio(0, -0.21, top - 0.02, 0, "chuveiro", g); torno([(0.012, 0.02), (0.020, 0.0), (0.072, -0.030), (0.078, -0.042), (0.074, -0.046), (0.001, -0.044)], 0, 0, 0, m, 26, ch); caixa(0.05, 0.05, 0.012, 0, -0.026, 0.62, m, 0.003, pai=g); return dict(g=g, volantes=vol, chuveiro=ch)


def cortina_ban(x0, y, comp, topo, abre):
    """Cortina presa por argolas: o pano é uma sanfona que nasce em x0 e corre pelo varão. `corre(C, f)` põe a ponta em x0 + comp·f."""
    g = vazio(x0, y, topo, 0, "cortina"); np_ = 7; rnd = random.Random(8); fas = [rnd.uniform(-1, 1) for _ in range(np_ + 2)]

    def f(u, v):
        s = u * np_; i = int(s); t = s - i; q = fas[i] * (1 - t) + fas[min(i + 1, np_ + 1)] * t; am = (0.030 + 0.016 * v) * (1 + 0.30 * q); return ((u + 0.006 * q * v) * comp, am * math.sin(2 * math.pi * s + 0.9 * q * v) + 0.010 * math.sin(4 * v + 3 * u) * v, -0.034 - 1.74 * v)
    p = grade("pano_cortina", np_ * 16, 14, f, foto_mat("ban_cortina", tx("cortina"), None, "UV", "FLAT", 1.0, 0.8), g, 0.003); u = p.data.uv_layers[0].data; [setattr(q, "uv", (q.uv[0], 1 - q.uv[1])) for q in u]
    ar = [tubo([(0, 0.024 * math.cos(a), 0.024 * math.sin(a) - 0.0073) for a in [2 * math.pi * i / 14 for i in range(14)]], 0.0042, metal(), g, "argola", True, 3) for _ in range(np_ + 1)]; C = dict(g=g, pano=p, argolas=ar, comp=comp, f=abre); corre(C, abre); return C


def corre(C, f, m=None):
    """Põe a cortina em f (ABRE = recolhida; 1 = fechada). Com m (Muda), dá para desfazer."""
    if m: m.escala(C["pano"], (f, 1, 1))
    else: C["pano"].scale = (f, 1, 1)
    for k, a in enumerate(C["argolas"]):
        x = C["comp"] * f * k / (len(C["argolas"]) - 1)
        if m: m.mover(a, (x - a.location.x, 0, 0))
        else: a.location = (x, 0, 0)


# ── janela, pia, armarinho, vaso ────────────────────────────────────
def janela_folhas(pos, larg, alt, z, noite=0.17, fora=(0, 0, 1, 1)):
    """Janela de duas folhas na parede do fundo, pintada de branco. Cada folha gira na sua dobradiça, para dentro."""
    g = vazio(pos, P, z, 0, "janela"); m = madeira("ban_esquadria", (0.56, 0.545, 0.50), (0.42, 0.405, 0.365), rugos=0.55); fo = []
    for s in (-1, 1): caixa(0.075, 0.17, alt + 0.10, s * (larg / 2 + 0.0375), 0.05, -0.05, m, 0.006, pai=g)
    caixa(larg + 0.24, 0.19, 0.075, 0, 0.045, alt, m, 0.008, pai=g); caixa(larg + 0.26, 0.25, 0.045, 0, 0.025, -0.045, m, 0.008, pai=g); lw = larg / 2
    for s in (-1, 1):
        q = vazio(s * lw, 0.015, 0, 0, "folha_j", g); c = lambda a: -s * a; [caixa(0.046, 0.034, alt - 0.012, c(a), 0, 0.006, m, 0.004, pai=q) for a in (0.024, lw - 0.024)]; [caixa(lw - 0.09, 0.032, h, c(lw / 2), 0, zz, m, 0.004, pai=q) for zz, h in ((0.006, 0.070), (alt * 0.60, 0.028), (alt - 0.056, 0.050))]
        v = plano(lw - 0.07, alt - 0.10, c(lw / 2), 0, alt / 2, M("vidro"), 90, 0, q, "vidro_j"); v.visible_shadow = False; fo.append(q)
        if s > 0: caixa(0.020, 0.016, 0.16, c(lw - 0.024), -0.024, alt * 0.40, M("latao"), 0.003, pai=q); bola(0.015, c(lw - 0.024), -0.042, alt * 0.40 + 0.08, M("latao"), pai=q, seg=12)
    ceu = plano(1.46, 1.56, -0.62, 0.95, alt / 2 - 0.26, fora_mat(noite, (0.45, 0.52, 0.66), "out", fora, "fora_muro.png"), 90, 0, g, "vidraca"); ceu.lightgroup = "out"; ceu.visible_shadow = False
    return dict(g=g, folhas=fo, ceu=ceu)


def pia(y):
    """Lavatório de coluna: aba com as duas torneiras, cuba oval e o ralo de cruz. No grupo, a frente é −Y e a parede fica em +0,23."""
    g = vazio(0.23, y, 0, 90, "pia"); lo = louca(); zt = 0.83; n = lambda c, s: 6.0 if s > 0 else 2.7; W, D = 0.295, 0.23
    fora = [oval(W * k, D * k, z, 0, 0.23 * (1 - k), n) for k, z in ((0.34, 0.63), (0.52, 0.665), (0.80, 0.72), (0.955, 0.765), (0.99, 0.785), (1.0, 0.815), (0.992, zt - 0.004), (0.972, zt))]
    cuba = [oval(a, b, z, 0, cy, 2.2) for a, b, cy, z in ((0.222, 0.143, -0.045, zt), (0.214, 0.135, -0.045, zt - 0.005), (0.206, 0.128, -0.042, zt - 0.030), (0.186, 0.114, -0.034, zt - 0.075), (0.145, 0.088, -0.018, zt - 0.112), (0.085, 0.055, 0.002, zt - 0.128), (0.030, 0.030, 0.012, zt - 0.131))]
    aneis(fora + cuba, lo, g, "bacia_p", (True, True), 60)
    aneis([oval(a, b, z, 0, 0.075, 3.2) for a, b, z in ((0.150, 0.125, 0), (0.150, 0.125, 0.035), (0.118, 0.100, 0.060), (0.092, 0.080, 0.13), (0.084, 0.074, 0.32), (0.092, 0.082, 0.50), (0.118, 0.105, 0.64), (0.135, 0.120, 0.69))], lo, g, "coluna")
    r = vazio(0, 0.012, zt - 0.1305, 0, "ralo_p", g); torno([(0.033, 0), (0.033, 0.004), (0.024, 0.005), (0.023, 0.001)], 0, 0, 0, metal(), 22, r); torno([(0.0235, 0), (0.001, 0.0002)], 0, 0, 0.0018, liso("ban_furo", 0.008, 0.9), 18, r); [caixa(0.046, 0.0045, 0.003, 0, 0, 0.002, metal(), 0, rz=a, pai=r) for a in (0, 90)]
    to = []
    for s in (-1, 1):
        t = vazio(s * 0.105, 0.150, zt, 0, "torneira", g); m = metal(); torno([(0.025, 0), (0.024, 0.007), (0.014, 0.013), (0.013, 0.050), (0.017, 0.056), (0.017, 0.068), (0.009, 0.074), (0.008, 0.088)], 0, 0, 0, m, 18, t); tubo([(0, 0, 0.040), (-s * 0.006, -0.045, 0.058), (-s * 0.012, -0.090, 0.050), (-s * 0.013, -0.098, 0.018)], 0.0095, m, t, "bico"); to.append(dict(g=t, volante=volante(t, 0, 0, 0.094, "Z", 0.034)))
    return dict(g=g, torneiras=to, ralo=r, topo=zt)


def armarinho(y, z, w=0.46, h=0.60, d=0.13):
    """Armarinho de parede com espelho na porta. A dobradiça é à esquerda de quem se olha: aberta, a câmera vê o lado de dentro."""
    g = vazio(0, y, z, 90, "armarinho"); m = madeira("ban_branca", (0.60, 0.585, 0.54), (0.46, 0.445, 0.40), rugos=0.5); de = liso("ban_dentro", (0.30, 0.29, 0.27), 0.8); e = 0.016
    for s in (-1, 1): caixa(e, d, h, s * (w - e) / 2, -d / 2, 0, m, 0.002, pai=g)
    for zz in (0, h - e): caixa(w, d, e, 0, -d / 2, zz, m, 0.002, pai=g)
    caixa(w - 2 * e, 0.006, h - 2 * e, 0, -0.004, e, de, 0, pai=g); caixa(w + 0.06, d + 0.045, 0.024, 0, -d / 2 - 0.0225, h, m, 0.008, pai=g); caixa(w + 0.03, d + 0.025, 0.020, 0, -d / 2 - 0.0125, -0.020, m, 0.006, pai=g); pr = [caixa(w - 2 * e, d - 0.025, 0.010, 0, -d / 2 + 0.008, zz, de, 0, pai=g) for zz in (h * 0.36, h * 0.68)]
    pi = vazio(-w / 2, -d - 0.002, 0, 0, "porta_a", g); b = 0.044; [caixa(b, 0.022, h, xx, -0.011, 0, m, 0.005, pai=pi) for xx in (b / 2, w - b / 2)]; [caixa(w - 2 * b, 0.022, b, w / 2, -0.011, zz, m, 0.005, pai=pi) for zz in (0, h - b)]; caixa(w - 2 * b, 0.006, h - 2 * b, w / 2, -0.004, b, de, 0, pai=pi)
    es = plano(w - 2 * b, h - 2 * b, w / 2, -0.0085, h / 2, liso("ban_espelho", (0.66, 0.67, 0.68), 0.025, 1.0), 90, 0, pi, "espelho"); bola(0.013, w - b / 2, -0.032, h * 0.40, M("latao"), pai=pi, seg=12)
    return dict(g=g, porta=pi, espelho=es, prat=pr)


def vaso(x, y, rz):
    """Vaso de louça com assento e tampa de madeira escura. A tampa e o assento giram atrás. Encosta na parede em +Y (0,36 do centro)."""
    g = vazio(x, y, 0, rz, "vaso"); lo = louca(); cy = -0.050
    aneis([oval(a, b, z, 0, c, 2.3) for a, b, z, c in ((0.120, 0.170, 0, 0.030), (0.120, 0.170, 0.022, 0.030), (0.098, 0.145, 0.040, 0.030), (0.088, 0.130, 0.12, 0.024), (0.098, 0.142, 0.18, 0.006), (0.134, 0.182, 0.25, -0.022), (0.168, 0.220, 0.32, cy), (0.182, 0.236, 0.368, cy), (0.186, 0.240, 0.392, cy), (0.178, 0.232, 0.402, cy), (0.150, 0.202, 0.402, cy), (0.140, 0.190, 0.388, cy), (0.118, 0.160, 0.32, cy + 0.01), (0.084, 0.112, 0.25, cy + 0.02), (0.048, 0.064, 0.215, cy + 0.03), (0.010, 0.012, 0.210, cy + 0.03))], lo, g, "bacia_v")
    torno([(0.074, 0), (0.001, 0.0003)], 0, cy + 0.02, 0.238, agua(), 24, g).scale = (1, 1.3, 1); caixa(0.150, 0.13, 0.12, 0, 0.215, 0.272, lo, 0.03, pai=g); cil(0.030, 0.10, 0, 0.255, 0.345, lo, "Y", 18, pai=g)
    m = madeira("ban_assento", (0.125, 0.066, 0.036), (0.060, 0.031, 0.018), 0, 0.30); yp = 0.180; a_ = vazio(0, yp, 0.404, 0, "assento", g); t = vazio(0, yp, 0.428, 0, "tampa", g); c = cy - yp
    aneis([oval(*q, 0, c, 2.3) for q in ((0.188, 0.242, 0), (0.190, 0.244, 0.012), (0.182, 0.236, 0.022), (0.126, 0.168, 0.022), (0.118, 0.160, 0.012), (0.120, 0.162, 0), (0.188, 0.242, 0))], m, a_, "assento_m", (False, False))
    aneis([oval(*q, 0, c, 2.3) for q in ((0.186, 0.240, 0), (0.190, 0.244, 0.006), (0.186, 0.240, 0.016), (0.150, 0.200, 0.021), (0.060, 0.080, 0.024), (0.004, 0.005, 0.0245))], m, t, "tampa_m"); [cil(0.011, 0.05, s * 0.075, 0.012, 0.008, M("latao"), "X", 10, pai=g_) for g_ in (t,) for s in (-1, 1)]
    return dict(g=g, assento=a_, tampa=t)


def caixa_dagua(y, z=1.92, lado=1):
    """Caixa de descarga alta, de louça, em duas mãos-francesas; o cano desce até o vaso e a correntinha pende da alavanca (lado = +1: para o fundo)."""
    g = vazio(0, y, z, 90, "caixa_agua"); lo = louca(); fe = liso("ban_ferro", (0.050, 0.048, 0.046), 0.5, 0.4); ch = liso("ban_chumbo", (0.135, 0.132, 0.125), 0.45, 0.5)
    caixa(0.46, 0.18, 0.28, 0, -0.105, 0, lo, 0.022, pai=g); caixa(0.35, 0.012, 0.16, 0, -0.194, 0.058, lo, 0.008, pai=g); caixa(0.50, 0.215, 0.034, 0, -0.110, 0.278, lo, 0.012, pai=g)
    for s in (-1, 1): caixa(0.022, 0.010, 0.24, s * 0.17, -0.005, -0.25, fe, 0.002, pai=g); caixa(0.022, 0.20, 0.012, s * 0.17, -0.105, -0.012, fe, 0.002, pai=g); tubo([(s * 0.17, -0.010, -0.21), (s * 0.17, -0.030, -0.11), (s * 0.17, -0.10, -0.060), (s * 0.17, -0.185, -0.014)], 0.008, fe, g)
    torno([(0.036, -0.03), (0.036, 0), (0.024, 0.002)], 0, -0.095, -0.002, ch, 18, g); vara((0, -0.095, -0.02), (0, -0.095, -z + 0.38), 0.0215, ch, g, 18); tubo([(0, -0.095, -z + 0.40), (0, -0.095, -z + 0.345), (0, -0.115, -z + 0.345), (0, -0.165, -z + 0.345)], 0.0215, ch, g); [torno([(0.027, 0), (0.027, 0.025)], 0, -0.095, zz, ch, 18, g) for zz in (-0.55, -1.25)]
    vara((-lado * 0.18, -0.03, 0.29), (-lado * 0.18, -0.03, H - z), 0.009, ch, g, 10); vara((lado * 0.02, -0.105, 0.335), (lado * 0.325, -0.125, 0.345), 0.0075, fe, g); torno([(0.012, 0), (0.012, 0.05)], lado * 0.02, -0.105, 0.30, fe, 12, g)
    c = vazio(lado * 0.318, -0.125, 0.342, 0, "corrente", g); comp = 0.64; el = liso("ban_elo", (0.52, 0.51, 0.48), 0.4, 0.3, brilho=0.6); vara((0, 0, 0), (0, 0, -comp), 0.0036, el, c, 6); [bola(0.0088, 0, 0, -0.012 - 0.027 * k, el, sz=1.2, pai=c, seg=8) for k in range(int(comp / 0.027))]
    torno([(0.005, 0), (0.017, -0.012), (0.021, -0.036), (0.015, -0.074), (0.021, -0.104), (0.014, -0.124), (0.001, -0.128)], 0, 0, -comp, lo, 16, c); return dict(g=g, corrente=c)


# ── panos ───────────────────────────────────────────────────────────
def toalha(x, y, z, mat, larg=0.25, alt=0.64, semente=1, rz=0, pai=None):
    """Toalha pendurada pela alça: o pano sai junto do gancho, cai pelos lados e abre embaixo. Pivô no gancho; a frente é −Y."""
    g = vazio(x, y, z, rz, "toalha", pai); rnd = random.Random(semente); a, b, k = rnd.uniform(0, 6), rnd.uniform(-0.3, 0.3), rnd.choice((2.5, 3.0, 3.5))

    def f(u, v):
        s = 2 * u - 1; ab = min(1.0, v / 0.34); w = 0.020 + (larg / 2 - 0.020) * (1 - (1 - ab) ** 1.9) * (0.90 + 0.10 * v); cai = 0.075 * abs(s) ** 1.4 * (1 - 0.45 * v); pr = (0.010 + 0.017 * ab) * math.sin(k * math.pi * s + a + b * v)
        return (s * w + 0.010 * math.sin(3 * v + a) * v, -0.036 - 0.012 * ab + pr, 0.010 - alt * v - cai - 0.012 * math.sin(k * math.pi * s + a) * v)
    grade("pano_toalha", 40, 26, f, mat, g, 0.007); return g


def roupao(x, y, z, rz):
    """Roupão de flanela escura no prego, de gola, punhos e cinto claros. Pivô no prego; a frente é −Y."""
    g = vazio(x, y, z, rz, "roupao"); c = pano("ban_roupao", (0.150, 0.145, 0.165), 0.5, 60, 0.3); e = pano("ban_gola", (0.60, 0.575, 0.53), 0.5, 60, 0.2); Y0 = -0.112

    def pele(a, v, fora=0.0):
        o = min(1.0, v / 0.11); w = 0.030 + 0.105 * o ** 0.6 - 0.014 * math.sin(math.pi * min(1, v * 1.7)) + 0.035 * v; dp = 0.030 + 0.030 * o ** 0.7 + 0.022 * v; pr = 0.011 * math.sin(a * 6 + v * 3) * v + fora
        return ((w + pr) * math.cos(a), Y0 + (dp + pr) * math.sin(a), -1.06 * v - 0.060 * abs(math.cos(a)) * o), w

    def frente(px, v, fora=0.005): return pele(-math.acos(max(-0.97, min(0.97, px / pele(0, v)[1]))), v, fora)[0]      # o ponto da frente do roupão que fica nesse x
    grade("roupao_c", 72, 28, lambda u, v: pele(2 * math.pi * (u + 0.25) + math.pi, v)[0], c, g, 0.010)
    for s in (-1, 1):
        tubo([(s * 0.085, Y0, -0.075), (s * 0.150, Y0 - 0.005, -0.150), (s * 0.172, Y0 - 0.015, -0.36), (s * 0.166, Y0 - 0.030, -0.60)], 0.040, c, g, "manga"); torno([(0.040, 0), (0.046, 0.004), (0.046, 0.070), (0.040, 0.075)], s * 0.166, Y0 - 0.0305, -0.665, e, 18, g, rx=-3)
        vm = 0.985 if s > 0 else 0.44; cx = lambda v, s=s: s * (0.010 + 0.052 * math.sin(math.pi * min(1.0, v / 0.44) ** 0.62) + 0.020 * max(0.0, 1 - v / 0.05))
        grade("gola", 4, 30, lambda u, t, s=s, vm=vm, cx=cx: frente(cx(t * vm) + (u - 0.5) * (0.044 if t * vm < 0.44 else 0.030), t * vm, 0.007 if s > 0 else 0.005), e, g, 0.004)
        tubo([frente(s * 0.004, 0.47, 0.020), frente(s * 0.020, 0.51, 0.018), frente(s * 0.030, 0.60, 0.012), frente(s * 0.034, 0.72 + 0.03 * s, 0.012)], 0.0095, e, g, "cinto")
    grade("cinto_c", 56, 2, lambda u, t: pele(2 * math.pi * u, 0.455 + 0.034 * t, 0.007)[0], e, g, 0.003); q = frente(0, 0.47, 0.014); bola(0.019, *q, e, sy=0.6, pai=g, seg=12)
    grade("bolso", 6, 6, lambda u, t: frente(0.050 + 0.075 * u, 0.60 + 0.085 * t, 0.006), c, g, 0.004); grade("vivo", 6, 1, lambda u, t: frente(0.048 + 0.079 * u, 0.592 + 0.014 * t, 0.009), e, g, 0.003); return g


def dobrada(x, y, z, rz, mat, w=0.28, d=0.20, h=0.056, pai=None, barra=None):
    """Toalha dobrada: duas voltas de pano, de quinas redondas, com a barra de outra cor atravessada."""
    g = vazio(x, y, z, rz, "dobrada", pai)
    for k in range(2):
        c = caixa(w - 0.006 * k, d - 0.008 * k, h / 2 - 0.001, 0, 0.003 * k, h / 2 * k, mat, h / 4.4, pai=g); c.modifiers[0].segments = 4
        if barra: [caixa(b, d - 0.008 * k + 0.0016, h / 2 + 0.0004, a, 0.003 * k, h / 2 * k - 0.0003, barra, h / 4.4, pai=g) for a, b in ((-w * 0.33, 0.026), (-w * 0.33 + 0.034, 0.009))]
    return g


def tapete_ban(x, y, rz, w=0.74, d=0.46):
    m = foto_mat("ban_tapete", tx("tapete"), None, "UV", "FLAT", 1.0, 0.98, rel=0.3); g = tapete(x, y, w, d, m, rz, 0.007, 0.003); g.name = "tapetinho"; f = pano("franja_b", (0.58, 0.56, 0.50), 0.2, 100, 0.3)
    [tubo([(s * w / 2, (k / 21 - 0.5) * (d - 0.02), 0.004), (s * (w / 2 + 0.045), (k / 21 - 0.5) * (d - 0.02) + 0.005 * math.sin(k * 5), 0.001)], 0.0045, f, g, "franja", res=2) for s in (-1, 1) for k in range(22)]; return g


def chinelo(x, y, rz, z=0.0):
    """Chinelo de feltro da Dona Albertina (o mesmo do quarto dela)."""
    g = vazio(x, y, z, rz, "chinelo"); p = pano("ban_feltro", (0.60, 0.565, 0.52), 0.4, 90, 0.3); q = pano("ban_feltro_e", (0.10, 0.092, 0.095), 0.4, 90, 0.2)

    def sola(u, v): w = (0.042 + 0.012 * math.sin(math.pi * min(1, v * 1.15)) + 0.006 * (v > 0.6)) * math.sqrt(max(0.0, 1 - abs(2 * v - 1) ** 7)) + 0.02 * 0.6; return ((u - 0.5) * 2 * w, (0.5 - v) * 0.26, 0.018)
    grade("sola", 10, 28, sola, p, g, 0.020)

    def peito(u, v): t = 0.5 + 0.44 * v; a = math.pi * u; w = 0.057 * math.sqrt(max(0.02, 1 - abs(2 * t - 1) ** 5)); return (-math.cos(a) * w, (0.5 - t) * 0.26, 0.020 + math.sin(a) * 0.055 * (1 - 0.55 * v))
    grade("peito", 16, 10, peito, q, g, 0.007); return g


# ── miudezas ────────────────────────────────────────────────────────
def vidro_frasco(k, x, y, z, pai=None):
    """Os cinco vidros, um de cada feitio: colônia alta, perfume de pera, remédio de rótulo, facetado com rolha, leite de magnésia."""
    g = vazio(x, y, z, 0, "vidro%d" % (k + 1), pai); br = lambda n, c: liso("frasco_" + n, c, 0.10, brilho=0.8); pr = liso("tampa_preta", 0.022, 0.4); pa = M("papel")
    if k == 0: torno([(0.028, 0), (0.031, 0.004), (0.031, 0.150), (0.022, 0.172), (0.012, 0.182), (0.012, 0.196)], 0, 0, 0, br("mel", (0.30, 0.24, 0.13)), 20, g); torno([(0.017, 0.194), (0.017, 0.226), (0.001, 0.228)], 0, 0, 0, M("latao"), 16, g); torno([(0.0316, 0.045), (0.0316, 0.110)], 0, 0, 0, pa, 20, g)
    if k == 1:
        torno([(0.024, 0), (0.046, 0.020), (0.054, 0.048), (0.044, 0.078), (0.018, 0.092), (0.014, 0.100)], 0, 0, 0, br("roxo", (0.040, 0.036, 0.050)), 24, g); torno([(0.017, 0.098), (0.017, 0.116), (0.008, 0.122), (0.008, 0.130), (0.001, 0.131)], 0, 0, 0, M("latao"), 14, g)
        tubo([(0.012, -0.004, 0.110), (0.045, -0.014, 0.116), (0.066, -0.020, 0.096)], 0.0045, pr, g); bola(0.021, 0.074, -0.022, 0.078, liso("pera", (0.50, 0.44, 0.42), 0.5), sz=1.25, pai=g, seg=14)
    if k == 2: torno([(0.033, 0), (0.036, 0.004), (0.036, 0.112), (0.028, 0.128), (0.014, 0.138), (0.014, 0.150)], 0, 0, 0, br("ambar", (0.050, 0.026, 0.012)), 20, g); torno([(0.019, 0.148), (0.019, 0.172), (0.001, 0.173)], 0, 0, 0, M("louca"), 16, g); torno([(0.0366, 0.022), (0.0366, 0.092)], 0, 0, 0, pa, 20, g); [torno([(0.0370, a), (0.0370, a + b)], 0, 0, 0, pr, 20, g) for a, b in ((0.070, 0.008), (0.052, 0.004), (0.040, 0.004))]
    if k == 3: caixa(0.076, 0.050, 0.092, 0, 0, 0, br("claro", (0.52, 0.53, 0.52)), 0.012, pai=g); caixa(0.050, 0.003, 0.045, 0, -0.0258, 0.022, pr, 0, pai=g); torno([(0.015, 0.090), (0.013, 0.106), (0.018, 0.110)], 0, 0, 0, br("claro", (0.52, 0.53, 0.52)), 14, g); bola(0.025, 0, 0, 0.132, pr, pai=g, seg=16)
    if k == 4: torno([(0.031, 0), (0.034, 0.005), (0.034, 0.098), (0.024, 0.118), (0.015, 0.126), (0.015, 0.134)], 0, 0, 0, liso("magnesia", (0.74, 0.74, 0.73), 0.3, brilho=0.5), 20, g); torno([(0.021, 0.132), (0.021, 0.160), (0.001, 0.161)], 0, 0, 0, pr, 16, g)
    return g


def prateleira(y, z, w=0.76):
    """Prateleira de madeira com três ganchos embaixo e, em cima, os cinco vidros. No grupo, a parede é y = 0 e a frente, −Y."""
    g = vazio(0, y, z, 90, "prateleira"); m = madeira("ban_prat", (0.115, 0.066, 0.038), (0.055, 0.03, 0.018), 0, 0.45); caixa(w, 0.150, 0.022, 0, -0.075, 0, m, 0.004, pai=g); caixa(w - 0.04, 0.018, 0.085, 0, -0.009, -0.125, m, 0.004, pai=g); gx = (-0.25, 0.0, 0.25)
    for s in (-1, 1): caixa(0.020, 0.115, 0.022, s * (w / 2 - 0.05), -0.058, -0.022, m, 0.003, pai=g); caixa(0.020, 0.018, 0.13, s * (w / 2 - 0.05), -0.009, -0.13, m, 0.003, pai=g); tubo([(s * (w / 2 - 0.05), -0.014, -0.115), (s * (w / 2 - 0.05), -0.045, -0.095), (s * (w / 2 - 0.05), -0.095, -0.045), (s * (w / 2 - 0.05), -0.108, -0.012)], 0.008, m, g)
    [(torno([(0.017, 0), (0.014, 0.006)], a, -0.018, -0.080, M("latao"), 14, g, rx=90), tubo([(a, -0.018, -0.080), (a, -0.050, -0.092), (a, -0.066, -0.078), (a, -0.066, -0.056)], 0.0058, M("latao"), g), bola(0.0095, a, -0.066, -0.054, M("latao"), pai=g, seg=10)) for a in gx]
    return g, gx


def copo_escovas(x, y, z, pai):
    """Copo esmaltado com três escovas de dente, cada uma para um lado."""
    g = vazio(x, y, z, 0, "copo", pai); torno([(0.029, 0), (0.031, 0.003), (0.036, 0.092), (0.033, 0.092), (0.028, 0.006), (0.001, 0.005)], 0, 0, 0, liso("ban_copo", (0.045, 0.060, 0.095), 0.25, brilho=0.6), 22, g); torno([(0.0365, 0.087), (0.0365, 0.094), (0.0325, 0.094)], 0, 0, 0, louca(), 22, g); es = []
    for k, (rx, ry, cor) in enumerate(((4, -23, (0.026, 0.026, 0.028)), (-7, 2, (0.62, 0.60, 0.56)), (6, 25, (0.15, 0.030, 0.026)))):
        e = vazio((-0.010, 0.0, 0.010)[k], 0.004, 0.007, (0, 0, 0)[k], "escova%d" % (k + 1), g); e.rotation_euler = (rad(rx), rad(ry), 0); m = liso("cabo%d" % k, cor, 0.35, brilho=0.5); caixa(0.0125, 0.0085, 0.150, 0, 0, 0, m, 0.003, pai=e); caixa(0.0135, 0.0075, 0.040, 0, 0, 0.148, m, 0.003, pai=e); caixa(0.0120, 0.0130, 0.030, 0, -0.0095, 0.153, liso("cerda", (0.74, 0.73, 0.70), 0.9), 0.002, pai=e); es.append(e)
    return g, es


def saboneteira(x, y, z, pai):
    g = vazio(x, y, z, 0, "saboneteira", pai); torno([(0.030, 0), (0.044, 0.005), (0.060, 0.020), (0.056, 0.021), (0.040, 0.009), (0.001, 0.008)], 0, 0, 0, liso("ban_prato", (0.075, 0.095, 0.090), 0.25, brilho=0.6), 28, g).scale = (1.0, 0.70, 1)
    s = vazio(x, y, z + 0.0095, 8, "sabonete", pai); aneis([oval(a, b, zz, 0, 0, 3.0, 28) for a, b, zz in ((0.034, 0.019, 0), (0.040, 0.024, 0.006), (0.041, 0.025, 0.014), (0.036, 0.021, 0.021), (0.022, 0.012, 0.023))], liso("ban_sabao", (0.66, 0.58, 0.52), 0.5), s, "sabao"); return g, s


def navalha(x, y, z, rz, pai):
    """Navalha do Olavo, meio aberta, deitada na prateleirinha: cabo escuro, lâmina clara."""
    g = vazio(x, y, z, rz, "navalha", pai); caixa(0.150, 0.016, 0.009, -0.075, 0, 0, liso("chifre", (0.020, 0.016, 0.013), 0.3, brilho=0.6), 0.003, pai=g); l = vazio(0, 0, 0.003, 38, "lamina", g); aco = liso("ban_aco", (0.62, 0.62, 0.61), 0.22, 0.5, brilho=0.7); caixa(0.090, 0.024, 0.003, 0.062, 0.003, 0, aco, 0.001, pai=l); caixa(0.030, 0.007, 0.003, 0.010, 0.006, 0, aco, 0, pai=l); return g


def pincel(x, y, z, pai):
    g = vazio(x, y, z, 0, "pincel", pai); torno([(0.017, 0), (0.019, 0.004), (0.013, 0.020), (0.018, 0.038), (0.012, 0.050), (0.013, 0.056)], 0, 0, 0, liso("chifre", (0.020, 0.016, 0.013), 0.3, brilho=0.6), 18, g); torno([(0.012, 0.055), (0.019, 0.080), (0.022, 0.100), (0.018, 0.110), (0.001, 0.114)], 0, 0, 0, pano("texugo", (0.50, 0.45, 0.38), 0.6, 200, 0.2), 18, g); return g


def cesto(x, y, rz=0, r=0.175, h=0.50):
    """Cesto de vime da roupa suja, com tampa solta (gira atrás). A trama é de verdade: a vareta passa por cima e por baixo."""
    g = vazio(x, y, 0, rz, "cesto"); m = pano("vime", (0.36, 0.265, 0.165), 0.3, 120, 0.4); NP, NB = 22, 13

    def lado(u, v):
        a = 2 * math.pi * u; b = v * NB; i = min(int(b), NB - 1); t = b - i; R = r * (0.86 + 0.14 * v) + 0.0075 * math.cos(NP * a + math.pi * i) * math.sin(math.pi * t) ** 0.6 - 0.004 * (1 - math.sin(math.pi * t) ** 0.5); return (R * math.cos(a), R * math.sin(a), 0.012 + h * v)
    grade("trama", NP * 8, NB * 5, lado, m, g); torno([(r * 0.86, 0), (r * 0.88, 0.016), (r * 0.86, 0.022), (0.001, 0.020)], 0, 0, 0, m, 30, g); torno([(r * 0.93, h - 0.004), (r * 1.035, h - 0.002), (r * 1.045, h + 0.012), (r * 0.99, h + 0.020), (r * 0.93, h + 0.014)], 0, 0, 0, m, 36, g); torno([(r * 0.93, h * 0.9), (0.001, h * 0.9 + 0.002)], 0, 0, 0, liso("ban_furo", 0.008, 0.9), 26, g)
    t = vazio(0, r, h + 0.022, 0, "tampa_cesto", g)

    def disco(u, v): a = 2 * math.pi * u; q = v; R = r * 1.05 * q; return (R * math.cos(a), -r + R * math.sin(a), 0.046 * (1 - q ** 2.4) + 0.0045 * math.cos(NP * a + math.pi * int(min(v, 0.999) * 8)) * math.sin(math.pi * ((v * 8) % 1)) * (q > 0.1))
    grade("trama_t", NP * 6, 32, disco, m, t); torno([(r * 1.03, -0.002), (r * 1.075, 0.002), (r * 1.075, 0.012), (r * 1.02, 0.016)], 0, -r, 0, m, 36, t); torno([(0.010, 0), (0.012, 0.014), (0.022, 0.022), (0.022, 0.032), (0.001, 0.038)], 0, -r, 0.044, m, 16, t); return g, t


def balanca(x, y, rz):
    g = vazio(x, y, 0, rz, "balanca"); caixa(0.275, 0.305, 0.045, 0, 0, 0.010, liso("ban_balanca", (0.52, 0.515, 0.49), 0.35, brilho=0.5), 0.016, pai=g); caixa(0.23, 0.26, 0.012, 0, 0, 0, M("breu"), 0, pai=g); plano(0.245, 0.272, 0, 0, 0.0557, foto_mat("ban_balanca_t", tx("balanca"), None, "UV", "FLAT", 1.0, 0.4), 0, 180, g, "mostrador_b"); return g


def bacia_jarro(x, y, rz):
    """Bacia e jarro de ágata branca com filete escuro."""
    a = liso("ban_agata", (0.70, 0.69, 0.66), 0.22, brilho=0.6); e = liso("ban_filete", (0.022, 0.028, 0.050), 0.3, brilho=0.6); b = vazio(x, y, 0, 0, "bacia"); torno([(0.095, 0), (0.105, 0.003), (0.150, 0.055), (0.180, 0.098), (0.202, 0.106), (0.202, 0.110), (0.176, 0.104), (0.144, 0.058), (0.098, 0.009), (0.001, 0.007)], 0, 0, 0, a, 44, b); tubo([(0.203 * math.cos(2 * math.pi * k / 40), 0.203 * math.sin(2 * math.pi * k / 40), 0.108) for k in range(40)], 0.0065, e, b, ciclico=True)
    j = vazio(x, y, 0.0085, rz, "jarro"); torno([(0.056, 0), (0.060, 0.004), (0.082, 0.050), (0.086, 0.100), (0.072, 0.165), (0.050, 0.215), (0.047, 0.245), (0.056, 0.275), (0.064, 0.292), (0.060, 0.292), (0.043, 0.245), (0.044, 0.215), (0.001, 0.200)], 0, 0, 0, a, 32, j); tubo([(0.0635 * math.cos(2 * math.pi * k / 24), 0.0635 * math.sin(2 * math.pi * k / 24), 0.292) for k in range(24)], 0.0055, e, j, ciclico=True)
    tubo([(-0.050, 0, 0.262), (-0.105, 0, 0.275), (-0.140, 0, 0.200), (-0.115, 0, 0.115), (-0.076, 0, 0.085)], 0.0088, e, j, "alca"); malha("bico_j", [(0.052, -0.030, 0.290), (0.052, 0.030, 0.290), (0.104, 0, 0.302), (0.050, 0, 0.240)], [(0, 2, 3), (2, 1, 3), (0, 1, 2)], a, False, j); return b, j


def leitoso():
    """Vidro leitoso aceso: claro no meio, onde está a lâmpada, e apagando para a beira, para a bola ter volume. A louça branca por baixo fica à vista quando a luz se apaga."""
    if "ban_globo" in base._mats: return base._mats["ban_globo"]
    m, nt, NN, LL, b = novo_mat("ban_globo"); b.inputs["Base Color"].default_value = (0.40, 0.395, 0.375, 1); b.inputs["Roughness"].default_value = 0.24; b.inputs["Specular IOR Level"].default_value = 0.5
    lw = NN.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5; LL.new(rampa(nt, lw.outputs["Facing"], 0.02, 0.74, (1.0, 0.95, 0.86), (0.11, 0.10, 0.085)), b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.46; base._mats["ban_globo"] = m; return m


def globo(x, y, haste=0.50, r=0.112, energia=52):
    """Globo leitoso pendurado na haste de latão. Pivô no teto."""
    g = vazio(x, y, H, 0, "lampada"); la = liso("ban_latao", (0.42, 0.33, 0.17), 0.35, 0.6, brilho=0.6); torno([(0.060, 0), (0.056, -0.012), (0.022, -0.030), (0.010, -0.034)], 0, 0, 0, la, 24, g); vara((0, 0, -0.02), (0, 0, -haste), 0.0085, la, g, 10); torno([(0.012, 0.045), (0.024, 0.036), (0.030, 0.018), (0.060, 0.002), (0.064, -0.026), (0.060, -0.030)], 0, 0, -haste, la, 26, g); zc = -haste - 0.022 - r * 0.86
    b = bola(r, 0, 0, zc, leitoso(), pai=g, nome="globo", seg=40); b.lightgroup = "lamp"; b.visible_shadow = False; l = ponto(0, 0, zc, energia, "lamp", 0.085); l.parent = g; return g, l, b


def papel_hig(x, y, z):
    """Rolo de papel no suporte da parede W."""
    g = vazio(x, y, z, 90, "rolo"); p = liso("ban_papel", (0.72, 0.71, 0.68), 0.95, brilho=0.05); cil(0.056, 0.105, 0, -0.075, 0, p, "X", 26, pai=g); cil(0.019, 0.107, 0, -0.075, 0, liso("ban_tubete", (0.16, 0.115, 0.075), 0.9), "X", 14, pai=g); caixa(0.105, 0.0022, 0.115, 0, -0.1305, -0.115, p, 0, pai=g)
    [(caixa(0.012, 0.085, 0.018, s * 0.066, -0.042, -0.009, metal(), 0.003, pai=g)) for s in (-1, 1)]; caixa(0.150, 0.010, 0.045, 0, -0.005, -0.022, metal(), 0.003, pai=g); return g


# ── a casca ─────────────────────────────────────────────────────────
def azulejos():
    """Rodapé preto, azulejo branco de 15 cm até 1,35 m, a faixa escura e o friso. Fica por cima da parede, com 1,2 cm."""
    a = foto_mat("ban_azulejo", tx("azulejo"), (2.4, 2.4), "UV", "BOX", 1.0, 0.24, mundo=True, rel=0.25); f = foto_mat("ban_faixa", tx("faixa"), (0.15, 0.15), "UV", "BOX", 1.0, 0.25, mundo=True); r = liso("ban_rodape", (0.030, 0.031, 0.033), 0.22, brilho=0.55); q = liso("ban_friso", (0.50, 0.495, 0.47), 0.3, brilho=0.5); g = vazio(nome="azulejo"); px, pl = PORTA; p0, p1 = px - pl / 2 - 0.09, px + pl / 2 + 0.09
    for z, h, e, m in ((0, 0.15, 0.017, r), (0.15, AZ - 0.15, 0.012, a), (AZ, FX - AZ, 0.013, f), (FX, 0.020, 0.020, q)):
        for x0, x1 in ((0, p0), (p1, L)): caixa(x1 - x0, e, h, (x0 + x1) / 2, P - e / 2, z, m, 0, pai=g)
        caixa(L, e, h, L / 2, e / 2, z, m, 0, pai=g); [caixa(e, P, h, xx, P / 2, z, m, 0, pai=g) for xx in (e / 2, L - e / 2)]
    return g


ABRE = 0.26                                                                             # quanto do varão a cortina recolhida ocupa


def monta():
    N = {}; pa = textura("ban_parede", "plastered_wall_04", 2.4, (0.47, 0.48, 0.47), rel=0.5, sujeira=0.55, suj_esc=0.9); piso = foto_mat("ban_piso", tx("piso"), (1.6, 1.6), "UV", "BOX", 1.0, 0.42, mundo=True, rel=0.12)
    (jx, jw, jz, jh), (px, pl) = JAN, PORTA; N["casca"] = casca(L, P, H, pa, piso, rodape=False, moldura=False, buracos=[("N", px - pl / 2, px + pl / 2, 0, 2.62), ("N", jx - jw / 2, jx + jw / 2, jz, jz + jh)]); N["azulejo"] = azulejos()
    N["porta"] = porta("N", px, L, P, pl, 2.2, dobra=-1); N["janela"] = janela_folhas(jx, jw, jh, jz); N["luar"] = foco(jx - 1.05, P + 3.0, jz + jh / 2 + 3.95, 900, (jx, P, jz + jh / 2), 13.5, "out", 0.11, (0.8, 0.86, 1.0), 0.15, "luar")      # a lua, num facho só do tamanho da janela: o teto não faz sombra e deixaria a luz entrar por cima da parede
    # parede da esquerda: pia e armarinho, toalhas e vidros, vaso
    N["pia"] = pia(PIA_Y); N["armarinho"] = armarinho(PIA_Y, 1.36); g, zt = N["pia"]["g"], N["pia"]["topo"]; N["copo"], N["escovas"] = copo_escovas(-0.215, 0.155, zt, g); N["saboneteira"], N["sabonete"] = saboneteira(0.212, 0.148, zt, g)
    q = vazio(0, PIA_Y, 1.185, 90, "prat_louca"); caixa(0.44, 0.115, 0.018, 0, -0.0695, 0, louca(), 0.006, pai=q); N["prat_louca"] = q; N["navalha"] = navalha(0.06, -0.085, 0.018, 8, q); N["pincel"] = pincel(-0.15, -0.075, 0.018, q)
    N["prateleira"], gx = prateleira(PRAT_Y, 1.80); g = N["prateleira"]; N["toalhas"] = [toalha(gx[k], 0, -0.065, foto_mat("ban_toalha_" + c, tx("toalha_" + c), None, "UV", "FLAT", 1.0, 0.95), (0.225, 0.215, 0.225)[k], (0.66, 0.60, 0.70)[k], k + 3, pai=g) for k, c in enumerate("abc")]; N["vidros"] = [vidro_frasco(k, dx, -0.080, 0.0225, g) for k, dx in enumerate((-0.315, -0.175, 0.0, 0.155, 0.305))]
    N["vaso"] = vaso(0.36, VASO_Y, 90); N["caixa"] = caixa_dagua(VASO_Y, lado=-1); N["corrente"] = N["caixa"]["corrente"]; N["rolo"] = papel_hig(0.012, 1.91, 0.74)
    # fundo: banheira, varão e cortina, roupão
    N["banheira"] = banheira(*BAN, 0); N["torn_b"] = torneiras_banheira(1.38, 0.82); xv, yv, zv = VAR; va = vazio(nome="varao"); tubo([(0.0, yv, zv), (xv * 0.5, yv, zv), (xv - 0.20, yv, zv), (xv, yv, zv), (xv, yv + 0.20, zv), (xv, P - 0.30, zv), (xv, P, zv)], 0.0125, metal(), va, "vara", res=8); vara((xv - 0.10, yv, zv), (xv - 0.10, yv, H), 0.007, metal(), va); [torno([(0.030, 0), (0.030, 0.012), (0.014, 0.016)], a, b, zv, metal(), 18, va, rx=rx, ry=ry) for a, b, rx, ry in ((0.0, yv, 0, 90), (xv, P, 90, 0))]
    N["varao"] = va; N["cortina"] = cortina_ban(0.05, yv, xv - 0.12, zv, ABRE); N["roupao"] = roupao(1.785, P, 1.80, 0); bola(0.013, 1.785, P - 0.030, 1.812, M("latao"), pai=None, nome="prego_r", seg=10)
    # no chão
    N["tapete"] = tapete_ban(1.16, 2.24, 0); N["chinelos"] = [chinelo(1.70, 2.38, 200, -0.0068), chinelo(1.86, 2.31, 212, -0.0068)]; N["balanca"] = balanca(0.92, 1.30, -78); N["bacia"], N["jarro"] = bacia_jarro(0.31, 1.46, 250)
    N["cesto"], N["tampa_cesto"] = cesto(1.785, 3.165, 0); N["banquinho"] = banquinho(2.69, 2.14, 20, 0.43); N["dobradas"] = [dobrada(2.69, 2.14, 0.431 + 0.057 * k, r, pano("ban_dobr%d" % k, c, 0.5, 90, 0.2), barra=pano("ban_barra%d" % k, b, 0.5, 90, 0.2)) for k, (r, c, b) in enumerate(((22, (0.62, 0.60, 0.55), (0.10, 0.09, 0.10)), (14, (0.13, 0.12, 0.135), (0.60, 0.58, 0.53)), (20, (0.72, 0.70, 0.66), (0.10, 0.09, 0.10))))]
    r = vazio(1.80, 1.75, 0, 0, "ralo_chao"); caixa(0.165, 0.165, 0.0035, 0, 0, 0, liso("ban_grelha", (0.36, 0.35, 0.33), 0.45, 0.2), 0.001, pai=r); [caixa(0.125, 0.0125, 0.001, 0, 0.025 * a, 0.0033, liso("ban_furo", 0.008, 0.9), 0, pai=r) for a in (-2, -1, 0, 1, 2)]; N["ralo"] = r
    N["lampada"], N["luz"], N["globo"] = globo(1.25, 1.85); mundo(0.32, (0.62, 0.62, 0.62)); camera(**CAM); return N


# ── de um dia para o outro: a Rezadeira passou ──────────────────────
def _ramo(N, seca=False): return arruda(PORTA[1] / 2, -0.028, 1.95, 0, seca, N["porta"]["folha"], 1.1)      # pendurado na folha: vai com ela


def estado2(N):
    x, l = PORTA; N["sal"] = [linha_sal(x - l / 2 + 0.03, P - 0.10, x + l / 2 - 0.03, P - 0.10, 0.05)]; N["arruda"] = _ramo(N)


def estado3(N):
    x, l = PORTA; esconde(*N["sal"], N["arruda"]); N["sal"] = [linha_sal(x - l / 2 + 0.03, P - 0.10, x + l / 2 - 0.03, P - 0.10, 0.055, 0.9, 3)]; N["arruda"] = _ramo(N, True); N["tocos"] = [toco(a, b, h, semente=k) for k, (a, b, h) in enumerate(((1.98, 3.02, 0.10), (2.90, 3.10, 0.07), (0.72, 2.50, 0.08)))]


PODE = []
ESTADOS = {2: estado2, 3: estado3}
ANOM, NOITES, QUADROS = {}, {}, {}
historia(globals())
