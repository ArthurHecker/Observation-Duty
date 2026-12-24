"""CAM 2 · Sala. Medidas da maquete aprovada: 5,2 × 4,2 × 3,1 m."""
from medo import *
from gente import camisola_mat

L, P, H = 5.2, 4.2, 3.1
CAM = dict(pos=(5.0, 0.2, 2.9), alvo=(1.6, 2.9), lente=16, inclina=36, ir=62)
PIVO = 0.29
SX, SY, MX, MY = 2.05, 3.50, 1.95, 2.36                                             # sofá e mesinha
LOCAL = dict(amb=1.6, k=0.25, suave=1.05)                                          # mais contraste: a parede clara, a porta e os móveis escuros, como na referência
RET = [os.path.join(TEXVO, "q1.png"), os.path.join(TEXVO, "retrato.png"), os.path.join(TEXVO, "q3.png"), os.path.join(TEXVO, "q2.png")]


def renda_mat(): return foto_mat("croche", "renda.png", None, "UV", "FLAT", 1.5, alfa=True)


def toalhinha(x, y, z, rz, larg=0.4, frente=0.34, tras=0.16, recl=8, pai=None):
    """Crochê caído por cima do encosto (frente = −Y)."""
    g = vazio(x, y, z, rz, "croche", pai); m = pano("croche_b", (0.74, 0.72, 0.66), 0.9, 60, 0.12); t = math.tan(rad(recl))

    def f(u, v):
        s = v * (frente + tras) - tras; px = (u - 0.5) * larg * (1 + 0.06 * math.sin(v * 9)); bic = 0.02 * abs(math.sin(u * math.pi * 6)) * (1 if v > 0.9 else 0)
        if s < 0: return (px, 0.10 + 0.0 * s, 0.012 + s)
        return (px, 0.09 - min(s, 0.12) * 1.45 - max(0, s - 0.12) * 0.02, 0.016 - max(0, s - 0.12) - bic)
    grade("croche_m", 26, 26, f, m, g, 0.006); return g


def relogio(x, y, rz):
    """Relógio de pêndulo, com ponteiros e pêndulo soltos."""
    g = vazio(x, y, 0, rz, "relogio"); m, mx = madeira("rel", (0.075, 0.042, 0.025), (0.035, 0.02, 0.012), 2, 0.35), madeira("rel_x", (0.075, 0.042, 0.025), (0.035, 0.02, 0.012), 0, 0.35)
    caixa(0.54, 0.30, 0.10, 0, 0, 0, mx, 0.01, pai=g); caixa(0.48, 0.26, 0.42, 0, 0, 0.10, m, 0.008, pai=g); caixa(0.52, 0.29, 0.04, 0, 0, 0.52, mx, 0.01, pai=g)
    caixa(0.40, 0.03, 0.90, 0, 0.09, 0.56, M("breu"), 0, pai=g)
    for s in (-1, 1): caixa(0.06, 0.23, 0.90, s * 0.18, 0, 0.56, m, 0.006, pai=g); torno([(0.016, 0), (0.022, 0.03), (0.014, 0.08), (0.014, 0.8), (0.022, 0.86), (0.016, 0.9)], s * 0.215, -0.10, 0.56, m, 12, g)
    caixa(0.40, 0.02, 0.05, 0, -0.105, 0.56, mx, 0.004, pai=g); caixa(0.40, 0.02, 0.05, 0, -0.105, 1.41, mx, 0.004, pai=g)
    caixa(0.56, 0.30, 0.05, 0, 0, 1.46, mx, 0.012, pai=g); caixa(0.50, 0.26, 0.50, 0, 0, 1.51, m, 0.006, pai=g)
    caixa(0.58, 0.32, 0.05, 0, 0, 2.01, mx, 0.014, pai=g)
    grade("frontao", 30, 4, lambda u, v: ((u - 0.5) * 0.5, -0.12, 2.06 + v * (0.05 + 0.13 * math.cos((u - 0.5) * math.pi) ** 1.5)), mx, g, 0.04)
    for s in (-1, 0, 1): bola(0.028, s * 0.24, -0.12, 2.10 if s else 2.27, M("latao"), sz=1.3, pai=g, seg=14)
    torno([(0.215, 0), (0.222, 0.012), (0.20, 0.02)], 0, -0.132, 1.755, M("latao"), 40, g, rx=90); md = foto_mat("mostrador", os.path.join(TEX, "mostrador.png"), None, "UV", "FLAT", 1.25, 0.4, alfa="canal"); plano(0.40, 0.40, 0, -0.156, 1.755, md, 90, 0, g)
    ph, pm = vazio(0, -0.162, 1.755, 0, "hora", g), vazio(0, -0.166, 1.755, 0, "minuto", g); caixa(0.018, 0.004, 0.105, 0, 0, -0.015, M("breu"), 0, pai=ph); caixa(0.012, 0.004, 0.165, 0, 0, -0.02, M("breu"), 0, pai=pm)
    ph.rotation_euler[1] = rad(8); pm.rotation_euler[1] = rad(96)
    pe = vazio(0, -0.03, 1.44, 0, "pendulo", g); caixa(0.012, 0.006, 0.62, 0, 0, -0.62, M("latao"), 0, pai=pe); torno([(0.085, 0), (0.09, 0.008), (0.08, 0.016)], 0, 0.01, -0.64, liso("latao_v", (0.62, 0.52, 0.32), 0.25, 0.6), 28, pe, rx=90)
    for s in (-1, 1): cil(0.022, 0.26, s * 0.075, 0.02, 1.12, M("latao"), pai=g); cil(0.002, 0.3, s * 0.075, 0.02, 1.38, M("latao"), pai=g, lados=6)
    return dict(g=g, hora=ph, minuto=pm, pendulo=pe)


