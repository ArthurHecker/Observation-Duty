"""CAM 4 · Jardim dos fundos: as vinte aparições da rodada 8 (noites 2 e 3). Peças comuns em r8.py; fichas em tools/dados/novas/jardim.txt."""
from comodo_jardim import *
from r8 import *
C = Cena(CAM)


def F(m, nome, x, y, giro=0, dz=0.0, **k): return C.g(m, nome, x, y, giro, z=altura(x, y) + dz, **k)


def _cerca(N, m, q=0):
    g = (("encapuzado", 0), ("enlutada", 0), ("jar_joaquim", 0), ("albertina_moca", 0), ("encapuzado", 1), ("sem_rosto", 0), ("enlutada", 1), ("encapuzado", 2), ("olavo_costas", 0))
    for k, (n, v) in enumerate(g): x = -4.9 + 1.02 * k + (0.35 if k > 4 else 0); C.g(m, n, x, 12.60 + 0.2 * (k % 2), z=0.62, v=v, luz=0.42, alto=1.6, e=1.10)


def _roda(N, m, q=0):
    for k in range(5): a = 72 * k + 36; x, y = ESPANTALHO[0] + 1.02 * math.sin(rad(a)), ESPANTALHO[1] - 0.80 * math.cos(rad(a)) - 0.1; F(m, "enlutada", x, y, rz=a + 180, v=k % 3, luz=0.10, alto=1.4)


def _tanque(N, m, q=0): F(m, "ladrao_dobrado", TANQUE[0] + 0.30, TANQUE[1] - 0.55, rz=184, dz=0.92, luz=0.26, alto=0.4)


def _canteiros(N, m, q=0):
    if "couves" in N: m.esconder(N["couves"] if not isinstance(N["couves"], (list, tuple)) else N["couves"][0])
    for k, (x, y) in enumerate(PLANTA["horta"]): C.g(m, "corpo_lencol", x, y, rz=(92, -88, 86, -93)[k], z=0.36, luz=0.05, alto=0.2)


def _embaixo(N, m, q=0): C.g(m, "grita", 0.28, 2.25, z=CALC, luz=0.24, alto=1.7)


def _lad_gal(N, m, q=0): m.esconder(*N["galinhas"]); C.g(m, "bandido_vidro", 3.62, 7.10, rz=-16, z=altura(3.6, 7.1) + 0.04, luz=0.60, alto=1.4)


def _familia(N, m, q=0):
    for n, d, r in (("rosa_foto", -0.50, 10), ("olavo_foto", 0.04, 0), ("albertina", 0.56, -8)): x, y = BANCO[0] + d, BANCO[1]; C.g(m, n, x, y, r + (-20 if n == "rosa_foto" else 0), z=altura(x, y) + 0.03, luz=0.16, alto=0.9)


def _casinha(N, m, q=0): C.g(m, "ela_tenda", CASINHA[0] - 0.02, CASINHA[1] + 0.02, z=2.24, luz=0.34, alto=0.6, e=1.0)


def _troca(N, m, q=0): m.esconder(N["espantalho"]); F(m, "encapuzado", ESPANTALHO[0], ESPANTALHO[1], v=2, luz=0.26, alto=1.4, e=1.04)


def _no_ar(N, m, q=0): s = math.sin(2.1 * q); g = C.g(m, "noiva_fundo", -0.75 + 0.05 * s, 6.9, 200, z=1.75 + 0.10 * s, luz=0.14, alto=1.2); g.rotation_euler[1] = rad(3 * math.sin(2.1 * q + 1))


def _lavadores(N, m, q=0):
    C.g(m, "corpo_lencol", -0.35, 4.30, rz=80, z=altura(-0.35, 4.3) + 0.01, luz=0.05, alto=0.2)
    for k, (x, y) in enumerate(((-1.45, 4.05), (-0.95, 4.72), (0.30, 4.72), (0.78, 4.10))): F(m, "por_guardado", x, y, rz=math.degrees(math.atan2(-0.35 - x, y - 4.3)), v=k % 3, luz=0.08, alto=1.3)


