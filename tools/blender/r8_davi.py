"""CAM 7 · Quarto do Davi: as vinte aparições da rodada 8 (noites 2 e 3). Peças comuns em r8.py; fichas em tools/dados/novas/davi.txt."""
from comodo_davi import *
from r8 import *
C = Cena(CAM)


def _teto(N, m, q=0): C.g(m, "jar_desce", 2.02, P - 0.03, rz=0, rx=90, z=2.42, luz=0.12, alto=0)


def _comprida(N, m, q=0): C.g(m, "comprida", 0.78, 2.45, rz=-60, luz=0.10, alto=1.8, e=0.90)


def _em_cima(N, m, q=0): m.esconder(N["cx"]["g"] if isinstance(N["cx"], dict) else N["cx"]); C.g(m, "debaixo", 2.62, P - 0.42, z=1.975, luz=0.20, alto=0.3)


def _lad_baixo(N, m, q=0): C.g(m, "ladrao_morto", 1.46, 1.92, rz=96, v=0, luz=0.20, alto=0.2); lanterna(m, 2.05, 1.55, 0.02, 200, None, 9, 50)


def _espia(N, m, q=0): C.g(m, "ela_olha", -0.42, 0.98, rz=82, luz=0.95, alto=1.6)


def _noel(N, m, q=0): m.esconder(N["coelho"]); C.g(m, "papai_noel", 1.16, 2.12, rz=62, z=0.02, luz=0.14, alto=0.9)


def _aula(N, m, q=0):
    m.esconder(N["banquinho"])
    for v, x, y in ((0, 1.30, 1.55), (2, 2.36, 1.62), (3, 1.92, 2.30)): C.g(m, "encapuzado", x, y, v=v, rz=math.degrees(math.atan2(1.68 - x, y - 2.84)), luz=0.05, alto=1.3)


def _janela(N, m, q=0): g = C.g(m, "espia", -0.20, 1.85, rz=86, ry=180, z=1.38, luz=0.55, alto=0.0); g.scale = (1.12, 0.45, 1.12); m.novo(caixa(0.01, 1.9, 2.3, -0.62, 1.70, 0.55, M("breu"), 0))      # o velho de cara no vidro, de ponta-cabeça. O escuro tapa a paisagem atrás dele: contra o claro, a pele sumia


def _coelho(N, m, q=0): m.esconder(N["coelho"], *N["cubos"]); m.novo(coelho(1.86, 1.55, 0.012, olha_camera(CAM, 1.86, 1.55), None, 2.7, "reto"))


def _corpo(N, m, q=0): C.g(m, "corpo_lencol", CX, CY + 0.02, rz=0, z=CZ + 0.10, luz=0.08, alto=0.2, e=0.95); m.mover(N["coelho"], (CX + 0.10, CY - 0.05, CZ + 0.40), abs_=True)


def _bracos(N, m, q=0): m.esconder(*N["cubos"]); C.g(m, "bracos_poco", 1.80, 1.42, z=-1.05 + 1.10 * suave(q), luz=0.14, alto=0.7)


def _travesseiro(N, m, q=0): m.esconder(N["coelho"]); C.g(m, "sala_rosto", CX, CY + CL / 2 - 0.22, rz=160, rx=-42, z=CZ + 0.24, v=min(5, round(q * 5)), luz=0.20, alto=0, e=1.9)


def _folia(N, m, q=0):
    m.esconder(N["banquinho"])
    for v, x, y in ((0, 1.72, 2.28), (1, 1.55, 1.42), (2, 0.72, 0.86)): C.g(m, "folia", x, y, v=v, rz=math.degrees(math.atan2(CX - x, y - CY)) * 0.6 + olha_camera(CAM, x, y) * 0.4, luz=0.14, alto=0.8)


def _braco_jan(N, m, q=0): C.g(m, "braco_janela", -0.55 + 0.62 * suave(q), 1.76, rz=62, z=1.72, luz=0.05, alto=-0.4, e=1.2)


def _olavo(N, m, q=0): m.mover(N["banquinho"], (2.20, 2.12, 0), abs_=True); C.g(m, "olavo_foto", 2.20, 2.12, z=-0.13, luz=0.24, alto=0.9)


def _pernas(N, m, q=0): C.g(m, "ladrao_pernas", 1.55, 0.66, 20, z=-0.02, v=0, luz=0.18, alto=0.5)


def _roda(N, m, q=0):
    m.esconder(*N["cubos"])
    for k in range(3): a = 90 * k + 90 * q; x, y = 1.80 + 0.62 * math.sin(rad(a)), 1.45 - 0.62 * math.cos(rad(a)); C.g(m, "fr_crianca", x, y, v=int(round(q * 7)) % 4, rz=a, luz=0.08, alto=0.8, e=0.95)


def _celia(N, m, q=0): C.g(m, "vis_celia", 0.78, 0.62, v=0, luz=0.26, alto=1.4)


def _lavadorzinho(N, m, q=0): C.g(m, "por_guardado", 1.62, 1.72, v=2, luz=0.30, alto=0.9, e=0.70)


def _olhos(N, m, q=0): olhos(m, [(1.15, 1.64, 0.13), (1.19, 1.95, 0.20), (1.18, 2.24, 0.12), (1.21, 2.52, 0.19), (0.96, 1.50, 0.17), (0.68, 1.47, 0.12)], 0.017, 0.066, 9.0, 53, pisca={0: (1,), 1: (0, 4), 2: (), 3: (2, 3)}[int(q)])


ANOM = {"davi_teto_quatro": _teto, "davi_comprida": _comprida, "davi_em_cima": _em_cima, "davi_lad_embaixo": _lad_baixo, "davi_espia_porta": _espia, "davi_noel": _noel, "davi_aula": _aula, "davi_invertida": _janela, "davi_coelho_grande": _coelho, "davi_corpo_cama": _corpo,
        "davi_bracos_tapete": _bracos, "davi_travesseiro": _travesseiro, "davi_folia": _folia, "davi_braco_janela": _braco_jan, "davi_olavo_banco": _olavo, "davi_pernas": _pernas, "davi_roda": _roda, "davi_celia": _celia, "davi_lavadorzinho": _lavadorzinho, "davi_olhos_cama": _olhos}
NOITES, QUADROS = fichas("davi", ANOM)
