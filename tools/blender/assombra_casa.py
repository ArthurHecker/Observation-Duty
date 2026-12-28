"""Rodada 9 · Quem é da casa, na rotina, e o que havia nela: só a câmera fantasma mostra (assombra.py monta e fotografa; tools/arte/fantasmas.py termina o recorte).
Os moradores (project/data/moradores.json) nunca olham para a câmera. As coisas que não existem mais são ocorrência: não têm olhos, mas não estão na imagem comum."""
from base import *
from elenco import figura
from mobilia import vara


def fig(g):
    globals().update({k: v for k, v in g.items() if k not in globals() and not k.startswith("__")}); return FIG


# ── quem é da casa ─────────────────────────────────────────────────
def coz_olavo(C, q):
    """Olavo na cadeira dele, o café na mão. 0 = a xícara na mesa; 1 = na boca. A mesa tapa as pernas."""
    import comodo_cozinha as CZ, trajes as T_
    antes = set(bpy.data.objects); CZ.toalha_mesa(CZ.MX, CZ.MY, 1.3, 0.85, CZ.MZ); _tapa(antes)
    H = Corpo(dict(age=64, male=1.0, muscle=0.4, weight=0.45, height=0.55), 1.72); g = vazio(nome="olavo"); v = vazio(nome="v0", pai=g)
    senta(H, 84, 82, 10); H.gira("spine05", (0, 1, 0), 8); H.gira("spine02", (0, 1, 0), 12); assento(H, 0.47); H.gira("neck01", (0, 1, 0), 24 if not q else 6); r = H.joint("root")
    H.braco("L", np.array([r[0] + 0.40, 0.17, r[2] + 0.25]), (-0.4, 0.9, -0.5)); H.dedos("L", 0.3); cb = H.joint("head")
    H.braco("R", np.array([r[0] + 0.42, -0.05, r[2] + 0.28]) if not q else np.array([cb[0] + 0.17, -0.06, cb[2] - 0.02]), (-0.4, -0.9, -0.5)); H.dedos("R", 0.9)
    T_.traje(H, "male_casualsuit01", v, cima=(0.60,) * 3, baixo=(0.13,) * 3, suja=0.5); fitas(H, v, None, 0.026); _cabeca(H, v, "curto", 0.0, sem=T_.por_baixo("male_casualsuit01"))
    m = H.junta("wrist.R") + Vector((0.0, -0.085, 0.0)); torno([(0.020, 0), (0.034, 0.012), (0.040, 0.050), (0.041, 0.066), (0.037, 0.066), (0.030, 0.014), (0.001, 0.010)], m.x, m.y, m.z - 0.02, tom("branco"), 20, g); no(g, 1.50, 1.82, 0, 90)


def _cava(x, y, rz, z=0.0):
    def f(C, q): figura("jar_cava", x, y, z, rz, q)
    return f


def frente_varre(C, q):
    """Uma velha varrendo o caminho, de costas para a câmera, como fazia todo dia de manhã."""
    from exterior import altura
    from mobilia import olha_camera
    x, y = 0.35, 3.75; figura("fr_varre", x, y, altura(x, y), olha_camera(C, x, y) + 158, q)


def ban_rosa(C, q):
    """Rosa se lavando na pia antes de rezar. Quando percebe você, vira só o rosto."""
    import comodo_banheiro as BA
    x, y, rz = 0.66, BA.PIA_Y + 0.02, -90; no(rosa("pe", olho_em(C, x, y, 0, rz) if q else None, 1.2, bracos=_na_pia), x, y, 0, rz)


def _na_pia(H):
    S = H.joint("spine02")
    for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([S[0] + 0.36, s * 0.10, 0.90]), (-0.5, s * 0.9, -0.4)); H.dedos(l, 0.5)
    H.gira("spine02", (0, 1, 0), 10)


def sot_menina(C, q):
    """Uma criança de antes ao lado do berço, olhando para dentro dele. Quando percebe você, já está de frente."""
    x, y, rz = ((2.86, 3.72, 138), (2.72, 3.30, 4))[q]; no(menina("pe", olho_em(C, x, y, 0, rz) if q else None, 1.4, 14 if q else 0), x, y, 0, rz)


def sot_rosa(C, q):
    """Rosa com a criança no colo, andando devagar para fazê-la dormir."""
    x, y, rz = 3.72, 3.25, -118; no(rosa("pe", None, colo=True), x, y, 0, rz)


