"""Rodada 9 · Cozinha: o Lavador que ficou de boca aberta para a câmera. Peças comuns em r8.py; ficha em tools/dados/novas/cozinha.txt."""
from comodo_cozinha import *
from r8 import *
C = Cena(CAM)


def _boca(N, m, q=0): k = int(round(q * 2)); C.g(m, "lavador_boca", 3.98, 0.64, z=0.56, v=k, luz=0.05, alto=1.65)      # rente à lente: os pés ficam fora da imagem


ANOM = {"coz_lad_boca": _boca}
NOITES, QUADROS = fichas("cozinha", ANOM)
