"""CAM 5 · Quarto do Davi. Medidas da maquete aprovada: 3,6 × 3,4 × 3,0 m."""
from medo import *

L, P, H = 3.6, 3.4, 3.0
CAM = dict(pos=(3.4, 0.2, 2.85), alvo=(0.9, 2.5), lente=16, inclina=37, ir=42)
PIVO = 0.29; NOITE_MIN = 2; LOCAL = dict(amb=0.95, k=0.15, kir=0.3, suave=1.2); DIA = dict(out=11, media=122)
CX, CY, CW, CL, CZ = 0.80, 2.30, 0.92, 1.86, 0.46
ENTREABERTA = 34                                                                       # a porta abre para o Corredor: é a mesma abertura que a câmera de lá mostra (estado2 do comodo_corredor)


def grade_cama(x, y, larg, alt, rz=0):
    g = vazio(x, y, 0, rz, "grade"); m = liso("ferro_b", (0.36, 0.35, 0.33), 0.5, 0.2); [tubo([(s * larg / 2, 0, 0), (s * larg / 2, 0, alt - 0.1), (s * larg / 2, 0, alt)], 0.018, m, g) for s in (-1, 1)]; [bola(0.028, s * larg / 2, 0, alt + 0.012, m, pai=g, seg=12) for s in (-1, 1)]
    for z in (alt - 0.02, 0.40): cil(0.014, larg, 0, 0, z, m, "X", 10, pai=g)
    for k in range(7): cil(0.008, alt - 0.44, -larg / 2 + larg * (k + 1) / 8, 0, 0.40 + (alt - 0.44) / 2, m, lados=8, pai=g)
    return g


def cavalinho(x, y, rz):
    """Cavalinho de balanço de madeira pintada. Pivô no chão."""
    b = vazio(x, y, 0, rz, "cav_base"); p = vazio(0, 0, 0, 0, "cav", b); m = madeira("cavalo", (0.42, 0.37, 0.30), (0.26, 0.21, 0.16), 0, 0.5); e = madeira("cav_e", (0.10, 0.055, 0.032), (0.05, 0.028, 0.017), 0, 0.4)
    for s in (-1, 1): tubo([(xx, s * 0.13, 0.02 + 0.11 * (abs(xx) / 0.5) ** 2) for xx in [-0.5 + 0.1 * k for k in range(11)]], 0.020, e, p)
    for xx in (-0.27, 0.27): caixa(0.05, 0.30, 0.022, xx, 0, 0.045, e, 0.004, pai=p)
    bola(0.165, 0, 0, 0.50, m, sx=1.75, sy=0.78, sz=0.82, pai=p)
    for sx in (-1, 1):
        for s in (-1, 1): tubo([(sx * 0.19, s * 0.07, 0.46), (sx * 0.27, s * 0.105, 0.28), (sx * 0.29, s * 0.125, 0.07)], 0.030, m, p)
    grade("pescoco", 18, 12, lambda u, v: (0.20 + 0.20 * v + math.cos(u * 6.2832) * (0.105 - 0.045 * v), math.sin(u * 6.2832) * (0.075 - 0.02 * v), 0.54 + 0.28 * v), m, p); bola(0.075, 0.45, 0, 0.845, m, sx=1.75, sy=0.75, sz=0.85, pai=p).rotation_euler[1] = rad(28)
    [torno([(0.018, 0), (0.014, 0.03), (0.002, 0.065)], 0.385, s * 0.035, 0.90, m, 10, p) for s in (-1, 1)]; [bola(0.010, 0.475, s * 0.052, 0.865, M("breu"), pai=p, seg=10) for s in (-1, 1)]; cil(0.013, 0.30, 0.36, 0, 0.74, e, "Y", 12, pai=p)
    cr = pano("crina", (0.07, 0.055, 0.045), 0.9, 30, 0.2); rnd = random.Random(6); [tubo([(0.36 - 0.017 * k, 0, 0.90 - 0.026 * k), (0.33 - 0.017 * k, rnd.uniform(-0.07, 0.07), 0.86 - 0.026 * k), (0.31 - 0.017 * k, rnd.uniform(-0.09, 0.09), 0.79 - 0.026 * k)], 0.009, cr, p, res=3) for k in range(12)]; [tubo([(-0.28, 0, 0.55), (-0.37, rnd.uniform(-0.03, 0.03), 0.50), (-0.40 + rnd.uniform(-0.02, 0.02), rnd.uniform(-0.05, 0.05), 0.33)], 0.008, cr, p, res=3) for _ in range(10)]
    grade("sela", 16, 10, lambda u, v: ((v - 0.5) * 0.24, math.cos(math.pi * u) * 0.138, 0.505 + math.sin(math.pi * u) * 0.150), pano("sela", (0.20, 0.06, 0.05), 0.3, 60, 0.3), p, 0.012); return dict(base=b, piv=p)


