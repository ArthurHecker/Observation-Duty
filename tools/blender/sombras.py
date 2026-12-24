"""Silhuetas das sombras sem dono (tipo Sombra): blender -b --factory-startup -P sombras.py
Cada uma sai em build/tex/<nome>.png: preto com transparência, a beira mais macia longe dos pés, como sombra de lâmpada."""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mobilia import *
import base, elenco

PRETO = None


def _foto(nome, larg, alt, cx, cz, de=(0, -6), res=512, cru=False):
    """Vista reta, sem perspectiva: larg × alt metros, centro em (cx, cz), olhando de `de` para a origem."""
    sc = bpy.context.scene; cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cd.ortho_scale = max(larg, alt); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
    d = Vector((-de[0], -de[1], 0)).normalized(); l = Vector((d.y, -d.x, 0)); cam.location = Vector((de[0], de[1], cz)) + l * cx; cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    m = liso("so_preto", (0, 0, 0), 1.0, brilho=0.0)
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE"): o.data.materials.clear(); o.data.materials.append(m)
    sc.render.engine = "CYCLES"; sc.cycles.samples = 16; sc.cycles.use_denoising = False; sc.render.film_transparent = True; sc.render.resolution_x = int(res * larg / max(larg, alt)); sc.render.resolution_y = int(res * alt / max(larg, alt)); sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    arq = os.path.join(TEX, nome + (".png" if cru else ".cru.png")); sc.render.filepath = arq; bpy.ops.render.render(write_still=True)
    if cru: print("SOMBRA", nome, flush=True); return
    subprocess.run(["python3", "-I", "-c", """
import sys, os; from PIL import Image, ImageFilter
import numpy as np
c = Image.open(sys.argv[1]).getchannel('A'); w, h = c.size; r = max(w, h) / 512
f = np.asarray(c.filter(ImageFilter.GaussianBlur(2.2 * r)), np.float32); g = np.asarray(c.filter(ImageFilter.GaussianBlur(7.0 * r)), np.float32); t = np.linspace(1, 0, h)[:, None]; a = f * (1 - 0.75 * t) + g * 0.75 * t      # nítida embaixo, macia em cima
y, x = np.mgrid[0:h, 0:w]; b = np.minimum(1, np.minimum(np.minimum(x, w - 1 - x) / (0.05 * w), np.minimum(y, h - 1 - y) / (0.05 * h)).clip(0)); a = np.clip(a * b * 0.80, 0, 255).astype(np.uint8)
o = Image.merge('RGBA', [Image.new('L', (w, h), 3)] * 3 + [Image.fromarray(a)]); o.save(sys.argv[2]); os.remove(sys.argv[1])
""", arq, os.path.join(TEX, nome + ".png")], check=True); print("SOMBRA", nome, sc.render.resolution_x, sc.render.resolution_y, flush=True)


def _pessoa(caida):
    """Alguém de roupa comum, visto de frente: em pé, de mãos afastadas do corpo; ou como quem caiu, um braço para cima e uma perna aberta."""
    from gente import Corpo, LADOS, junta_pes, corpo_malha, _braco_len
    import numpy as np, trajes as T_
    H = Corpo(dict(age=45, male=1.0, muscle=0.4, weight=0.5, height=0.6), 1.80); g = vazio(nome="pessoa"); junta_pes(H, 0.30 if caida else 0.22)
    for l, s, (y, z, k) in (("L", 1, (0.62, 0.72, 0.86) if caida else (0.30, -0.95, 0.99)), ("R", -1, (0.86, -0.42, 0.97) if caida else (0.24, -0.97, 0.99))):
        S = H.joint("upperarm01." + l); d = np.array([0.0, s * y, z]); H.braco(l, S + d / np.linalg.norm(d) * _braco_len(H, l) * k, (0.0, s * 0.9, 0.35 if z > 0 else 0.1)); H.dedos(l, 0.05)
    if caida: H.gira("upperleg01.R", (1, 0, 0), -24); H.gira("lowerleg01.R", (1, 0, 0), 34); H.gira("upperleg01.L", (1, 0, 0), 9); H.gira("head", (1, 0, 0), 16)
    H.assenta(); corpo_malha(H, liso("so_preto_c", (0, 0, 0), 1.0, brilho=0.0), g); T_.traje(H, "male_casualsuit01", g, amassa=0.004); return g


def corpos():
    """O contorno de um corpo, sem acabamento (texturas_casa.fuligem o queima na parede e no chão)."""
    for nome, caida, larg, alt in (("corpo_pe", False, 0.95, 2.02), ("corpo_caido", True, 1.60, 2.36)):
        base.cena_nova(); _pessoa(caida); _foto(nome, larg, alt, 0.0, alt / 2 - 0.10, res=1024, cru=True)


if __name__ == "__main__":
    if "corpos" in sys.argv: corpos(); sys.exit()
    base.cena_nova(); figura("comprida", 0, 0, 0, -62); _foto("sombra_comprida", 1.9, 3.1, 0.10, 1.52)
    base.cena_nova(); figura("vulto", 0, 0, 0, 14); _foto("sombra_pe", 1.3, 2.3, 0.0, 1.10)
    base.cena_nova()
    import comodo_vo; c = comodo_vo.cadeira_balanco(0, 0, 0, False); figura("ela_sentada", 0, 0.02, 0.022, 0, 0); _foto("sombra_cadeira", 1.7, 1.7, 0.0, 0.80, (6, 0))
    base.cena_nova(); g = figura("mao", 0, 0, 0, 0); g.rotation_euler[0] = rad(90); bpy.context.view_layer.update(); _foto("sombra_mao", 0.46, 0.62, 0.02, 0.10)