def cristaleira(x, y, rz, vira=False):
    """Móvel de vidro com 40 peças de louça. A louça é um grupo à parte (normal e de boca para baixo)."""
    g = vazio(x, y, 0, rz, "cristaleira"); m, mx = madeira("cri", (0.085, 0.048, 0.028), (0.04, 0.023, 0.014), 2, 0.35), madeira("cri_x", (0.085, 0.048, 0.028), (0.04, 0.023, 0.014), 0, 0.35); w, d, h = 1.08, 0.42, 2.02
    caixa(w + 0.06, d + 0.04, 0.09, 0, 0, 0, mx, 0.01, pai=g); caixa(w, d, 0.62, 0, 0, 0.09, m, 0.006, pai=g); caixa(w + 0.05, d + 0.05, 0.04, 0, -0.01, 0.71, mx, 0.01, pai=g)
    for s in (-1, 1): caixa(w / 2 - 0.07, 0.02, 0.46, s * w / 4, -d / 2 - 0.004, 0.17, mx, 0.02, pai=g); bola(0.014, s * 0.05, -d / 2 - 0.03, 0.4, M("latao"), pai=g, seg=10)
    caixa(w, 0.02, h - 0.75, 0, d / 2 - 0.01, 0.75, liso("fundo_cri", (0.16, 0.12, 0.09), 0.9), 0, pai=g)
    for s in (-1, 1): caixa(0.04, d, h - 0.75, s * (w / 2 - 0.02), 0, 0.75, m, 0.004, pai=g); caixa(0.035, 0.03, h - 0.75, s * (w / 2 - 0.05), -d / 2 + 0.015, 0.75, m, 0.004, pai=g)
    caixa(0.04, 0.03, h - 0.75, 0, -d / 2 + 0.015, 0.75, m, 0.004, pai=g); caixa(w + 0.08, d + 0.08, 0.07, 0, 0, h, mx, 0.02, pai=g); grade("coroa", 24, 4, lambda u, v: ((u - 0.5) * w, -d / 2, h + 0.07 + v * 0.16 * math.sin(math.pi * u) ** 0.8), mx, g, 0.03)
    zs = (0.77, 1.08, 1.37, 1.68); [caixa(w - 0.08, d - 0.05, 0.018, 0, 0.01, z - 0.018, mx, 0, pai=g) for z in zs[1:]]
    louca = M("louca"); az = liso("louca_a", (0.36, 0.42, 0.55), 0.25, brilho=0.5)

    def jogo(inv):
        q = vazio(nome="louca_inv" if inv else "louca", pai=g); s = -1 if inv else 1

        def p(perfil, x_, y_, z_, mt, alt): return torno([(r, (alt - z) if inv else z) for r, z in (perfil[::-1] if inv else perfil)], x_, y_, z_, mt, 20, q)
        for k in range(5): xx = -0.40 + 0.2 * k; p([(0.045, 0), (0.05, 0.01), (0.012, 0.03), (0.011, 0.11), (0.03, 0.13), (0.06, 0.17), (0.07, 0.235), (0.066, 0.235), (0.045, 0.16), (0.004, 0.14)], xx, -0.03, zs[0], louca if k % 2 else az, 0.235)
        for k in range(4): xx = -0.36 + 0.24 * k; p([(0.05, 0), (0.055, 0.015), (0.04, 0.03), (0.09, 0.09), (0.115, 0.15), (0.108, 0.15), (0.08, 0.09), (0.004, 0.05)], xx, -0.02, zs[1], louca, 0.15)
        for k in range(6): xx = -0.41 + 0.164 * k; p([(0.035, 0), (0.038, 0.008), (0.008, 0.025), (0.008, 0.10), (0.02, 0.115), (0.045, 0.16), (0.05, 0.215), (0.046, 0.215), (0.03, 0.15), (0.003, 0.125)], xx, -0.05, zs[2], louca, 0.215)
        for k in range(3): xx = -0.32 + 0.32 * k; p([(0.06, 0), (0.07, 0.02), (0.045, 0.04), (0.10, 0.10), (0.14, 0.2), (0.132, 0.2), (0.09, 0.1), (0.004, 0.06)], xx, 0.0, zs[3], louca if k != 1 else az, 0.2)
        return q
    a, b = jogo(False), jogo(True); esconde(b); return dict(g=g, louca=a, inv=b)


def radio(x, y, z, rz, pai=None):
    """Rádio de madeira dos anos 40: capelinha arredondada, tela de pano, mostrador em meia-lua."""
    g = vazio(x, y, z, rz, "radio", pai); m = madeira("rad", (0.15, 0.082, 0.045), (0.075, 0.04, 0.022), 2, 0.3); w, d, h = 0.36, 0.24, 0.44; perf = []
    for k in range(25): a = math.pi * k / 24; perf.append((math.cos(a) * w / 2, h - 0.17 + math.sin(a) * 0.17))
    pts = [(w / 2, 0.0)] + perf + [(-w / 2, 0.0)]; n = len(pts); v = [(px, -d / 2, pz) for px, pz in pts] + [(px, d / 2, pz) for px, pz in pts]; f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    o = malha("capela", v, f, m, False, g); o.modifiers.new("b", "BEVEL").width = 0.008; caixa(w + 0.04, d + 0.03, 0.03, 0, 0, -0.005, m, 0.006, pai=g)
    tp = pano("tela_radio", (0.40, 0.33, 0.22), 0.5, 300, 0.1); torno([(0.115, 0), (0.115, 0.004)], 0, -d / 2 - 0.001, 0.285, tp, 32, g, rx=90)
    for s in (-0.05, 0.0, 0.05): caixa(0.012, 0.01, 0.21, s, -d / 2 - 0.006, 0.18, m, 0.003, pai=g)
    on, off = luz_mat("dial_on", 2.6, (1.0, 0.8, 0.45)), liso("dial_off", (0.33, 0.29, 0.2), 0.4); dial = caixa(0.24, 0.006, 0.075, 0, -d / 2 - 0.002, 0.075, off, 0.004, pai=g)
    for s in (-1, 1): cil(0.018, 0.02, s * 0.11, -d / 2 - 0.012, 0.045, M("breu"), "Y", 16, pai=g)
    return dict(g=g, dial=dial, on=on, off=off)


