"""CAM 0 · Guarita. Presa no poste da rua, a 2,9 m, olhando para a janela grande: você de costas, com a luz das telas na frente.
O bilhete do Doze (E4) está colado nas costas da cadeira.
Os objetos do lado de fora (lâmpada da porta, placa, relógio de luz, sino, guarda-chuva, vassoura, leite, vaso) são montados aqui, e não em exterior.py: a CAM 1 e a vista da
janela mostram a mesma guarita de outro ângulo, e as imagens delas não mudam."""
from exterior import *
from mobilia import vara
from comum import linha_sal_lisa as linha_sal                                            # a linha de sal que já está na placa

CAM = dict(pos=(CAM0[0] - 0.05, CAM0[1], CAM0[2]), alvo=(GX1, 8.50), lente=61, inclina=13.9, ir=230)
PIVO = 0.29
PESOS = dict(amb=1.0, lamp=1.9, out=0.30, ir=0.0)                                   # a guarita acesa no meio da rua escura
LOCAL = dict(amb=0.7, k=0.12, suave=1.3)
GR = dict(poste="out", janela="out", guarita="lamp", van="out")
CAD = (GX0 + 1.17, 8.36, GZ + 0.02, 270)


XF = GX1 + 0.07                                                                         # a face de fora da parede da porta e da janela
PORTA = (-4.55, 7.60)                                                                    # onde para quem toca o interfone
LAMP = (-4.15, 7.96, 2.335)                                                              # a boca do prato da lâmpada


def lampada_porta(N, energia=40.0):
    """Luminária de prato, no braço comprido que sai da parede: ilumina de cima quem para na frente da porta."""
    x, y, z = LAMP; g = vazio(nome="lampada_porta"); fe = liso("braco_lamp", (0.085, 0.085, 0.080), 0.5, 0.5); fo = liso("prato_fora", (0.050, 0.062, 0.055), 0.32, brilho=0.6); de = liso("prato_dentro", (0.74, 0.73, 0.69), 0.35, brilho=0.5)
    torno([(0.055, 0), (0.055, 0.012), (0.030, 0.020)], XF, y + 0.02, 2.36, fe, 20, g, ry=90); tubo([(XF, y + 0.02, 2.36), (XF + 0.12, y + 0.02, 2.37), (-5.02, y + 0.015, 2.45), (-4.70, y + 0.01, 2.60), (-4.35, y, 2.66), (x - 0.02, y, 2.62), (x, y, 2.50), (x, y, z + 0.10)], 0.013, fe, g)
    torno([(0.002, 0.112), (0.024, 0.112), (0.030, 0.080), (0.066, 0.058), (0.108, 0.022), (0.130, 0.002), (0.133, -0.004)], x, y, z, fo, 40, g); torno([(0.131, -0.004), (0.126, 0.002), (0.104, 0.016), (0.062, 0.048), (0.024, 0.060), (0.002, 0.060)], x, y, z, de, 40, g)
    torno([(0.017, 0.0), (0.017, 0.05), (0.002, 0.05)], x, y, z + 0.006, M("latao"), 16, g); b = bola(0.031, x, y, z - 0.030, luz_mat("bulbo_porta", 58, (1.0, 0.80, 0.52)), sz=1.3, pai=g, seg=18); b.lightgroup = "out"; b.visible_shadow = False; b.visible_glossy = False
    N["lamp_porta"], N["bulbo_porta"] = g, b; N["l_porta"] = ponto(x, y, z - 0.045, energia, "out", 0.032, (1.0, 0.80, 0.54), "porta")


