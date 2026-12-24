"""Render com grupos de luz separados + limpeza de ruído em numpy (sem dependência externa).

Cada imagem sai com 4 camadas em cinza: amb, lamp, out, ir. No jogo a câmera soma as camadas com pesos: apagar, piscar ou
balançar uma luz é mudar um número. Mesma semente em todo render: fora do que mudou, os pixels são idênticos.
"""
import atexit, bpy, os, shutil, tempfile
import numpy as np
from base import GRUPOS
from tom import limpa, revela, filtro, PESOS

LARG, ALT = 1280, 720
LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)
_tmp = None
BORDA = True                                                                           # correção das bordas no limpador; um cômodo pode desligar (BORDA = False) se a placa dele for de antes dela


def prepara(amostras=64, larg=LARG, alt=ALT, semente=13, fios=2):
    sc = bpy.context.scene; c = sc.cycles; r = sc.render
    r.engine = "CYCLES"; c.device = "CPU"; r.threads_mode = "FIXED"; r.threads = fios
    c.samples = amostras; c.use_adaptive_sampling = False; c.use_denoising = False; c.seed = semente
    c.max_bounces = 5; c.diffuse_bounces = 2; c.use_light_tree = False; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 16
    c.sample_clamp_indirect = 3.0; c.sample_clamp_direct = 0; c.caustics_reflective = False; c.caustics_refractive = False; c.blur_glossy = 1.0
    r.use_persistent_data = True; r.resolution_x, r.resolution_y, r.resolution_percentage = larg, alt, 100
    r.film_transparent = False; c.pixel_filter_type = "BLACKMAN_HARRIS"; c.filter_width = 1.4
    r.use_compositing = True; r.use_sequencer = False
    vl = sc.view_layers[0]
    vl.use_pass_diffuse_color = True; vl.use_pass_normal = True; vl.use_pass_z = True
    sc.view_settings.view_transform = "Raw"
    for m in bpy.data.materials:                                                    # quem ilumina são as luzes; o que brilha só aparece
        if m.use_nodes and any(n.type == "EMISSION" for n in m.node_tree.nodes): m.cycles.emission_sampling = "NONE"
    _nos()


def _nos():
    global _tmp
    sc = bpy.context.scene; sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear()
    rl = nt.nodes.new("CompositorNodeRLayers"); fo = nt.nodes.new("CompositorNodeOutputFile")
    comp = nt.nodes.new("CompositorNodeComposite"); nt.links.new(rl.outputs["Image"], comp.inputs["Image"])
    fim(); _tmp = tempfile.mkdtemp(prefix="placa_"); fo.base_path = _tmp              # uma pasta por vez: cada uma pesa até 74 MB
    fo.format.file_format = "OPEN_EXR"; fo.format.color_depth = "32"; fo.format.exr_codec = "NONE"; fo.format.color_mode = "RGB"
    fo.file_slots.clear()
    for nome, saida in [("alb", "DiffCol"), ("nrm", "Normal"), ("z", "Depth")] + [(g, "Combined_" + g) for g in GRUPOS]:
        fo.file_slots.new(nome + "_"); nt.links.new(rl.outputs[saida], fo.inputs[nome + "_"])


def _le(nome):
    p = [f for f in os.listdir(_tmp) if f.startswith(nome + "_")]
    p = os.path.join(_tmp, p[0]); im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"
    w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1, :, :3].copy()


def renderiza(rect=None, limpa_=True, amostras=None, larg=None, alt=None, cor=False):
    """rect = (x0, y0, x1, y1) em pixels da imagem inteira, origem em cima à esquerda. Devolve dict de matrizes (cor=True: camadas em RGB)."""
    sc = bpy.context.scene; r = sc.render
    if amostras: sc.cycles.samples = amostras
    if larg: r.resolution_x, r.resolution_y = larg, alt
    L, A = r.resolution_x, r.resolution_y
    r.use_border = rect is not None; r.use_crop_to_border = rect is not None
    if rect is not None:
        e = 0.02; r.border_min_x, r.border_max_x = (rect[0] + e) / L, min(1.0, (rect[2] + e) / L); r.border_min_y, r.border_max_y = (A - rect[3] + e) / A, min(1.0, (A - rect[1] + e) / A)   # o Blender trunca: sem a folga, às vezes falta uma linha
    for f in os.listdir(_tmp): os.remove(os.path.join(_tmp, f))
    r.filepath = os.path.join(_tmp, "zz.png"); r.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=False)
    d = {k: _le(k) for k in ("alb", "nrm", "z") + GRUPOS}
    if cor:
        ac = np.maximum(d["alb"], 0); d["alb"] = ac @ LUMA; d["z"] = d["z"][..., 0]
        for g in GRUPOS:
            L_ = np.maximum(d[g], 0); d[g] = np.stack([limpa(L_[..., k], np.where(d["alb"] < 0.004, 0, np.maximum(ac[..., k], 0.02)), d["nrm"], d["z"], borda=BORDA) for k in range(3)], -1) if limpa_ else L_
        return d
    d["alb"] = np.maximum(d["alb"] @ LUMA, 0); d["z"] = d["z"][..., 0]
    for g in GRUPOS: d[g] = np.maximum(d[g] @ LUMA, 0)
    if limpa_:
        for g in GRUPOS: d[g] = limpa(d[g], d["alb"], d["nrm"], d["z"], borda=BORDA)
    return d


def salva_png(a, caminho, larg=None):
    """Grava cinza 0–1 como PNG usando o próprio Blender (não depende do Pillow)."""
    h, w = a.shape; im = bpy.data.images.new("saida", w, h, float_buffer=False); im.colorspace_settings.name = "Non-Color"
    px = np.ones((h, w, 4), np.float32); px[..., :3] = np.clip(a, 0, 1)[::-1, :, None]; im.pixels.foreach_set(px.ravel())
    im.filepath_raw = caminho; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)


def fim():
    if _tmp and os.path.isdir(_tmp): shutil.rmtree(_tmp, ignore_errors=True)


atexit.register(fim)
