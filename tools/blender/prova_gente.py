"""Olha uma figura sozinha, em fundo neutro: blender -b --factory-startup -P prova_gente.py -- <funcao> <saida.png> [alt_px] [amostras] [giro=0,90] [arg=valor]"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy, math
import base, render
from base import *
import gente
A = sys.argv[sys.argv.index("--") + 1:]
kv = dict(a.split("=", 1) for a in A if "=" in a); A = [a for a in A if "=" not in a]
base.cena_nova(); t0 = time.time()
arg = {k: (float(v) if v.replace(".", "").replace("-", "").isdigit() else v) for k, v in kv.items() if k not in ("giro", "dist", "zalvo", "zcam", "lente", "luz")}
r = getattr(gente, A[0])(**{k: (int(v) if isinstance(v, float) and v == int(v) else v) for k, v in arg.items()}); g = r[0] if isinstance(r, tuple) else r
print("MONTA %.1fs" % (time.time() - t0))
plano(14, 14, 0, 0, 0, liso("chao", (0.22, 0.22, 0.22)), 0); plano(14, 8, 0, 3.0, 4, liso("fundo", (0.3, 0.3, 0.3)), 90)
ponto(-1.6, -2.4, 2.6, 160, "lamp", 0.12, (1, 1, 1)); mundo(0.25, (1, 1, 1))
alt = int(A[2]) if len(A) > 2 else 420; am = int(A[3]) if len(A) > 3 else 16; ims = []
sc = bpy.context.scene; cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
za = float(kv.get("zalvo", 1.05)); zc = float(kv.get("zcam", 1.5)); D = float(kv.get("dist", 4.2)); cd.lens = float(kv.get("lente", 55)); cd.sensor_width = 36; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36
for ang in [float(x) for x in kv.get("giro", "0,60,180").split(",")]:
    a = rad(ang); cam.location = (math.sin(a) * D, -math.cos(a) * D, zc); d = Vector((0, 0, za)) - cam.location; cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    render.prepara(am, int(alt * 0.62), alt); t0 = time.time(); q = render.renderiza(); print("RENDER %.1fs" % (time.time() - t0)); ims.append(render.revela(q, exposicao=float(kv.get("luz", 1.0))))
f = np.concatenate(ims, 1); f = np.where(f <= 0.0031308, f * 12.92, 1.055 * f ** (1 / 2.4) - 0.055); render.salva_png(f, A[1]); render.fim()
