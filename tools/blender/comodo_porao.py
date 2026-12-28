"""CAM 9 · Porão. Medidas da maquete aprovada: 4,2 × 3,8 × 2,2 m. O alçapão fica bem em cima da boca do poço."""
from medo import *

L, P, H = 4.2, 3.8, 2.2
CAM = dict(pos=(0.2, 0.2, 2.05), alvo=(2.6, 3.0), lente=16, inclina=30, ir=26)
PIVO = 0.22
NOITE_MIN = 3
LOCAL = dict(amb=1.0, k=0.16, suave=1.2, kir=0.9, irmin=0.05, irg=1.45); DIA = dict(out=14, media=88)
PX, PY = 2.35, 1.72                                                                    # centro do poço
R0, ALT = 0.62, 0.60
FOTOS_X = [0.92, 1.46, 2.00, 2.54, 3.08]
VIGA_Z = 1.52


def tabua(comp, larg, esp, mat, pai=None, quebra=0.0, semente=1, x=0, y=0, z=0, rx=0, ry=0, rz=0, dupla=False):
    """Tábua ao longo de +X; quebra = comprimento das lascas na ponta (dupla: nas duas pontas)."""
    rnd = random.Random(semente); n = 9; v, f = [], []
    pf = [rnd.random() ** 1.6 * quebra * (1.0 if k % 2 else 0.35) for k in range(n + 1)]; pi = [rnd.random() ** 1.6 * quebra * (0.35 if k % 2 else 1.0) if dupla else 0 for k in range(n + 1)]
    for k in range(n + 1):
        yy = (k / n - 0.5) * larg
        for xx in (pi[k], comp - pf[k]):
            for zz in (0, esp * (1 if quebra == 0 else rnd.uniform(0.85, 1.0))): v.append((xx, yy, zz))
    for k in range(n): a, b = k * 4, k * 4 + 4; f += [(a, a + 2, b + 2, b), (a + 1, b + 1, b + 3, a + 3), (a, b, b + 1, a + 1), (a + 2, a + 3, b + 3, b + 2)]
    f += [(0, 1, 3, 2), (n * 4, n * 4 + 2, n * 4 + 3, n * 4 + 1)]; o = malha("tabua", v, f, mat, False, pai); o.location = (x, y, z); o.rotation_euler = (rad(rx), rad(ry), rad(rz)); return o


def pregos(pts, pai=None):
    for x, y, z in pts: torno([(0.007, 0), (0.007, 0.003), (0.002, 0.004), (0.002, -0.03)], x, y, z, M("ferro"), 8, pai)


def foto_vigia(i, x, z, torta=0.0, y=None):
    """Foto pregada na viga, com a ponta de baixo levantada. Devolve o eixo no prego."""
    y = P - 0.205 if y is None else y; arq = os.path.join(TEX, f"vigia_{i}.png"); g = vazio(x, y, z, 0, "foto_vigia"); g.rotation_euler[1] = rad(torta); lar, alt = 0.235, 0.305
    m = foto_mat(f"foto_v{i}", arq if os.path.isfile(arq) else os.path.join(TEX, "retrato_rosa.png"), None, "UV", "FLAT", 1.15, 0.55)
    b = grade("borda", 6, 8, lambda u, v: ((u - 0.5) * (lar + 0.026), -0.004 - 0.030 * (1 - v) ** 2.4 * (0.6 + 0.4 * u), (v - 1) * (alt + 0.026) + 0.022), liso("papel_foto", (0.70, 0.67, 0.58), 0.6), g, 0.001)
    grade("img", 6, 8, lambda u, v: ((u - 0.5) * lar, -0.0062 - 0.030 * (1 - v * 0.96 - 0.02) ** 2.4 * (0.6 + 0.4 * u), (v - 1) * alt + 0.009), m, g); pregos([(0, -0.012, 0.012)], g); g.children[-1].rotation_euler[0] = rad(90); return g


def escada(comp=2.38, larg=0.42):
    """Escada de mão, de pé, com o pé na origem e encostada para +Y quando girada em X."""
    g = vazio(0, 0, 0, 0, "escada"); m = textura("esc_po", "worn_planks", 0.9, (0.95, 0.82, 0.66), rel=1.2, sujeira=0.3, mundo=False, giro=90); [caixa(0.045, 0.075, comp, s * larg / 2, 0, 0, m, 0.006, pai=g) for s in (-1, 1)]; [caixa(larg + 0.03, 0.055, 0.032, 0, -0.012, 0.22 + k * 0.29, m, 0.005, pai=g, rx=(-3, 2, 4, -2)[k % 4], ry=(0, 1.5, -1, 0)[k % 4]) for k in range(8)]; return g


