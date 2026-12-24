"""CAM 1 · Frente: as cinco cenas da história. Cada uma é um instante parado, posto na frente da câmera.
1920, o poço antes da casa · 1935, a fila dos doentes · 1975, o Olavo tirado pelo respiro · 1998, o Doze entrando · hoje, a porta do quarto do Ademar."""
from comodo_frente import *
import comodo_frente as C
from medo import escurece


def _limpa(N, m, *areas):
    """Nenhum capim brota por dentro do que apareceu: some só a moita que está ali. areas = (x, y, raio)."""
    m.esconder(*[o for o in N["mato"].children if any((o.location.x - a) ** 2 + (o.location.y - b) ** 2 < r * r for a, b, r in areas)])


# ── 1920 ───────────────────────────────────────────────────────────
def _poco(N, m, q=0):
    """O poço de pedra que existia antes da casa: a mureta na altura da cintura, dois postes, o sarilho e o balde na corda. A boca é preta."""
    x, y = 2.12, 4.32; g = vazio(x, y, 0, olha_camera(CAM, x, y) - 42, "poco"); m.novo(g); rnd = random.Random(20); R0, H0 = 0.74, 0.70; pe = [textura("pedra_poco%d" % k, "stone_wall_04", 1.1, c, rel=1.8, sujeira=0.45, suj_esc=1.6, mundo=False) for k, c in enumerate(((0.92, 0.88, 0.80), (0.78, 0.75, 0.68), (1.0, 0.96, 0.88)))]; n, fi = 17, 5; hh = H0 / fi
    for f in range(fi):
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (f % 2) + rnd.uniform(-0.06, 0.06)) / n; r = R0 - 0.10 + rnd.uniform(-0.016, 0.016) + 0.02 * (1 - f / fi); b = caixa(2 * math.pi * R0 / n * rnd.uniform(0.88, 0.98), 0.20, hh * rnd.uniform(0.90, 0.99), math.cos(a) * r, math.sin(a) * r, f * hh - 0.02, pe[rnd.randrange(3)], 0.028, rz=math.degrees(a) - 90 + rnd.uniform(-4, 4), pai=g); b.modifiers["bisel"].segments = 3
    for k in range(11): a = 2 * math.pi * (k + 0.3) / 11; b = caixa(2 * math.pi * R0 / 11 * rnd.uniform(0.92, 0.985), 0.285, rnd.uniform(0.070, 0.088), math.cos(a) * (R0 - 0.105), math.sin(a) * (R0 - 0.105), H0 - 0.025, pe[rnd.randrange(3)], 0.026, rz=math.degrees(a) - 90 + rnd.uniform(-3, 3), pai=g); b.modifiers["bisel"].segments = 3
    ri = R0 - 0.215; pr = liso("fundo_p", 0.0010, 1.0, brilho=0.0); torno([(ri + 0.004, H0 - 0.085), (ri + 0.004, 0.02), (0.001, 0.021)], 0, 0, 0, pr, 40, g, "fundo_poco")
    md = madeira("poste_p", (0.30, 0.22, 0.145), (0.17, 0.12, 0.080), 2, 0.9); xp, zs = R0 + 0.075, 1.56                      # os postes, o sarilho com a manivela, a corda e o balde
    for s in (-1, 1): caixa(0.105, 0.105, 1.78, s * xp, 0, -0.03, md, 0.010, rz=4 * s, pai=g); caixa(0.16, 0.13, 0.035, s * xp, 0, 1.745, md, 0.008, rz=4 * s, pai=g); [tubo([(s * xp, t * 0.40, 0.0), (s * xp, t * 0.055, 0.62)], 0.028, md, g, res=2) for t in (-1, 1)]
    cil(0.066, 2 * xp - 0.115, 0, 0, zs, madeira("sarilho", (0.42, 0.32, 0.21), (0.27, 0.20, 0.13), 0, 0.8), "X", 20, pai=g); fe = M("ferro"); cil(0.016, 2 * xp + 0.24, 0.02, 0, zs, fe, "X", 12, pai=g); tubo([(xp + 0.13, 0, zs), (xp + 0.15, 0, zs), (xp + 0.15, -0.13, zs - 0.21), (xp + 0.17, -0.135, zs - 0.215), (xp + 0.29, -0.135, zs - 0.215)], 0.014, fe, g, res=3)
    co = pano("corda_p", (0.60, 0.52, 0.38), 1.0, 120, 0.35); tubo([(-0.135 + 0.27 * k / 150, 0.080 * math.cos(k * 2 * math.pi / 15), zs + 0.080 * math.sin(k * 2 * math.pi / 15)) for k in range(151)], 0.0125, co, g, "corda", res=1); zb = 0.90; tubo([(0.135, -0.080, zs), (0.075, -0.081, zs - 0.10), (0.03, -0.080, zb + 0.44)], 0.0125, co, g, res=4)
    b = vazio(0.03, -0.08, zb, 24, "balde", g); ma = [madeira("aduela%d" % k, c, tuple(x * 0.62 for x in c), 2, 0.85) for k, c in enumerate(((0.44, 0.33, 0.21), (0.37, 0.275, 0.175)))]
    for k in range(14): a = 2 * math.pi * k / 14; caixa(0.057, 0.016, 0.25, math.cos(a) * 0.118, math.sin(a) * 0.118, 0, ma[k % 2], 0.003, rz=math.degrees(a) - 90, rx=-4, pai=b)
    [torno([(r + 0.001, z), (r + 0.006, z), (r + 0.007, z + 0.022), (r + 0.002, z + 0.022)], 0, 0, 0, fe, 32, b) for r, z in ((0.1205, 0.035), (0.1345, 0.195))]; torno([(0.108, 0.200), (0.001, 0.201)], 0, 0, 0, liso("agua_p", (0.010, 0.010, 0.011), 0.05, brilho=1.0), 26, b); tubo([(-0.132, 0, 0.215), (-0.120, 0, 0.36), (0, 0, 0.445), (0.120, 0, 0.36), (0.132, 0, 0.215)], 0.0075, fe, b, res=6)
    _limpa(N, m, (x, y, 1.12)); clareia(m, g, CAM, 0.45, 1.5, alvo=(x, y, 0.8))


