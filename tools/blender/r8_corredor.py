"""CAM 5 · Corredor: as vinte aparições da rodada 8. A câmera olha para o fundo (y desce de 6,85 até o escuro em −1,7). Peças comuns em r8.py; fichas em tools/dados/novas/corredor.txt."""
from comodo_corredor import *
from r8 import *
C = Cena(CAM)
FRENTE = 180                                                                           # rz de quem olha para a câmera daqui


def _corre(N, m, q=0): k = int(round(q * 7)); C.g(m, "fr_homem", 0.74, (-0.7, 0.2, 1.0, 1.8, 2.55, 3.25, 3.8, 4.15)[k], v=2 if k == 7 else k % 2, luz=0.22, alto=0.6)


def _parede(N, m, q=0): C.g(m, "jar_desce", L - 0.02, (1.2, 2.55, 4.05)[int(q)], z=(1.75, 1.60, 1.45)[int(q)], rz=180, ry=90, luz=0.18, alto=0)


def _lavadores(N, m, q=0):
    m.esconder(N["banco"], N["mesinha"], N["pano_mesa"], N["telefone"]["g"])
    for k, (x, y, r) in enumerate(((0.24, 1.35, 90), (L - 0.24, 1.35, -90), (0.24, 2.85, 90), (L - 0.24, 2.60, -90))): C.g(m, "por_guardado", x, y, rz=r + (24 if r > 0 else -24), v=k % 3, luz=0.04, alto=1.3)


def _atras(N, m, q=0): C.g(m, "comprida_olha", 0.78, 1.05, luz=0.18, alto=2.0); C.g(m, "bandido", 0.72, 1.95, luz=0.22, alto=1.2)


def _corpos(N, m, q=0):
    for y, r in ((0.75, 3), (2.62, -4), (4.40, 2)): escurece(C.g(m, "corpo_lencol", 0.75, y, rz=r, z=0.012, luz=0.0), 0.55)


def _vendados(N, m, q=0):
    m.esconder(N["banco"])
    for x, y, r in ((0.22, 1.05, 90), (L - 0.22, 2.35, -90), (0.22, 4.10, 90)): C.g(m, "doze_faixa", x, y, rz=r, luz=0.14, alto=0.6)


def _olhos(N, m, q=0): R = random.Random(8); pr = [(R.uniform(0.32, 1.18), R.uniform(-1.5, -0.35), R.uniform(0.25, 2.15)) for _ in range(17)]; olhos(m, pr, 0.017, 0.070, 7.0, 0, pisca={0: (1, 9), 1: (4, 5, 12), 2: (), 3: (0, 7, 8, 14)}[int(q)])


def _olavo(N, m, q=0): C.g(m, "olavo_martelo", (0.85, 0.70, 0.80)[int(q)], (0.65, 2.45, 4.15)[int(q)], luz=0.20, alto=1.4)


def _deitada(N, m, q=0): C.g(m, "vo_comprida", 0.75, 1.75, rz=0, z=0.014, luz=0.12, alto=0.2)


def _maos(N, m, q=0):
    R = random.Random(5); k = 0
    for lado in (0, 1):
        for i in range(9):
            y = 0.55 + i * 0.47 + R.uniform(-0.12, 0.12); z = R.uniform(0.55, 1.95); e = R.uniform(1.15, 1.5); t = trecho(q, 0.05 * (k % 5), 0.6 + 0.08 * (k % 5)); k += 1
            if lado == 0 and 2.9 < y < 3.7 and z < 1.15: z = 1.35
            C.g(m, "mao", (-0.42 * e + 0.62 * e * t) if lado == 0 else L + 0.42 * e - 0.62 * e * t, y, rz=(90 if lado == 0 else -90) + R.uniform(-9, 9), z=z, rx=R.uniform(-60, 60), luz=0, e=e)


def _vela(N, m, q=0): y = 4.3 - 5.2 * q; C.g(m, "rosa_costas", 0.76, y, rz=0, luz=0.06, alto=1.3); v = vela(0.98, y - 0.24, 0.13, 0.015, 1.05, True, energia=11); m.novo(v)


def _romeiros(N, m, q=0):
    m.esconder(N["banco"])
    for k, (x, y, r) in enumerate(((0.62, 4.25, 150), (0.98, 3.35, 190), (0.60, 2.35, 172), (0.92, 1.35, 186))): C.g(m, "romeiros", x, y, rz=r, v=k, luz=0.16, alto=1.4)


def _levita(N, m, q=0): g = C.g(m, "jar_defunto", 0.75, 3.35, rz=0, z=1.02, luz=0.16, alto=0.2); g.location.z += 0.05 * math.sin(2.1 * q); g.rotation_euler = (rad(-4 + 3 * math.sin(2.1 * q + 1)), rad(5 * math.sin(2.1 * q)), 0)


def _atravessa(N, m, q=0): C.g(m, "vulto", -0.42 + 2.34 * q, 2.55, rz=90, luz=0.05, alto=1.6)


def _lencol(N, m, q=0): C.g(m, "lencol", (0.62, 0.86, 0.72)[int(q)], (0.45, 2.35, 4.25)[int(q)], v=int(q), luz=0.10, alto=1.4)


def _lad_parede(N, m, q=0): C.g(m, "bandido", 0.10, 3.10, rz=52, luz=0.22, alto=1.3)


def _arco(N, m, q=0): C.g(m, "cabeca_vaso", 0.76, 0.12, rz=180, ry=180, z=2.95 - 0.62 * suave(q), luz=0.40, e=2.7, alto=-0.4)


def _ajoelhada(N, m, q=0): m.esconder(N["banco"]); escurece(C.g(m, "davi_reza", 0.76, 1.75, luz=0.03, alto=2.0), 0.40)


def _menina(N, m, q=0): escurece(C.g(m, "fr_crianca", L - 0.005, 2.95, z=1.50, rz=180, ry=90, luz=0.03, alto=0), 0.42)


def _dois(N, m, q=0): m.esconder(N["banco"]); C.g(m, "ladrao_sentado", 0.05, 3.00, rz=90, v=0, luz=0.08, alto=0.6); C.g(m, "ladrao_sentado", L - 0.05, 2.55, rz=-90, v=1, luz=0.08, alto=0.6)


ANOM = {"cor_corre": _corre, "cor_aranha": _parede, "cor_lavadores": _lavadores, "cor_atras_dele": _atras, "cor_corpos": _corpos, "cor_vendados": _vendados, "cor_olhos_fundo": _olhos, "cor_olavo": _olavo, "cor_deitada": _deitada, "cor_maos_paredes": _maos,
        "cor_vela_anda": _vela, "cor_romeiros": _romeiros, "cor_levita": _levita, "cor_atravessa": _atravessa, "cor_lencol": _lencol, "cor_lad_parede": _lad_parede, "cor_espia_arco": _arco, "cor_ajoelhada": _ajoelhada, "cor_menina_parede": _menina, "cor_lad_dois": _dois}
NOITES, QUADROS = fichas("corredor", ANOM)
