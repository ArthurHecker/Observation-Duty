"""interfone13.py: o corpo do 13 visto pelo interfone (rodada 10). A câmera está na altura do peito: aparecem a farda, o crachá e o pescoço dobrado para trás. O rosto, não.
  blender -b --factory-startup -P tools/blender/interfone13.py        → build/rostos/r10_voce_<v>.png (tools/arte/fotos.py faz o resto)"""
import os, sys, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import base
from base import *
from elenco import figura
SAI = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "build", "rostos")

for v, (cx, cz, mira_z, lente) in {0: (0.06, 1.40, 1.44, 34), 1: (-0.16, 1.30, 1.42, 32)}.items():
    base.cena_nova(); base._mats.clear(); figura("voce_morto", 0, 0, 0, 0, v); bpy.context.view_layer.update(); sc = bpy.context.scene; r = sc.render; c = sc.cycles
    ok, p, n, *_ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((0.095, -1.0, 1.335)), Vector((0, 1, 0)))
    if ok:                                                                               # o crachá, preso no bolso: 13, e terra em cima
        q = (-n).to_track_quat("Y", "Z"); m = bpy.data.materials.new("cracha"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.62, 0.60, 0.55, 1); b.inputs["Roughness"].default_value = 0.35
        bpy.ops.mesh.primitive_cube_add(size=1, location=p + n * 0.005); o = bpy.context.object; o.scale = (0.066, 0.003, 0.042); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q; o.data.materials.append(m)
        t = bpy.data.curves.new("n", "FONT"); t.body = "13"; t.align_x = t.align_y = "CENTER"; t.size = 0.040; t.offset = 0.0006; o = bpy.data.objects.new("n", t); sc.collection.objects.link(o); o.location = p + n * 0.0075; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q @ __import__("mathutils").Euler((1.5708, 0, 0)).to_quaternion()
        k = bpy.data.materials.new("tinta"); k.use_nodes = True; k.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.01, 0.01, 0.01, 1); t.materials.append(k)
    cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.lens = lente; cd.clip_start = 0.02; cam.location = (cx, -0.74, cz); cam.rotation_euler = (Vector((0, 0.02, mira_z)) - Vector(cam.location)).to_track_quat("-Z", "Y").to_euler()
    r.engine = "CYCLES"; c.device = "CPU"; r.threads_mode = "FIXED"; r.threads = 2; c.samples = 40; c.use_denoising = False; c.max_bounces = 3; r.film_transparent = True; r.resolution_x = r.resolution_y = 512; r.resolution_percentage = 100; sc.view_settings.view_transform = "Standard"
    if sc.world and sc.world.use_nodes:
        for nd in sc.world.node_tree.nodes:
            if nd.type == "BACKGROUND": nd.inputs[1].default_value = 0.0
    for pos, w, tam in ((Vector((0.20, -0.80, 1.10)), 6.5, 0.10), (Vector((-0.9, 0.9, 2.3)), 5.0, 0.4)):
        ld = bpy.data.lights.new("l", "AREA"); ld.energy = w; ld.size = tam; o = bpy.data.objects.new("l", ld); sc.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector((0, 0, 1.45)) - pos).to_track_quat("-Z", "Y").to_euler()
    r.filepath = os.path.join(SAI, "r10_voce_%d.png" % v); r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; bpy.ops.render.render(write_still=True); print("INTERFONE", v, flush=True)
