"""CAM 0 na derrota, bem de perto: o boné do vigia e o rosto dela no ouvido dele. Depois, o mesmo quadro, e ela olha para a câmera."""
from comodo_fim import *
from comodo_fim import _ela
CAM = dict(CAM, alvo=(CAD[0], 8.33), lente=185, inclina=10.9)                              # quadro de uns 70 cm de altura: os ombros dele embaixo e, em cima, o lugar onde o rosto dela aparece quando ela se vira
PESOS = dict(amb=1.0, lamp=1.5, out=0.55, ir=0.0)                                      # no jogo o infravermelho acende devagar quando ela se vira (tela_gameover.gd)


def monta():
    import comodo_fim
    velha = comodo_fim.CAM; comodo_fim.CAM = CAM
    try: N = comodo_fim.monta()
    finally: comodo_fim.CAM = velha
    N["ela"] = _ela(1); return N


def _vira(N, m, q=0): m.esconder(N["ela"]); m.novo(_ela(2))


ANOM = {"fim_vira": _vira}
NOITES = {"fim_vira": [1]}