def caixinha(x, y, z, rz):
    """Caixinha de música: tampa com espelho e a bailarina (só aparece aberta)."""
    g = vazio(x, y, z, rz, "caixinha"); m = madeira("cx_m", (0.20, 0.11, 0.06), (0.10, 0.055, 0.03), 0, 0.3); w, d, h = 0.36, 0.25, 0.14; c = caixa(w, d, h, 0, 0, 0, m, 0.008, pai=g); caixa(w - 0.03, d - 0.03, 0.004, 0, 0, h, pano("cetim_c", (0.45, 0.16, 0.18), 0.4, 60, 0.1), 0, pai=g)
    piv = vazio(0, d / 2, h + 0.004, 0, "tampa", g); caixa(w, d, 0.035, 0, -d / 2, 0, m, 0.008, pai=piv); caixa(w - 0.06, d - 0.06, 0.004, 0, -d / 2, -0.004, liso("espelho", (0.75, 0.76, 0.78), 0.05, 0.9), 0, pai=piv); [caixa(0.05, 0.01, 0.03, s * 0.1, -d / 2 - 0.004, h - 0.045, M("latao"), 0.002, pai=g) for s in (0,)]
    b = vazio(0.02, -0.02, h, 0, "bailarina", g); lo = M("louca"); torno([(0.03, 0), (0.03, 0.006), (0.004, 0.008), (0.004, 0.06), (0.055, 0.075), (0.012, 0.095), (0.016, 0.125), (0.006, 0.137), (0.015, 0.152), (0.0, 0.168)], 0, 0, 0, lo, 18, b); [tubo([(0, 0, 0.122), (s * 0.03, -0.01, 0.15), (s * 0.012, -0.01, 0.185)], 0.003, lo, b, res=3) for s in (-1, 1)]; esconde(b); return dict(g=g, tampa=piv, bai=b)


def guarda_roupa(x, y):
    g = vazio(x, y, 0, 0, "guarda_roupa"); m, mx = madeira("gr", (0.095, 0.054, 0.032), (0.046, 0.026, 0.016), 2, 0.4), madeira("gr_x", (0.095, 0.054, 0.032), (0.046, 0.026, 0.016), 0, 0.4); w, d, h = 1.12, 0.52, 1.92
    caixa(w + 0.04, d + 0.02, 0.10, 0, 0, 0, mx, 0.01, pai=g); [caixa(0.035, d, h - 0.1, s * (w / 2 - 0.017), 0, 0.10, m, 0.004, pai=g) for s in (-1, 1)]; caixa(w, 0.02, h - 0.1, 0, d / 2 - 0.01, 0.10, M("breu"), 0, pai=g); caixa(w - 0.06, d - 0.03, 0.02, 0, 0, 0.10, M("breu"), 0, pai=g); caixa(w + 0.08, d + 0.06, 0.07, 0, -0.01, h - 0.02, mx, 0.02, pai=g); po = []
    for s in (-1, 1):
        q = vazio(s * (w / 2 - 0.02), -d / 2, 0.13, 0, "porta_gr", g); lw = w / 2 - 0.024; caixa(lw, 0.028, h - 0.18, -s * lw / 2, 0, 0, m, 0.006, pai=q); [caixa(lw - 0.14, 0.012, hh, -s * lw / 2, -0.018, z, mx, 0.02, pai=q) for z, hh in ((0.09, 0.66), (0.86, 0.80))]; bola(0.017, -s * (lw - 0.05), -0.035, 0.82, M("latao"), pai=q, seg=12); po.append(q)
    cil(0.012, w - 0.08, 0, 0, 1.70, M("ferro"), "X", 10, pai=g); rp = pano("roupa_v", (0.24, 0.22, 0.20), 0.3, 70, 0.4)
    for k in range(5): xx = -0.36 + 0.09 * k; grade("roupa", 10, 10, lambda u, v, xx=xx, k=k: (xx + 0.02 * math.sin(u * 7 + k), (u - 0.5) * 0.36, 1.66 - (0.75 + 0.1 * (k % 3)) * v), rp, g, 0.02)
    return dict(g=g, portas=po)