def _olhos(N, m, q=0): R = random.Random(3); olhos(m, [(R.uniform(-9, 9), R.uniform(14.5, 18), R.uniform(1.5, 3.2)) for _ in range(16)], 0.050, 0.20, 9.0, 0, pisca={0: (1, 9), 1: (4, 5, 12), 2: (), 3: (0, 7, 8, 14)}[int(q)])


def _cabelo(N, m, q=0):
    """Mechas soltas, cada uma no seu galho e do seu comprimento: entre uma e outra se vê a cerca."""
    r = random.Random(11)
    for k in range(11):
        x = -5.95 + k * 0.245 + r.uniform(-0.05, 0.05); z0 = 2.95 - 0.30 * abs(k - 5) / 5; z1 = (0.55, 1.35, 0.30, 0.95, 0.18, 1.20, 0.42, 0.80, 0.25, 1.30, 0.70)[k]
        cabeleira(m, x, 9.62 + r.uniform(-0.14, 0.14), z0, z1, 0.052 + 0.02 * (k % 3), 170, 0.20 * q * (0.7 + 0.06 * k), sem=k + 2, fundo=0.6, onda=0.035)


def _doze(N, m, q=0):
    for k in range(12): x, y = -1.95 + 1.25 * (k % 4), 3.95 + 1.05 * (k // 4) + 0.12 * (k % 3); F(m, "doze_costas", x, y, 180, luz=0.0, alto=1.3)
    l = area(0, 1.2, 3.6, 40, (0, 1, -0.55), 1.6, "out", (0.85, 0.9, 1.0)); m.novo(l); m.esconder(N["carrinho"], N["regador"], N["espantalho"])


def _voce(N, m, q=0): x, y = -0.55, 4.35; c = cadeira_j(x, y, 180); m.novo(c); F(m, "vigia", x, y, rz=180, v=0, luz=0.12, alto=1.0)


def cadeira_j(x, y, rz): g = vazio(x, y, altura(x, y), rz, "cad"); modelo("painted_wooden_chair_02", 0, 0, 0, 0, alt=0.98, pai=g, tom=0.55); return g


def _bananeira(N, m, q=0): C.g(m, "atras_porta", 6.30, 10.75, z=0.02, luz=0.60, alto=2.7, e=1.72)


def _plantado(N, m, q=0): x, y = PLANTA["horta"][1]; C.g(m, "ladrao_carrega", x - 0.05, y, rz=20, ry=180, z=1.36, luz=0.26, alto=-0.5)


def _passa(N, m, q=0): x = -5.0 + 7.4 * q; C.g(m, "comprida_olha", x, 12.65, rz=90 if q < 0.99 else 0, z=0.0, luz=0.34, alto=2.9, e=1.45)


def _cresce(N, m, q=0): e = (1.0, 1.75, 3.0)[int(q)]; C.g(m, "ela_pe", -1.15, 13.1, z=-0.05, luz=0.30, alto=1.6 * e, e=e)


def _santas(N, m, q=0):
    for k, (x, y, v) in enumerate(((-2.35, 5.35, 0), (0.05, 4.35, 2), (2.60, 5.60, 1))): F(m, "estatua", x, y, v=v, luz=0.05, alto=1.5)


ANOM = {"jar_fila_cerca": _cerca, "jar_roda_preto": _roda, "jar_lad_tanque": _tanque, "jar_corpos": _canteiros, "jar_embaixo": _embaixo, "jar_lad_galinheiro": _lad_gal, "jar_familia": _familia, "jar_ela_casinha": _casinha, "jar_troca": _troca, "jar_no_ar": _no_ar,
        "jar_lavadores": _lavadores, "jar_olhos_mata": _olhos, "jar_cabelo_arvore": _cabelo, "jar_doze": _doze, "jar_voce": _voce, "jar_bananeira": _bananeira, "jar_plantado": _plantado, "jar_passa_cerca": _passa, "jar_cresce": _cresce, "jar_santas": _santas}
NOITES, QUADROS = fichas("jardim", ANOM)
