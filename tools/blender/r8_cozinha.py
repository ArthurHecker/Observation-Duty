"""CAM 3 · Cozinha: as vinte aparições da rodada 8. Peças comuns em r8.py; fichas em tools/dados/novas/cozinha.txt."""
from comodo_cozinha import *
from r8 import *
C = Cena(CAM)


def _limpa(N, m): m.esconder(N["fruteira"], N["pao"], N["bule"], *N["xic"])


def _debaixo(N, m, q=0): x, y, r = anda([(2.45, 1.75), (2.95, 1.20), (3.45, 0.95)], suave(q)); C.g(m, "debaixo", x, y, 0, luz=0.22, alto=0.4)


def _teto_mesa(N, m, q=0): C.g(m, "rasteja", 2.75, 1.35, -35, z=H, luz=0.20, alto=-0.6)


def _pescoco_jan(N, m, q=0): g = C.g(m, "albertina", 3.05, 3.12, luz=0.20, alto=1.5); cresce_pescoco(g, 0.10 + 1.00 * suave(q), curva=0.55)


def _forno(N, m, q=0): C.g(m, "ladrao_pernas", 1.63, 3.13, rz=0, rx=90, z=0.52, luz=0.18, e=0.96, alto=0.5)


def _lad_pia(N, m, q=0): C.g(m, "ladrao_dobrado", 4.02, 3.18, rz=180, z=0.92, luz=0.24, alto=0.6)


def _bracos(N, m, q=0):
    g = C.g(m, "bracos_poco", 2.3, 1.8, 180, z=H + 1.1 * (1 - suave(q)), ry=180, luz=0.02, alto=-0.8); escurece(g, 0.20)


def _mascaras(N, m, q=0):
    _limpa(N, m)
    for k, (dx, v) in enumerate(((-0.42, 0), (0.0, 1), (0.42, 2))): escurece(C.g(m, "davi_mascara", MX + dx, MY + 0.05, z=MZ + 0.008, v=v, luz=0.03, e=0.80, alto=0.5), 0.42)


def _voce(N, m, q=0): c = N["cad"][2]; m.mover(c, (3.45, 1.05, 0), abs_=True); r = olha_camera(CAM, 3.45, 1.05); c.rotation_euler[2] = rad(r); C.g(m, "vigia_vira", 3.45, 1.05, z=-0.03, v=min(7, round(q * 7)), luz=0.26, alto=1.0)


def _cabelo_pia(N, m, q=0):
    r = random.Random(4); L_ = []; tot = 0.55 + 2.0 * suave(q)
    for k in range(420):
        a = r.gauss(0, 1); f = r.uniform(0, 6.28); d = 0.05 * a; esp = 0.16 * a; c = [(3.74 + d * 0.3, 3.56, 1.12), (3.76 + d, 3.50, 0.92), (3.78 + d, 3.28, 0.905 + 0.004 * abs(a)), (3.80 + d, 3.17, 0.90), (3.82 + d * 1.2, 3.135, 0.60), (3.80 + d * 1.6, 3.12, 0.25), (3.76 + esp, 3.00, 0.012), (3.60 + esp * 1.6, 2.65 + 0.1 * math.sin(f), 0.008), (3.40 + esp * 2.0, 2.25 + 0.2 * math.sin(f), 0.007), (3.25 + esp * 2.3, 1.85 + 0.25 * math.sin(f), 0.006)]
        s = 0; P_ = [c[0]]; lim = tot * r.uniform(0.86, 1.05)
        for u, w in zip(c, c[1:]):
            l = math.dist(u, w)
            if s + l > lim: t = (lim - s) / l; P_.append(tuple(u[i] + (w[i] - u[i]) * t for i in range(3))); break
            P_.append(w); s += l
        L_.append(P_)
    m.novo(fios(L_, 0.0022, BREU(), None, "cabelo_pia", 4))


def _aranha(N, m, q=0): x, y = [(0.80, 0.80), (1.75, 0.45), (3.10, 0.75)][int(q)]; C.g(m, "jar_desce", x, y, luz=0.20, alto=0.3)


def _morto(N, m, q=0):
    _limpa(N, m); C.g(m, "jar_defunto", MX + 0.02, MY - 0.02, rz=90, z=MZ + 0.012, v=(0, 1, 2, 3, 4, 5)[int(q)], luz=0.20, alto=0.4)