def monta():
    N = {}; pedra = textura("pedra_po", "old_stone_wall", 2.1, (0.88, 0.84, 0.78), rel=2.6, sujeira=0.55, suj_esc=0.7); terra = textura("terra_po", "dirt_floor", 1.9, (0.80, 0.70, 0.58), rel=2.2, sujeira=0.5, suj_esc=0.8, rugos=0.95); viga = textura("viga_po", "worn_planks", 1.4, (0.50, 0.40, 0.31), rel=1.6, sujeira=0.4, giro=90); tab = textura("tab_po", "worn_planks", 1.1, (0.86, 0.73, 0.58), rel=1.6, sujeira=0.3, mundo=False)
    N["tab"] = tab; N["casca"] = casca(L, P, H, pedra, terra, teto=False, rodape=False)
    ch = grade("chao", 90, 82, lambda u, v: (u * L, v * P, 0.006 + 0.016 * (math.sin(u * 9 + 1.3 * math.sin(v * 7)) * math.sin(v * 8 + 0.6) + 0.55 * math.sin(u * 23 + 2 * v) * math.sin(v * 19))), terra, None, 0.0)
    # o assoalho do quarto visto por baixo: tábuas, caibros e o alçapão pregado por dentro
    for k in range(20):
        w = L / 20; x = (k + 0.5) * w; ax = 0.44
        if abs(x - PX) < ax:
            for a, b in ((0, PY - 0.42), (PY + 0.42, P)): so_camera(caixa(w - 0.006, b - a, 0.03, x, (a + b) / 2, H + 0.002 * (k % 3), viga, 0.002))
        else: so_camera(caixa(w - 0.006, P, 0.03, x, P / 2, H + 0.002 * (k % 3), viga, 0.002))
    for x in (1.62, 3.08, 4.0): caixa(0.14, P, 0.18, x, P / 2, H - 0.18, viga, 0.012)
    for y in (PY - 0.47, PY + 0.47): caixa(1.35, 0.10, 0.14, PX, y, H - 0.14, viga, 0.01)
    alc = vazio(PX, PY, H - 0.005, 0, "alcapao"); [caixa(0.80 / 5 - 0.008, 0.80, 0.028, (k - 2) * 0.162, 0, 0, tab, 0.002, pai=alc) for k in range(5)]
    for s, rz in ((-0.2, 7), (0.05, -11), (0.24, 3)): tabua(1.02, 0.12, 0.028, tab, alc, x=-0.51, y=s, z=-0.032, rz=rz)
    for (x, y, dx, dy) in ((PX, PY - 0.412, 0.84, 0.012), (PX + 0.415, PY, 0.012, 0.84), (PX - 0.415, PY, 0.010, 0.84)): f = plano(dx, dy, x, y, H + 0.010, luz_mat("fresta_alc", 5.0, (1.0, 0.86, 0.66)), 180, 0); f.lightgroup = "out"
    N["l_alc"] = area(PX, PY, H - 0.06, 5.5, (0.02, 0.05, -1), 0.7, "out", (1.0, 0.88, 0.70))
    # viga da parede do fundo, com as fotos
    caixa(L, 0.15, 0.17, L / 2, P - 0.10, VIGA_Z - 0.07, viga, 0.014); [caixa(0.15, 0.13, H - 0.1, x, P - 0.09, 0, viga, 0.014) for x in (0.42, 3.62)]; [caixa(0.62, 0.10, 0.10, x, P - 0.09, z, viga, 0.01, ry=s * 45) for x, z, s in ((0.66, 1.72, 1), (3.38, 1.72, -1))]
    N["fotos"] = [foto_vigia(i, FOTOS_X[i], VIGA_Z + 0.05, (-3, 2, -5, 4)[i]) for i in range(4)]; pregos([(FOTOS_X[4], P - 0.182, VIGA_Z + 0.05)])
    N["marca5"] = plano(0.23, 0.30, FOTOS_X[4], P - 0.1755, VIGA_Z + 0.05 - 0.02, liso("marca_5", (0.36, 0.30, 0.23), 0.9), 90, 0)
    # altar: mesa de tábuas com pano encardido
    g = vazio(1.72, P - 0.58, 0, 0, "altar"); N["altar"] = g; [caixa(0.09, 0.09, 0.70, sx * 0.62, sy * 0.22, 0, viga, 0.006, pai=g) for sx in (-1, 1) for sy in (-1, 1)]; [caixa(1.48, 0.142, 0.035, 0, (k - 1.5) * 0.146, 0.70, tab, 0.004, pai=g) for k in range(4)]
    pa = pano("pano_altar", (0.62, 0.58, 0.49), 0.6, 90, 0.75)

    def f_pano(u, v):
        x = (u - 0.5) * 1.30; s = (v - 0.62) * 0.92; y0 = -0.30
        if s > -0.0: return (x, y0 + s, 0.742)
        return (x + 0.012 * math.sin(s * 14 + x * 9), y0 - 0.012 - 0.030 * abs(math.sin(x * 11 + 1.0)) * min(1, -s * 5), 0.742 + s * (0.93 + 0.12 * math.sin(x * 5.1)))
    grade("pano_altar", 70, 46, f_pano, pa, g, 0.004); N["f_pano"] = f_pano
    lou = liso("agata", (0.60, 0.58, 0.53), 0.35, brilho=0.5); N["tig"] = []
    for k in range(4): N["tig"].append(torno([(0.055, 0), (0.062, 0.012), (0.105, 0.045), (0.138, 0.085), (0.143, 0.088), (0.134, 0.084), (0.098, 0.044), (0.03, 0.022), (0.002, 0.020)], -0.48 + k * 0.32, -0.10 + 0.03 * (k % 2), 0.744, lou, 26, g))
    N["velas_p"] = [(1.72 + x, P - 0.58 + y, h) for x, y, h in ((-0.62, 0.17, 0.11), (-0.40, 0.20, 0.17), (-0.20, 0.16, 0.08), (0.0, 0.21, 0.20), (0.20, 0.17, 0.10), (0.42, 0.20, 0.15), (0.63, 0.15, 0.07))]
    N["velas"] = [vela(x, y, h, 0.023, 0.743, semente=i) for i, (x, y, h) in enumerate(N["velas_p"])]
    cz = vazio(1.72, P - 0.215, 1.02, 0, "cruz"); [caixa(*d, m_, 0.006, pai=cz, ry=r) for d, m_, r in (((0.05, 0.03, 0.44, 0, 0, -0.16), viga, 0), ((0.27, 0.03, 0.045, 0, 0, 0.10), viga, 3))]
    # o poço: três fiadas de pedra solta, boca escura e as tábuas do Olavo arrombadas de baixo
    poco = vazio(PX, PY, 0, 0, "poco"); ped = textura("pedra_poco", "stone_wall_04", 1.1, (0.92, 0.88, 0.80), rel=1.8, sujeira=0.45, suj_esc=1.6, mundo=False); rnd = random.Random(8)
    for fi in range(4):
        n = 17; hh = ALT / 4
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (fi % 2)) / n; r = R0 - 0.075 + rnd.uniform(-0.012, 0.012); b = caixa(2 * math.pi * R0 / n * rnd.uniform(0.86, 0.97), 0.15, hh * rnd.uniform(0.88, 0.99), math.cos(a) * r, math.sin(a) * r, fi * hh, ped, 0.022, rz=math.degrees(a) - 90 + rnd.uniform(-4, 4), pai=poco); b.modifiers["bisel"].segments = 3
    v, fc = [], []; n = 40
    for z, r in ((ALT - 0.03, R0 - 0.14), (0.0, R0 - 0.145), (0.02, 0.001)):
        for k in range(n): a = 2 * math.pi * k / n; v.append((math.cos(a) * r, math.sin(a) * r, z))
    fc = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]; malha("tubo_poco", v, fc, liso("umido", (0.045, 0.040, 0.034), 0.35, brilho=0.5), True, poco); torno([(R0 - 0.13, 0.02), (0.001, 0.021)], 0, 0, 0, M("breu"), 30, poco)
    N["poco"] = poco; tb = vazio(PX, PY, ALT, 0, "tabuas"); N["tabuas"] = tb
    tabua(0.52, 0.17, 0.034, tab, tb, 0.20, 3, -0.66, -0.26, 0.0, 0, -9, 14); tabua(0.44, 0.17, 0.034, tab, tb, 0.18, 5, 0.66, -0.20, 0.0, 0, -13, 186)
    tabua(0.62, 0.16, 0.034, tab, tb, 0.24, 7, -0.62, 0.02, 0.0, 6, -34, 4); tabua(0.50, 0.17, 0.034, tab, tb, 0.22, 9, 0.63, 0.06, 0.0, -5, -27, 178)
    tabua(1.36, 0.17, 0.034, tab, tb, 0.0, 11, -0.68, 0.36, 0.0, 0, 0, -3); tabua(0.55, 0.16, 0.034, tab, None, 0.25, 13, PX - 0.98, PY - 0.52, 0.02, 0, 0, 58, True); tabua(0.40, 0.15, 0.03, tab, None, 0.18, 15, PX + 0.25, PY - 0.98, 0.02, 0, 0, -21, True); tabua(0.95, 0.17, 0.034, tab, None, 0.22, 17, PX + 0.92, PY + 0.02, 0.03, 0, -44, 172)
    pregos([(PX + x, PY + y, ALT + 0.036) for x, y in ((-0.60, -0.26), (-0.58, -0.20), (0.60, -0.23), (0.58, -0.16), (-0.57, 0.04), (0.58, 0.08), (-0.6, 0.36), (0.6, 0.33))])
    # escada deitada no chão, junto da parede leste, e o resto do porão esquecido
    N["escada"] = escada(); N["escada"].rotation_euler = (rad(-90), 0, rad(-5)); N["escada"].location = (3.42, 0.30, 0.06)
    N["balde"] = vazio(1.42, 1.10, 0.012, 40, "balde"); modelo("wooden_bucket_01", 0, 0, 0, 0, alt=0.30, pai=N["balde"], tom=0.9); N["corda"] = tubo([(1.42, 1.10, 0.29), (1.52, 1.28, 0.20), (1.62, 1.20, 0.036), (1.80, 1.32, 0.036), (1.66, 1.50, 0.05), (1.70, 1.60, 0.45), (1.84, 1.66, 0.645)], 0.011, pano("corda", (0.42, 0.35, 0.24), 1.0, 200, 0.4), None, res=8)
    # o que a casa guardou aqui embaixo: barril no canto, prateleira de conservas, latão de leite, engradado, pá e machado
    N["barril"] = modelo("wine_barrel_01", 3.74, 3.28, 0.02, 20, alt=0.86, tom=0.9); N["latao"] = latao_leite(0.42, 2.62, 30, 0.60); N["engr"] = engradado(0.44, 2.05, 82)["g"]; N["cesto"] = modelo("wicker_basket_01", 0.56, 1.46, 0.02, 30, larg=0.46, tom=0.9)
    pr = N["prat"] = vazio(L - 0.19, 2.10, 0.01, -90, "prateleira"); [caixa(0.045, 0.30, 1.46, s * 0.60, 0, 0, viga, 0.005, pai=pr) for s in (-1, 1)]; [caixa(1.16, 0.29, 0.030, 0, 0, z, tab, 0.004, pai=pr) for z in (0.16, 0.56, 0.96, 1.36)]; rn = random.Random(5); N["potes"] = []
    for z, n in ((0.19, 5), (0.59, 6), (0.99, 6)):
        for k in range(n): N["potes"].append(pote_vidro(-0.47 + 0.94 * k / (n - 1) + rn.uniform(-0.02, 0.02), rn.uniform(-0.05, 0.03), z + 0.001, rn.uniform(0.052, 0.066), rn.uniform(0.15, 0.22), ((0.30, 0.17, 0.05), (0.10, 0.13, 0.04), (0.34, 0.08, 0.05), (0.42, 0.36, 0.24))[rn.randrange(4)], pr))
    modelo("oil_tin", -0.34, 0, 1.391, 14, alt=0.26, pai=pr, tom=0.9); modelo("Lantern_01", 0.10, 0, 1.391, -20, alt=0.28, pai=pr, tom=0.8); modelo("can_rusted", 0.42, 0, 1.391, 8, alt=0.15, pai=pr)
    N["pa"] = modelo("rusted_spade_01", 3.02, P - 0.24, 0.02, 0, alt=1.16, tom=1.1)
    plano(0.55, 0.38, 2.9, P - 0.004, 1.98, textura("cimento", "worn_plaster_wall", 1.2, (0.78, 0.77, 0.74), rel=1.0), 90, 0)                    # o respiro cimentado
    plano(1.5, 1.2, PX - 0.05, PY - 0.55, 0.026, mancha("umido_chao", 0.6, (0.035, 0.028, 0.020), 2.4, 3.0), 0, 20)
    # a luz: um lampião da equipe, pendurado no caibro perto da câmera
    lx, ly, lz = 3.08, 2.66, 1.40; lp = modelo("Lantern_01", lx, ly, lz, 25, alt=0.32, tom=0.7); N["lamp_obj"] = lp; tubo([(lx, ly, lz + 0.30), (lx, ly, 2.03)], 0.004, M("ferro")); b = bola(0.026, lx, ly, lz + 0.13, luz_mat("lampiao", 60, (1.0, 0.76, 0.45)), sz=1.9, seg=12); b.lightgroup = "lamp"; b.visible_shadow = False; N["luz"] = ponto(lx, ly, lz + 0.14, 34, "lamp", 0.03, (1.0, 0.74, 0.46))
    for o in filhos(lp): o.visible_shadow = False
    import novas_porao; novas_porao.pecas_novas(N)                                      # rodada 7: três lampiões apagados, a foice na pedra e os sacos de sal
    mundo(0.036, (0.62, 0.62, 0.62)); camera(**CAM); return N