def cubo_letra(x, y, z, rz, casa, s=0.115, pai=None):
    """Cubo de madeira com uma casa do atlas cubos.png (4 × 2: A 1 V 3 D 7 I 0) virada para −Y e para cima."""
    g = vazio(x, y, z, rz, "cubo", pai); caixa(s, s, s, 0, 0, 0, madeira("cubo_m", (0.45, 0.36, 0.25), (0.32, 0.25, 0.17), 0, 0.6), 0.006, pai=g); m = foto_mat("tx_cubos", os.path.join(TEX, "cubos.png"), None, "UV", "FLAT", 1.15, 0.8); i, j = casa % 4, 1 - casa // 4
    for (a, b, c, rx, r2) in ((0, -s / 2 - 0.0012, s / 2, 90, 0), (0, 0, s + 0.0012, 0, 0), (s / 2 + 0.0012, 0, s / 2, 90, 90)):
        o = plano(s * 0.94, s * 0.94, a, b, c, m, rx, r2, g); u = o.data.uv_layers[0].data; [setattr(u[k], "uv", ((i + q[0]) / 4, (j + q[1]) / 2)) for k, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    return g


def coberta(mat, corpo=False, nome="coberta"):
    """Colcha de retalhos na cama; corpo=True: com a forma de alguém comprido demais por baixo."""
    def f(u, v):
        px, py = (u - 0.5) * (CW + 0.34), -CL / 2 + 0.02 + (v * (CL * (1.0 if corpo else 0.70)) - (0.30 if corpo else 0.0)); ex = max(0, abs(px) - CW / 2); z = CZ + 0.035 + 0.008 * math.sin(px * 17 + py * 9) + 0.007 * math.sin(py * 23)
        if corpo:
            t = (py + CL / 2) / CL; w = 0.15 + 0.07 * math.exp(-((t - 0.70) / 0.13) ** 2) - 0.03 * (t < 0.3); al = 0.19 * math.exp(-((t - 0.72) / 0.16) ** 2) + 0.12 + 0.05 * math.exp(-((t - 0.32) / 0.07) ** 2) + 0.09 * math.exp(-((t + 0.12) / 0.045) ** 2); cx = 0.03 * math.sin(t * 5); z += al * math.exp(-abs((px - cx) / w) ** 2.6)
            if py < -CL / 2 - 0.02: z -= 0.02
        q = min(ex, 0.17); return (CX + math.copysign(min(abs(px), CW / 2 + 0.02), px) + 0.014 * math.sin(py * 19) * (ex > 0), CY + py, z - q * 1.25)
    return grade(nome, 46, 84, f, mat, None, 0.016)


def _ramo(N, seca=False): return arruda(0.37, -0.028, 1.95, 0, seca, N["porta"]["folha"], 1.1)      # pendurado na folha: vai com ela


def monta():
    N = {}; al = textura("parede_davi", "plastered_wall_04", 2.4, (0.72, 0.74, 0.74), rel=0.5, sujeira=0.45, suj_esc=0.8); piso = textura("piso_davi", "old_wooden_floor_02", 2.0, (0.78, 0.62, 0.48), giro=0, rel=1.2, sujeira=0.45, suj_esc=1.1, desl=(0.4, 0.2, 0))
    N["casca"] = casca(L, P, H, al, piso, buracos=[("W", 1.30, 2.10, 1.0, 2.2), ("W", 0.12, 0.88, 0, 2.62)]); bar = textura("barrado", "plastered_wall_04", 2.4, (0.33, 0.37, 0.40), rel=0.5, sujeira=0.5, suj_esc=1.0)           # barrado de tinta a óleo até 1 m
    [caixa(b - a, 0.008, 0.86, (a + b) / 2, P - 0.004, 0.17, bar, 0) for a, b in ((0, L),)]; [caixa(0.008, b - a, 0.86, 0.004, (a + b) / 2, 0.17, bar, 0) for a, b in ((0.97, P),)]; caixa(L, 0.012, 0.03, L / 2, P - 0.006, 1.03, M("escura_x"), 0.003); caixa(0.012, P - 0.97, 0.03, 0.006, (P + 0.97) / 2, 1.03, M("escura_y"), 0.003)
    N["porta"] = porta("W", 0.50, L, P, 0.74, 2.2, dobra=-1, fundo=False, luz=0.08); N["porta"]["folha"].rotation_euler[2] = rad(ENTREABERTA); corredor_atras(-0.12, -1, 2.9, 0.0, 1.25, 11, False)
    N["janela"] = janela("W", 1.70, L, P, 0.8, 1.2, 1.0, 0.30, vidros=(2, 2), fora=(0.172, 0.0915, 0.924, 1.166)); ce = [o for o in filhos(N["janela"]) if o.name.startswith("vidraca")][0]; ce.location.y += 0.55; ce.scale = (2.6, 1.7, 1)
    for k in (0, 3): ce.data.vertices[k].co.x = -0.169; ce.data.uv_layers[0].data[k].uv.x = 0.289      # o céu acaba antes da porta: a parte que sobra não aparece pela janela, e pela fresta se veria a rua no lugar do Corredor
    N["luar"] = area(-0.6, 1.70, 1.85, 30, (1, 0.10, -0.62), 0.7, "out", (0.8, 0.86, 1.0), 1.0)
    ct = pano("cortina_d", (0.52, 0.50, 0.46), 0.3, 120, 0.5); [grade("cort_d", 20, 12, lambda u, v, a=a, s=s: (0.13 + 0.022 * math.sin(u * 26 + s), a + (u - 0.5) * 0.20 + 0.01 * math.sin(v * 7), 2.36 - 1.55 * v), ct, None, 0.006) for a, s in ((1.24, 0), (2.17, 2))]; cil(0.011, 1.3, 0.13, 1.70, 2.38, M("ferro"), "Y", 10)
    # cama e coelho
    N["cab"] = grade_cama(CX, CY + CL / 2 + 0.03, CW, 1.12); N["pes"] = grade_cama(CX, CY - CL / 2 - 0.03, CW, 0.86); N["cama_px"] = [caixa(0.03, CL, 0.05, CX + s * CW / 2, CY, 0.30, M("ferro"), 0.004) for s in (-1, 1)] + [caixa(CW - 0.04, CL - 0.02, 0.17, CX, CY, 0.31, pano("colchao", (0.55, 0.53, 0.47), 0.3, 40, 0.4), 0.05)]; caixa(CW, CL, 0.01, CX, CY, 0.035, M("breu"), 0)
    pil = pano("fronha", (0.70, 0.69, 0.65), 0.4, 90, 0.2); tv = grade("travesseiro", 20, 14, lambda u, v: (CX + (u - 0.5) * 0.62, CY + CL / 2 - 0.22 + (v - 0.5) * 0.36, CZ + 0.04 + 0.12 * (math.sin(math.pi * u) * math.sin(math.pi * v)) ** 0.45), pil, None, 0.02); N["trav"] = tv
    cm = foto_mat("retalhos", "colcha.png", None, "UV", "FLAT", 0.80, mofo=0.2, rel=0.6); cm.node_tree.nodes["Mapping"].inputs["Scale"].default_value = (2.4, 3.2, 1); N["coberta"] = coberta(cm); N["coberta_corpo"] = coberta(cm, True, "coberta_c"); esconde(N["coberta_corpo"]); N["coelho"] = coelho(CX + 0.02, CY + 0.36, CZ + 0.06, 282)
    # guarda-roupa, caixinha, cavalinho, cubos, desenhos
    N["gr"] = guarda_roupa(2.72, P - 0.29); N["cx"] = caixinha(2.66, P - 0.33, 1.975, -8); N["cav"] = cavalinho(2.90, 1.26, 218)
    N["cubos"] = [cubo_letra(x, y, 0.010, r, c) for x, y, r, c in ((1.62, 1.32, 24, 0), (1.86, 1.52, -31, 4), (1.50, 1.54, 63, 2), (1.80, 1.22, 8, 6), (1.66, 1.68, -52, 5), (2.04, 1.38, 41, 7))]
    N["des"] = [papel_plano(f"desenho_{k}.png", x, P - 0.012, z, 0.27, 0.21, 90, 0, alfa=False, ganho=1.1, nome=f"des{k}") for k, (x, z) in enumerate(((1.42, 1.72), (1.76, 1.78), (1.45, 1.40), (1.79, 1.45)))]; [setattr(o, "rotation_euler", Euler((rad(90), rad(t), 0))) for o, t in zip(N["des"], (3, -4, -2, 5))]
    N["lampada"], N["luz"] = lampada(1.8, 1.7, H, 0.62, 34)
    N["sal"] = [linha_sal(0.09, 0.14, 0.09, 0.86, 0.045), linha_sal(0.10, 1.32, 0.10, 2.08, 0.02, semente=4)]; N["sal"][1].location.z = 1.01; N["arruda"] = _ramo(N)
    # móveis e brinquedos que faltavam
    c = N["criado"] = vazio(0.21, 1.148, 0, 0, "criado"); modelo("painted_wooden_nightstand", 0, 0, 0, 90, alt=0.462, pai=c, tom=0.85); a = vazio(-0.02, 0.05, 0.47, 0, "abajur_d", c); torno([(0.050, 0), (0.050, 0.010), (0.014, 0.022), (0.011, 0.15), (0.001, 0.15)], 0, 0, 0, M("latao"), 20, a); torno([(0.095, 0.125), (0.062, 0.245)], 0, 0, 0, pano("cupula_d", (0.60, 0.55, 0.42), 0.2, 90, 0.2), 26, a); apoia(a)
    apoia(caixa(0.14, 0.10, 0.022, 0.06, -0.08, 0.48, liso("capa_livrinho", (0.32, 0.10, 0.08), 0.6), 0.003, 12, pai=c))
    N["tapete_d"] = tapete_trancado(1.80, 1.42, 0.50, 0.36, 0); N["trem"] = trem(1.62, 0.66, -8, 1.0); N["trem"]["poe"](0.62)
    N["lousa"] = lousa(1.68, 2.84, 20); N["pipa"] = pipa(0.80, P - 0.004, 2.12, 0, -22, 1.0); N["banquinho"] = modelo("painted_wooden_stool", 2.02, 2.55, 0, 20, alt=0.30, tom=0.8)
    N["bola"] = bola_brinquedo(3.17, 1.93, 0, 20)
    mundo(0.30, (0.62, 0.62, 0.62)); camera(**CAM); return N


def estado3(N):
    esconde(*N["sal"], N["arruda"]); linha_sal(0.09, 0.14, 0.09, 0.86, 0.055, 0.9, 3); N["arruda"] = _ramo(N, True)
    for i, (x, y, h) in enumerate(((0.13, 1.48, 0.09), (2.05, 3.26, 0.08), (2.03, 3.14, 0.05), (3.42, 2.72, 0.09))): toco(x, y, h, semente=i)


def _coelho(N, m, q=0): m.mover(N["coelho"], (CX + 0.24, CY + 0.06, CZ + 0.06), abs_=True); N["coelho"].rotation_euler[2] = rad(50)


def _caixinha(N, m, q=0): m.mover(N["cx"]["tampa"], giro=(-104, 0, 0)); m.mostrar(N["cx"]["bai"])


def _mao(N, m, q=0):
    """Comprida demais para um braço: sai pela lateral da cama, no chão limpo entre a cama e o guarda-roupa."""
    o = figura("mao", CX + CW / 2 - 0.08 + 0.58 * q, CY - 0.30 - 0.18 * q, 0.0, 66 - 12 * q, 0); o.scale = (1.75, 1.60, 1.60); m.novo(o)


def _cav(N, m, q=0): m.mover(N["cav"]["piv"], (0, 0, 0.021 * abs(q) / 11), (0, q, 0))


def _gr(N, m, q=0):
    m.mover(N["gr"]["portas"][0], giro=(0, 0, -30)); m.mover(N["gr"]["portas"][1], giro=(0, 0, 16)); g = vazio(2.66, P - 0.30, 1.36, 0, "olhos_gr"); e = liso("olho_vivo", (0.62, 0.60, 0.56), 0.15, brilho=0.8); [bola(0.024, s * 0.038, -0.10, 0, e, pai=g, seg=14) for s in (-1, 1)]; [bola(0.011, s * 0.038 + 0.004, -0.122, -0.002, M("breu"), pai=g, seg=10) for s in (-1, 1)]
    for s in (-1, 1): b = bola(0.017, s * 0.038 + 0.004, -0.128, 0, luz_mat("olho_ir", 9.0, (1, 1, 1)), pai=g, seg=10); b.lightgroup = "ir"; b.visible_shadow = False
    bola(0.10, 0, 0.0, 0.0, liso("sombra_rosto", (0.05, 0.046, 0.042), 0.8), sy=0.95, sz=1.3, pai=g); m.novo(g); m.novo(ponto(2.70, P - 0.62, 1.42, 0.10, "lamp", 0.02, (1, 1, 1)))


def _cama(N, m, q=0): m.esconder(N["coberta"], N["coelho"]); m.mostrar(N["coberta_corpo"])


def _cubos(N, m, q=0):
    m.esconder(*N["cubos"]); a = 49; g = vazio(1.74, 1.42, 0.010, a, "pilha"); s = 0.150
    for x, z, c in ((-0.155, 0, 0), (0.0, 0, 4), (0.155, 0, 6), (-0.079, s, 1), (0.079, s, 3)): cubo_letra(x, 0, z, random.Random(int(x * 100)).uniform(-3, 3), c, s, g)
    m.novo(g)


def _desenho(N, m, q=0): m.novo(papel_plano("desenho_4.png", 1.61, P - 0.016, 2.17, 0.60, 0.468, 90, 0, alfa=False, ganho=1.3, nome="des4"))


def _relance(N, m, q=0): m.novo(figura("ela_pe", 0.62, 0.62, 0, 106, 0))


def _agrupa(m, x, y, nome, objs):
    """Junta peças soltas num grupo só enquanto a anomalia dura."""
    g = vazio(x, y, 0, 0, nome); bpy.context.view_layer.update(); antes = [(o, o.parent, o.matrix_world.copy()) for o in objs]

    def volta():
        for o, pai, w in antes: o.parent = pai; o.matrix_world = w
    m._g(volta)
    for o, _p, w in antes: o.parent = g; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_world = Matrix.Identity(4); o.matrix_basis = g.matrix_world.inverted() @ w
    bpy.context.view_layer.update(); return g


def _cama_voa(N, m, q=0):
    """A cama inteira no ar, torta."""
    voa(m, _agrupa(m, CX, CY, "cama_g", [N["cab"], N["pes"], N["trav"], N["coberta"], N["coelho"], *N["cama_px"]]), q, 0.14, -0.20, 0.62, 9, -9, 8, 0.0)


def _brinquedos(N, m, q=0):
    """Tudo o que é dele em roda, com o coelho no meio dos trilhos."""
    m.esconder(*N["cubos"]); m.mover(N["coelho"], (1.80, 1.42, 0.012), abs_=True); N["coelho"].rotation_euler[2] = rad(olha_camera(CAM, 1.80, 1.42) + 50)
    for x, y, c in ((1.36, 1.24, 0), (1.62, 1.06, 4), (1.94, 1.04, 2), (1.42, 1.72, 6), (1.68, 1.86, 5), (2.02, 1.84, 7)): m.novo(cubo_letra(x, y, 0.001, math.degrees(math.atan2(y - 1.42, x - 1.80)) - 90, c))
    m.mover(N["bola"], (2.36, 1.72, 0.105), abs_=True)


def _lousa(N, m, q=0): m.material(N["lousa"]["quadro"], foto_mat("tx_lousa_1", os.path.join(TEX, "lousa_1.png"), None, "UV", "FLAT", 1.15, 0.85))


def _garranchos(N, m, q=0): m.esconder(*N["des"]); marca(m, "garranchos.png", 1.62, P - 0.006, 2.05, 1.12, 1.02, 90, 0, 0.9)


def _janela_vulto(N, m, q=0):
    """Alguém magro demais parado do lado de fora, com a testa no vidro."""
    m.novo(figura("vulto", -0.36, 1.74, -0.02, 90, 0)); m.novo(ponto(-0.12, 1.42, 2.02, 1.6, "out", 0.05, (0.9, 0.95, 1.0)))


def _trem(N, m, q=0): m._g(lambda: N["trem"]["poe"](0.62)); N["trem"]["poe"]((0.62 + q / 8.0) % 1.0)


def _guarda_porta(N, m, q=0):
    """O guarda-roupa atravessou o quarto e parou na frente da porta."""
    m.mover(N["criado"], (1.02, 1.12, 0), (0, 0, 24), abs_=True); m.mover(N["gr"]["g"], (0.36, 0.62, 0), (0, 0, 84), abs_=True); m.mover(N["cx"]["g"], (2.52, P - 0.34, 0.0), abs_=True)


def _lencol(N, m, q=0):
    """O lençol está de pé no meio do quarto, com alguém pequeno embaixo."""
    m.novo(alguem_no_lencol(2.30, 2.16, olha_camera(CAM, 2.30, 2.16) - 6, 1.22))


def _pipa(N, m, q=0):
    """A pipa saiu da parede e voa dentro do quarto fechado, sem vento."""
    x, y = 0.98 + 0.08 * q, 2.30 - 0.04 * q; m.mover(N["pipa"]["g"], (x, y, 1.42 + 0.07 * math.sin(q * 2.1)), abs_=True); N["pipa"]["g"].rotation_euler = (rad(-20), 0, rad(olha_camera(CAM, x, y))); m.mover(N["pipa"]["gira"], giro=(0, 9 * math.sin(q * 2.1), 0))


def _cama_terra(N, m, q=0):
    """Uma cova em cima da cama: o monte de terra, uma cruz de gravetos na cabeceira e o coelho enterrado até o peito. Terra escorrida pelo lado e no chão."""
    m.esconder(N["coberta"]); from mathutils import noise; rnd = random.Random(13); g = m.novo(vazio(nome="cova")); t = pano("terra_cova", (0.075, 0.055, 0.040), 0.9, 26, 0.9); bruto = lambda x, y, k: noise.fractal(Vector((x * k, y * k, 1.7)), 0.9, 2.1, 5)

    def f(u, v):
        px, py = (u - 0.5) * (CW + 0.10), -CL / 2 + 0.03 + v * (CL - 0.50); b = min(1, 5 * min(u, 1 - u)) ** 0.7 * min(1, 6 * min(v, 1 - v)) ** 0.7
        return (CX + px + 0.02 * bruto(px, py, 9), CY + py, CZ - 0.02 + b * (0.27 - 0.42 * abs(px) ** 1.6) + (0.030 * bruto(px, py, 7) + 0.022 * bruto(py, px, 21)) * (0.35 + b))
    grade("terra_cama", 110, 170, f, t, g)
    def torrao(x, y, z, r): o = bola(r, x, y, z, t, sx=rnd.uniform(0.8, 1.4), sy=rnd.uniform(0.8, 1.3), sz=rnd.uniform(0.6, 0.95), pai=g, seg=10); o.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3)); d = o.modifiers.new("d", "DISPLACE"); d.texture = bpy.data.textures.get("torrao") or bpy.data.textures.new("torrao", "CLOUDS"); d.texture.noise_scale = 0.03; d.strength = r * 0.9
    for _ in range(90): u, v = rnd.uniform(0.06, 0.94), rnd.uniform(0.04, 0.96); x, y, z = f(u, v); torrao(x, y, z + 0.004, rnd.uniform(0.012, 0.034))
    for _ in range(80): a = abs(rnd.gauss(0, 0.17)); torrao(CX + CW / 2 + 0.05 + a, rnd.uniform(CY - 0.80, CY + 0.50), 0.006, rnd.uniform(0.008, 0.030) * (1.2 - min(1, a * 1.8)))
    for k in range(3): x, y = CX + CW / 2 + 0.07, CY - 0.55 + 0.42 * k; grade("escorrido", 24, 24, lambda u, v, x=x, y=y, k=k: (x + (u - 0.5) * 0.26, y + (v - 0.5) * 0.40, 0.004 + 0.085 * max(0, 1 - ((u - 0.5) ** 2 + (v - 0.5) ** 2) * 4.6) * (1 + 0.5 * bruto(u + k, v, 5))), t, g)
    gr = madeira("graveto", (0.26, 0.20, 0.14), (0.15, 0.11, 0.08), 0, 0.7); c = vazio(CX + 0.02, CY + CL / 2 - 0.50, CZ + 0.10, 0, "cruz_gr", g); c.rotation_euler = (rad(-9), rad(5), rad(olha_camera(CAM, CX, CY + 0.5)))
    tubo([(0, 0, 0), (0.008, 0, 0.30), (-0.006, 0, 0.62)], 0.017, gr, c); tubo([(-0.19, -0.02, 0.405), (0, -0.022, 0.42), (0.20, -0.02, 0.44)], 0.015, gr, c); [tubo([(-0.03, -0.045, 0.395 + 0.014 * k), (0.03, -0.045, 0.440 - 0.014 * k)], 0.004, pano("barbante", (0.50, 0.45, 0.34), 0.5, 90, 0.3), c, res=3) for k in range(4)]
    m.mover(N["coelho"], (CX + 0.10, CY - 0.10, CZ + 0.115), abs_=True); N["coelho"].rotation_euler[2] = rad(50)