def monta():
    N = {}
    papel = textura("papel_sala", "decrepit_wallpaper", 2.6, (0.92, 0.86, 0.76), rel=0.6, sujeira=0.35, suj_esc=0.7); piso = textura("piso_sala", "old_wooden_floor_02", 2.0, (0.78, 0.62, 0.48), giro=0, rel=1.2, sujeira=0.45, suj_esc=0.9)
    N["casca"] = casca(L, P, H, papel, piso, buracos=[("N", 2.15, 3.25, 0.85, 2.35), ("W", 1.1 - 0.46, 1.1 + 0.46, 0, 2.72), ("E", 2.55, 3.85, 0, 2.45)])
    # arco para o corredor
    ar = madeira("arco", (0.13, 0.075, 0.042), (0.065, 0.036, 0.02), rugos=0.5)
    for yy in (2.5, 3.9): caixa(0.17, 0.10, 2.55, L + 0.05, yy, 0, ar, 0.008)
    caixa(0.19, 1.52, 0.12, L + 0.05, 3.2, 2.45, ar, 0.01); caixa(1.4, 2.2, 0.02, L + 0.8, 3.2, -0.012, piso, 0); caixa(0.02, 2.4, 2.6, L + 1.5, 3.2, 0, M("breu"), 0); [caixa(1.4, 0.02, 2.6, L + 0.8, yy, 0, M("breu"), 0) for yy in (2.1, 4.3)]
    # porta da frente e janela
    N["porta"] = porta("W", 1.1, L, P, 0.92, 2.3, luz=0.10); N["janela"] = janela("N", 2.7, L, P, 1.1, 1.5, 0.85, 0.34, fora=(0.30, 0.04, 0.58, 0.86))
    cor = pano("cortina_sala", (0.55, 0.51, 0.44), 0.3, 120, 0.5); N["cort_m"] = cor; N["cort"] = [cortina(a, b, P - 0.13, 2.62, 2.5, cor, 0.09, 0.08, semente=s) for a, b, s in ((1.98, 2.32, 3), (3.08, 3.42, 5))]; cil(0.014, 1.7, 2.7, P - 0.13, 2.64, M("ferro"), "X", 12)
    N["poste"] = area(2.7, P + 0.6, 1.7, 40, (-0.15, -1, -0.45), 0.9, "out", (0.8, 0.86, 1.0), 1.3)
    # sofá, poltronas, crochê
    N["sofa"] = vazio(SX, SY, 0, 0, "sofa"); modelo("Sofa_01", 0, 0, 0, 0, larg=2.1, pai=N["sofa"], tom=0.62); N["croche"] = [toalhinha(SX + d, SY + 0.20, 0.86, 0, 0.36) for d in (-0.63, 0, 0.63)]
    N["polt1"] = vazio(0.98, 1.98, 0, 112, "polt1"); modelo("ArmChair_01", 0, 0, 0, 0, larg=0.80, pai=N["polt1"], tom=1.5); N["polt2"] = vazio(2.72, 1.60, 0, 206, "polt2"); modelo("ArmChair_01", 0, 0, 0, 0, larg=0.80, pai=N["polt2"], tom=1.5)
    # tapete e mesinha
    tm = foto_mat("tapete_sala2", os.path.join(TEX, "tapete_sala.png"), None, "UV", "FLAT", 1.35, rugos=0.98, rel=0.3); N["tapete"] = tapete(1.95, 2.24, 2.62, 1.66, tm, 0); N["tapete_m"] = tm
    N["mesa"] = mesa_centro(MX, MY, 0, 1.05, 0.55, 0.42); apoia(N["mesa"]); tz = N["mesa"].location.z + 0.42; N["tz"] = tz; N["toalha"] = caminho(MX, MY, tz + 0.001, 0.55, 0.30, 90)
    N["vaso"] = modelo("antique_ceramic_vase_01", MX - 0.10, MY + 0.02, tz + 0.012, 0, alt=0.25, tom=1.7); N["album"] = caixa(0.25, 0.19, 0.032, MX + 0.27, MY - 0.06, tz + 0.012, liso("capa_album", (0.16, 0.05, 0.04), 0.5), 0.004, 14)
    # cristaleira, relógio, rádio
    N["cri"] = cristaleira(0.245, 2.68, 90); N["rel"] = relogio(4.2, P - 0.19, 0); [o.data.materials.__setitem__(0, foto_mat("mostrador2", os.path.join(TEX, "mostrador2.png"), None, "UV", "FLAT", 1.15, 0.4, alfa="canal")) for o in filhos(N["rel"]["g"]) if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("mostrador")]
    mr = vazio(3.56, P - 0.24, 0, 0, "mesa_radio"); N["mesa_radio"] = mr; [torno([(0.016, 0), (0.024, 0.03), (0.015, 0.1), (0.02, 0.4), (0.026, 0.58), (0.02, 0.66)], sx * 0.19, sy * 0.13, 0, M("escura"), 12, mr) for sx in (-1, 1) for sy in (-1, 1)]; caixa(0.48, 0.36, 0.03, 0, 0, 0.66, M("escura_x"), 0.008, pai=mr); caixa(0.40, 0.28, 0.02, 0, 0, 0.22, M("escura_x"), 0.004, pai=mr)
    N["radio"] = radio(3.56, P - 0.25, 0.70, 6); N["orat"] = oratorio(3.60, P - 0.024, 1.42, 0)
    # o que faltava numa sala de verdade
    N["tv"] = televisao(0.47, 3.72, 45); N["abajur"] = abajur(3.36, 3.42); N["cab"] = cabideiro(0.30, 0.27, 62); N["roca"] = roca(3.62, 2.72, olha_camera(CAM, 3.62, 2.72) - 24); N["cesto"] = cesto_la(3.52, 2.20, 20)
    # retratos
    N["ret"] = [retrato("ret_rosa3", 0.66, P - 0.035, 1.98, 0.40, 0.52, 0), retrato("ret_vo", 1.34, P - 0.035, 1.98, 0.56, 0.73, 0, -1), retrato("ret_olavo3", 0.035, 3.66, 2.00, 0.40, 0.52, 90)]; N["ret_lado"] = retrato("ret_celia2", 0.035, 1.90, 2.06, 0.32, 0.42, 90, 1)
    # luz
    N["lampada"], N["luz"] = lampada(2.4, 2.2, H, 0.78, 58)
    mundo(0.32, (0.62, 0.62, 0.62)); camera(**CAM); return N