# ── o que não existe mais ──────────────────────────────────────────
def sala_caixao(C, q):
    """O caixão da Rosa no meio da sala, em 1951, com as quatro velas."""
    import comodo_sala as SA
    from comum import vela
    x, y, rz = 3.02, 1.86, 58; SA._caixao(x, y, rz); a = rad(rz)
    for sx, sy in ((-0.62, -1.12), (0.62, -1.12), (-0.62, 1.12), (0.62, 1.12)):
        X, Y = x + sx * math.cos(a) - sy * math.sin(a), y + sx * math.sin(a) + sy * math.cos(a); torno([(0.15, 0), (0.15, 0.02), (0.03, 0.05), (0.022, 0.5), (0.032, 0.86), (0.075, 0.90), (0.07, 0.915), (0.001, 0.91)], X, Y, 0, tom("meio"), 20); vela(X, Y, 0.34, 0.024, 0.91, True, energia=0, semente=int(9 * sx + sy))


def coz_mesa(C, q):
    """A mesa posta para treze: os pratos virados para baixo, uma vela no meio."""
    import comodo_cozinha as CZ
    from comum import vela
    from mobilia import prato
    x, y, z = CZ.MX, CZ.MY, CZ.MZ + 0.010; b = tom("branco"); k = 0
    for sy in (-1, 1):
        for i in range(5): prato(x - 0.50 + 0.25 * i, y + sy * 0.29, z + 0.024, 0.105, None, 180, 0, b).children[0].location.z = 0; k += 1
    for sx in (-1, 1): prato(x + sx * 0.52, y + (0.02 if sx > 0 else -0.02), z + 0.024, 0.105, None, 180, 0, b).children[0].location.z = 0
    prato(x + 0.27, y, z + 0.024, 0.105, None, 180, 0, b).children[0].location.z = 0; vela(x - 0.10, y, 0.30, 0.026, z, True, energia=0)


def cor_relogio(C, q):
    """Um relógio de pé no meio do corredor, parado às 3h33. Foi vendido em 1951."""
    x, y = 0.76, 2.35; g = vazio(x, y, 0, 180, "relogio_pe"); m, e, c = tom("meio"), tom("escuro"), tom("branco")
    caixa(0.52, 0.30, 0.36, 0, 0, 0, m, 0.012, pai=g); caixa(0.56, 0.34, 0.05, 0, 0, 0.34, m, 0.010, pai=g); caixa(0.38, 0.24, 0.92, 0, 0, 0.39, m, 0.010, pai=g); caixa(0.26, 0.012, 0.76, 0, -0.121, 0.47, e, 0.004, pai=g)
    caixa(0.50, 0.30, 0.05, 0, 0, 1.31, m, 0.010, pai=g); caixa(0.46, 0.27, 0.50, 0, 0, 1.36, m, 0.012, pai=g); caixa(0.56, 0.34, 0.06, 0, 0, 1.86, m, 0.014, pai=g)
    for s in (-1, 1): bola(0.035, s * 0.22, -0.10, 1.95, m, pai=g, seg=16)
    grade("frontao", 24, 4, lambda u, v: ((u - 0.5) * 0.50, -0.14 + 0.05 * v, 1.92 + 0.15 * math.sin(math.pi * u) ** 1.5 * (1 - 0.0 * v)), m, g, 0.02)
    d = cil(0.185, 0.012, 0, -0.140, 1.61, c, "Y", 40, pai=g)
    for k in range(12): a = rad(30 * k); caixa(0.010, 0.006, 0.030, 0.155 * math.sin(a), -0.150, 1.61 + 0.155 * math.cos(a) - 0.015, e, 0, ry=math.degrees(a), pai=g)
    for ang, comp, w in ((106.5, 0.085, 0.016), (198.0, 0.130, 0.010)): a = rad(ang); h = vazio(0, -0.156, 1.61, 0, "ponteiro", g); o = caixa(w, 0.004, comp, 0, 0, 0, e, 0, pai=h); h.rotation_euler[1] = a
    cil(0.065, 0.012, 0.03, -0.132, 0.62, c, "Y", 28, pai=g); caixa(0.010, 0.006, 0.46, 0.015, -0.132, 0.66, c, 0, pai=g, ry=-3)


def davi_berco(C, q):
    """O berço que está no sótão, aqui, balançando. q = o ângulo."""
    import comodo_sotao as SO
    b = SO.berco(1.98, 2.02, 24); [o for o in b["g"].children_recursive if o.name.startswith("balanca")][0].rotation_euler[0] = rad(q)


def vo_velas(C, q):
    """Sete velas acesas em volta do tapete, por cima do alçapão."""
    from comum import vela
    for k in range(7): a = rad(20 + 360 / 7 * k); vela(2.68 + 1.02 * math.cos(a), 2.72 + 0.86 * math.sin(a), 0.16 + 0.05 * (k % 3), 0.026, 0.0, True, energia=0, semente=k + 3)