def _folhas_espada(g, z0, alto=0.46, n=9, semente=3):
    """Espada-de-são-jorge: folhas em pé, de beirada clara."""
    rnd = random.Random(semente); f, b = liso("espada_f", (0.055, 0.085, 0.045), 0.45, brilho=0.4), liso("espada_b", (0.62, 0.60, 0.36), 0.5)
    for k in range(n):
        a = 2.4 * k + rnd.uniform(-0.2, 0.2); r = 0.012 + 0.034 * (k / 8); alt = rnd.uniform(0.70, 1.05) * alto * (1.1 - 0.35 * k / 8); inc = 0.05 + 0.26 * (k / 8); w0 = rnd.uniform(0.024, 0.031); giro = a + rnd.uniform(-0.5, 0.5); m = 10; v, fc, fb = [], [], []
        for i in range(m + 1):
            t = i / m; cx, cy = math.cos(a) * (r + inc * alt * t ** 1.6), math.sin(a) * (r + inc * alt * t ** 1.6); w = w0 * (0.75 + 0.5 * math.sin(math.pi * min(1, t * 0.8 + 0.1))) * (1 - max(0, (t - 0.62) / 0.38) ** 1.7); dx, dy = -math.sin(giro + 0.5 * t), math.cos(giro + 0.5 * t)
            v += [(cx + dx * w * q, cy + dy * w * q, z0 + alt * t) for q in (-1, -0.62, 0.62, 1)]
        for i in range(m): p, q = i * 4, i * 4 + 4; fc.append((p + 1, p + 2, q + 2, q + 1)); fb += [(p, p + 1, q + 1, q), (p + 2, p + 3, q + 3, q + 2)]
        malha("folha", v, fc, f, False, g); malha("beira", v, fb, b, False, g)


def vassoura(pai=None, comp=1.20):
    """Vassoura de piaçava, de cabo fino. Em pé: a piaçava em cima (é assim que se manda a visita embora). A origem é a ponta do cabo."""
    g = vazio(nome="vassoura_gua", pai=pai); ca = liso("cabo_vass", (0.42, 0.33, 0.22), 0.6); ta = liso("taco_vass", (0.30, 0.10, 0.06), 0.5); pi = pano("piacava", (0.30, 0.17, 0.09), 1.0, 90, 0.3); rnd = random.Random(4); torno([(0.0115, 0), (0.0115, comp)], 0, 0, 0, ca, 12, g); torno([(0.020, comp - 0.05), (0.020, comp + 0.01)], 0, 0, 0, ta, 14, g)
    caixa(0.250, 0.050, 0.042, 0, 0, comp, ta, 0.008, pai=g); v, f = [], []
    for k in range(150):                                                                # os fios abrem em leque
        u = rnd.uniform(-1, 1); w = rnd.uniform(-1, 1); x0, y0 = u * 0.118, w * 0.019; L = rnd.uniform(0.105, 0.135); x1, y1 = u * 0.150 + rnd.gauss(0, 0.004), w * 0.034 + rnd.gauss(0, 0.003); r = 0.0030; b = len(v)
        for q in range(3): a = q * 2.09; v.append((x0 + math.cos(a) * r, y0 + math.sin(a) * r, comp + 0.040))
        for q in range(3): a = q * 2.09; v.append((x1 + math.cos(a) * r * 0.8, y1 + math.sin(a) * r * 0.8, comp + 0.040 + L))
        f += [(b, b + 1, b + 4, b + 3), (b + 1, b + 2, b + 5, b + 4), (b + 2, b, b + 3, b + 5), (b + 3, b + 4, b + 5)]
    malha("piacava", v, f, pi, False, g); return g


def guarda_chuva(pai=None):
    """Guarda-chuva preto fechado, pendurado pelo cabo curvo. A origem é o prego."""
    g = vazio(nome="guarda_chuva", pai=pai); ma = liso("cabo_gc", (0.26, 0.15, 0.08), 0.4, brilho=0.5); pr = pano("pano_gc", (0.020, 0.020, 0.023), 0.4, 200, 0.2); fe = M("ferro")
    tubo([(0.050, 0, -0.050), (0.052, 0, -0.012), (0.030, 0, 0.010), (0.004, 0, -0.004), (0.0, 0, -0.045), (0.0, 0, -0.16)], 0.0105, ma, g); torno([(0.006, 0), (0.006, 0.09)], 0, 0, -0.24, fe, 10, g)
    def pregas(u, v):
        a = 2 * math.pi * u; R = (0.012 + 0.036 * min(1, v / 0.10)) * (1 - 0.72 * max(0, (v - 0.12) / 0.88)); k = 1 + 0.26 * math.cos(a * 8 + 5 * v) * (1 - 0.6 * v); return (math.cos(a) * R * k, math.sin(a) * R * k, -0.215 - 0.60 * v)
    grade("pano_gc", 96, 24, pregas, pr, g); torno([(0.046, 0), (0.047, 0.018)], 0, 0, -0.50, liso("fita_gc", (0.09, 0.09, 0.10), 0.5), 24, g).scale = (0.80, 0.80, 1); torno([(0.004, 0), (0.0075, 0.05), (0.0075, 0.07)], 0, 0, -0.875, fe, 10, g); return g