# ── noites ─────────────────────────────────────────────────────────
def estado2(N):
    N["sal"] = [linha_sal(0.09, 0.62, 0.09, 1.58, 0.05), linha_sal(L - 0.06, 2.6, L - 0.06, 3.8, 0.05, semente=4)]; N["arruda"] = arruda(0.008, 1.1, 2.0, 90, esc=1.2); N["saco"] = saco_sal(0.18, 1.96, olha_camera(CAM, 0.18, 1.96))


def estado3(N):
    esconde(*N["sal"], N["arruda"]); linha_sal(0.09, 0.62, 0.09, 1.58, 0.06, 0.9, 3); linha_sal(L - 0.06, 2.6, L - 0.06, 3.8, 0.06, 0.9, 6); N["arruda"] = arruda(0.008, 1.1, 2.0, 90, True, esc=1.2)
    for i, (x, y, h) in enumerate(((0.15, 1.70, 0.09), (0.27, 1.75, 0.05), (4.78, 3.98, 0.10), (4.72, 3.86, 0.06), (0.62, 0.20, 0.08))): toco(x, y, h, semente=i)


# ── anomalias ──────────────────────────────────────────────────────
def _polt(N, m, q=0): m.mover(N["polt2"], (2.76, 1.62, 0), abs_=True); N["polt2"].rotation_euler[2] = rad(58)


def _relogio(N, m, q=0):
    """O pêndulo preso de um lado e os ponteiros andando para trás: um quadro a cada 45 graus do ponteiro grande."""
    r = N["rel"]; m.mover(r["hora"], giro=(0, -70 - 3.75 * q, 0)); m.mover(r["minuto"], giro=(0, 150 - 45 * q, 0)); m.mover(r["pendulo"], giro=(0, 11, 0)); m.escala(r["minuto"], (1.6, 1, 1.12)); m.escala(r["hora"], (1.4, 1, 1.1))


def _porta(N, m, q=0):
    if "arruda" in N: m.esconder(N["arruda"])                                         # o ramo vai com a folha, não fica no ar
    m.mover(N["porta"]["folha"], giro=(0, 0, 82)); l = area(-0.7, 1.1, 1.9, 16, (1, 0, -0.45), 0.7, "out", (0.8, 0.86, 1.0)); m.novo(l)


def _radio(N, m, q=0):
    m.material(N["radio"]["dial"], N["radio"]["on"]); N["radio"]["dial"].lightgroup = "out"; l = ponto(3.54, P - 0.49, 0.80, 4.2, "out", 0.05, (1.0, 0.8, 0.5)); m.novo(l)


def cadeira_coz(x, y, rz, pai=None): g = vazio(x, y, 0, rz, "cad", pai); modelo("painted_wooden_chair_02", 0, 0, 0, 0, alt=0.98, pai=g, tom=0.42); return g


def _cad(N, m, q=0): m.novo(cadeira_coz(3.72, 1.62, 70))


