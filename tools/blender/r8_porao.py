"""CAM 9 · Porão: as vinte aparições da rodada 8 (só na noite 3). Peças comuns em r8.py; fichas em tools/dados/novas/porao.txt."""
from comodo_porao import *
from r8 import *
C = Cena(CAM)
D = Vector((CAM["pos"][0] - PX, CAM["pos"][1] - PY, 0)).normalized()                    # do poço para a câmera
B = lambda r: (PX + D.x * r, PY + D.y * r)


def _aranha(N, m, q=0): x, y, z = [(1.92, 1.42, 0.62), (1.50, 0.98, 0.0), (0.92, 0.92, 0.0)][int(q)]; m.esconder(N["balde"], N["corda"]); C.g(m, "jar_desce", x, y, z=z, luz=0.12, alto=0.3)


def _altar(N, m, q=0): m.esconder(*N["tig"], *N["velas"][2:4]); C.g(m, "lavada", 1.72, P - 0.58, rz=90, z=0.748, luz=0.10, alto=0.2, e=0.94)


def _raios(N, m, q=0):
    m.esconder(N["balde"], N["corda"], *(N[k] for k in ("cesto", "latao") if k in N))
    for a in (-112, -62, -14, 36): b = rad(a); x, y = PX + math.cos(b + math.atan2(D.y, D.x)) * 1.52, PY + math.sin(b + math.atan2(D.y, D.x)) * 1.52; C.g(m, "corpo_lencol", x, y, rz=math.degrees(math.atan2(PY - y, PX - x)) - 90, z=0.01, luz=0.0, e=0.92)


def _velha(N, m, q=0): m.esconder(N["tabuas"]); x, y = B(0.56); C.g(m, "sala_velha", x, y, z=ALT + 0.02, v=min(7, round(q * 7)), luz=0.16, alto=0.2)


def _olhos(N, m, q=0): olhos(m, [(4.06, 1.72, 1.12), (4.06, 2.02, 1.42), (4.06, 2.38, 1.10), (4.08, 2.52, 0.80), (4.06, 1.86, 0.78), (4.06, 2.22, 0.50), (4.06, 1.66, 0.50)], 0.015, 0.062, 6.0, -62, pisca={0: (2,), 1: (0, 5), 2: (), 3: (1, 3, 6)}[int(q)])


def _bracos(N, m, q=0):
    for k, (x, y, r) in enumerate(((1.15, 2.15, 10), (1.85, 1.05, -30), (3.15, 1.15, 35))): C.g(m, "bracos_poco", x, y, r, ry=180, z=H + 1.08 * (1 - trecho(q, 0.12 * k, 0.76 + 0.12 * k)) - 0.02, luz=0.05, alto=-0.7)


def _lad_sal(N, m, q=0): g = C.g(m, "ladrao_sentado", 2.98, 1.30, rz=28, v=0, luz=0.05, alto=0.6); veste_tudo(g, sal_mat())


def _olavo(N, m, q=0): m.esconder(N["tabuas"]); g = C.g(m, "olavo_alcapao", 2.72, 2.36, z=-0.26, luz=0.16, alto=1.4); t = N["tab"]; [m.novo(tabua(1.25, 0.17, 0.034, t, None, PX - 0.02 + 0.10 * k, PY - 0.24 + 0.20 * k, ALT + 0.02 + 0.004 * k, 20 + 3 * k)) for k in range(3)]


def _terno(N, m, q=0): m.esconder(N["tabuas"]); C.g(m, "sem_rosto", PX, PY, z=-0.42, luz=0.14, alto=1.5)


def _rostos(N, m, q=0):
    for k, (y, z, v) in enumerate(((0.42, 1.32, 0), (0.74, 1.58, 0), (0.80, 1.16, 1), (1.12, 1.40, 0), (0.34, 1.00, 0), (1.14, 1.05, 0))): C.g(m, "sala_rosto", L + 0.015, y, rz=-90 + (k % 3 - 1) * 7, z=z, v=(min(5, round(q * 5)) if k == 2 else 0), luz=0.0, e=1.25)
    l = area(2.6, 0.6, 1.5, 5, (1, 0.05, -0.1), 0.6, "out", (0.9, 0.9, 1.0)); m.novo(l)


