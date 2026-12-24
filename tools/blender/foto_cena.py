"""As duas pessoas a mais da foto de 1979: Rosa e Olavo sentados de verdade, um de cada lado dela, com a perspectiva e a luz da foto. Sai com transparência (e a sombra deles no chão); quem monta é tools/arte/foto_dois.py.
    blender -b --factory-startup -P foto_cena.py -- [esc=1.0] [am=64] [saida=arquivo.png]
A câmera foi tirada da foto: horizonte em y = 287 de 988, distância focal de 1606 pontos para 1372 de largura, a 1,12 m do chão."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from elenco import figura
import base

A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; kv = dict(a.split("=", 1) for a in A if "=" in a); ESC, AM = float(kv.get("esc", 1)), int(kv.get("am", 64)); SAI = kv.get("saida", os.path.join(RAIZ, "build", "foto", "dois_cena.png")); os.makedirs(os.path.dirname(SAI), exist_ok=True)
W, H, F, CX, CY, HOR, ALTO = 1372, 988, 1606.0, 686, 494, 287, 1.12
cena_nova()


def na_foto(px, d): return (px - CX) / F * d                                           # x do cômodo para quem aparece na coluna px da foto, a d metros


def cadeira(x, y, rz): g = vazio(x, y, 0, rz, "cad"); modelo("painted_wooden_chair_02", 0, 0, 0, 0, alt=0.98, pai=g, tom=0.42); return g


xr, yr, xo, yo = na_foto(float(kv.get("rosa", 992)), 3.62), 3.62, na_foto(float(kv.get("olavo", 392)), 3.80), 3.80
gr, go = -10.5 - 44, 9.5 + 34; cadeira(xr, yr, gr); figura("rosa_foto", xr, yr, 0, gr); cadeira(xo, yo, go); figura("olavo_foto", xo, yo, 0, go)                      # o corpo de três quartos, virado para ela; o rosto, para a câmera
ch = plano(9, 9, 0, 4, 0, liso("chao", (0.4, 0.4, 0.4)), 0); ch.is_shadow_catcher = True
area(-1.0, 0.4, 2.3, 125, (0.75, 3.2, -1.35), 0.9, "lamp", (1, 1, 1)); ponto(-0.90, 4.35, 1.12, 26, "lamp", 0.09, (1, 1, 1)); ponto(1.62, 3.97, 1.06, 24, "lamp", 0.09, (1, 1, 1)); mundo(0.16, (1, 1, 1))
sc = bpy.context.scene; r = sc.render; c = sc.cycles; cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (0, 0, ALTO); cam.rotation_euler = (math.radians(90) - math.atan((CY - HOR) / F), 0, 0); cd.sensor_width = 36; cd.lens = F / W * 36
r.engine = "CYCLES"; c.device = "CPU"; r.threads_mode = "FIXED"; r.threads = 2; c.samples = AM; c.use_denoising = False; c.max_bounces = 4; c.diffuse_bounces = 2; c.sample_clamp_indirect = 3.0; r.film_transparent = True; c.pixel_filter_type = "BLACKMAN_HARRIS"; c.filter_width = 1.5; c.transparent_max_bounces = 16
r.resolution_x, r.resolution_y, r.resolution_percentage = round(W * ESC), round(H * ESC), 100; sc.use_nodes = False; sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = float(kv.get("expo", 0.0)); r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.filepath = SAI; bpy.ops.render.render(write_still=True); print("FOTO", SAI, flush=True)