def _cauda(x, y, z, rz):
    """A barra da camisola, comprida demais: desce do assento pela frente do sofá e se espalha no tapete, fazendo a curva da mesinha. Sai do quadril dela para −Y."""
    g = vazio(x, y, 0, rz, "cauda"); tr = [(-0.13, z + 0.40), (-0.18, z + 0.25), (-0.235, z + 0.12), (-0.34, z + 0.062), (-0.42, z + 0.01), (-0.475, z - 0.16), (-0.51, 0.13), (-0.61, 0.045), (-0.86, 0.036), (-1.12, 0.030)]; ac = [0.0]
    for a, b in zip(tr, tr[1:]): ac.append(ac[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))

    def f(u, v):
        t_ = v * ac[-1]; k = max(i for i in range(len(tr) - 1) if ac[i] <= t_ + 1e-9); t = (t_ - ac[k]) / (ac[k + 1] - ac[k]); yy, zz = (tr[k][i] + (tr[k + 1][i] - tr[k][i]) * t for i in (0, 1))
        c = (u - 0.5) * 2; chao = min(1.0, max(0.0, (v - 0.60) / 0.40)); w = 0.23 + 0.08 * v + 0.34 * chao ** 1.2; pr = 0.018 * (0.4 + v) * (math.sin(c * 11 + v * 3) + 0.6 * math.sin(c * 23 - v * 5)); cai = 0.35 < v < 0.62
        cin = max(0.0, 1 - v / 0.22); w -= 0.05 * cin; return (c * w + 0.62 * chao * chao * (3 - 2 * chao) * 1.0, yy + 0.20 * c * chao + 0.13 * c * c * cin - (0.10 * (1 - c * c) - 0.05 * math.sin(c * 9)) * chao - pr * (0.7 if cai else 0.15), max(0.026, zz + (pr * 0.25 if cai else abs(pr) * 0.9)))
    grade("cauda", 90, 110, f, camisola_mat("camisola_cauda"), g, 0.004); return g


def _mulher(N, m, q=0):
    """De costas para a câmera, sentada de lado no sofá, as pernas dobradas para o canto."""
    m.esconder(N["cesto"]); m.novo(figura("ela_sentada", SX + 0.45, SY - 0.04, 0.03, 236, int(q))); m.novo(_cauda(SX + 0.49, SY - 0.02, 0.47, 6))


def _croche(N, m, q=0): m.esconder(*N["croche"][1:])


def _ret(N, m, q=0):
    v = foto_mat("verso_q", "verso_quadro.png", None, "UV", "FLAT", 1.0, 0.95) if os.path.isfile(os.path.join(TEXVO, "verso_quadro.png")) else pano("papelao", (0.42, 0.34, 0.23), 0.25, 60, 0.6)
    for g in N["ret"]:
        for o in filhos(g):
            if o.name.startswith("imagem"): m.material(o, v)
        c = vazio(0, -0.012, 0, 0, "verso", g.children[0]); m.novo(c); tubo([(-0.14, 0, 0.12), (0, -0.004, 0.17), (0.14, 0, 0.12)], 0.003, M("breu"), c, res=3); [caixa(0.012, 0.004, 0.36, sx * 0.07, 0, -0.18, M("escura"), 0, pai=c, ry=sx * 0) for sx in (-1, 1)]


def _louca(N, m, q=0): m.esconder(N["cri"]["louca"]); m.mostrar(N["cri"]["inv"])


def _livro(N, m, q=0):
    """O livro de visitas aberto na mesinha, entre duas velas acesas, como no velório."""
    m.esconder(N["vaso"], N["toalha"], N["album"]); m.novo(livro_aberto("livro_visitas.png", MX, MY - 0.03, N["tz"] + 0.004, 0.66, 180 + 16))
    for i, x in enumerate((MX - 0.43, MX + 0.43)): m.novo(vela(x, MY + 0.16, 0.17, 0.018, N["tz"], True, energia=7, semente=i))


def _caixao(x, y, rz):
    g = vazio(x, y, 0, rz, "caixao"); m = madeira("caixao", (0.10, 0.055, 0.032), (0.05, 0.028, 0.017), 1, 0.28); z0, hh = 0.62, 0.36
    pl = [(-0.18, -0.98), (0.18, -0.98), (0.34, 0.45), (0.22, 0.98), (-0.22, 0.98), (-0.34, 0.45)]; n = 6
    v = [(px * 0.88, py * 0.98, z0) for px, py in pl] + [(px, py, z0 + hh) for px, py in pl]; f = [tuple(range(n))[::-1]] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]; o = malha("cx", v, f, m, False, g); s = o.modifiers.new("e", "SOLIDIFY"); s.thickness = 0.03
    grade("cetim", 24, 40, lambda u, v: ((u - 0.5) * 2 * (0.30 if v > 0.55 else 0.20 + 0.12 * v) * 0.95, -0.93 + 1.86 * v, z0 + 0.24 + 0.02 * math.sin(u * 23) * math.sin(v * 31)), pano("cetim", (0.72, 0.70, 0.66), 0.5, 40, 0.05), g, 0.01)
    for sx in (-1, 1):
        for yy in (-0.6, 0.0, 0.5): tubo([(sx * 0.31, yy - 0.09, z0 + 0.2), (sx * 0.37, yy, z0 + 0.16), (sx * 0.31, yy + 0.09, z0 + 0.2)], 0.012, M("latao"), g, res=3)
    for yy in (-0.65, 0.65): caixa(0.66, 0.07, z0, 0, yy, 0, M("breu"), 0.01, pai=g)
    pn = pano("veludo", (0.05, 0.045, 0.05), 0.4, 60, 0.1); grade("saia", 60, 6, lambda u, v: (math.copysign(1, math.sin(u * 2 * math.pi + 1e-6)) * min(0.33, abs(math.sin(u * 2 * math.pi)) * 0.7) , -1.0 * math.cos(u * 2 * math.pi) * 0.92, z0 * v), pn, g, 0.01); return g