def _cabecas(N, m, q=0):
    for k, (x, y) in enumerate(((2.35, 0.45), (3.05, 0.62), (3.75, 1.05), (4.05, 1.85))): C.g(m, "cabecas_chao", x, y, z=-0.30 * (1 - trecho(q, k * 0.12, 0.6 + k * 0.12)), v=k, luz=0.14, alto=0.1)


def _amarrados(N, m, q=0):
    x, y, r = 3.40, 0.98, olha_camera(CAM, 3.40, 0.98) + 55; a, b = rad(r), rad(r + 180); d = 0.13
    C.g(m, "bandido", x + math.sin(a) * d, y - math.cos(a) * d, rz=r, luz=0.26); C.g(m, "bandido", x + math.sin(b) * d, y - math.cos(b) * d, rz=r + 180, luz=0.26); R = random.Random(2); L_ = []
    for k in range(260):
        z = R.uniform(0.86, 1.30) + 0.02 * math.sin(k); f = R.uniform(0, 6.28); ra, rb = 0.30 + R.uniform(-0.01, 0.02), 0.37 + R.uniform(-0.01, 0.02); i = R.uniform(-0.05, 0.05); L_.append([(x + math.cos(f + t * 0.785) * ra * math.cos(a) - math.sin(f + t * 0.785) * rb * math.sin(-a), y + math.cos(f + t * 0.785) * ra * math.sin(a) + math.sin(f + t * 0.785) * rb * math.cos(a), z + i * math.sin(f + t * 0.785)) for t in range(9)])
    m.novo(fios(L_, 0.0028, BREU(), None, "cabelo_amarra", 3))


def _embala(N, m, q=0): g = C.g(m, "rosa_embala", 1.30, 0.75, 6, luz=0.26, alto=1.3); g.rotation_euler[1] = rad(4.5 * q)


def _fila_fora(N, m, q=0):
    for n, x, y, v in (("encapuzado", 3.40, 4.55, 0), ("encapuzado", 3.86, 4.75, 1), ("encapuzado", 3.62, 5.45, 2), ("encapuzado", 4.12, 5.35, 0)): C.g(m, n, x, y, v=v, z=0.18, luz=0.08, alto=1.5)


def _velha_pia(N, m, q=0): C.g(m, "velha_agua", 4.00, 3.50, z=0.90 - 0.95 * (1 - suave(q)), v=1 if q > 0.85 else 0, luz=0.24, e=0.92, alto=0.4)


def _em_cima(N, m, q=0): m.esconder(N["pinguim"]); C.g(m, "empoleirado", 0.44, 2.56, z=1.635, luz=0.24, alto=0.6, e=0.94)


def _lencol(N, m, q=0): g = C.g(m, "corpo_lencol", 3.25, 0.90, rz=205, luz=0.20, alto=0.5); senta(g, 74 * suave(q), y0=0.02, z0=0.10)


def _virado(N, m, q=0): g = C.g(m, "bandido", 3.55, 2.35, 180, luz=0.30, alto=1.4); torce(g, 180)


def _aponta(N, m, q=0): C.g(m, "menina_aponta", 1.55, 0.72, 84, v=min(5, round(q * 5)), luz=0.24, alto=1.0)


def _chapa(N, m, q=0):
    """A chapa do fogão com duas mãos espalmadas saindo por baixo das bocas."""
    for x, r in ((0.98, -14), (1.36, 12)): C.g(m, "mao", x, 3.46 - 0.10 * suave(q), rz=r, z=0.895, luz=0)


ANOM = {"coz_debaixo_mesa": _debaixo, "coz_teto_mesa": _teto_mesa, "coz_pescoco": _pescoco_jan, "coz_lad_forno": _forno, "coz_lad_pia": _lad_pia, "coz_bracos": _bracos, "coz_mascaras": _mascaras, "coz_voce": _voce, "coz_cabelo_pia": _cabelo_pia, "coz_aranha": _aranha,
        "coz_morto": _morto, "coz_cabecas": _cabecas, "coz_amarrados": _amarrados, "coz_embala": _embala, "coz_fila_fora": _fila_fora, "coz_velha_pia": _velha_pia, "coz_em_cima": _em_cima, "coz_lencol": _lencol, "coz_lad_virado": _virado, "coz_aponta": _aponta}
NOITES, QUADROS = fichas("cozinha", ANOM)