def entorno(N):
    """O que há do lado de fora da guarita, além da parede."""
    fe, fz = M("ferro"), liso("metal_cz", (0.20, 0.21, 0.20), 0.5, 0.2)
    p = vazio(XF + 0.002, 8.99, 2.118, 90, "placa13"); caixa(0.305, 0.010, 0.212, 0, -0.005, 0, liso("esmalte", (0.03, 0.04, 0.08), 0.3), 0.004, pai=p); papel_plano("r7_guarita_13.png", 0, -0.0115, 0.106, 0.300, 0.208, 90, 0, p, False, 0.28); N["placa13"] = p
    r = vazio(XF, 8.43, 2.108, 90, "relogio_luz"); caixa(0.215, 0.105, 0.285, 0, -0.0525, 0, fz, 0.010, pai=r); torno([(0.083, 0), (0.083, 0.024), (0.074, 0.030)], 0, -0.105, 0.150, liso("aro_med", (0.33, 0.33, 0.32), 0.35, 0.4), 36, r, rx=90); q = papel_plano("r7_guarita_medidor.png", 0, -0.1365, 0.150, 0.148, 0.148, 90, 0, r, True, 0.35); q.visible_shadow = False
    pt = vazio(0, -0.139, 0.158, 0, "ponteiro", r); caixa(0.0055, 0.002, 0.052, 0, 0, 0, liso("ponteiro", (0.35, 0.02, 0.015), 0.4), 0, pai=pt); torno([(0.008, 0), (0.007, 0.004)], 0, 0, 0, M("breu"), 14, pt, rx=90); pt.rotation_euler[1] = rad(-34); N["ponteiro"] = pt
    [cil(0.0125, 0.60, x, -0.030, 0.55, fz, pai=r) for x in (-0.055,)]; tubo([(0.06, -0.03, 0.0), (0.06, -0.03, -0.05), (0.062, -0.012, -0.062), (0.064, 0.02, -0.064)], 0.0095, fz, r); N["relogio_luz"] = r
    s = vazio(XF, 8.003, 1.985, 90, "sino"); la = liso("bronze", (0.42, 0.31, 0.13), 0.28, 0.75); caixa(0.034, 0.008, 0.115, 0, -0.004, -0.060, fe, 0.002, pai=s); tubo([(0, 0, 0.035), (0, -0.05, 0.050), (0, -0.095, 0.036), (0, -0.108, 0.008)], 0.0058, fe, s); vara((0, 0, -0.045), (0, -0.070, 0.040), 0.0045, fe, s)
    b = vazio(0, -0.108, 0.004, 0, "sino_b", s); torno([(0.002, 0.0), (0.014, -0.002), (0.026, -0.014), (0.031, -0.042), (0.037, -0.068), (0.052, -0.088), (0.055, -0.095), (0.050, -0.095), (0.030, -0.060), (0.002, -0.030)], 0, 0, 0, la, 30, b); tubo([(0, 0, -0.03), (0.002, 0, -0.10)], 0.004, fe, b); bola(0.0105, 0.002, 0, -0.106, fe, pai=b, seg=12)
    tubo([(0.002, 0, -0.112), (0.006, 0.004, -0.22), (-0.004, 0.0, -0.34), (0.002, 0, -0.43)], 0.0048, pano("corda", (0.42, 0.35, 0.24), 1.0, 200, 0.4), b); bola(0.013, 0.002, 0, -0.44, pano("corda", (0.42, 0.35, 0.24), 1.0, 200, 0.4), sz=1.3, pai=b, seg=12); N["sino"], N["sino_b"] = s, b
    c = vazio(XF + 0.050, 7.246, 1.700, 90, "chuva"); vara((0.026, 0.050, -0.006), (0.026, -0.030, 0.004), 0.004, fe, c); guarda_chuva(c); N["chuva"] = c
    v = vazio(XF + 0.150, 9.515, GZ, 90, "vassoura_enc"); vassoura(v); v.rotation_euler = (rad(0), rad(-5.4), rad(90)); N["vassoura_g"] = v
    l = vazio(GX1 + 0.055, 8.985, GZ + 0.62, 0, "leite"); vi = liso("leite_g", (0.80, 0.80, 0.77), 0.12, brilho=0.8); torno([(0.034, 0), (0.038, 0.006), (0.038, 0.125), (0.034, 0.148), (0.019, 0.180), (0.0165, 0.196), (0.0165, 0.208), (0.0195, 0.212), (0.0195, 0.224), (0.002, 0.226)], 0, 0, 0, vi, 28, l); torno([(0.0215, 0.210), (0.0215, 0.228), (0.016, 0.233), (0.002, 0.233)], 0, 0, 0, liso("lacre", (0.40, 0.40, 0.41), 0.3, 0.7), 22, l); N["leite"] = l
    for o in list(bpy.data.objects):                                                    # o vaso toma o lugar da pinha de cimento do pilar
        if o.name.startswith("torno") and (o.location - Vector((-5.35, 7.0, 1.51))).length < 0.01: esconde(o); N["pinha"] = o
    w = vazio(-5.33, 7.02, 1.51, 0, "vaso_gua"); modelo("planter_pot_clay", 0, 0, 0, 0, alt=0.20, pai=w, tom=1.35); _folhas_espada(w, 0.175); N["vaso_g"] = w


