"""O Lavador do ícone e da imagem da loja: de frente, máscara lisa, visto de cima por uma câmera.
    blender -b --factory-startup -P icone.py [-- lado=1024 am=48]   → build/icone/lavador.npz (luzes separadas; as cores entram em tools/arte/icone.py)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, render
from base import *
import gente2 as G2

A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; kv = dict(a.split("=", 1) for a in A if "=" in a); W = int(kv.get("lado", 1024)); AM = int(kv.get("am", 48)); SAI = os.path.join(RAIZ, "build", "icone"); os.makedirs(SAI, exist_ok=True)
cena_nova(); g = G2.lavador(1); ms = next(o for o in filhos(g) if o.name.startswith("mascara")); bpy.context.view_layer.update(); co = [ms.matrix_world @ v.co for v in ms.data.vertices]
cx = sum(p.x for p in co) / len(co); topo, pe = max(p.z for p in co), min(p.z for p in co); cz = (topo + pe) / 2; fr = min(p.y for p in co)


def na_mascara(x, z):
    """Ponto da frente da máscara na altura z (x a partir do meio)."""
    p = min(co, key=lambda q: (q.x - cx - x) ** 2 + (q.z - z) ** 2 + (0 if q.y < fr + 0.09 else 1)); return p


linha = liso("linha", (0.02, 0.018, 0.016), 0.8); zb = cz - 0.060; rnd = random.Random(12)                 # a boca costurada: um corte e nove pontos tortos
tubo([(cx + x, na_mascara(x, zb + 0.004 * math.sin(x * 60)).y - 0.0015, zb + 0.004 * math.sin(x * 60)) for x in [(-0.040 + 0.008 * k) for k in range(11)]], 0.0017, linha)
for k in range(9): x = -0.036 + 0.009 * k; a, h = rnd.uniform(-0.004, 0.004), rnd.uniform(0.010, 0.015); tubo([(cx + x - a, na_mascara(x - a, zb - h).y - 0.001, zb - h), (cx + x, na_mascara(x, zb).y - 0.0045, zb), (cx + x + a, na_mascara(x + a, zb + h).y - 0.001, zb + h)], 0.0014, linha)
plano(6, 6, 0, 1.6, 1.4, textura("fundo", "decrepit_wallpaper", 1.5, (0.5, 0.47, 0.42), rel=0.6, sujeira=0.7), 90) if kv.get("fundo") else None
foco(cx - 0.55, fr - 0.95, cz + 0.85, 22, (cx, fr, cz - 0.02), 46, "lamp", 0.06, (1, 1, 1)); foco(cx + 0.95, fr + 0.95, cz + 0.55, 46, (cx, fr + 0.1, cz), 60, "out", 0.10, (1, 1, 1)); foco(cx - 1.0, fr + 1.0, cz + 0.35, 20, (cx, fr + 0.1, cz), 60, "out", 0.10, (1, 1, 1)); mundo(0.05, (1, 1, 1))
sc = bpy.context.scene; cd = bpy.data.cameras.new("c"); c = bpy.data.objects.new("c", cd); sc.collection.objects.link(c); sc.camera = c; c.location = (cx + 0.05, fr - 1.28, cz + 0.36); c.rotation_euler = (Vector((cx, fr + 0.05, cz - 0.085)) - Vector(c.location)).to_track_quat("-Z", "Y").to_euler(); cd.lens = 66; cd.sensor_width = 36; cd.clip_start = 0.03
render.prepara(AM, W, W); d = render.renderiza(); np.savez_compressed(os.path.join(SAI, "lavador.npz"), **{k: d[k].astype(np.float16) for k in ("alb", "nrm", "z") + render.GRUPOS}); print("FOTO icone", flush=True); render.fim()