# ── por volta de 1935 ──────────────────────────────────────────────
FILA = ((0, -0.56, 3.00, 0.07, -4), (1, -0.42, 3.62, 0.07, -12), (4, -0.13, 4.27, 0.07, -18), (3, 0.43, 4.75, 0, -50), (2, 1.32, 5.35, 0, -54), (5, 2.14, 5.20, 0, None))


def _tinge(f, mat, k):
    """Clareia só o que é feito desse material: roupa escura na frente da cerca viva sumia."""
    escurece(f, k, tuple(o.name for o in filhos(f) if any(l.material and l.material.name.startswith(mat) for l in getattr(o, "material_slots", ()))) or ("-",))


def _fila(N, m, q=0):
    """Seis pessoas doentes em fila, do pé da escada até o gramado, esperando a porta abrir. Só a última virou o rosto para a câmera."""
    g = vazio(nome="fila"); m.novo(g); m.esconder(N["balanco"])                            # o balanço some: em 1935 não existia, e a corda dele acabava em cima de uma cabeça
    for i, x, y, z, a in FILA:
        f = figura("romeiros", x, y, (z if z else altura(x, y)) + 0.022, olha_camera(CAM, x, y) if a is None else a, i, g)
        if i in (0, 1): _tinge(f, ("muleta_m", "vestido_q1")[i], (1.7, 2.1)[i])
    _limpa(N, m, *[(x, y, 0.34) for _, x, y, _, _ in FILA]); clareia(m, g, CAM, 0.55, 1.6, alvo=(0.5, 4.0, 1.0)); clareia(m, f, CAM, 0.45, 1.6, alvo=(2.1, 5.1, 1.3))