def monta():
    N = tudo({}, GR, 0.6, 31.0); sem_vidro(N); esconde(N["cam0"]); lampada_porta(N); entorno(N); camera(**CAM); return N


def estado2(N): N["arr0"] = arruda(GX1 + 0.05, 7.65, GZ + 2.16, 90, esc=1.1); N["sal0"] = linha_sal(GX1 + 0.12, 7.32, GX1 + 0.12, 7.98, 0.06, semente=8); N["sal0"].location.z = 0.12


def estado3(N): esconde(N["arr0"], N["sal0"]); arruda(GX1 + 0.05, 7.65, GZ + 2.16, 90, True, esc=1.1); s = linha_sal(GX1 + 0.12, 7.32, GX1 + 0.12, 7.98, 0.06, 0.95, 8); s.location.z = 0.12


def _outro(N, m, q=0): m.esconder(N["vigia"]); m.novo(figura("vigia", *CAD, 2 + int(q)))


def _vazia(N, m, q=0): m.esconder(N["vigia"])


def _inclina(N, m, q=0): m.esconder(N["vigia"]); m.novo(figura("vigia", *CAD, 1))


def _porta(N, m, q=0):
    """A porta da guarita escancarada para a rua: alguém entrou."""
    m.mover(N["porta_gua"], giro=(0, 0, -102))


def _telas(N, m, q=0):
    """As nove telas mostram a mesma coisa: ela, olhando para você."""
    mt = luz_img("telas_rosto", "tv_rosto_0.png", 1.5, (0.90, 0.95, 1.0)); [m.material(o, mt) for o in [N["tela"], *N["minis"]]]


def _fim_vidro(N, m, q=0): m.novo(figura("ela_rua", GX1 + 0.33, 8.72, 0.12, 270, 3))                    # a derrota: do lado de fora, as mãos no vidro


def _fim_porta(N, m, q=0): _porta(N, m); m.novo(figura("ela_fim", GX1 + 0.18, 7.62, 0.12, 262, 4))      # a porta aberta, e ela entrando


# Ela na sua janela, vista pelas costas: os mesmos lugares da vista de dentro (guarita_cor.py). No último, a cabeça virou para trás: é esta câmera que ela olha.
ELA_RUA = {3: (2, -2.05, 8.44), 4: (0, -4.20, 8.41), 5: (3, -5.12, 8.40), 6: (5, -5.12, 8.40)}


def _na_rua(k): v, x, y = ELA_RUA[k]; return lambda N, m, q=0: m.novo(figura("ela_rua", x, y, 0.12, math.degrees(math.atan2(-6.98 - x, y - 8.36)), v))


ESTADOS = {2: estado2, 3: estado3}
ANOM = {"guarita_outro": _outro, "guarita_vazia": _vazia, "guarita_inclina": _inclina, "guarita_porta": _porta, "guarita_telas": _telas, "fim_vidro": _fim_vidro, "fim_porta": _fim_porta, **{f"gua_ela_{k}": _na_rua(k) for k in ELA_RUA}}
QUADROS = {"guarita_outro": [0, 1]}
NOITES = {"guarita_outro": [1, 2, 3], "guarita_vazia": [1, 2, 3], "guarita_inclina": [1, 2, 3], "guarita_porta": [1, 2, 3], "guarita_telas": [1, 2, 3], "fim_vidro": [1, 2, 3], "fim_porta": [1, 2, 3], **{f"gua_ela_{k}": [1, 2, 3] for k in ELA_RUA}}
historia(globals())
