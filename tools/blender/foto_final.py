"""A cadeira vazia da foto do final verdadeiro, no ângulo e na luz da foto de 1979, com fundo transparente e a sombra no chão.
    blender -b --factory-startup -P foto_final.py [-- escala=2 am=48 rz=36 px=290 z=2.4]   → build/fotos/cadeira.png (a montagem fica em tools/arte/foto_final.py)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
import comodo_vo as V

A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; kv = dict(a.split("=", 1) for a in A if "=" in a); E = int(kv.get("escala", 2)); SAI = os.path.join(RAIZ, "build", "fotos"); os.makedirs(SAI, exist_ok=True)
F, HC, YH, Z = float(kv.get("f", 516)), float(kv.get("alt", 1.0)), float(kv.get("yh", 165)), float(kv.get("z", 2.4))      # foco em pixels, altura da câmera, linha do horizonte e distância, medidos na foto (640 × 448)
cena_nova(); V.cadeira_balanco((float(kv.get("px", 290)) - 320) / F * Z, Z, float(kv.get("rz", 36)), xale=False)
ch = plano(8, 8, 0, 3, 0, liso("chao", (0.05, 0.04, 0.03), 0.9)); ch.is_shadow_catcher = True
sc = bpy.context.scene; cd = bpy.data.cameras.new("c"); c = bpy.data.objects.new("c", cd); sc.collection.objects.link(c); sc.camera = c; c.location = (0, 0, HC); c.rotation_euler = (rad(90), 0, 0); cd.sensor_width = 36; cd.lens = F / 640 * 36; cd.shift_y = -(224 - YH) / 640
foco(-1.7, Z + 0.55, 1.55, 60, (0.1, Z, 0.6), 120, "lamp", 0.12, (1.0, 0.72, 0.42)); foco(1.5, 0.3, 1.9, 34, (0, Z, 0.6), 80, "out", 0.35, (1.0, 0.86, 0.68)); mundo(0.10, (1.0, 0.9, 0.78))
r = sc.render; r.engine = "CYCLES"; k = sc.cycles; k.device = "CPU"; r.threads_mode = "FIXED"; r.threads = 2; k.samples = int(kv.get("am", 48)); k.use_denoising = False; k.max_bounces = 4; r.film_transparent = True; r.resolution_x, r.resolution_y, r.resolution_percentage = 640 * E, 448 * E, 100
sc.view_settings.view_transform = "Standard"; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.filepath = os.path.join(SAI, "cadeira.png"); bpy.ops.render.render(write_still=True); print("FOTO cadeira", flush=True)
