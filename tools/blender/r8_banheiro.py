"""CAM 6 · Banheiro: as vinte aparições da rodada 8. Peças comuns em r8.py; fichas em tools/dados/novas/banheiro.txt."""
from comodo_banheiro import *
from r8 import *
C = Cena(CAM)
BX, BY = BAN


def _parede(N, m, q=0): C.g(m, "jar_desce", 0.03, 1.02, rz=90, rx=90, z=2.28, luz=0.20, alto=0)


def _lad_ban(N, m, q=0): C.g(m, "ladrao_pernas", BX + 0.10, BY - 0.02, 25, z=0.42, luz=0.18, alto=0.5)


def _lav_pia(N, m, q=0): C.g(m, "lavador_pia", 0.70, PIA_Y, rz=-90, luz=0.12, alto=1.3)


def _moca(N, m, q=0): C.g(m, "vis_moca", 1.75, 1.35, luz=0.26, alto=1.3)


def _lad_vaso(N, m, q=0): C.g(m, "ladrao_sofa", 0.40, VASO_Y, rz=70, z=0.0, luz=0.24, alto=0.9)


def _corpo(N, m, q=0): m.esconder(*(N[k]["g"] if isinstance(N[k], dict) else N[k] for k in ("cortina", "balanca"))); C.g(m, "corpo_lencol", 1.45, 1.05, rz=52, luz=0.06, alto=0.2)


def _ponte(N, m, q=0): x, y = [(2.25, 2.80), (2.05, 2.20), (1.85, 1.62)][int(q)]; m.esconder(*N["chinelos"]); C.g(m, "ponte", x, y, 12, luz=0.20, alto=0.5)


def _fila(N, m, q=0):
    m.esconder(*N["chinelos"])
    for k, (x, y) in enumerate(((1.55, 2.12), (1.86, 1.72), (2.10, 1.26), (2.28, 0.78))): C.g(m, "albertina_costas", x, y, rz=218 + 4 * k, luz=0.06, alto=1.2)


def _em_pe(N, m, q=0): C.g(m, "corpo_lencol", BX, BY, rz=olha_camera(CAM, BX, BY), rx=88, z=0.98, luz=0.10, alto=0.4)


def _bracos(N, m, q=0): g = C.g(m, "bracos_poco", BX + 0.10, BY - 0.02, z=-0.62 + 1.02 * suave(q), luz=0.10, alto=0.8); escurece(g, 0.42)


def _cabelo(N, m, q=0): cabeleira(m, 0.33, VASO_Y + 0.02, 2.10, 1.95 - 1.78 * suave(q), 0.15, 460, 0.0, rz=90, fundo=0.5)


def _agachada(N, m, q=0): C.g(m, "ela_tenda", BX + 0.12, BY - 0.02, z=0.20, luz=0.16, alto=0.7, e=0.95)


def _lavadores(N, m, q=0):
    m.esconder(N["cortina"]["g"] if isinstance(N["cortina"], dict) else N["cortina"], N["tapete"], *N["chinelos"]); C.g(m, "corpo_lencol", BX, BY, rz=90, z=0.40, luz=0.05, alto=0.2, e=0.82)
    for x, y, r, v in ((0.62, 2.22, 176, 1), (1.72, 2.42, 130, 0)): C.g(m, "por_guardado", x, y, rz=r, v=v, luz=0.10, alto=1.3)


def _por_fora(P_, n):
    """O que não cabe no vão da janela fica do lado de fora da parede."""
    P_ = P_.copy(); x, z = P_[:, 0] * 2.45, P_[:, 2] * 2.45 + 2.17; fora = (np.abs(x) > JAN[1] / 2 - 0.02) | (z < JAN[2] + 0.02) | (z > JAN[2] + JAN[3] - 0.02); P_[fora, 1] = np.maximum(P_[fora, 1], -0.05); return P_


def _janela(N, m, q=0): m.esconder(N["janela"]["ceu"]); g = vazio(nome="escuro_janela"); m.novo(g); caixa(1.9, 0.02, 2.2, JAN[0], P + 1.35, JAN[2] - 0.6, M("breu"), 0, pai=g); f = C.g(m, "espia", JAN[0], P + 0.31, rz=0, z=2.17, luz=0.55, alto=-0.1, e=2.45); cada(f, _por_fora)


def _molhada(N, m, q=0): x, y = [(2.10, 2.85), (1.98, 2.00), (1.80, 1.10)][int(q)]; m.esconder(*N["chinelos"]); m.novo(poca(x, y, 0.36, 0.28, 0.0045, 6, 10, agua())); C.g(m, "molhada", x, y, v=min(1, int(q)), luz=0.24, alto=1.4)


def _gira(N, m, q=0): g = C.g(m, "afogada", BX + 0.10, BY - 0.02, z=0.45, v=1, luz=0.16, alto=0.6); torce(g, 360 * q)


def _lad_teto(N, m, q=0): C.g(m, "ladrao_teto", 1.10, 1.95, 180, z=2.12, luz=0.16, alto=-0.3)


def _mao(N, m, q=0): m.novo(caixa(0.13, 0.13, 0.002, 1.80, 1.75, 0.0036, M("breu"), 0)); C.g(m, "mao", 1.80, 1.75, rz=90 * int(q) + 15, rx=-90 + 16, z=0.10, luz=0.10, alto=0.2, e=1.25)


def _noiva(N, m, q=0):
    m.esconder(*N["chinelos"], N["tapete"]); C.g(m, "noiva_fundo", BX + 0.05, BY, 180 + 12, z=0.20, luz=0.06, alto=1.3)
    velas_fila(m, [(BX + 1.12 * math.cos(rad(a)), BY + 0.62 * math.sin(rad(a))) for a in (-165, -140, -112, -84, -56, -32)], [(BX, BY - 0.8)], 0.13, 15)


def _cracha(N, m, q=0): C.g(m, "vis_cracha", 2.30, 2.86, 180, luz=0.30, alto=1.5)


ANOM = {"ban_parede_aranha": _parede, "ban_lad_banheira": _lad_ban, "ban_lavador_pia": _lav_pia, "ban_moca": _moca, "ban_lad_vaso": _lad_vaso, "ban_corpo_chao": _corpo, "ban_ponte": _ponte, "ban_fila": _fila, "ban_corpo_em_pe": _em_pe, "ban_bracos": _bracos,
        "ban_cabelo_caixa": _cabelo, "ban_agachada": _agachada, "ban_lavadores": _lavadores, "ban_janela_rosto": _janela, "ban_molhada": _molhada, "ban_gira": _gira, "ban_lad_teto": _lad_teto, "ban_mao_ralo": _mao, "ban_noiva": _noiva, "ban_cracha": _cracha}
NOITES, QUADROS = fichas("banheiro", ANOM)
