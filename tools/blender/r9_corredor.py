"""Rodada 9 · Corredor: o Lavador que ficou de boca aberta para a câmera. Peças comuns em r8.py; ficha em tools/dados/novas/corredor.txt."""
from comodo_corredor import *
from r8 import *
C = Cena(CAM)


def _boca(N, m, q=0): k = int(q); C.g(m, "lavador_boca", 0.75, (0.75, 3.55, 6.16)[k], z=(0.0, 0.0, 0.60)[k], v=k, luz=(0.05, 0.045, 0.05)[k], alto=1.65)      # a última é rente à lente: os pés ficam fora da imagem


ANOM = {"cor_lad_boca": _boca}
NOITES, QUADROS = fichas("corredor", ANOM)
