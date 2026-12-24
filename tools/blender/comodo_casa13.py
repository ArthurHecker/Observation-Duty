"""Final Transferência: "CAM 1 · CASA DO VIGIA 13". Uma sala pequena de 1999, e você numa cadeira de balanço, olhando para um tapete."""
from comum import *
from comodo_vo import cadeira_balanco

L, P, H = 4.0, 3.8, 2.7
CAM = dict(pos=(0.24, 0.24, 2.52), alvo=(2.5, 2.7), lente=16, inclina=33, ir=60)
PIVO = 0.29
LOCAL = dict(amb=0.7, k=0.10, suave=1.35)
TX, TY = 2.02, 1.72                                                                    # meio do tapete


def monta():
    N = {}; pa = textura("parede13", "plastered_wall_04", 2.8, (0.95, 0.93, 0.86), rel=0.5, sujeira=0.22, suj_esc=0.6); pi = textura("taco", "brown_planks_03", 1.7, (0.78, 0.66, 0.54), rel=0.5, sujeira=0.3, giro=45); casca(L, P, H, pa, pi)
    janela("N", 3.05, L, P, 1.05, 1.15, 1.0, 0.03, vidros=(2, 1)); cortina(2.38, 3.02, P - 0.12, 2.32, 1.45, pano("cort13", (0.42, 0.40, 0.36), 0.5, 60, 0.3), semente=4); cortina(3.12, 3.74, P - 0.12, 2.32, 1.45, pano("cort13", (0.42, 0.40, 0.36), 0.5, 60, 0.3), semente=8); cil(0.012, 1.55, 3.06, P - 0.12, 2.34, M("ferro"), "X", 10)
    # tapete com o quadrado marcado por baixo: existe um alçapão aqui também
    tp = textura("tap13", "velour_velvet", 1.1, (0.34, 0.20, 0.17), rel=0.5, sujeira=0.3); lim = 0.40

    def f(u, v):
        x, y = (u - 0.5) * 1.75, (v - 0.5) * 1.30; d = max(abs(x), abs(y)); h = 0.006 + 0.004 * math.sin(x * 9 + 1) * math.sin(y * 7)
        h += 0.017 * (1 - min(1, abs(d - lim) / 0.035)) ** 0.6 + (0.012 if d < lim else 0); return (TX + x, TY + y, h)
    grade("tapete13", 110, 84, f, tp, None, 0.008)
    c = cadeira_balanco(2.55, 2.55, -36, False); N["cadeira"] = c; N["voce"] = figura("vigia_casa", 0, 0, 0.10, 0, 0, c["piv"])
    # sofá, tv, rack, telefone, relógio, árvore pequena ainda montada em janeiro
    modelo("Sofa_01", 3.42, 1.05, 0, -90, larg=1.75, tom=0.55); modelo("small_wooden_table_01", 3.62, 2.30, 0, 0, alt=0.52, tom=0.6); modelo("alarm_clock_01", 3.62, 2.26, 0.52, -60, alt=0.13)
    modelo("drawer_cabinet", 0.90, 3.48, 0, 0, alt=0.72, tom=0.6); tv = modelo("Television_01", 0.92, 3.44, 0.72, 18, alt=0.44); N["tv"] = tv; t = plano(0.36, 0.28, 0.90, 3.235, 0.965, luz_mat("tv13", 0.9, (0.75, 0.85, 1.0)), 90, 18); t.lightgroup = "out"; N["l_tv"] = area(0.93, 3.16, 0.96, 6.5, (0.32, -1, -0.12), 0.34, "out", (0.72, 0.84, 1.0))
    arv = vazio(0.42, 2.45, 0, 0, "arvorinha"); torno([(0.12, 0), (0.12, 0.10), (0.03, 0.11), (0.018, 0.30)], 0, 0, 0, M("breu"), 18, arv); ve = pano("pinho", (0.075, 0.12, 0.075), 1.0, 40, 0.3); rnd = random.Random(8)
    for k in range(150):
        z = 0.30 + 0.85 * (k / 150) ** 0.9; r = 0.36 * (1 - (z - 0.30) / 0.92) + 0.02; a = k * 2.4; tubo([(0, 0, z), (math.cos(a) * r * 0.6, math.sin(a) * r * 0.6, z - 0.01), (math.cos(a) * r, math.sin(a) * r, z - 0.06 - 0.05 * r)], 0.012, ve, arv, res=2)
        if k % 9 == 4: b = bola(0.016, math.cos(a) * r, math.sin(a) * r, z - 0.07, luz_mat("pisca", 7.0, (1, 0.85, 0.6)), pai=arv, seg=10); b.lightgroup = "out"; b.visible_shadow = False
        elif k % 7 == 3: bola(0.026, math.cos(a) * r, math.sin(a) * r, z - 0.09, liso("bolinha", (0.35, 0.05, 0.04), 0.15, 0.3), pai=arv, seg=14)
    caixa(0.30, 0.42, 0.012, 0.42, 3.05, 0, M("papel"), 0.002, rz=12); chinelo_(2.95, 1.75)
    lampada(2.0, 1.95, H, 0.35, 34); mundo(0.05, (0.6, 0.64, 0.7)); area(3.05, P + 0.5, 1.6, 26, (0, -1, -0.35), 1.0, "out", (0.62, 0.72, 1.0)); camera(**CAM); return N


def chinelo_(x, y):
    from comodo_vo import chinelo
    chinelo(x, y, 30); chinelo(x + 0.10, y - 0.05, 14)


def _olha(N, m, q=0): m.esconder(N["voce"]); m.novo(figura("vigia_casa", 0, 0, 0.10, 0, 1, N["cadeira"]["piv"]))


def _balanco(N, m, q=0): m.mover(N["cadeira"]["piv"], giro=(q, 0, 0))


ESTADOS = {}
ANOM = {"casa_olha": _olha, "casa_balanca": _balanco}
QUADROS = {"casa_balanca": [-5, -2.5, 2.5, 5]}
NOITES = {"casa_olha": [1], "casa_balanca": [1]}