# ── 1975 ───────────────────────────────────────────────────────────
def _respiro(N, m, q=0):
    """O respiro do porão aberto no gramado, a grade tirada, e na frente dele um corpo amarrado num lençol. Um rasto na terra liga os dois."""
    x, y = 1.16, 2.98; m.esconder(N["regador"]); g = vazio(x, y, 0, 4, "respiro"); m.novo(g); rnd = random.Random(75); tj = [textura("tijolo_r%d" % k, "worn_plaster_wall", 0.5, c, rel=1.2, sujeira=0.6, suj_esc=3.0, mundo=False) for k, c in enumerate(((0.50, 0.29, 0.21), (0.58, 0.36, 0.26), (0.42, 0.24, 0.18)))]; W, D = 1.02, 0.82
    for f in range(2):                                                                   # duas fiadas de tijolo em volta da boca preta
        for lx, n_, hor in ((W, 5, True), (D - 0.22, 3, False)):
            for s in (-1, 1):
                for k in range(n_): c = -lx / 2 + lx / n_ * (k + 0.5) + (0.03 if f else -0.03) * (1 if hor else 0); w = lx / n_ - 0.012; caixa(w if hor else 0.110, 0.110 if hor else w, 0.066, c if hor else s * (W / 2 - 0.055), s * (D / 2 - 0.055) if hor else c, -0.012 + f * 0.074, tj[rnd.randrange(3)], 0.007, rz=rnd.uniform(-1.6, 1.6), pai=g)
    caixa(W - 0.05, D - 0.05, 0.070, 0, 0, -0.012, textura("massa_r", "worn_plaster_wall", 0.8, (0.42, 0.40, 0.36), rel=1.0, mundo=False), 0, pai=g); caixa(W - 0.215, D - 0.215, 0.003, 0, 0, 0.0585, liso("boca_r", 0.0010, 1.0, brilho=0.0), 0, pai=g)
    gr = vazio(2.12, 2.86, 0.045, 24, "grade_r"); fe = textura("ferrugem_r", "worn_plaster_wall", 0.4, (0.30, 0.215, 0.16), rel=1.4, sujeira=0.5, suj_esc=5, mundo=False); gr.rotation_euler[1] = rad(-3); m.novo(gr); [caixa(0.74, 0.040, 0.016, 0, s * 0.27, 0, fe, 0.002, pai=gr) for s in (-1, 1)]; [caixa(0.040, 0.58, 0.016, s * 0.35, 0, 0, fe, 0.002, pai=gr) for s in (-1, 1)]; [cil(0.011, 0.55, -0.35 + 0.0875 * k, 0, 0.008, fe, "Y", 10, pai=gr) for k in range(1, 8)]
    bx, by, a = 1.92, 4.24, -47; f = figura("corpo_lencol", bx, by, max(0.0, altura(bx, by)) + 0.012, a); m.novo(f)
    pt = [(1.13, 3.34), (1.14, 3.52), (1.24, 3.72), (1.46, 3.90)]; te = textura("rasto_r", "dirt_floor", 0.8, (0.40, 0.33, 0.26), rel=2.2, sujeira=0.4, rugos=1.0)                      # o rasto: a grama arrancada até a terra

    def faixa(u, v):
        k = u * 3; i = min(2, int(k)); t = k - i; p = Vector(pt[i]).lerp(Vector(pt[i + 1]), t); d = (Vector(pt[i + 1]) - Vector(pt[i])).normalized(); l = Vector((-d.y, d.x)); w = 0.25 + 0.035 * math.sin(u * 23) + 0.03 * math.sin(u * 51 + 2); s = (v - 0.5) * 2; X, Y = p.x + l.x * s * w, p.y + l.y * s * w; return (X, Y, altura(X, Y) + 0.012 * (1 - abs(s) ** 3) + 0.010 * math.sin(s * 9 + 2) * (1 - s * s) - 0.004 * abs(s) ** 6)
    m.novo(grade("rasto_r", 60, 16, faixa, te, None, 0)); _limpa(N, m, (x, y, 0.80), (2.12, 2.86, 0.55), (1.15, 3.55, 0.45), (1.5, 3.9, 0.45), (2.0, 4.3, 0.42), (2.6, 4.9, 0.45)); clareia(m, f, CAM, 0.18, 1.4, alvo=(bx, by, 0.2))