def _velorio(N, m, q=0):
    """q: 0 = todos de costas; 1 = um virou; 2 = todos olham para a câmera."""
    m.esconder(N["mesa"], N["toalha"], N["vaso"], N["album"], N["polt1"], N["polt2"], N["tapete"], N["sofa"], *N["croche"], N["roca"]["g"], N["cesto"], N["abajur"]["g"]); m.novo(_caixao(1.95, 2.45, 62))
    for i, (sx, sy) in enumerate(((1.0, 3.05), (2.95, 1.92), (2.72, 2.98), (1.25, 1.72))): m.novo(vela(sx, sy, 0.95, 0.03, 0.0, True, energia=9, semente=i))
    if "velorio" in GENTE:
        for i, (x, y, rz, v) in enumerate(((0.75, 2.35, 250, 0), (1.35, 3.28, 217, 1), (2.45, 3.40, 227, 2), (3.30, 2.75, 203, 0), (1.95, 1.42, 233, 1), (3.0, 1.35, 228, 2), (0.85, 1.35, 259, 1))):
            olha = q >= 2 or (q >= 1 and i == 5); cam = math.degrees(math.atan2(CAM["pos"][1] - y, CAM["pos"][0] - x)) + 90
            m.novo(figura("enlutada", x, y, 0, cam if olha else rz, v))


def _bandidos(N, m, q=0):
    _porta(N, m); d = 0.18 * q; m.novo(figura("bandido", 1.52 + d, 1.18, 0, 92 - 6 * q, 0)); m.novo(figura("bandido", 2.94, 2.36 + 0.6 * d, 0, 148 + 10 * q, 1))
    m.novo(foco(1.89 + d, 1.23, 1.18, 90, (4.0, 3.2, 0.9 + 0.3 * q), 34, "out")); m.novo(foco(3.01, 2.76 + 0.6 * d, 1.12, 90, (1.2, 4.1, 1.6 - 0.35 * q), 34, "out"))


def _cracha(N, m, q=0): m.novo(figura("cracha_azul", 2.92, 2.42, 0, 145, int(q)))


def _relance(N, m, q=0): m.novo(figura("ela_pe", 4.76, 3.46, 0, 6, 0))            # inteira, ao lado do relógio e de frente para a câmera: colada na parede, a cabeça saía da tela


ELA = [(3.74, 1.80, 48), (0.56, 1.30, 108)]


def _ela(N, m, q=0): x, y, _ = ELA[int(q)]; g = figura("ela_olha", x, y, 0, olha_camera(CAM, x, y)); m.novo(g); clareia(m, g, CAM, 0.20, 1.6)


def _tv(N, m, q=0): liga_tv(m, N["tv"], "tv_%d.png" % (int(q) % 3), (15, 21, 12)[int(q) % 3], 0.75)


def _tv_rosto(N, m, q=0): liga_tv(m, N["tv"], "tv_rosto_%d.png" % (int(q) % 2), (15, 11)[int(q) % 2], 0.95)


def _polt_voa(N, m, q=0): voa(m, N["polt1"], q, -0.06, -0.34, 0.58, 17, -13, 30, 0.4)


def _sofa_virado(N, m, q=0):
    """O sofá de pernas para o ar, no mesmo lugar, apoiado no encosto e nos braços."""
    m.esconder(*N["croche"]); m.mover(N["sofa"], (0.05, 0.0, 0.735), (150, 0, 4))


def _sangue(N, m, q=0): marca(m, "sangue_quadro.png", 1.34, P - 0.006, 0.93, 1.66, 1.90, 90, 0, 0.25)                      # sai de trás da moldura do retrato grande


def _marca_chao(N, m, q=0): marca(m, "vulto_chao.png", 3.10, 0.95, 0.004, 1.40, 2.05, 0, -74, 0.9)


def _cortina_gente(N, m, q=0):
    """As duas cortinas fechadas, e alguém parado entre o pano e o vidro, contra a luz da rua."""
    m.esconder(*N["cort"]); m.novo(cortina_com_gente(1.98, 3.36, P - 0.17, 0.12, 2.62, 2.70, pano_fino("cortina_luz", (0.62, 0.58, 0.50), 0.62, 0.22), 1.98, 0.09)); m.novo(figura("vulto", 2.70, P + 0.015, 0.02, 0, 0)); l = area(2.70, P + 1.15, 1.70, 70, (0, -1, -0.04), 0.30, "out", (0.8, 0.86, 1.0), 1.0); l.visible_camera = False; m.novo(l)


def _santo(N, m, q=0):
    """A santa virada para a parede e as velas do oratório acesas."""
    m.mover(N["orat"]["santa"], giro=(0, 0, 180)); m.esconder(*N["orat"]["velas"]); g = N["orat"]["g"].location
    for i, sx in enumerate((-1, 1)): m.novo(vela(g.x + sx * 0.095, g.y - 0.102, 0.075, 0.010, g.z + 0.001, True, energia=0.22, semente=i))


def _roca(N, m, q=0):
    """A roda gira sozinha, e o que ela fia é cabelo: já tem um monte dele no chão."""
    m.mover(N["roca"]["roda"], giro=(0, 9 * q, 0)); c = liso("cabelo_roca", (0.016, 0.012, 0.010), 0.5, brilho=0.35); rnd = random.Random(21); g = vazio(nome="fiado"); X, Y = 4.20, 2.02
    for k in range(34):                                       # as mechas que descem da roda
        e = rnd.gauss(0, 1); a, b = rnd.uniform(-0.04, 0.04), rnd.uniform(-0.05, 0.05)
        tubo([(4.045, 2.745 + 0.012 * e, 0.80), (4.085 + 0.01 * e, 2.70, 0.62), (4.12 + a, 2.62 + b, 0.34), (4.15 + a, 2.50 + b, 0.10), (4.17 + a, 2.36 + b, 0.018), (X + 2 * a, Y + 0.12 + 2 * b, 0.022)], 0.0034, c, g, res=4)
    for k in range(230):                                      # o monte: voltas de cabelo umas por cima das outras
        r = 0.05 + 0.33 * rnd.random() ** 0.8; a0, da, ex = rnd.uniform(0, 6.28), rnd.uniform(2.6, 6.0) * rnd.choice((-1, 1)), rnd.uniform(0.72, 0.95); cx, cy = X + rnd.gauss(0, 0.05), Y + rnd.gauss(0, 0.05)
        tubo([(cx + r * (1 + 0.10 * math.sin(3 * t_ + k)) * math.cos(t_), cy + r * ex * math.sin(t_), 0.006 + 0.085 * max(0.0, 1 - r / 0.40) * rnd.uniform(0.5, 1.0) + 0.006 * rnd.random()) for t_ in [a0 + da * i / 9 for i in range(10)]], 0.0034, c, g, res=3)
    m.novo(g)


