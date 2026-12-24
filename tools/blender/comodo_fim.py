"""CAM 0 na derrota: a mesma câmera da rua, que chegou mais perto sozinha. A porta da guarita está aberta e ela está lá dentro.
Quadros parados, trocados um a um pela falha da fita (tela_gameover.gd). Não é cômodo do jogo: nada daqui se reporta."""
from comodo_guarita import *
from comodo_guarita import _porta
CAM = dict(pos=(CAM0[0] - 0.05, CAM0[1], CAM0[2]), alvo=(GX1, 8.30), lente=104, inclina=13.4, ir=230)
LUGAR = (CAD[0] + 0.50, CAD[1] + 0.28, 292)                                            # onde ela para: meio metro atrás da cadeira e um palmo para a direita dele, virada para ele


def monta():
    N = tudo({}, GR, 0.6, 31.0); sem_vidro(N); esconde(N["cam0"]); camera(**CAM); N["porta_gua"].rotation_euler.z += rad(-102); return N


def _ela(v): return figura("ela_fim", LUGAR[0], LUGAR[1], GZ + 0.02, LUGAR[2], v)


def _entra(N, m, q=0): m.novo(figura("ela_fim", GX1 - 0.34, 7.66, GZ + 0.02, 250, 4))                 # já dentro, ao lado da porta, no meio do passo
def _atras(N, m, q=0): m.novo(_ela(0))
def _maos(N, m, q=0): m.novo(_ela(1))


ESTADOS = {}
ANOM = {"fim_entra": _entra, "fim_atras": _atras, "fim_maos": _maos}
NOITES = {k: [1] for k in ANOM}
