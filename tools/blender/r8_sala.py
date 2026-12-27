"""CAM 2 · Sala: as vinte aparições da rodada 8. Peças comuns em r8.py; as fichas (título, noites, quadros, laudo) em tools/dados/novas/sala.txt."""
from comodo_sala import *
from r8 import *
C = Cena(CAM)


def _afunda(N, m, q=0):
    p = poca(4.15, 2.45, 0.50, 0.40, 0.0045, 5, 20, agua()); m.novo(p); C.g(m, "molhada", 4.15, 2.45, z=-1.44 * suave(q), v=1, alto=1.3)


def _pescoco(N, m, q=0):
    m.esconder(N["croche"][1]); g = C.g(m, "rosa_foto", SX, SY - 0.06, rz=olha_camera(CAM, SX, SY) - 20, luz=0.10); escurece(g, 0.75)
    if q > 0: cresce_pescoco(g, 1.00 * suave(q), curva=0.95)


def _vira(N, m, q=0): g = C.g(m, "voce_porta", 4.10, 2.35, 180, v=1, luz=0.30, alto=1.5); torce(g, 180 * suave(q))


def _teto(N, m, q=0):
    for n, x, y, v in (("enlutada", 2.55, 2.15, 0), ("jar_joaquim", 3.45, 2.75, 0), ("albertina_costas", 3.35, 1.70, 0)): C.g(m, n, x, y, z=H, v=v, ry=180, rz=olha_camera(CAM, x, y), luz=0)
    l = area(4.6, 0.8, 1.2, 9, (-0.7, 1, 0.25), 0.8, "out", (0.8, 0.86, 1.0)); m.novo(l)


def _lad_relogio(N, m, q=0): C.g(m, "ladrao_sentado", 4.22, 3.78, rz=6, v=1, luz=0.22, alto=0.7); lanterna(m, 3.86, 3.02, 0.03, 40, None, 12, 50)


def _lad_canto(N, m, q=0):
    g = C.g(m, "bandido", 4.62, 3.30, rz=152, luz=0.30, alto=1.3); tomba(g, 0, 16 * q)


def _meninas_tv(N, m, q=0): liga_tv(m, N["tv"], "tv_%d.png" % (int(q) % 3), (15, 21, 12)[int(q) % 3], 0.75); C.g(m, "meninas", 3.45, 1.20, rz=229, luz=0.10, e=0.98)


def _relogio_dentro(N, m, q=0): m.mover(N["rel"]["pendulo"], (0, 0.05, 0)); C.g(m, "por_emparedado", 4.2, P - 0.36, rz=0, z=1.02, luz=0.30, e=0.62, alto=0)


def _cabelo(N, m, q=0): cabeleira(m, 3.55, 1.45, H, 0.38, 0.24, 520, 0.30 * q, rz=38)


def _corpo_mesa(N, m, q=0): m.esconder(N["toalha"], N["vaso"], N["album"]); C.g(m, "corpo_lencol", MX + 0.02, MY, rz=90, z=N["tz"], luz=0.16, alto=0.2)


def _quatro(N, m, q=0): x, y, r = anda([(1.0, 0.55), (2.4, 0.42), (3.80, 1.45)], suave(q)); C.g(m, "fr_homem", x, y, rz=r, v=2 if q >= 1 else int(round(q * 7)) % 2, luz=0.26, alto=0.6)


def _lav_caido(N, m, q=0): C.g(m, "por_guardado", 3.05, 0.70, rz=-50, rx=-90, z=0.13, v=1, luz=0.14, alto=0.1)


def _chuva(N, m, q=0): p = poca(3.60, 1.35, 0.55, 0.42, 0.0045, 11, 15, agua()); m.novo(p); C.g(m, "jar_chuva", 3.60, 1.35, luz=0.26, alto=1.0)


def _janela(N, m, q=0):
    C.g(m, "espia", 2.62, P + 0.06, rz=0, z=1.78, luz=1.5, alto=0, e=1.15); C.g(m, "sem_rosto", 3.02, P + 0.20, rz=16, z=0.40, luz=1.3, alto=1.6); C.g(m, "grita", 2.24, P + 0.20, rz=18, z=0.34, luz=1.2, alto=1.6)


def _pilha(N, m, q=0):
    for x, y, z, r in ((3.27, 1.12, 0, 40), (3.62, 1.46, 0, 42), (3.22, 1.52, 0.27, 131), (3.68, 1.08, 0.27, 128), (3.44, 1.30, 0.54, 38)): C.g(m, "corpo_lencol", x, y, rz=r, z=z, luz=0)
    l = area(4.6, 0.6, 2.2, 2.6, (-0.8, 0.6, -0.9), 0.8, "out", (0.8, 0.86, 1.0)); m.novo(l)


def _maos_sofa(N, m, q=0):
    for k, (d, a) in enumerate(((-0.72, -10), (-0.40, 6), (-0.05, -4), (0.30, 9), (0.66, -7))): t = trecho(q, k * 0.08, 0.6 + k * 0.08); C.g(m, "mao", SX + d, SY + 0.10 - 0.86 * t, rz=a, z=0.0, luz=0.05, alto=0.1, e=1.75)


def _gira(N, m, q=0): p = N["polt1"].location; C.g(m, "albertina_costas", p.x + 0.04, p.y - 0.02, rz=360 * q, z=0.44, luz=0.10, alto=1.3)


def _vulto(N, m, q=0): x, y, r = anda([(0.75, 0.95), (2.3, 0.75), (4.25, 2.6)], q); C.g(m, "vulto", x, y, rz=r, luz=0.05, alto=1.6)


def _lav_sofa(N, m, q=0):
    m.esconder(*N["croche"])
    for k, d in enumerate((-0.62, 0.0, 0.62)): C.g(m, "lavador_banco", SX + d, SY - 0.05, rz=(8, 0, -6)[k], z=0.0, luz=0.035, alto=0.9)


def _arrasta(N, m, q=0): x, y, r = anda([(3.85, 1.9), (2.6, 0.75), (0.9, 0.62)], suave(q)); C.g(m, "ladrao_morto", x, y, rz=r + 180, v=0, luz=0.20, alto=0.2)


ANOM = {"sala_afunda": _afunda, "sala_pescoco": _pescoco, "sala_vira": _vira, "sala_teto_tres": _teto, "sala_lad_relogio": _lad_relogio, "sala_lad_canto": _lad_canto, "sala_meninas_tv": _meninas_tv, "sala_relogio_dentro": _relogio_dentro, "sala_cabelo_teto": _cabelo,
        "sala_corpo_mesa": _corpo_mesa, "sala_de_quatro": _quatro, "sala_lav_caido": _lav_caido, "sala_chuva": _chuva, "sala_janela_gente": _janela, "sala_pilha": _pilha, "sala_maos_sofa": _maos_sofa, "sala_gira": _gira, "sala_vulto": _vulto, "sala_lav_sofa": _lav_sofa, "sala_arrasta": _arrasta}
NOITES, QUADROS = fichas("sala", ANOM)