ELA = [(1.42, 2.52, 62), (3.02, 2.42, 10)]


def _ela(N, m, q=0): x, y, _ = ELA[int(q)]; m.novo(figura("ela_olha", x, y, 0, olha_camera(CAM, x, y)))


# ── rodada 5: ficam paradas até alguém limpar ──────────────────────
def _debaixo(N, m, q=0):
    """Uma mulher saindo de debaixo da cama, de bruços, com o rosto virado para a câmera."""
    x, y = 1.34, 2.06; g = figura("debaixo", x, y, 0.0, 84); m.novo(g); clareia(m, g, CAM, 0.12, 1.0, alvo=(x + 0.3, y, 0.3))


def _olho(N, m, q=0):
    """Um olho do tamanho da janela, encostado no vidro do lado de fora."""
    v = [o for o in filhos(N["janela"]) if o.name.startswith("vidraca")][0]; m.esconder(v); m.novo(olho_gigante(-0.84, 1.70, 1.62, (CAM["pos"][0], CAM["pos"][1] + 0.5, 2.2), 0.62)); l = area(0.25, 1.70, 2.6, 9, (-1, 0, -0.9), 0.5, "out", (0.9, 0.95, 1.0)); l.visible_camera = False; l.visible_glossy = False; m.novo(l)