def frente_carroca(C, q):
    """A carroça que levava os mortos da rua, parada na frente da casa, sem cavalo."""
    from exterior import altura
    x, y = -1.15, 5.35; g = vazio(x, y, altura(x, y), 62, "carroca"); m, e = tom("meio"), tom("escuro")
    for k in range(6): caixa(1.02, 0.29, 0.035, 0, -0.80 + 0.32 * k, 0.86, m, 0.004, pai=g)
    for s in (-1, 1): caixa(0.05, 2.0, 0.10, s * 0.47, 0, 0.77, e, 0.006, pai=g); caixa(0.045, 1.98, 0.045, s * 0.52, 0, 1.24, e, 0.006, pai=g); [caixa(0.04, 0.04, 0.38, s * 0.52, yy, 0.89, e, 0.004, pai=g) for yy in (-0.94, -0.47, 0, 0.47, 0.94)]
    caixa(1.02, 0.045, 0.045, 0, 0.97, 1.24, e, 0.006, pai=g); cil(0.035, 1.42, 0, 0.15, 0.62, e, "X", 14, pai=g)
    for s in (-1, 1):
        r = vazio(s * 0.68, 0.15, 0.62, 0, "roda", g); R = 0.60; torno([(R - 0.055, -0.03), (R, -0.032), (R + 0.012, 0), (R, 0.032), (R - 0.055, 0.03), (R - 0.055, -0.03)], 0, 0, 0, e, 48, r, ry=90); cil(0.085, 0.16, 0, 0, 0, e, "X", 20, pai=r)
        for k in range(12): t = 2 * math.pi * k / 12; tubo([(0, 0.07 * math.cos(t), 0.07 * math.sin(t)), (0, (R - 0.04) * math.cos(t), (R - 0.04) * math.sin(t))], 0.021, m, r, res=2)
        tubo([(s * 0.40, -0.95, 0.80), (s * 0.42, -1.7, 0.70), (s * 0.36, -2.55, 0.42), (s * 0.34, -2.85, 0.10)], 0.032, m, g, res=3)


def jar_cruzes(C, q):
    """Treze cruzes de tábua na horta, em fila. Na última não há nome."""
    import comodo_jardim as JA
    m, c, rnd = tom("meio"), tom("branco"), random.Random(13)
    for k in range(13):
        lin, col = divmod(k, 5); x, y = -1.90 + 0.95 * col + (0.48 if lin == 2 else 0) + rnd.uniform(-0.05, 0.05), 5.05 + 1.15 * lin; z = JA.altura(x, y); g = vazio(x, y, z - 0.03, rnd.uniform(-9, 9), "cruz"); g.rotation_euler[1] = rad(rnd.uniform(-6, 6)); h = 0.78 + rnd.uniform(-0.05, 0.05)
        caixa(0.085, 0.035, h, 0, 0, 0, m, 0.006, pai=g); caixa(0.46, 0.035, 0.080, 0, -0.012, h * 0.64, m, 0.006, pai=g)
        if k < 12: caixa(0.24, 0.006, 0.050, 0, -0.034, h * 0.64 + 0.015, c, 0.002, pai=g)
        grade("terra_c", 18, 26, lambda u, v: ((u - 0.5) * 0.60, -0.12 - 0.90 * v, 0.03 + 0.13 * math.sin(math.pi * u) * math.sin(math.pi * v) ** 0.6), tom("escuro"), g)


def ban_tina(C, q):
    """Uma tina de madeira cheia de água no meio do banheiro, com um pano de molho."""
    x, y = 1.78, 1.72; m, e = tom("meio"), tom("escuro"); g = vazio(x, y, 0, 0, "tina"); R0, R1, h = 0.40, 0.47, 0.46
    for k in range(22):
        a = 2 * math.pi * k / 22; w = 2 * math.pi * R1 / 22 * 0.97; p = vazio(0, 0, 0, math.degrees(a), "aduela", g); o = caixa(w, 0.026, h + (0.10 if k in (0, 11) else 0), 0, -(R0 + R1) / 2, 0, m, 0.004, pai=p); o.rotation_euler[0] = rad(8.6)
    for z in (0.10, 0.34): r = R0 + (R1 - R0) * z / h + 0.016; torno([(r, -0.016), (r + 0.007, -0.016), (r + 0.007, 0.016), (r, 0.016), (r, -0.016)], 0, 0, z, tom("couro"), 48, g)
    cil(R1 - 0.05, 0.01, 0, 0, h - 0.10, liso("fan_agua", (0.05,) * 3, 0.05, brilho=1.0), pai=g, lados=40)
    grade("pano_t", 30, 30, lambda u, v: ((u - 0.35) * 0.62, -0.30 - 0.22 * v * (1 if v < 0.5 else 1.05), h + 0.012 - (0.0 if v < 0.40 else (v - 0.40) * 0.62) + 0.010 * math.sin(u * 19 + 4 * v)), tom("claro"), g, 0.004)