def _barril(N, m, q=0): C.g(m, "velha_agua", 3.60, 3.32, z=0.80, v=1, luz=0.045, alto=0.5)      # um palmo para o lado: no meio do barril, o lampião pendurado tapava o rosto dela


def _maos(N, m, q=0):
    m.esconder(N["balde"], N["corda"]); R = random.Random(7); k = 0; G_ = vazio(nome="maos_terra"); m.novo(G_)
    for x, y in ((0.95, 2.75), (1.25, 2.20), (0.85, 1.95), (1.35, 1.65), (1.02, 1.30), (1.55, 1.02), (1.95, 0.75), (2.45, 0.62), (2.95, 0.70), (1.45, 0.62)):
        t = trecho(q, 0.05 * k, 0.55 + 0.05 * k); k += 1; C.g(m, "mao", x, y, rz=R.uniform(0, 360), rx=-90 + R.uniform(-14, 14), z=-0.52 + 0.52 * t, luz=0, e=1.45, pai=G_)
    clareia(m, G_, CAM, 0.20, 1.0, alvo=(1.4, 1.5, 0.1))


def _cava(N, m, q=0): C.g(m, "jar_cava", 1.02, 2.10, 30, v=int(q), luz=0.14, alto=1.1); m.novo(modelo("rusted_spade_01", 0, 0, -5, 0, alt=0.1)); o = poca(1.10, 1.72, 0.42, 0.30, 0.02, 4, 0, pano("terra_r8", (0.050, 0.036, 0.026), 0.9, 24, 0.9)); m.novo(o)


def _olho(N, m, q=0): m.esconder(N["tabuas"]); g = olho_gigante(PX, PY, 0.36, (CAM["pos"][0], CAM["pos"][1], CAM["pos"][2] + 0.6), 0.50, (27, 30)); m.novo(g)


def _sobe(N, m, q=0): m.esconder(N["tabuas"]); C.g(m, "corpo_lencol", PX, PY, rz=olha_camera(CAM, PX, PY), rx=90, z=-0.95 + 1.42 * suave(q), luz=0.06, alto=0.8, e=0.9)


def _costas(N, m, q=0): C.g(m, "ela_pe", 0.98, 1.05, 180 - 14, luz=0.10, alto=1.6)


def _gigante(N, m, q=0): m.esconder(N["latao"]); C.g(m, "por_guardado", 0.98, 2.35, v=0, luz=0.14, alto=1.6, e=1.18)


def _santa(N, m, q=0): C.g(m, "estatua", 1.05, 2.05, v=int(q), luz=0.05, alto=1.5, e=0.96)


def _reza(N, m, q=0): m.esconder(*N["velas"], *N["tig"]); C.g(m, "rosa_costas", 1.62, 2.56, rz=184, luz=0.06, alto=1.3); [m.novo(vela(1.72 + d, P - 0.52, 0.13 + 0.03 * (k % 3), 0.02, 0.748, True, energia=7, semente=k)) for k, d in enumerate((-0.5, -0.2, 0.12, 0.44))]


def _tabuas(N, m, q=0): C.g(m, "ela_tenda", PX - 0.02, PY, z=ALT + 0.10, luz=0.14, alto=0.6, e=0.95)


ANOM = {"por_aranha": _aranha, "por_corpo_altar": _altar, "por_raios": _raios, "por_velha_beira": _velha, "por_olhos_potes": _olhos, "por_bracos_teto": _bracos, "por_lad_sal": _lad_sal, "por_olavo_prega": _olavo, "por_terno_poco": _terno, "por_rostos_pedra": _rostos,
        "por_velha_barril": _barril, "por_maos_terra": _maos, "por_cava": _cava, "por_olho_poco": _olho, "por_corpo_sobe": _sobe, "por_costas_perto": _costas, "por_lavador_grande": _gigante, "por_santa_mexe": _santa, "por_reza_altar": _reza, "por_ela_tabuas": _tabuas}
NOITES, QUADROS = fichas("porao", ANOM)