def _maos_cama(N, m, q=0):
    """Mãos por baixo de toda a volta da cama, agarradas na beira do colchão."""
    x1 = CX + CW / 2 + 0.03; maos_sobem(m, [(x1 + (0.10, 0.06, 0.13, 0.08, 0.11, 0.05)[k], CY - 0.72 + 0.27 * k, CZ + (0.03, 0.13, 0.06, 0.16, 0.02, 0.10)[k], -90 + (14, -9, 6, -16, 10, -5)[k], (13, 6, 17, 9, 15, 7)[k]) for k in range(5)] + [(CX - 0.13 + 0.25 * k, CY - CL / 2 - (0.17, 0.13, 0.19)[k], CZ + (0.10, 0.02, 0.13)[k], 180 + (9, -8, 12)[k], (8, 14, 10)[k]) for k in range(3)])


def _ladrao_armario(N, m, q=0):
    """O ladrão morto dentro do guarda-roupa aberto, sentado, com as pernas para fora."""
    m.mover(N["gr"]["portas"][0], giro=(0, 0, -86)); m.mover(N["gr"]["portas"][1], giro=(0, 0, 96)); m.esconder(*[o for o in filhos(N["gr"]["g"]) if o.name.startswith("roupa")]); g = figura("ladrao_sentado", 2.72, P - 0.09, 0.125, 4, 0); escurece(g, 0.32, ("moletom", "jeans", "roupa", "calca", "blusa", "camisa")); m.novo(g); m.novo(ponto(2.70, P - 0.75, 1.35, 1.6, "lamp", 0.05, (1, 1, 1)))