def _velas(N, m, q=0):
    m.esconder(*N["velas"]); [m.novo(vela(x, y, h, 0.023, 0.743, True, None, "out", 1.5, i)) for i, (x, y, h) in enumerate(N["velas_p"] + [(1.72 + 0.10, P - 0.58 - 0.02, 0.13)])]


def _tigelas(N, m, q=0):
    """As quatro tigelas cheias até a borda; o que passou da borda o pano do altar bebeu e escorreu pela frente."""
    s = liso("coisa", (0.012, 0.006, 0.005), 0.12, brilho=0.8); g = vazio(0, 0, 0, 0, "coisa", N["altar"]); m.novo(g); rnd = random.Random(7)
    for k in range(4):
        x, y = -0.48 + k * 0.32, -0.10 + 0.03 * (k % 2); torno([(0.139, 0.0), (0.137, 0.004), (0.001, 0.006)], x, y, 0.744 + 0.083, s, 26, g)
        for a, e in ((-104 + 25 * k, 0.0048), (-74, 0.0070), (-52 - 9 * k, 0.0040), (-88 + 6 * k, 0.0030)): ca, sa = math.cos(rad(a)), math.sin(rad(a)); fim = rnd.choice((0.749, 0.749, 0.772)); tubo([(x + ca * 0.135, y + sa * 0.135, 0.832), (x + ca * 0.1455, y + sa * 0.1455, 0.822), (x + ca * 0.106, y + sa * 0.106, 0.782)] + ([(x + ca * 0.068, y + sa * 0.068, 0.750)] if fim < 0.75 else []), e, s, g, res=4)

    def f(u, v):                                                                       # a imagem dobra junto com o pano: tampo e frente
        t = -0.36 + 0.66 * v; px, py, pz = N["f_pano"](u, 0.62 + t / 0.92); k = max(0.0, min(1.0, -t / 0.02)); return px, py - 0.0048 * k, pz + 0.0048 * (1 - k)
    o = grade("sangue_pano", 110, 66, f, foto_mat("tx_sangue_altar", os.path.join(TEX, "sangue_altar.png"), None, "UV", "FLAT", 1.0, 0.5, alfa="canal"), g); o.visible_shadow = False