def sot_roca(C, q):
    """A roca da sala, aqui em cima, girando sozinha. q = quanto a roda já girou."""
    from mobilia import roca
    r = roca(2.45, 3.05, 24); r["roda"].rotation_euler[1] = rad(q)


def por_ferramentas(C, q):
    """O que ficou de quem cavou o poço em 1920: a pá, a picareta, o balde de tábua, o chapéu e o lampião aceso."""
    m, e, b = tom("meio"), tom("escuro"), tom("branco"); g = vazio(3.02, 2.72, 0, -28, "ferramentas")
    mt = caixa(0.10, 0.10, 0.92, 0, 0.10, 0, m, 0.01, pai=g); pa = vazio(-0.16, 0, 0, 0, "pa", g); pa.rotation_euler[0] = rad(-9); vara((0, 0, 0.22), (0, 0, 1.22), 0.017, m, pa, 12); vara((-0.07, 0, 1.22), (0.07, 0, 1.22), 0.016, m, pa, 10)
    grade("lamina", 12, 16, lambda u, v: ((u - 0.5) * 0.23 * (1 - 0.55 * max(0, 0.35 - v) / 0.35), 0.03 * (2 * u - 1) ** 2, 0.02 + 0.28 * v), e, pa, 0.004)
    pi = vazio(0.18, 0, 0, 0, "picareta", g); pi.rotation_euler[0] = rad(-11); vara((0, 0, 0.0), (0, 0, 0.98), 0.019, m, pi, 12); tubo([(-0.34, 0, 0.82), (-0.18, 0, 0.93), (0, 0, 0.965), (0.18, 0, 0.93), (0.33, 0, 0.84)], 0.020, e, pi, res=4)
    bd = vazio(-0.48, -0.34, 0, 0, "balde", g); torno([(0.125, 0), (0.165, 0.27), (0.158, 0.27), (0.118, 0.012), (0.001, 0.012)], 0, 0, 0, m, 26, bd); [torno([(r, z - 0.012), (r + 0.006, z - 0.012), (r + 0.006, z + 0.012), (r, z + 0.012)], 0, 0, 0, e, 26, bd) for r, z in ((0.134, 0.05), (0.158, 0.21))]; tubo([(-0.16, 0, 0.25), (-0.13, 0, 0.42), (0, 0, 0.49), (0.13, 0, 0.42), (0.16, 0, 0.25)], 0.006, e, bd, res=4)
    la = vazio(0.46, -0.30, 0, 0, "lampiao", g); torno([(0.085, 0), (0.090, 0.05), (0.055, 0.075), (0.040, 0.085), (0.001, 0.085)], 0, 0, 0, e, 24, la); torno([(0.042, 0.085), (0.066, 0.15), (0.050, 0.235), (0.036, 0.25), (0.033, 0.25), (0.047, 0.232), (0.062, 0.15), (0.039, 0.088)], 0, 0, 0, b, 24, la); torno([(0.060, 0.25), (0.020, 0.31), (0.001, 0.315)], 0, 0, 0, e, 20, la); tubo([(-0.085, 0, 0.03), (-0.10, 0, 0.20), (0, 0, 0.40), (0.10, 0, 0.20), (0.085, 0, 0.03)], 0.005, e, la, res=4)
    ch = vazio(-0.02, -0.52, 0, 0, "chapeu", g); torno([(0.20, 0.004), (0.205, 0.010), (0.115, 0.016), (0.105, 0.085), (0.080, 0.115), (0.001, 0.108)], 0, 0, 0, tom("claro"), 32, ch)


RODA = (0, 12, 24)
FIG = {
    "coz_olavo": ("cozinha", coz_olavo, [0, 1]), "jar_cava": ("jardim", _cava(0.06, 4.20, -96), [0, 1, 2, 3, 4]), "por_joaquim": ("porao", _cava(1.02, 2.10, 30), [0, 1, 2, 3]), "frente_varre": ("frente", frente_varre, [0, 1, 2, 3, 4]),
    "ban_rosa": ("banheiro", ban_rosa, [0, 1]), "sot_menina": ("sotao", sot_menina, [0, 1]), "sot_rosa": ("sotao", sot_rosa, [0]),
    "sala_caixao": ("sala", sala_caixao, [0]), "coz_mesa": ("cozinha", coz_mesa, [0]), "cor_relogio": ("corredor", cor_relogio, [0]), "davi_berco": ("davi", davi_berco, [-7, 0, 7]), "vo_velas": ("vo", vo_velas, [0]), "frente_carroca": ("frente", frente_carroca, [0]),
    "jar_cruzes": ("jardim", jar_cruzes, [0]), "ban_tina": ("banheiro", ban_tina, [0]), "sot_roca": ("sotao", sot_roca, RODA), "por_ferramentas": ("porao", por_ferramentas, [0]),
}
