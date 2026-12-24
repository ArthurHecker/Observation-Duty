"""CAM 0 · Guarita. Presa no poste da rua, a 2,9 m, olhando para a janela grande: você de costas, com a luz das telas na frente.
O bilhete do Doze (E4) está colado nas costas da cadeira."""
from exterior import *
from comum import linha_sal_lisa as linha_sal                                            # a linha de sal que já está na placa

CAM = dict(pos=(CAM0[0] - 0.05, CAM0[1], CAM0[2]), alvo=(GX1, 8.50), lente=61, inclina=13.9, ir=230)
PIVO = 0.29
PESOS = dict(amb=1.0, lamp=1.9, out=0.30, ir=0.0)                                   # a guarita acesa no meio da rua escura
LOCAL = dict(amb=0.7, k=0.12, suave=1.3)
GR = dict(poste="out", janela="out", guarita="lamp", van="out")
CAD = (GX0 + 1.17, 8.36, GZ + 0.02, 270)


def monta(): N = tudo({}, GR, 0.6, 31.0); sem_vidro(N); esconde(N["cam0"]); camera(**CAM); return N


def estado2(N): N["arr0"] = arruda(GX1 + 0.05, 7.65, GZ + 2.16, 90, esc=1.1); N["sal0"] = linha_sal(GX1 + 0.12, 7.32, GX1 + 0.12, 7.98, 0.06, semente=8); N["sal0"].location.z = 0.12


def estado3(N): esconde(N["arr0"], N["sal0"]); arruda(GX1 + 0.05, 7.65, GZ + 2.16, 90, True, esc=1.1); s = linha_sal(GX1 + 0.12, 7.32, GX1 + 0.12, 7.98, 0.06, 0.95, 8); s.location.z = 0.12


def _outro(N, m, q=0): m.esconder(N["vigia"]); m.novo(figura("vigia", *CAD, 2 + int(q)))


def _vazia(N, m, q=0): m.esconder(N["vigia"])


def _inclina(N, m, q=0): m.esconder(N["vigia"]); m.novo(figura("vigia", *CAD, 1))


def _porta(N, m, q=0):
    """A porta da guarita escancarada para a rua: alguém entrou."""
    m.mover(N["porta_gua"], giro=(0, 0, -102))


def _telas(N, m, q=0):
    """As nove telas mostram a mesma coisa: ela, olhando para você."""
    mt = luz_img("telas_rosto", "tv_rosto_0.png", 1.5, (0.90, 0.95, 1.0)); [m.material(o, mt) for o in [N["tela"], *N["minis"]]]


def _fim_vidro(N, m, q=0): m.novo(figura("ela_rua", GX1 + 0.33, 8.72, 0.12, 270, 3))                    # a derrota: do lado de fora, as mãos no vidro


def _fim_porta(N, m, q=0): _porta(N, m); m.novo(figura("ela_fim", GX1 + 0.18, 7.62, 0.12, 262, 4))      # a porta aberta, e ela entrando


# Ela na sua janela, vista pelas costas: os mesmos lugares da vista de dentro (guarita_cor.py). No último, a cabeça virou para trás: é esta câmera que ela olha.
ELA_RUA = {3: (2, -2.05, 8.44), 4: (0, -4.20, 8.41), 5: (3, -5.12, 8.40), 6: (5, -5.12, 8.40)}


def _na_rua(k): v, x, y = ELA_RUA[k]; return lambda N, m, q=0: m.novo(figura("ela_rua", x, y, 0.12, math.degrees(math.atan2(-6.98 - x, y - 8.36)), v))


ESTADOS = {2: estado2, 3: estado3}
ANOM = {"guarita_outro": _outro, "guarita_vazia": _vazia, "guarita_inclina": _inclina, "guarita_porta": _porta, "guarita_telas": _telas, "fim_vidro": _fim_vidro, "fim_porta": _fim_porta, **{f"gua_ela_{k}": _na_rua(k) for k in ELA_RUA}}
QUADROS = {"guarita_outro": [0, 1]}
NOITES = {"guarita_outro": [1, 2, 3], "guarita_vazia": [1, 2, 3], "guarita_inclina": [1, 2, 3], "guarita_porta": [1, 2, 3], "guarita_telas": [1, 2, 3], "fim_vidro": [1, 2, 3], "fim_porta": [1, 2, 3], **{f"gua_ela_{k}": [1, 2, 3] for k in ELA_RUA}}