def _escada(N, m, q=0):
    m.esconder(N["escada"]); a = vazio(3.42, 1.98, 0.0, 104, "esc"); e = escada(); e.parent = a; e.rotation_euler = (rad(-24), 0, 0); m.novo(a)


def _unhas(N, m, q=0):
    """Treze riscos: duas mãos descendo pela pedra do poço (4 + 4) e uma arrastada para fora, na terra, na direção da câmera (5)."""
    d = (Vector((CAM["pos"][0], CAM["pos"][1], 0)) - Vector((PX, PY, 0))).normalized(); s = Vector((-d.y, d.x, 0)); [_na_pedra(m, "unhas_pedra_%d.png" % k, g, z, 0.38, 0.55) for k, (g, z) in enumerate(((-15, 0.590), (25, 0.600)))]                     # 38 × 55 cm de pedra cada mão
    x, y, _z = Vector((PX, PY, 0)) + d * (R0 + 0.08 + 1.133 / 2) + s * 0.05; marca(m, "unhas_terra.png", x, y, 0.0365, 0.667, 1.133, 0, math.degrees(math.atan2(d.x, -d.y)), 0.95)


def _foto5(): g = foto_vigia(4, FOTOS_X[4] - 0.03, VIGA_Z + 0.05, 1.5); g.scale = (1.66, 1.0, 1.66); return g           # a sua é maior que as outras


