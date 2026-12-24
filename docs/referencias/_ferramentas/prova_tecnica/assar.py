"""PROVA TÉCNICA (não é o jogo): monta um cômodo da maquete, assa cor e luz numa folha única e exporta .glb.
blender -b --factory-startup -P assar.py -- <maquete.py> <comodo> <pasta_saida> [--tex dir] [--luz 1024] [--cor 2048] [--am 32]
Saída: <comodo>.glb (UV única), <comodo>_cor.png (cinza) e <comodo>_luz.png (R = ambiente, G = lâmpada principal, B = as outras).
"""
import bpy, sys, time, os
import numpy as np

A = sys.argv[sys.argv.index("--") + 1:]
MAQ, ROOM_, SAIDA = A[0], A[1], A[2]


def opt(n, d):
    return A[A.index(n) + 1] if n in A else d


T_LUZ, T_COR, AM = int(opt("--luz", 1024)), int(opt("--cor", 2048)), int(opt("--am", 32))
os.makedirs(SAIDA, exist_ok=True)
T0 = time.time()


def log(*a):
    print("[%6.1fs]" % (time.time() - T0), *a, flush=True)


# 1. monta a cena da maquete sem renderizar
src = open(MAQ, encoding="utf-8").read()
src = src[:src.index('sc.render.engine = "BLENDER_EEVEE"')]
sys.argv = ["blender", "--", ROOM_, "/dev/null"] + (["--tex", opt("--tex", "")] if "--tex" in A else [])
exec(compile(src, "maquete", "exec"), globals())
sc = bpy.context.scene
cam = sc.camera
luzes = [o for o in sc.objects if o.type == "LIGHT"]
pecas = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]
log("cena:", len(pecas), "peças,", len(luzes), "luzes")

# 2. aplica modificadores e junta (na prova; no jogo o que se mexe fica separado)
bpy.ops.object.select_all(action="DESELECT")
for o in pecas:
    if o.data.users > 1:
        o.data = o.data.copy()
    o.select_set(True)
bpy.context.view_layer.objects.active = pecas[0]
bpy.ops.object.convert(target="MESH")
pecas = [o for o in bpy.context.selected_objects if o.type == "MESH"]
bpy.context.view_layer.objects.active = pecas[0]
bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
ob.name = "comodo"
me = ob.data
log("juntou:", len(me.polygons), "faces,", len(me.materials), "materiais")

# 3. uma UV só, sem sobreposição
while me.uv_layers:
    me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name="folha")
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.0015)
bpy.ops.object.mode_set(mode="OBJECT")
log("UV pronta")

# 4. imagens e nós de destino
for m in me.materials:
    b = m.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Metallic"].default_value = 0.0  # metal não tem cor difusa: sairia preto


def alvo(nome, lado):
    img = bpy.data.images.new(nome, lado, lado, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    for m in me.materials:
        n = m.node_tree.nodes.get("ALVO") or m.node_tree.nodes.new("ShaderNodeTexImage")
        n.name = "ALVO"; n.image = img
        m.node_tree.nodes.active = n
    return img


def px(img):
    a = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(img.size[1], img.size[0], 4)


sc.render.engine = "CYCLES"
cy = sc.cycles
cy.device = "CPU"; cy.use_denoising = False; cy.use_adaptive_sampling = False
cy.max_bounces = 3; cy.diffuse_bounces = 2; cy.sample_clamp_indirect = 1.0
sc.render.threads_mode = "FIXED"; sc.render.threads = 2
sc.render.bake.margin = 6

img = alvo("cor", T_COR); cy.samples = 1
bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, use_clear=True)
c = px(img); cor = c[..., 0] * 0.299 + c[..., 1] * 0.587 + c[..., 2] * 0.114
log("cor assada", T_COR)

grupos = []
img = alvo("ao", T_LUZ); cy.samples = AM
sc.world.light_settings.distance = 0.9
bpy.ops.object.bake(type="AO", use_clear=True)
grupos.append(px(img)[..., 0].copy())
log("ambiente assado", T_LUZ, AM, "amostras")

forte = max(luzes, key=lambda o: o.data.energy)
for nome, conj in (("lampada", [forte]), ("outras", [o for o in luzes if o is not forte])):
    for o in luzes:
        o.hide_render = o not in conj
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0
    img = alvo(nome, T_LUZ)
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, use_clear=True)
    p = px(img); grupos.append((p[..., 0] * 0.299 + p[..., 1] * 0.587 + p[..., 2] * 0.114).copy())
    log("luz assada:", nome, "máx %.2f média %.3f" % (grupos[-1].max(), grupos[-1].mean()))


# 5. tira o granulado da luz (mediana 3x3 + média 3x3) e grava
def limpa(a):
    p = np.pad(a, 1, mode="edge")
    v = np.stack([p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)])
    m = np.median(v, axis=0)
    p = np.pad(m, 1, mode="edge")
    return np.mean(np.stack([p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)]), axis=0)


def salva(nome, canais, lado):
    im = bpy.data.images.new(nome, lado, lado, alpha=False)
    im.colorspace_settings.name = "Non-Color"
    a = np.ones((lado, lado, 4), dtype=np.float32)
    for i in range(3):
        a[..., i] = np.clip(canais[min(i, len(canais) - 1)], 0, 1)
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw = os.path.join(SAIDA, nome + ".png"); im.file_format = "PNG"; im.save()


# raiz quadrada: guarda melhor o escuro em 8 bits; faixa da luz 0..4 (o shader desfaz)
salva(ROOM_ + "_cor", [np.sqrt(np.clip(cor, 0, 1))], T_COR)
salva(ROOM_ + "_luz", [np.sqrt(np.clip(limpa(g) / 4.0, 0, 1)) for g in grupos], T_LUZ)

# 6. exporta a malha com um material simples e a câmera
me.materials.clear(); me.materials.append(bpy.data.materials.new("comodo"))
for o in luzes:
    bpy.data.objects.remove(o)
bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); cam.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(SAIDA, ROOM_ + ".glb"), use_selection=True, export_cameras=True, export_apply=False)
log("PRONTO", {f: os.path.getsize(os.path.join(SAIDA, f)) // 1024 for f in sorted(os.listdir(SAIDA))})