def _casaco(N, m, q=0):
    """O cabideiro no meio da sala, de casaco e chapéu, virado para a câmera."""
    m.mover(N["cab"]["g"], (3.52, 1.55, 0), abs_=True); N["cab"]["g"].rotation_euler[2] = rad(olha_camera(CAM, 3.52, 1.55))


def _malas(N, m, q=0):
    for n, (x, y, rz, a) in enumerate(((1.74, 0.98, 60, 0.46), (2.62, 0.60, 14, 0.42))): m.novo(mala(x, y, rz, a, tom=(1.5, 1.9)[n]))      # cada peça do modelo são duas malas


def _tapete_gente(N, m, q=0):
    """O tapete enrolado no meio da sala, com um par de pés saindo da ponta."""
    m.esconder(N["tapete"]); m.mover(N["mesa"], (0, 0, -N["mesa"].location.z)); d = -N["tz"] + 0.42; [m.mover(o, (0, 0, d)) for o in (N["toalha"], N["vaso"], N["album"])]
    g = vazio(2.62, 0.86, 0, 8, "rolo"); mt = foto_mat("tapete_rolo", os.path.join(TEX, "tapete_sala.png"), None, "UV", "FLAT", 1.35, rugos=0.98, rel=0.3)

    def f(u, v):
        a = -math.pi / 2 + u * 2 * math.pi * 2.15; R = 0.150 + 0.034 * u * 2.15; py = (v - 0.5); amassa = 1 + 0.05 * math.sin(py * 9 + 1); b = R * 1.10; return (py * 1.66, b * amassa * math.cos(a), max(0.004, 0.222 + R * amassa * math.sin(a) - 0.0))
    grade("rolo_t", 130, 40, f, mt, g, 0.010); m.novo(g)
    m.novo(pes_descalcos(2.62 + 1.02 * math.cos(rad(8)), 0.86 + 1.02 * math.sin(rad(8)), 0.17, 98))


def _abajur(N, m, q=0): acende_abajur(m, N["abajur"], 30)


def _fios(N, m, q=0):
    """A lã saiu do cesto e foi amarrada na sala inteira, de um canto ao outro."""
    la = pano("la_viva", (0.52, 0.10, 0.09), 0.9, 40, 0.1); A = [(3.52, 2.20, 0.24), (0.24, 2.05, 1.92), (3.36, 3.42, 1.42), (0.10, 1.62, 1.30), (4.20, 3.92, 1.60), (0.62, 3.45, 1.02), (3.62, 2.60, 1.12), (0.30, 0.42, 1.62), (2.72, 1.72, 0.86), (3.90, 3.85, 0.62), (0.98, 1.98, 0.86), (4.98, 3.92, 1.95), (1.00, 3.60, 0.80), (3.56, 3.80, 1.10), (0.05, 1.10, 2.30), (3.62, 2.72, 0.80)]
    for a, b in zip(A, A[1:]): c = [(a[k] + b[k]) / 2 - (0.05 if k == 2 else 0) for k in range(3)]; m.novo(tubo([a, c, b], 0.0070, la, None, res=6))


def _pegadas(N, m, q=0): pegadas(m, [(0.25, 1.10), (1.55, 1.02), (3.35, 1.02), (3.98, 2.05), (4.86, 3.10)], cor="pegada_sal.png")


def _tres_lencois(N, m, q=0):
    """Três pessoas em pé embaixo de lençóis, da maior para a menor, olhando para a câmera."""
    for x, y, a in ((3.06, 0.86, 1.74), (3.62, 1.46, 1.56), (4.02, 2.06, 1.16)): m.novo(alguem_no_lencol(x, y, olha_camera(CAM, x, y), a))
    m.mover(N["roca"]["g"], (0.22, 0.42, 0))


# ── rodada 5: ficam paradas até alguém limpar ──────────────────────
def _sem_rosto(N, m, q=0):
    """Um homem de terno parado no meio da sala, virado para a câmera. A cabeça é lisa: não tem rosto."""
    x, y = 4.02, 2.62; g = figura("sem_rosto", x, y, 0, olha_camera(CAM, x, y)); m.novo(g); clareia(m, g, CAM, 0.20, 1.0)


def _pendente(N, m, q=0):
    """Uma mulher saindo do teto da cintura para cima, de cabeça para baixo, os braços e o cabelo pendurados."""
    x, y = 3.00, 2.62; g = figura("pendente", x, y, H - 0.20, olha_camera(CAM, x, y)); m.novo(g); clareia(m, g, CAM, 0.26, 1.2, alvo=(x, y, 1.9))