def _quinta(N, m, q=0): m.esconder(N["marca5"]); m.novo(_foto5())


def _inquilino(N, m, q=0):
    """0 = só as mãos na beira · 1 = o alto da cabeça · 2 = a cabeça mais alta. As tábuas que tampavam a boca foram parar no chão."""
    m.esconder(*N["tabuas"].children[:4]); tab = N["tab"]; m.novo(figura("inquilino", PX, PY, ALT, 305, int(q)))
    m.novo(tabua(0.56, 0.17, 0.034, tab, None, 0.20, 3, PX - 1.16, PY + 0.16, 0.03, 0, 0, -38)); m.novo(tabua(0.48, 0.17, 0.034, tab, None, 0.18, 5, PX - 0.42, PY - 1.06, 0.03, 0, 0, 24))


def _fotos_caem(N, m, q=0):
    """Final verdadeiro: as fotos caem da viga, uma por uma (a quinta também). q = quantas já caíram."""
    f5 = _foto5(); m.novo(f5); m.esconder(N["marca5"]); fs = N["fotos"] + [f5]; ordem = [2, 0, 3, 1, 4]
    for j in range(int(q)):
        i = ordem[j]; m.esconder(fs[i]); g = foto_vigia(i, FOTOS_X[i] + (0.10, -0.12, 0.16, -0.05, 0.05)[j], 0.10, 0, P - 0.80 - 0.10 * j if i != 2 else P - 1.05); g.rotation_euler = (rad(-88), 0, rad((40, -25, 110, 15, -60)[j])); g.scale = (1.66, 1.0, 1.66) if i == 4 else (1, 1, 1); m.novo(g)


