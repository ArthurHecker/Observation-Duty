"""As figuras leves para o jogo (tempo real): blender -b --factory-startup -P tools/blender/exporta_lavadores.py -- 0
Uma por vez: 0 a 5 = os Lavadores (5 instala as câmeras) · escada = a escada com o rolo de cabo · zefa0 zefa1 zefa2 = a Rezadeira (sal, arruda, terço) · espelho = o espelho coberto · arrastado = o homem que a casa puxa."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import gente2
quais = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["0"]
for v in quais[:1]:
    op = {}
    if v.isdigit(): nome, g = f"lavador{v}", gente2.lavador(int(v), tampa=True); op = dict(tris=6400, pesos={"luva_l": 0.95, "mascara": 0.40}, cores={"luva_l": 0.105, "mascara": 0.50}) if v == "5" else {}      # o que instala fica com as mãos e a máscara coladas na lente
    elif v.startswith("zefa"): nome, g, op = v, gente2.zefa(int(v[4:])), dict(gente2.CORES_ZEFA)
    elif v == "escada": nome, g, op = v, gente2.escada(), dict(capa_cor=0.36, tris=2600, cores={"escada": 0.36, "cabo_cam": 0.06, "ferragem": 0.30}, pesos={"cabo_cam": 0.16})
    elif v == "arrastado": nome, g, op = v, gente2.arrastado(), dict(gente2.CORES_ARRASTADO)
    else: nome, g, op = v, gente2.espelho(), dict(capa_cor=0.60, tris=1800)
    arq = os.path.join(RAIZ, "project", "assets", "figuras", nome + ".glb"); gente2.exporta_glb(g, arq, **op); print("GLB", v, os.path.getsize(arq) // 1024, "KB", flush=True)
