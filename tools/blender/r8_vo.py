"""CAM 8 · Quarto da Vó: as vinte aparições da rodada 8. Cama com a cabeceira do lado da câmera (y pequeno). Peças comuns em r8.py; fichas em tools/dados/novas/vo.txt."""
from comodo_vo import *
from r8 import *
C = Cena(CAM)
CX, CY = 2.25, 3.62


def _cad(N, m, x=CX, y=CY, rz=0.0, z=0.0):
    c = N["cadeira"]; m.mover(c["base"], (x, y, z), abs_=True); c["base"].rotation_euler[2] = rad(rz)
    if c["xale"]: m.esconder(c["xale"])
    return c["base"]


def _teto(N, m, q=0):                                                                     # a figura já vem deitada: as costas na parede, a cabeça para o lado da porta. A luz bate no meio do corpo, não nos pés
    f = C.g(m, "vo_comprida", L - 0.03, 4.42, **deita_parede((0, 1, 0), (-1, 0, 0)), z=1.34, luz=0); clareia(m, f, CAM, 0.34, 1.0, alvo=(4.40, 3.25, 1.34)); return f


def _bracos(N, m, q=0): m.mover(N["alcapao"], giro=(-104, 0, 0)); C.g(m, "bracos_poco", 2.75, 2.80, z=-1.05 + 1.22 * suave(q), luz=0.18, alto=0.8, e=1.05)


def _vira(N, m, q=0): _cad(N, m, 2.45, 3.45, 118 + olha_camera(CAM, 2.45, 3.45)); g = C.g(m, "ela_sentada", 2.45, 3.45, 118, z=0.022, luz=0.22, alto=1.1); torce(g, -118 * suave(q))


def _escala(N, m, q=0): x, y, z = [(3.25, 2.75, 0.0), (2.10, 2.20, 0.0), (0.92, 1.50, 0.64)][int(q)]; C.g(m, "jar_desce", x, y, z=z, luz=0.16, alto=0.3)


def _lad_cama(N, m, q=0):
    m.esconder(N["cobertor"]); g = C.g(m, "jar_defunto", 0.86, 1.38, rz=180, z=0.645, luz=0.12, alto=0.2); veste_tudo(g, liso("mascara_lad", (0.012, 0.012, 0.013), 0.9), ("couro", "cabelo"))
    for k, (x, y) in enumerate(((2.02, 1.72), (2.34, 1.28))): m.novo(vela(x, y, 0.16, 0.02, 0.0, True, energia=9, semente=k))


def _vigias(N, m, q=0):
    _cad(N, m, 2.60, 3.10, olha_camera(CAM, 2.6, 3.1))
    for k in range(5): a = 200 + 72 * k; x, y = 2.60 + 0.86 * math.sin(rad(a)), 3.05 - 0.80 * math.cos(rad(a)); C.g(m, "doze_costas", x, y, rz=a, luz=0.12, alto=1.3)


def _levita(N, m, q=0): s = math.sin(2.1 * q); g = C.g(m, "lavada", 2.75, 2.65, rz=148, z=1.02 + 0.05 * s, luz=0.16, alto=0.2); g.rotation_euler = (rad(2.5 * s), rad(3 * math.sin(2.1 * q + 1)), g.rotation_euler[2])


def _pes(N, m, q=0):
    for x, r in ((1.62, 6), (2.02, -5), (2.42, 4)): C.g(m, "pes", x, P - 0.48, rz=r, luz=0.26, alto=0.1, e=1.18)


def _cad_teto(N, m, q=0):
    c = N["cadeira"]; b = _cad(N, m, 2.75, 3.05, 0); piv = b.children[0] if b.children else b; m.mover(b, (2.75, 3.05, H - 0.02), abs_=True); b.rotation_euler = (0, rad(180), rad(olha_camera(CAM, 2.75, 3.05)))
    g = figura("ela_sentada", 0, 0.02, 0.022, 0, 0, b); m.novo(g); a = rad(9 * q); m.mover(piv, giro=(math.degrees(a), 0, 0)); g.rotation_euler[0] = a; clareia(m, g, CAM, 0.18, 1.0, alvo=(2.75, 3.05, 1.9))


def _roda_lav(N, m, q=0):
    for k, (x, y) in enumerate(((2.25, 1.85), (3.55, 2.05), (3.35, 3.35))): C.g(m, "lavador_chao", x, y, rz=math.degrees(math.atan2(2.80 - x, y - 2.62)), luz=0.10, alto=0.6)


def _reza(N, m, q=0): _cad(N, m, 2.30, 3.85, 6); C.g(m, "ladrao_revira", 2.55, 2.72, rz=195, v=0, luz=0.24, alto=0.7)


def _cabelo(N, m, q=0): _cad(N, m, 2.40, 3.55, olha_camera(CAM, 2.40, 3.55)); cabeleira(m, 2.40, 3.50, 1.26, 0.10, 0.17, 620, 0.12 * q, rz=olha_camera(CAM, 2.4, 3.5), mat=liso("branco_r8", (0.52, 0.51, 0.48), 0.5, brilho=0.4), fundo=0.55)


def _medico(N, m, q=0): m.esconder(N["criado"]); C.g(m, "atras_porta", 1.98, 1.42, rz=-70, luz=0.26, alto=1.5); m.novo(mala(2.42, 1.00, 40, 0.30))


def _cresce(N, m, q=0): g = C.g(m, "ela_pe", 2.95, 2.05, luz=0.20, alto=1.6); estica(g, 1.0, 1 + 0.62 * suave(q), 0.0)


def _ponte(N, m, q=0): m.esconder(N["cadeira"]["base"]); g = C.g(m, "ponte", 2.55, 3.05, 40, luz=0.22, alto=0.6); g.rotation_euler[0] = rad(7 * q)


def _voce(N, m, q=0): m.esconder(N["cobertor"]); C.g(m, "voce_porta", 0.86, 0.50, rz=0, rx=-90, z=0.80, v=0, luz=0.14, alto=0.2)


def _corpos(N, m, q=0):
    for k in range(4): C.g(m, "corpo_lencol", 2.05 + 0.52 * k, 2.65 - 0.10 * k, rz=(4, -3, 2, -5)[k] + 180, luz=0.06, alto=0.2)


def _varre(N, m, q=0): C.g(m, "fr_varre", 2.95, 1.75, 30, v=int(q), luz=0.18, alto=1.1)


def _cheira(N, m, q=0): m.esconder(N["criado"]); C.g(m, "ela_dobrada", 2.02, 1.15, rz=-82, luz=0.24, alto=1.4)


def _colchao(N, m, q=0): m.esconder(N["cobertor"]); C.g(m, "sai_espelho", 0.90, 1.45, z=0.635, v=int(q), luz=0.14, alto=0.4)


ANOM = {"vo_teto_deitada": _teto, "vo_bracos_alcapao": _bracos, "vo_vira_cadeira": _vira, "vo_escala_cama": _escala, "vo_defunto_cama": _lad_cama, "vo_vigias_volta": _vigias, "vo_levita": _levita, "vo_pes_cortina": _pes, "vo_cadeira_teto": _cad_teto, "vo_roda_lavadores": _roda_lav,
        "vo_ladrao_reza": _reza, "vo_cabelo_cadeira": _cabelo, "vo_medico": _medico, "vo_cresce": _cresce, "vo_ponte": _ponte, "vo_voce_cama": _voce, "vo_corpos": _corpos, "vo_varre": _varre, "vo_cheira": _cheira, "vo_sai_colchao": _colchao}
NOITES, QUADROS = fichas("vo", ANOM)