def _da_vo():
    import comodo_vo; return comodo_vo


def _cadeira(N, m, q=0):
    """A cadeira de balanço da Vó desceu para o porão e está de frente para o poço."""
    x, y = 2.72, 0.62; c = _da_vo().cadeira_balanco(x, y, 0, True); c["base"].rotation_euler[2] = math.atan2(PX - x, y - PY); c["base"].location.z = 0.022; m.novo(c["base"])


def _na_pedra(m, img, graus, topo_, larg, alt, rugos=0.75):
    """Imagem na curva de fora do poço. graus = para que lado do rumo da câmera (cresce para a direita)."""
    r = R0 + 0.022; c = math.atan2(CAM["pos"][1] - PY, CAM["pos"][0] - PX) + rad(graus); o = grade("mancha_nova", max(12, round(larg / 0.01)), 4, lambda u, v: (PX + math.cos(c + (u - 0.5) * larg / r) * r, PY + math.sin(c + (u - 0.5) * larg / r) * r, topo_ - alt * (1 - v)), foto_mat("tx_" + img, os.path.join(TEX, img), None, "UV", "FLAT", 1.0, rugos, alfa="canal")); o.visible_shadow = False; m.novo(o); return o


def _sangue(N, m, q=0):
    """O poço transborda: o sangue passa da borda, desce pela pedra e abre uma poça até o balde."""
    _na_pedra(m, "sangue_poco.png", -4, ALT + 0.006, 1.25, 0.60, 0.22); p = marca(m, "sangue_poca.png", 1.60, 1.10, 0.036, 1.50, 1.20, 0, 25, 0.20); next(n for n in p.data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Specular IOR Level"].default_value = 0.10


def _balde(N, m, q=0): m.esconder(N["corda"]); voa(m, N["balde"], q, -0.36, 0.74, 0.74, 24, -16, 20, 0.5)


def _roda(N, m, q=0):
    """Cinco pessoas de luto em volta do poço, olhando para dentro."""
    m.esconder(N["corda"], N["balde"])
    for k, a in enumerate((172, 232, 292, 22, 100)): x, y = PX + 0.98 * math.cos(rad(a)), PY + 0.98 * math.sin(rad(a)); m.novo(figura("enlutada", x, y, 0.02, math.degrees(math.atan2(PX - x, y - PY)), k % 3))


def _fotos_viradas(N, m, q=0):
    for i, g in enumerate(N["fotos"]):
        mt = foto_mat(f"foto_f{i}", os.path.join(TEX, f"vigia_frente_{i}.png"), None, "UV", "FLAT", 1.45, 0.55); [m.material(o, mt) for o in filhos(g) if o.name.startswith("img")]


def _mesa_virada(N, m, q=0):
    """O altar tombado para a frente; as tigelas e as velas rolaram."""
    m.esconder(*N["tig"], *N["velas"]); m.mover(N["altar"], (-0.26, -0.14, 0.368), (92, 0, 5)); lou = liso("agata", (0.60, 0.58, 0.53), 0.35, brilho=0.5); pf = [(0.055, 0), (0.062, 0.012), (0.105, 0.045), (0.138, 0.085), (0.143, 0.088), (0.134, 0.084), (0.098, 0.044), (0.03, 0.022), (0.002, 0.020)]
    for x, y, rx, ry, z in ((1.02, 2.02, 180, 0, 0.115), (1.44, 1.84, 0, 0, 0.03), (0.66, 1.90, 62, 20, 0.12), (1.62, 2.14, 180, 0, 0.115)): m.novo(torno(pf, x, y, z, lou, 26, rx=rx, ry=ry))
    for i, (x, y, rz) in enumerate(((1.10, 1.66, 30), (1.32, 2.12, -50), (1.50, 1.56, 80))): v = vela(0, 0, 0.15, 0.023, 0, semente=i); g = vazio(x, y, 0.05, rz, "vela_c"); v.parent = g; g.rotation_euler[0] = rad(90); m.novo(g)


def _escrito(N, m, q=0): marca(m, "ele_sobe.png", L - 0.012, 0.80, 1.36, 1.24, 0.94, 90, -90, 0.4)


def _cavalinho(N, m, q=0):
    import comodo_davi; x, y = 1.30, 1.02; m.esconder(N["balde"], N["corda"]); c = comodo_davi.cavalinho(x, y, 138); c["base"].location.z = 0.02; m.novo(c["base"])


def _potes(N, m, q=0):
    """Os potes saíram da prateleira e fizeram um círculo no chão, cada um com uma vela no meio da roda."""
    m.esconder(*N["potes"], N["corda"]); rn = random.Random(5)
    for k in range(15): a = rad(150 + 13.5 * k); x, y = PX + 0.94 * math.cos(a), PY + 0.94 * math.sin(a); (x > 0.6 and y > 0.3) and m.novo(pote_vidro(x, y, 0.052 if min(math.hypot(x - 1.48, y - 1.35), math.hypot(x - 2.63, y - 0.81)) < 0.14 else 0.022, 0.062, 0.20, ((0.30, 0.17, 0.05), (0.10, 0.13, 0.04), (0.34, 0.08, 0.05), (0.42, 0.36, 0.24))[k % 4]))


def _vulto(N, m, q=0): m.novo(figura("vulto", 2.74, 2.48, 0.02, olha_camera(CAM, 2.74, 2.48), 0)); m.esconder(N["pa"])      # entre o poço e a prateleira, na frente do lampião: contra a luz


def _fechado(N, m, q=0):
    """O poço está fechado de novo: tábuas inteiras, pregadas, com pedras em cima."""
    m.esconder(N["tabuas"]); g = vazio(PX, PY, ALT, 0, "tampa_p"); m.novo(g); tab = N["tab"]
    for k in range(7): tabua(1.30 - 0.10 * abs(k - 3) ** 1.3, 0.165, 0.034, tab, g, 0.0, 20 + k, -0.65 + 0.05 * abs(k - 3) ** 1.3, (k - 3) * 0.172, 0.0, 0, 0, (1, -1, 0.5, -0.6, 1, -1, 0.4)[k])
    for y in (-0.34, 0.34): tabua(1.10, 0.12, 0.030, tab, g, 0.0, 33, -y * 1.62, -0.55, 0.036, 0, 0, 90)
    ped = textura("pedra_poco", "stone_wall_04", 1.1, (0.92, 0.88, 0.80)); rn = random.Random(4); [bola(rn.uniform(0.09, 0.13), x, y, 0.13, ped, sx=1.2, sy=0.95, sz=0.72, pai=g, seg=18) for x, y in ((-0.20, 0.10), (0.12, -0.16), (0.20, 0.20))]


def _pegadas(N, m, q=0): pegadas(m, [(1.72, 1.28), (1.10, 0.92), (0.55, 0.62)], 0.036, 0.145, "pegada_sal.png"); pegadas(m, [(1.72, 2.10), (1.20, 2.40), (0.86, 2.86)], 0.036, 0.145, "pegada_sal.png")


# ── rodada 5: ficam paradas até alguém limpar ──────────────────────
def _tabuas_chao(N, m):
    m.esconder(*N["tabuas"].children[:4]); m.novo(tabua(0.56, 0.17, 0.034, N["tab"], None, 0.20, 3, PX - 1.16, PY + 0.16, 0.03, 0, 0, -38)); m.novo(tabua(0.48, 0.17, 0.034, N["tab"], None, 0.18, 5, PX - 0.42, PY - 1.06, 0.03, 0, 0, 24))


def _ladrao_poco(N, m, q=0):
    """O ladrão de cabeça para baixo no poço: só as pernas para fora. A lanterna dele ficou acesa no chão."""
    _tabuas_chao(N, m); g = figura("ladrao_pernas", PX - 0.04, PY - 0.02, ALT + 0.01, 214); m.novo(g); clareia(m, g, CAM, 0.10, 1.0, alvo=(PX, PY, 1.0)); lanterna(m, 1.22, 1.62, 0.03, 60, (PX - 0.2, PY, 0.4), 22)


def _no_canto(N, m, q=0):
    """Um velho de pijama de frente para a parede do fundo. O corpo está de costas; o rosto, virado inteiro para trás."""
    x, y = 2.98, P - 0.36; m.esconder(N["pa"]); g = figura("no_canto", x, y, 0.02, olha_camera(CAM, x, y) + 180, 1); escurece(g, 0.36); m.novo(g); clareia(m, g, CAM, 0.05, 1.0)


def _ponte(N, m, q=0):
    """Uma mulher dobrada para trás, de mãos e pés no chão, com a cabeça pendurada de cabeça para baixo, olhando para a câmera."""
    x, y = 1.38, 2.26; m.mover(N["cesto"], (2.18, 0.76, 0.02), (0, 0, 48), abs_=True); g = figura("ponte", x, y, 0.024, olha_camera(CAM, x, y)); m.novo(g); clareia(m, g, CAM, 0.12, 1.0, alvo=(x, y, 0.5))      # o cesto estava onde ela apoia a mão: foi empurrado


def _grita(N, m, q=0):
    """Uma mulher parada na frente do poço, com o queixo caído até o peito e dois buracos no lugar dos olhos."""
    x, y = 1.40, 1.92; g = figura("grita", x, y, 0.022, olha_camera(CAM, x, y)); m.novo(g); clareia(m, g, CAM, 0.12, 1.0)


def _barril(N, m, q=0): m.esconder(N["barril"]); marca(m, "sangue_poca.png", 3.70, 3.24, 0.030, 0.62, 0.58, 0, 10, 0.4)


PODE = [("tabuas", "poco"), ("tabua", "poco"), ("chao", ""), ("altar", "pano_altar"), ("tubo", ""), ("inquilino", "poco"), ("inquilino", "chao"), ("inquilino", "piso"), ("altar", "vela")]; FORA = ("caixa",)
ANOM = {"por_velas": _velas, "por_tigelas": _tigelas, "por_escada": _escada, "por_unhas": _unhas, "por_quinta_foto": _quinta, "por_inquilino": _inquilino, "por_fotos_cairam": _fotos_caem, "davi_coelho_fora": lambda N, m, q=0: coelho_em(m, CAM, 1.15, 1.84, 0.03, 1.5),
        "por_cadeira": _cadeira, "por_sangue": _sangue, "por_balde": _balde, "por_roda": _roda, "por_fotos_viradas": _fotos_viradas, "por_mesa_virada": _mesa_virada, "por_escrito": _escrito, "por_cavalinho": _cavalinho, "por_potes": _potes, "por_vulto": _vulto, "por_fechado": _fechado, "por_pegadas": _pegadas,
        "por_ladrao_poco": _ladrao_poco, "por_no_canto": _no_canto, "por_ponte": _ponte, "por_grita": _grita, "por_barril": _barril}
QUADROS = {"por_balde": [0, 1, 2], "por_inquilino": [2, 1], "por_fotos_cairam": [0, 1, 2, 3, 4, 5]}
NOITES = {"por_fotos_cairam": [3], "davi_coelho_fora": [3], "por_ladrao_poco": [3], "por_no_canto": [3], "por_ponte": [3], "por_grita": [3], "por_barril": [3]}
historia(globals())