def _cavalinho_sumiu(N, m, q=0): m.esconder(N["cav"]["base"])


def _sombra(N, m, q=0): sombra(m, "sombra_comprida.png", 0.98, P - 0.0085, 1.74, 1.50, 2.40, 90, 0)


def _porta_fecha(N, m, q=0):
    """A porta, que fica entreaberta, encostada no batente: a fila do Corredor está na frente dela (cor_fila)."""
    m.mover(N["porta"]["folha"], giro=(0, 0, -ENTREABERTA))


PODE = [("caixa", "mao"), ("coberta", "mao"), ("guarda_roupa", "olhos_gr"), ("parede_W", "porta")]
ESTADOS = {3: estado3}
ANOM = {"davi_coelho": _coelho, "davi_caixinha": _caixinha, "davi_mao": _mao, "davi_cavalinho": _cav, "davi_guarda_roupa": _gr, "davi_cama": _cama, "davi_cubos": _cubos, "davi_desenho": _desenho, "ela_relance_davi": _relance, "ela_davi": _ela,
        "davi_cama_voa": _cama_voa, "davi_brinquedos": _brinquedos, "davi_lousa": _lousa, "davi_garranchos": _garranchos, "davi_janela": _janela_vulto, "davi_trem": _trem, "davi_guarda_porta": _guarda_porta, "davi_lencol": _lencol, "davi_pipa": _pipa, "davi_cama_terra": _cama_terra,
        "davi_debaixo": _debaixo, "davi_olho": _olho, "davi_maos_cama": _maos_cama, "davi_ladrao_armario": _ladrao_armario, "davi_cavalinho_sumiu": _cavalinho_sumiu, "davi_sombra": _sombra}
ANOM["davi_porta_fecha"] = _porta_fecha                                                # do outro lado de uma mudança do Corredor
QUADROS = {"davi_mao": [1.0], "davi_cavalinho": [-11, -7.4, -3.7, 3.7, 7.4, 11], "ela_davi": [0, 1], "davi_cama_voa": [0, 1, 2], "davi_trem": [0, 1, 2, 3, 4, 5, 6, 7], "davi_pipa": [0, 1, 2]}
NOITES = {"ela_relance_davi": [3], "ela_davi": [3], "davi_desenho": [2], "davi_debaixo": [2, 3], "davi_olho": [2, 3], "davi_maos_cama": [3], "davi_ladrao_armario": [2, 3], "davi_cavalinho_sumiu": [2, 3], "davi_sombra": [2, 3]}
NOITES["davi_porta_fecha"] = [2, 3]
SO_LUZ = {"davi_luz": {"lamp": 0.0}}
historia(globals())
