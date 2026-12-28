"""Rodada 9 · Sala: o Lavador que ficou de boca aberta para a câmera. Peças comuns em r8.py; ficha em tools/dados/novas/sala.txt."""
from comodo_sala import *
from r8 import *
C = Cena(CAM)


def _boca(N, m, q=0): C.g(m, "lavador_boca", 3.72, 2.62, v=2, luz=0.09, alto=1.65)


ANOM = {"sala_lad_boca": _boca}
NOITES, QUADROS = fichas("sala", ANOM)
