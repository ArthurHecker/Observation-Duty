"""O reflexo na tela apagada da guarita, na derrota: o vigia e, depois, ela no ouvido dele. O olho fica atrás do vidro, à mesma distância que o vigia está na frente (o vidro é um espelho).
    blender -b --factory-startup -P reflexo.py -- [larg=1280] [am=32]   → build/guarita/reflexo.npz (duas cenas × quatro luzes); depois tools/arte/reflexo.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, render
from comodo_fim import *
from comodo_fim import _ela
A = sys.argv[sys.argv.index("--") + 1:]; kv = dict(a.split("=", 1) for a in A if "=" in a); L = int(kv.get("larg", 1280)); am = int(kv.get("am", 32)); cena_nova(); N = tudo({}, GR, 0.6, 31.0); sem_vidro(N); esconde(N["cam0"], N["monitor"], N["l_tela"])
xv = GX0 + 0.43 + 0.022; olho = Vector((CAD[0] - 0.335, CAD[1], GZ + 0.02 + 1.196)); cd = bpy.data.cameras.new("esp"); c = bpy.data.objects.new("esp", cd); sc = bpy.context.scene; sc.collection.objects.link(c); sc.camera = c
c.location = (2 * xv - olho.x, olho.y, olho.z + 0.01); c.rotation_euler = Vector((1, 0, -0.06)).to_track_quat("-Z", "Y").to_euler(); cd.sensor_width = 36; cd.lens = 18 / (0.285 / (olho.x - xv)); cd.clip_start = (xv - c.location.x) / 1.0 + 0.02; cd.clip_end = 100
l = area(xv + 0.02, CAD[1], GZ + 1.02, 5.0, (1, 0, 0.12), 0.55, "ir", (1, 1, 1)); l.visible_camera = False; l.visible_glossy = True                     # o resto de luz do tubo que acabou de apagar
render.BORDA = False; S = {}
for i in range(2):
    if i: _ela(3)
    render.prepara(am, L, L * 9 // 16); d = render.renderiza(); [S.__setitem__(f"{'ela' if i else 'voce'}_{g}", d[g].astype(np.float32)) for g in GRUPOS]; print("REFLEXO", i, {g: round(float(d[g].mean()), 4) for g in GRUPOS}, flush=True)
np.savez_compressed(os.path.join(RAIZ, "build", "guarita", "reflexo.npz"), **S); render.fim()