# ── 17-12-1998 ─────────────────────────────────────────────────────
def _doze(N, m, q=0):
    """O Doze entrando: de costas, a mão na maçaneta, a lanterna acesa em cima da madeira da porta."""
    x, y = -0.50, 0.56; m.esconder(N["botas"]); f = figura("doze_porta", x, y, PISO + 0.018, -14); m.novo(f); l = foco(-0.300, 0.300, PISO + 1.215, 10, (-0.60, 0.0, PISO + 1.22), 84, "out", 0.018, (1.0, 0.95, 0.84)); m.novo(l); clareia(m, f, CAM, 0.85, 1.5, alvo=(x, y, 1.4))


# ── hoje, na casa do Ademar ────────────────────────────────────────
def _porta_fundos(N, m, q=0):
    """A porta do quarto dos fundos do Ademar, em pé no gramado, sem parede; pela fresta só há preto. Na frente dela, a cadeira de quem vigia e o rádio aceso."""
    from comodo_sala import radio
    x, y, a = 1.56, 4.86, 24; g = vazio(x, y, altura(x, y), a, "porta_solta"); m.novo(g); tn = madeira("porta_a", (0.62, 0.58, 0.48), (0.50, 0.46, 0.37), 2, 0.55); w, h = 0.80, 2.04; [caixa(0.105, 0.150, h + 0.02, s * (w / 2 + 0.056), 0, 0.0, tn, 0.006, pai=g) for s in (-1, 1)]; caixa(w + 0.217, 0.150, 0.105, 0, 0, h + 0.02, tn, 0.006, pai=g); caixa(w + 0.02, 0.150, 0.030, 0, 0, -0.012, tn, 0.004, pai=g)
    [caixa(0.085, 0.020, h + 0.05, s * (w / 2 + 0.050), -0.083, 0.0, tn, 0.005, pai=g) for s in (-1, 1)]; caixa(w + 0.225, 0.020, 0.085, 0, -0.083, h + 0.035, tn, 0.005, pai=g); caixa(w + 0.16, 0.004, h + 0.06, 0, 0.079, 0.0, liso("breu_porta", 0.0010, 1.0, brilho=0.0), 0, pai=g); p = vazio(-w / 2 + 0.004, -0.045, 0.022, -31, "folha_a", g); folha_porta(w, h, tn, p, 1)
    cx, cy = 1.93, 3.66; c = vazio(cx, cy, 0, a + 180 - 6, "cadeira_a"); modelo("painted_wooden_chair_02", 0, 0, 0, 0, alt=0.98, pai=c, tom=1.5); m.novo(c); rx, ry = 2.76, 4.06; ra = radio(rx, ry, altura(rx, ry) + 0.004, olha_camera(CAM, rx, ry) + 16); m.novo(ra["g"]); m.material(ra["dial"], ra["on"]); ra["dial"].lightgroup = "out"
    d = (Vector(CAM["pos"]) - Vector((rx, ry, 0.3))).normalized(); m.novo(ponto(rx + d.x * 0.34, ry + d.y * 0.34, 0.36, 1.6, "out", 0.05, (1.0, 0.8, 0.5))); _limpa(N, m, (x, y, 0.75), (cx, cy, 0.45), (rx, ry, 0.42)); clareia(m, g, CAM, 0.25, 1.3, alvo=(x, y, 1.1)); clareia(m, c, CAM, 1.10, 1.3, alvo=(cx, cy, 0.5))


ANOM = {"frente_poco": _poco, "frente_fila": _fila, "frente_respiro": _respiro, "frente_doze": _doze, "frente_porta_fundos": _porta_fundos}
NOITES = {"frente_poco": [1, 2], "frente_fila": [2, 3], "frente_respiro": [2, 3], "frente_doze": [3], "frente_porta_fundos": [3]}
QUADROS = {}
PODE = [("fila", "vela"), ("doze_porta", "porta"), ("respiro", "rasto_r"), ("corpo_lencol", "rasto_r"), ("poco", "jardim")]