def _buraco(N, m, q=0):
    """O assoalho abriu entre a porta e o tapete, e alguém está saindo dele."""
    x, y = 1.30, 1.20; buraco_chao(m, x, y, 0.54, 0.44, "X", (-1, 0.4), 0.0, 9); g = figura("inquilino", x, y, 0.008, olha_camera(CAM, x, y), 2); m.novo(g); clareia(m, g, CAM, 0.34, 1.0, alvo=(x, y, 0.3))


def _ladrao_tv(N, m, q=0):
    """O ladrão atravessando a sala com a televisão nos braços. A porta da rua ficou aberta."""
    _porta(N, m); g = figura("ladrao_carrega", 1.98, 1.02, 0, -20); m.novo(g); T_ = N["tv"]["g"]; pecas = [o for o in filhos(T_) if o.type == "MESH" and min((T_.matrix_world.inverted() @ o.matrix_world @ v.co).z for v in o.data.vertices) > 0.495]; t = vazio(1.98 - 0.42 * math.sin(rad(20)), 1.02 - 0.42 * math.cos(rad(20)), 0.86 - 0.50, 160, "tv_mao"); bpy.context.view_layer.update()
    for o in pecas: c = o.copy(); c.data = o.data; bpy.context.scene.collection.objects.link(c); c.parent = t; c.matrix_parent_inverse = Matrix.Identity(4); c.matrix_basis = T_.matrix_world.inverted() @ o.matrix_world; c.hide_render = False
    m.esconder(*pecas); m.novo(t); p = Vector((1.98 - 0.42 * math.sin(rad(20)), 1.02 - 0.42 * math.cos(rad(20)), 0.96)); m.novo(tubo([(p.x + 0.10, p.y + 0.12, p.z), (p.x + 0.16, p.y + 0.20, 0.42), (p.x + 0.12, p.y + 0.30, 0.02), (p.x - 0.05, p.y + 0.72, 0.008), (p.x - 0.22, p.y + 1.02, 0.008)], 0.005, M("breu")))


def _ladrao_sofa(N, m, q=0):
    """O ladrão morto, sentado no sofá como visita, com uma toalhinha de crochê em cima do rosto."""
    m.esconder(N["croche"][1]); x, y = SX - 0.03, SY - 0.10; g = figura("ladrao_sofa", x, y, 0.02, 6); m.novo(g); pano_em_cima(m, g, x + 0.01, y + 0.03, 0.38, 0.46, 8, cai=0.34, queda=3.6); clareia(m, g, CAM, 0.035, 0.6)


def _radio_sumiu(N, m, q=0): m.esconder(N["radio"]["g"])


GENTE = set(os.path.splitext(f)[0] for f in os.listdir(os.path.join(RAIZ, "build", "figuras"))) if os.path.isdir(os.path.join(RAIZ, "build", "figuras")) else set()
if "enlutada" in GENTE: GENTE.add("velorio")
ESTADOS = {2: estado2, 3: estado3}
ANOM = {"sala_poltrona_camera": _polt, "sala_relogio": _relogio, "sala_porta_frente": _porta, "sala_radio": _radio, "sala_cadeira_a_mais": _cad, "sala_mulher_sofa": _mulher, "sala_croche": _croche, "davi_coelho_fora": lambda N, m, q=0: coelho_em(m, CAM, 3.95, 1.55, 0.012, 2.0), "sala_retratos": _ret, "sala_louca": _louca,
        "sala_livro_visitas": _livro, "sala_velorio": _velorio, "sala_bandidos": _bandidos, "sala_cracha_azul": _cracha, "ela_relance_sala": _relance, "ela_sala": _ela,
        "sala_tv": _tv, "sala_tv_rosto": _tv_rosto, "sala_poltrona_voa": _polt_voa, "sala_sofa_virado": _sofa_virado, "sala_sangue_quadro": _sangue, "sala_marca_chao": _marca_chao, "sala_cortina_alguem": _cortina_gente, "sala_santo": _santo, "sala_roca": _roca, "sala_casaco": _casaco, "sala_malas": _malas,
        "sala_tapete": _tapete_gente, "sala_abajur": _abajur, "sala_fios": _fios, "sala_pegadas": _pegadas, "sala_tres_lencois": _tres_lencois,
        "sala_sem_rosto": _sem_rosto, "sala_pendente": _pendente, "sala_buraco": _buraco, "sala_ladrao_tv": _ladrao_tv, "sala_ladrao_sofa": _ladrao_sofa, "sala_radio_sumiu": _radio_sumiu}
PODE = [("parede_W", "porta"), ("sofa", "cauda"), ("sofa", "ela_sentada"), ("cauda", "ela_sentada"), ("tubo", ""), ("tapete", ""), ("croche", "sofa"), ("croche", "ela_sentada")]; FORA = ("caixa",)
QUADROS = {"sala_relogio": [0, 1, 2, 3, 4, 5, 6, 7], "sala_velorio": [2], "sala_bandidos": [0, 2], "ela_sala": [0, 1], "sala_cracha_azul": [1], "sala_tv": [0, 1, 2], "sala_tv_rosto": [1], "sala_poltrona_voa": [0, 1, 2], "sala_roca": [0, 1, 2, 3]}
NOITES = {"ela_relance_sala": [1], "ela_sala": [3], "davi_coelho_fora": [3], "sala_livro_visitas": [1], "sala_velorio": [3], "sala_bandidos": [2, 3], "sala_cracha_azul": [2],
          "sala_sem_rosto": [2, 3], "sala_pendente": [3], "sala_buraco": [3], "sala_ladrao_tv": [1, 2, 3], "sala_ladrao_sofa": [1, 2, 3], "sala_radio_sumiu": [1, 2]}
historia(globals())
