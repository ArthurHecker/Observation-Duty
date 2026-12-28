"""Base dos cômodos: materiais, peças, móveis CC0, luz por grupo e câmera.

Tudo em metros, na mesma convenção das maquetes aprovadas (docs/referencias/_ferramentas/maquete.py):
X = largura, Y = fundo, Z = altura, origem no canto; a frente dos móveis é −Y.
Grupos de luz (um canal cada na imagem final): amb (ambiente), lamp (lâmpada principal), out (outras), ir (refletor da câmera).
"""
import bpy, math, os, random
from mathutils import Vector, Matrix, Euler

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODELOS = os.path.join(RAIZ, "build", "ativos", "modelos")
TEXTURAS = os.path.join(RAIZ, "build", "ativos", "texturas")
REFS = os.path.join(RAIZ, "docs", "referencias")
TEXVO = os.path.join(REFS, "_ferramentas", "tex_quarto_vo")
GRUPOS = ("amb", "lamp", "out", "ir")


def rad(g): return math.radians(g)


def cena_nova():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    vl = sc.view_layers[0]
    for g in GRUPOS: vl.lightgroups.add(name=g)
    _mats.clear(); _imgs.clear(); _modelos.clear(); _origem.clear()
    return sc


# ── materiais ──────────────────────────────────────────────────────
_mats, _imgs = {}, {}


def imagem(caminho, dados=False):
    k = (caminho, dados)
    if k not in _imgs:
        im = bpy.data.images.load(caminho, check_existing=not dados)
        if dados: im.colorspace_settings.name = "Non-Color"
        _imgs[k] = im
    return _imgs[k]


def novo_mat(nome):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]


def liso(nome, cor, rugos=0.8, metal=0.0, emite=0.0, cor_e=None, alfa=1.0, brilho=0.35):
    if nome in _mats: return _mats[nome]
    m, nt, N, L, b = novo_mat(nome)
    c = cor if isinstance(cor, (tuple, list)) else (cor, cor, cor)
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rugos
    b.inputs["Metallic"].default_value = metal; b.inputs["Specular IOR Level"].default_value = brilho
    if emite:
        b.inputs["Emission Color"].default_value = (*(cor_e or c), 1); b.inputs["Emission Strength"].default_value = emite
    if alfa < 1: b.inputs["Alpha"].default_value = alfa
    _mats[nome] = m
    return m


def mistura(nt, a, b, fac, modo="MULTIPLY"):
    m = nt.nodes.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = modo; m.clamp_result = False
    if isinstance(fac, (int, float)): m.inputs[0].default_value = fac
    else: nt.links.new(fac, m.inputs[0])
    for sock, v in ((6, a), (7, b)):
        if isinstance(v, (tuple, list)): m.inputs[sock].default_value = (*v, 1)
        else: nt.links.new(v, m.inputs[sock])
    return m.outputs[2]


def ruido(nt, vec, escala, detalhe=6, rugos=0.6, dist=0.0):
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = escala; n.inputs["Detail"].default_value = detalhe
    n.inputs["Roughness"].default_value = rugos; n.inputs["Distortion"].default_value = dist
    nt.links.new(vec, n.inputs["Vector"])
    return n.outputs["Fac"]


def rampa(nt, fac, p0, p1, c0=(0, 0, 0), c1=(1, 1, 1)):
    r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position, e[1].position = p0, p1; e[0].color = (*c0, 1); e[1].color = (*c1, 1)
    nt.links.new(fac, r.inputs["Fac"])
    return r.outputs["Color"]


def coord(nt, tipo="Object", escala=(1, 1, 1), giro=(0, 0, 0), desl=(0, 0, 0)):
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = escala; mp.inputs["Rotation"].default_value = giro; mp.inputs["Location"].default_value = desl
    if tipo == "Mundo":
        g = nt.nodes.new("ShaderNodeNewGeometry"); nt.links.new(g.outputs["Position"], mp.inputs["Vector"])
    else:
        nt.links.new(tc.outputs[tipo], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def textura(nome, pasta, metros=2.0, tom=(1, 1, 1), giro=0.0, rel=1.0, sujeira=0.0, suj_esc=0.8, rugos=None, mundo=True, proj="BOX", contraste=1.0, desl=(0, 0, 0)):
    """Textura PBR do Poly Haven projetada pelo mundo (metros = tamanho de uma repetição)."""
    if nome in _mats: return _mats[nome]
    m, nt, N, L, b = novo_mat(nome); p = os.path.join(TEXTURAS, pasta)
    v = coord(nt, "Mundo" if mundo else "Object", (1 / metros,) * 3, (0, 0, rad(giro)), desl)

    def img(arq, dados):
        t = N.new("ShaderNodeTexImage"); t.image = imagem(os.path.join(p, arq), dados)
        t.projection = proj; t.projection_blend = 0.15 if proj == "BOX" else 0
        L.new(v, t.inputs["Vector"]); return t.outputs["Color"]
    c = mistura(nt, img("cor.jpg", False), tom, 1.0)
    if contraste != 1.0:
        bc = N.new("ShaderNodeBrightContrast"); bc.inputs["Contrast"].default_value = contraste - 1.0; L.new(c, bc.inputs["Color"]); c = bc.outputs["Color"]
    if sujeira > 0:
        vm = coord(nt, "Mundo"); n = ruido(nt, vm, suj_esc, 9, 0.62)
        c = mistura(nt, c, rampa(nt, n, 0.38, 0.62, (0.22, 0.19, 0.15), (1, 1, 1)), sujeira)
    L.new(c, b.inputs["Base Color"])
    if os.path.exists(os.path.join(p, "rugos.jpg")) and rugos is None: L.new(img("rugos.jpg", True), b.inputs["Roughness"])
    else: b.inputs["Roughness"].default_value = 0.8 if rugos is None else rugos
    if rel > 0 and os.path.exists(os.path.join(p, "normal.jpg")):
        bw = N.new("ShaderNodeBump"); bw.inputs["Strength"].default_value = 0.35 * rel; bw.inputs["Distance"].default_value = 0.02
        g = N.new("ShaderNodeRGBToBW"); L.new(img("cor.jpg", False), g.inputs["Color"]); L.new(g.outputs["Val"], bw.inputs["Height"]); L.new(bw.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.3
    m["cor_arq"] = os.path.join(p, "cor.jpg"); m["tom"] = [float(x) for x in tom]; m["suj"] = float(sujeira); _mats[nome] = m
    return m


def _media(img):
    """Cor média de uma imagem, em luz linear."""
    import numpy as np
    a = np.empty(len(img.pixels), np.float32); img.pixels.foreach_get(a); a = a.reshape(-1, img.channels)[::23, :3]; a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4); return [float(x) for x in a.mean(0)]


def calma(m, raso=0.09, cheio=0.32, perto=(1.3, 2.5), resto=0.10):
    """Parede vista de raspão, como as duas que encostam na câmera: a textura esticada virava tábua, risco ou pelo. Ali ela perde o desenho e o relevo e fica na cor média, como numa lente de verdade.
    perto = a partir de que distância da câmera (m) o desenho começa e fica inteiro."""
    if "calma" in m or "cor_arq" not in m: return m
    nt = m.node_tree; N, L, b = nt.nodes, nt.links, nt.nodes["Principled BSDF"]; g = N.new("ShaderNodeNewGeometry"); d = N.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; L.new(g.outputs["True Normal"], d.inputs[0]); L.new(g.outputs["Incoming"], d.inputs[1])
    ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L.new(d.outputs["Value"], ab.inputs[0]); r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; L.new(ab.outputs[0], r.inputs["Value"]); r.inputs["From Min"].default_value = raso; r.inputs["From Max"].default_value = cheio; fac = r.outputs[0]
    if perto:
        cd = N.new("ShaderNodeCameraData"); r2 = N.new("ShaderNodeMapRange"); r2.interpolation_type = "SMOOTHSTEP"; L.new(cd.outputs["View Distance"], r2.inputs["Value"]); r2.inputs["From Min"].default_value, r2.inputs["From Max"].default_value = perto; r2.inputs["To Min"].default_value = resto
        mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY"; L.new(fac, mx.inputs[0]); L.new(r2.outputs[0], mx.inputs[1]); fac = mx.outputs[0]
    med = _media(imagem(m["cor_arq"])); k = 1 - 0.36 * m["suj"]; L.new(mistura(nt, tuple(med[i] * m["tom"][i] * k for i in range(3)), b.inputs["Base Color"].links[0].from_socket, fac, "MIX"), b.inputs["Base Color"])
    for n in [n for n in N if n.type == "BUMP"]: mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = n.inputs["Strength"].default_value; L.new(fac, mu.inputs[0]); L.new(mu.outputs[0], n.inputs["Strength"])
    m["calma"] = 1; return m


def foto_mat(nome, arq, tam=None, coords="UV", proj="FLAT", ganho=1.0, rugos=0.85, mofo=0.0, alfa=False, rel=0.0, mundo=False, cinza=0.0, tom=(1, 1, 1), giro=(0, 0, 0), desl=(0, 0, 0)):
    """Material com uma imagem qualquer (as texturas tiradas da foto de 1979, retratos, papéis)."""
    if nome in _mats: return _mats[nome]
    m, nt, N, L, b = novo_mat(nome)
    esc = (1, 1, 1) if tam is None else (1 / tam[0], 1 / tam[1], 1 / tam[1])
    v = coord(nt, "Mundo" if mundo else coords, esc, giro, desl)
    t = N.new("ShaderNodeTexImage"); t.image = imagem(arq if os.path.isabs(arq) else os.path.join(TEXVO, arq))
    t.projection = proj; t.projection_blend = 0.1 if proj == "BOX" else 0; L.new(v, t.inputs["Vector"])
    c = mistura(nt, t.outputs["Color"], (ganho * tom[0], ganho * tom[1], ganho * tom[2]), 1.0)
    if cinza > 0: c = mistura(nt, c, (0.5, 0.48, 0.44), cinza, "MIX")
    if mofo > 0:
        vm = coord(nt, "Mundo"); n = ruido(nt, vm, 0.9, 10, 0.64, 0.4)
        c = mistura(nt, c, rampa(nt, n, 0.40, 0.60, (0.13, 0.11, 0.085), (1, 1, 1)), mofo)
        n2 = ruido(nt, coord(nt, "Mundo", (6, 6, 0.55)), 1.0, 5, 0.5)                 # escorridos de umidade
        c = mistura(nt, c, rampa(nt, n2, 0.35, 0.55, (0.5, 0.46, 0.4), (1, 1, 1)), mofo * 0.55)
    L.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rugos; b.inputs["Specular IOR Level"].default_value = 0.2
    if rel > 0:
        bw = N.new("ShaderNodeBump"); bw.inputs["Strength"].default_value = rel; bw.inputs["Distance"].default_value = 0.01
        g = N.new("ShaderNodeRGBToBW"); L.new(t.outputs["Color"], g.inputs["Color"]); L.new(g.outputs["Val"], bw.inputs["Height"]); L.new(bw.outputs["Normal"], b.inputs["Normal"])
    if alfa == "canal": L.new(t.outputs["Alpha"], b.inputs["Alpha"])
    elif alfa: L.new(rampa(nt, t.outputs["Color"], 0.05, 0.75, (0.22, 0.22, 0.22), (0.92, 0.92, 0.92)), b.inputs["Alpha"])
    _mats[nome] = m
    return m


def mancha(nome, forca=0.6, cor=(0.02, 0.017, 0.014), esc=3.0, semente=0.0, borda=0.2):
    """Mancha irregular com transparência (mofo, sangue velho, umidade). Usar em planos finos."""
    if nome in _mats: return _mats[nome]
    m, nt, N, L, b = novo_mat(nome)
    b.inputs["Base Color"].default_value = (*cor, 1); b.inputs["Roughness"].default_value = 0.9; b.inputs["Specular IOR Level"].default_value = 0.15
    tc = N.new("ShaderNodeTexCoord")
    n = ruido(nt, coord(nt, "Generated", (1, 1, 1), desl=(semente, semente * 0.7, 0)), esc, 11, 0.6)
    gr = N.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
    mp = N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (-1, -1, 0); mp.inputs["Scale"].default_value = (2, 2, 0)
    L.new(tc.outputs["Generated"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], gr.inputs["Vector"])
    mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY"; L.new(n, mx.inputs[0]); L.new(gr.outputs["Fac"], mx.inputs[1])
    a = rampa(nt, mx.outputs[0], max(0.02, 0.30 - forca * 0.24), max(0.02, 0.30 - forca * 0.24) + borda)
    mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L.new(a, mu.inputs[0]); mu.inputs[1].default_value = min(1.0, 0.5 + forca * 0.5)
    L.new(mu.outputs[0], b.inputs["Alpha"])
    _mats[nome] = m
    return m


def madeira(nome="madeira", c1=(0.115, 0.066, 0.038), c2=(0.055, 0.03, 0.018), eixo=2, rugos=0.45):
    """Madeira escura envernizada, com veio ao longo do eixo da peça."""
    if nome in _mats: return _mats[nome]
    m, nt, N, L, b = novo_mat(nome)
    e = [14.0, 14.0, 14.0]; e[eixo] = 1.1
    n = ruido(nt, coord(nt, "Object", e), 1.6, 8, 0.65, 0.8)
    n2 = ruido(nt, coord(nt, "Mundo"), 1.3, 4)
    c = mistura(nt, rampa(nt, n, 0.32, 0.7, c2, c1), rampa(nt, n2, 0.3, 0.7, (0.6, 0.6, 0.6), (1.15, 1.12, 1.1)), 1.0)
    L.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rugos; b.inputs["Specular IOR Level"].default_value = 0.4
    bw = N.new("ShaderNodeBump"); bw.inputs["Strength"].default_value = 0.12; L.new(n, bw.inputs["Height"]); L.new(bw.outputs["Normal"], b.inputs["Normal"])
    _mats[nome] = m
    return m


def pano(nome, cor, rel=0.25, esc=160.0, sujo=0.25):
    if nome in _mats: return _mats[nome]
    m, nt, N, L, b = novo_mat(nome)
    n = ruido(nt, coord(nt, "Mundo"), 2.2, 6)
    c = mistura(nt, cor, rampa(nt, n, 0.3, 0.68, (0.55, 0.52, 0.47), (1, 1, 1)), sujo)
    L.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.95; b.inputs["Specular IOR Level"].default_value = 0.1
    b.inputs["Sheen Weight"].default_value = 0.15
    f = ruido(nt, coord(nt, "Object"), esc, 2)
    bw = N.new("ShaderNodeBump"); bw.inputs["Strength"].default_value = rel; bw.inputs["Distance"].default_value = 0.004; L.new(f, bw.inputs["Height"]); L.new(bw.outputs["Normal"], b.inputs["Normal"])
    m["cor"] = list(cor) if isinstance(cor, (tuple, list)) else [cor] * 3; _mats[nome] = m
    return m


def M(k):
    """Materiais comuns, criados quando pedidos."""
    return {
        "escura": lambda: madeira("escura"),
        "escura_x": lambda: madeira("escura_x", eixo=0),
        "escura_y": lambda: madeira("escura_y", eixo=1),
        "media": lambda: madeira("media", (0.22, 0.13, 0.075), (0.12, 0.068, 0.038)),
        "branca": lambda: madeira("pintada", (0.52, 0.5, 0.45), (0.4, 0.38, 0.33), rugos=0.6),
        "ferro": lambda: liso("ferro", (0.05, 0.05, 0.05), 0.45, 0.7),
        "latao": lambda: liso("latao", (0.35, 0.26, 0.12), 0.4, 0.8),
        "breu": lambda: liso("breu", 0.003, 1.0, brilho=0.0),
        "louca": lambda: liso("louca", (0.72, 0.71, 0.68), 0.2, brilho=0.5),
        "barro": lambda: liso("barro", (0.34, 0.17, 0.09), 0.9),
        "lencol": lambda: pano("lencol", (0.72, 0.7, 0.65)),
        "tecido": lambda: pano("tecido", (0.23, 0.19, 0.16)),
        "teto": lambda: textura("teto", "worn_plaster_wall", 2.5, (0.8, 0.79, 0.77), rel=0.4, sujeira=0.35),
        "papel": lambda: liso("papel", (0.66, 0.62, 0.52), 0.95, brilho=0.05),
        "vidro": lambda: vidro(),
        "pele": lambda: liso("pele", (0.5, 0.44, 0.4), 0.55),
    }[k]()


def vidro():
    if "vidro" in _mats: return _mats["vidro"]
    m = bpy.data.materials.new("vidro"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; N.clear()
    o = N.new("ShaderNodeOutputMaterial"); mx = N.new("ShaderNodeMixShader"); tr = N.new("ShaderNodeBsdfTransparent"); gl = N.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.08; tr.inputs["Color"].default_value = (0.9, 0.92, 0.92, 1); mx.inputs[0].default_value = 0.08
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs["Surface"])
    _mats["vidro"] = m
    return m


def luz_mat(nome, forca, cor=(1.0, 0.85, 0.62)):
    """Superfície que brilha (lâmpada, cúpula, chama)."""
    if nome in _mats: return _mats[nome]
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; N.clear()
    o = N.new("ShaderNodeOutputMaterial"); e = N.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*cor, 1); e.inputs["Strength"].default_value = forca
    nt.links.new(e.outputs[0], o.inputs["Surface"]); _mats[nome] = m
    return m


# ── peças ──────────────────────────────────────────────────────────
def _liga(o, mat, bisel=0.0, suave=False, pai=None):
    if bisel:
        b = o.modifiers.new("bisel", "BEVEL"); b.width = bisel; b.segments = 2; b.limit_method = "ANGLE"; b.angle_limit = rad(40)
    if mat is not None: o.data.materials.append(mat)
    if suave:
        for f in o.data.polygons: f.use_smooth = True
    if pai is not None:
        o.parent = pai
    return o


def _obj(nome, me):
    o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); return o


def vazio(x=0, y=0, z=0, rz=0, nome="grupo", pai=None):
    o = bpy.data.objects.new(nome, None); bpy.context.scene.collection.objects.link(o)
    o.location = (x, y, z); o.rotation_euler = (0, 0, rad(rz))
    if pai is not None: o.parent = pai
    return o


def caixa(dx, dy, dz, x, y, z, mat, bisel=0.004, rz=0, rx=0, ry=0, pai=None, nome="caixa"):
    """Caixa apoiada em z (z = base)."""
    hx, hy = dx / 2, dy / 2
    v = [(-hx, -hy, 0), (hx, -hy, 0), (hx, hy, 0), (-hx, hy, 0), (-hx, -hy, dz), (hx, -hy, dz), (hx, hy, dz), (-hx, hy, dz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(nome); me.from_pydata(v, [], f)
    uv = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        for li, c in zip(p.loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = c
    o = _obj(nome, me); o.location = (x, y, z); o.rotation_euler = (rad(rx), rad(ry), rad(rz))
    return _liga(o, mat, bisel, False, pai)


def torno(perfil, x, y, z, mat, lados=28, pai=None, nome="torno", rx=0, ry=0, rz=0):
    """Peça torneada: perfil = [(raio, altura), ...]."""
    v, f = [], []
    for r, h in perfil:
        for k in range(lados):
            a = 2 * math.pi * k / lados; v.append((r * math.cos(a), r * math.sin(a), h))
    for i in range(len(perfil) - 1):
        for k in range(lados):
            k2 = (k + 1) % lados; f.append((i * lados + k, i * lados + k2, (i + 1) * lados + k2, (i + 1) * lados + k))
    f.append(tuple(range(lados))[::-1]); f.append(tuple((len(perfil) - 1) * lados + k for k in range(lados)))
    me = bpy.data.meshes.new(nome); me.from_pydata(v, [], f); o = _obj(nome, me); o.location = (x, y, z)
    o.rotation_euler = (rad(rx), rad(ry), rad(rz))
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    es = o.modifiers.new("q", "EDGE_SPLIT"); es.split_angle = rad(50)
    return _liga(o, mat, 0, False, pai)


def cil(r, h, x, y, z, mat, eixo="Z", lados=20, r2=None, pai=None, nome="cil"):
    """Cilindro centrado em (x, y, z)."""
    r2 = r if r2 is None else r2
    o = torno([(r, -h / 2), (r2, h / 2)], x, y, z, mat, lados, pai, nome)
    if eixo == "X": o.rotation_euler[1] = math.pi / 2
    if eixo == "Y": o.rotation_euler[0] = math.pi / 2
    return o


def bola(r, x, y, z, mat, sx=1, sy=1, sz=1, pai=None, nome="bola", seg=24):
    import bmesh
    me = bpy.data.meshes.new(nome); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r); bm.to_mesh(me); bm.free()
    o = _obj(nome, me); o.location = (x, y, z); o.scale = (sx, sy, sz)
    return _liga(o, mat, 0, True, pai)


def plano(w, h, x, y, z, mat, rx=90, rz=0, pai=None, nome="plano", ry=0):
    me = bpy.data.meshes.new(nome); me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for li, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = c
    o = _obj(nome, me); o.location = (x, y, z); o.rotation_euler = (rad(rx), rad(ry), rad(rz))
    return _liga(o, mat, 0, False, pai)


def malha(nome, v, f, mat, suave=True, pai=None, uvs=None):
    me = bpy.data.meshes.new(nome); me.from_pydata(v, [], f)
    if uvs:
        uv = me.uv_layers.new(name="UVMap")
        for l in me.loops: uv.data[l.index].uv = uvs[l.vertex_index]
    me.update(); o = _obj(nome, me)
    return _liga(o, mat, 0, suave, pai)


def grade(nome, nx, ny, func, mat, pai=None, esp=0.0, suave=True):
    """Malha em grade: func(u, v) → (x, y, z). Serve para pano, cortina, tapete, terreno."""
    v, uv = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            v.append(func(i / nx, j / ny)); uv.append((i / nx, j / ny))
    w = nx + 1
    f = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(ny) for i in range(nx)]
    o = malha(nome, v, f, mat, suave, pai, uv)
    if esp: s = o.modifiers.new("esp", "SOLIDIFY"); s.thickness = esp; s.offset = 0
    return o


def tubo(pontos, r, mat, pai=None, nome="tubo", ciclico=False, res=6):
    cu = bpy.data.curves.new(nome, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.resolution_u = res
    s = cu.splines.new("NURBS"); s.points.add(len(pontos) - 1)
    for p, q in zip(s.points, pontos): p.co = (*q, 1)
    s.use_endpoint_u = True; s.order_u = min(4, len(pontos)); s.use_cyclic_u = ciclico
    o = _obj(nome, cu); cu.materials.append(mat)
    if pai is not None: o.parent = pai
    return o


# ── móveis CC0 (Poly Haven) ────────────────────────────────────────
_modelos, _origem = {}, {}


def modelo(nome, x, y, z=0.0, rz=0.0, alt=None, larg=None, esc=None, pai=None, tom=None, centro=True, so=None, sem=None):
    """Importa o modelo (uma vez) e devolve um vazio com cópias das peças. alt/larg = tamanho final em metros. so/sem = trechos de nome: só estas peças, ou sem elas."""
    if nome not in _modelos:
        antes = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(MODELOS, nome, nome + ".gltf"))
        novos = [o for o in bpy.data.objects if o not in antes]
        bpy.context.view_layer.update()
        pecas = []
        for o in novos:
            if o.type == "MESH":
                me = o.data; mw = o.matrix_world.copy(); pecas.append((o.name, me, mw))
        for o in novos: bpy.data.objects.remove(o, do_unlink=True)
        pts = [mw @ Vector(v.co) for _, me, mw in pecas for v in me.vertices]
        mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
        _modelos[nome] = (pecas, mn, mx)
    pecas, mn, mx = _modelos[nome]
    if so or sem:
        tem = lambda n, q: any(t.lower() in n.lower() for t in ((q,) if isinstance(q, str) else q))
        pecas = [p for p in pecas if (not so or tem(p[0], so)) and not (sem and tem(p[0], sem))]
        if not pecas: raise SystemExit("modelo %s sem a peça pedida (%s / %s)" % (nome, so, sem))
        pts = [mw @ Vector(v.co) for _, me, mw in pecas for v in me.vertices]; mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    d = mx - mn
    s = esc if esc is not None else (alt / d.z if alt else (larg / d.x if larg else 1.0))
    g = vazio(x, y, z, rz, nome, pai)
    c = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z)) if centro else Vector((0, 0, 0))
    sm = Matrix.Diagonal((*(s if isinstance(s, (tuple, list)) else (s, s, s)), 1))
    for n, me, mw in pecas:
        o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); o.parent = g
        o.matrix_local = sm @ Matrix.Translation(-c) @ mw
        o["peca"] = n
    if tom is not None: tingir(g, tom)
    return g


CORPO = ("MESH", "CURVES")                                                              # malhas e fios de cabelo


def pontos(o):
    """Os pontos de uma malha ou de um cabelo, no objeto (n × 3)."""
    import numpy as np
    d = o.data
    if o.type == "CURVES": q = np.empty(len(d.points) * 3, np.float32); d.attributes["position"].data.foreach_get("vector", q)
    else: q = np.empty(len(d.vertices) * 3, np.float32); d.vertices.foreach_get("co", q)
    return q.reshape(-1, 3)


def poe_pontos(o, P):
    import numpy as np
    d = o.data; q = np.asarray(P, np.float32).ravel()
    if o.type == "CURVES": d.attributes["position"].data.foreach_set("vector", q); d.update_tag()
    else: d.vertices.foreach_set("co", q); d.update()


def filhos(g):
    out = []
    for c in g.children: out.append(c); out += filhos(c)
    return out


def tingir(g, tom, rugos=None):
    """Escurece/clareia os materiais de um móvel sem mexer nos outros que usam o mesmo modelo."""
    for o in filhos(g):
        if o.type != "MESH": continue
        o.data = o.data.copy()
        for i, m in enumerate(o.data.materials):
            if m is None: continue
            k = f"{m.name}*{tom}"
            if k not in _mats:
                m2 = m.copy(); nt = m2.node_tree; b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
                if b:
                    s = b.inputs["Base Color"]; t = tom if isinstance(tom, (tuple, list)) else (tom,) * 3
                    if s.is_linked:
                        o_ = s.links[0].from_socket; nt.links.new(mistura(nt, o_, t, 1.0), s)
                    else: s.default_value = (*[a * b_ for a, b_ in zip(s.default_value[:3], t)], 1)
                    if rugos is not None:
                        for l in list(b.inputs["Roughness"].links): nt.links.remove(l)
                        b.inputs["Roughness"].default_value = rugos
                _mats[k] = m2
            o.data.materials[i] = _mats[k]
    return g


def peca(g, trecho):
    return [o for o in filhos(g) if trecho.lower() in o.get("peca", o.name).lower()]


# ── luzes ──────────────────────────────────────────────────────────
def ponto(x, y, z, energia, grupo="lamp", raio=0.06, cor=(1.0, 0.82, 0.6), nome="luz"):
    l = bpy.data.lights.new(nome, "POINT"); l.energy = energia; l.color = cor; l.shadow_soft_size = raio
    o = _obj(nome, l); o.location = (x, y, z); o.lightgroup = grupo
    return o


def area(x, y, z, energia, dir_, tam=1.0, grupo="out", cor=(0.75, 0.82, 1.0), tam_y=None, nome="area"):
    l = bpy.data.lights.new(nome, "AREA"); l.energy = energia; l.color = cor; l.size = tam
    if tam_y: l.shape = "RECTANGLE"; l.size_y = tam_y
    o = _obj(nome, l); o.location = (x, y, z); o.rotation_euler = Vector(dir_).to_track_quat("-Z", "Y").to_euler(); o.lightgroup = grupo
    o.visible_camera = False
    return o


def foco(x, y, z, energia, alvo, abertura=60, grupo="out", raio=0.05, cor=(1, 0.95, 0.85), mistura_=0.4, nome="foco"):
    l = bpy.data.lights.new(nome, "SPOT"); l.energy = energia; l.color = cor; l.shadow_soft_size = raio; l.spot_size = rad(abertura); l.spot_blend = mistura_
    o = _obj(nome, l); o.location = (x, y, z); o.rotation_euler = (Vector(alvo) - Vector((x, y, z))).to_track_quat("-Z", "Y").to_euler(); o.lightgroup = grupo
    return o


def grupo_luz(obj, grupo):
    """Põe as peças que brilham no grupo de luz certo."""
    for o in ([obj] + filhos(obj)): o.lightgroup = grupo
    return obj


def lampada(x, y, teto, fio=0.7, energia=35, raio=0.035, grupo="lamp"):
    """Lâmpada nua pendurada pelo fio. Devolve (grupo com pivô no teto, luz)."""
    g = vazio(x, y, teto, 0, "lampada")
    cil(0.05, 0.03, 0, 0, -0.015, M("breu"), pai=g); cil(0.004, fio, 0, 0, -fio / 2, M("breu"), lados=8, pai=g)
    torno([(0.012, 0.0), (0.022, 0.01), (0.022, 0.05), (0.012, 0.07)], 0, 0, -fio - 0.06, M("breu"), 14, g)
    b = bola(0.034, 0, 0, -fio - 0.09, luz_mat("bulbo", 60), sz=1.25, pai=g); b.lightgroup = grupo
    b.visible_shadow = False
    l = ponto(0, 0, -fio - 0.09, energia, grupo, raio); l.parent = g
    return g, l


# ── mundo e câmera ─────────────────────────────────────────────────
def mundo(forca, cor=(0.55, 0.6, 0.7)):
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new("mundo"); sc.world = w; w.use_nodes = True; w.lightgroup = "amb"
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (*cor, 1); bg.inputs["Strength"].default_value = forca


def camera(pos, alvo, lente, inclina, ir=45.0):
    """Câmera no alto do canto. A direção vem do alvo; a inclinação para baixo é fixa (graus)."""
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("cam"); c = _obj("cam", cd); c.location = pos
    d = Vector((alvo[0] - pos[0], alvo[1] - pos[1], 0)); d.normalize()
    d = Vector((d.x * math.cos(rad(inclina)), d.y * math.cos(rad(inclina)), -math.sin(rad(inclina))))
    c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cd.lens = lente; cd.sensor_width = 36; cd.clip_start = 0.03; cd.clip_end = 200; sc.camera = c
    if ir:
        l = ponto(pos[0] + d.x * 0.05, pos[1] + d.y * 0.05, pos[2] - 0.03, ir, "ir", 0.03, (1, 1, 1), "refletor"); l.visible_camera = False
    return c


def so_camera(o):
    """A peça aparece, mas não faz sombra nem segura a luz ambiente (teto: deixa o ambiente entrar por cima)."""
    o.visible_diffuse = False; o.visible_shadow = False; o.visible_glossy = False; o.visible_transmission = False
    return o


# ── casca do cômodo ────────────────────────────────────────────────
def casca(L, P, H, parede, piso, teto=True, rodape=True, buracos=(), moldura=True, rod_mat=None, perto=(1.3, 2.5)):
    """Paredes S (y=0), N (y=P), W (x=0), E (x=L), com vãos já abertos.
    buracos = [(parede, inicio, fim, z0, z1)] em metros ao longo da parede."""
    w = {}; calma(parede, perto=perto)
    for lado in "SNWE":
        comp = L if lado in "SN" else P
        fur = sorted([b[1:] for b in buracos if b[0] == lado])
        partes = []; x = 0.0
        for a, b_, z0, z1 in fur:
            if a > x: partes.append((x, a, 0, H))
            if z0 > 0: partes.append((a, b_, 0, z0))
            if z1 < H: partes.append((a, b_, z1, H))
            x = b_
        if x < comp: partes.append((x, comp, 0, H))
        g = vazio(nome="parede_" + lado)
        for a, b_, z0, z1 in partes:
            if lado == "S": caixa(b_ - a, 0.12, z1 - z0, (a + b_) / 2, -0.06, z0, parede, 0, pai=g)
            if lado == "N": caixa(b_ - a, 0.12, z1 - z0, (a + b_) / 2, P + 0.06, z0, parede, 0, pai=g)
            if lado == "W": caixa(0.12, b_ - a, z1 - z0, -0.06, (a + b_) / 2, z0, parede, 0, pai=g)
            if lado == "E": caixa(0.12, b_ - a, z1 - z0, L + 0.06, (a + b_) / 2, z0, parede, 0, pai=g)
        w[lado] = g
        if rodape:
            rm = rod_mat or M("escura_x")
            x = 0.0; tre = []
            for a, b_, z0, z1 in fur:
                if z0 <= 0.01:
                    if a - 0.09 > x: tre.append((x, a - 0.09))
                    x = b_ + 0.09
            if x < comp: tre.append((x, comp))
            for a, b_ in tre:
                c = (a + b_) / 2; t = b_ - a
                if lado == "S": caixa(t, 0.02, 0.17, c, 0.01, 0, rm, 0.004, pai=g)
                if lado == "N": caixa(t, 0.02, 0.17, c, P - 0.01, 0, rm, 0.004, pai=g)
                if lado == "W": caixa(0.02, t, 0.17, 0.01, c, 0, rm, 0.004, pai=g)
                if lado == "E": caixa(0.02, t, 0.17, L - 0.01, c, 0, rm, 0.004, pai=g)
    ch = caixa(L + 0.24, P + 0.24, 0.05, L / 2, P / 2, -0.05, piso, 0, nome="piso"); w["piso"] = ch
    if teto:
        t = caixa(L, P, 0.05, L / 2, P / 2, H, M("teto"), 0, nome="teto"); so_camera(t); w["teto"] = t
        if moldura:
            for (dx, dy, x, y) in ((L, 0.07, L / 2, P - 0.035), (L, 0.07, L / 2, 0.035), (0.07, P, 0.035, P / 2), (0.07, P, L - 0.035, P / 2)):
                caixa(dx, dy, 0.08, x, y, H - 0.08, M("escura_x"), 0.01)
    return w


# ── portas, janelas, quadros ───────────────────────────────────────
def porta(lado, pos, L, P, larg=0.88, alt=2.25, aberta=0.0, mat=None, bandeira=True, dobra=1, fundo=True, maca=True, luz=0.0):
    """Porta de almofadas com batente e bandeira de vidro, num vão já aberto na casca (vão = larg, alt + 0.42).
    aberta = graus (para dentro do cômodo). dobra = lado da dobradiça (+1/−1). Devolve {"g", "folha"}."""
    mat = mat or madeira("porta", (0.13, 0.075, 0.042), (0.065, 0.036, 0.02), rugos=0.5)
    r = {"S": 180, "N": 0, "W": 90, "E": -90}[lado]
    x, y = {"S": (pos, 0.0), "N": (pos, P), "W": (0.0, pos), "E": (L, pos)}[lado]
    g = vazio(x, y, 0, r, "porta")
    ht = alt + (0.42 if bandeira else 0.0)
    for s in (-1, 1): caixa(0.09, 0.17, ht + 0.09, s * (larg / 2 + 0.045), 0.05, 0, mat, 0.008, pai=g)
    caixa(larg + 0.24, 0.19, 0.1, 0, 0.045, ht, mat, 0.01, pai=g)
    if bandeira:
        caixa(larg, 0.12, 0.06, 0, 0.05, alt, mat, 0.004, pai=g)
        caixa(0.03, 0.05, 0.36, 0, 0.06, alt + 0.06, mat, 0, pai=g)
        plano(larg, 0.38, 0, 0.07, alt + 0.24, liso("vidro_noite", (0.05, 0.055, 0.065), 0.12, brilho=0.6) if not luz else luz_mat("vidro_aceso", luz, (1.0, 0.9, 0.75)), 90, 0, g).lightgroup = "out"
    la = []
    if fundo: la.append(caixa(larg + 0.1, 0.02, ht, 0, 0.9, 0, M("breu"), 0, pai=g))
    if fundo:                                                                          # do lado de lá também tem chão: sem ele, a porta aberta mostrava um triângulo claro
        la.append(caixa(larg + 0.14, 0.86, 0.012, 0, 0.47, -0.013, madeira("chao_porta", (0.10, 0.062, 0.038), (0.05, 0.030, 0.018), rugos=0.6), 0, pai=g))
        for s in (-1, 1): la.append(caixa(0.02, 0.8, ht, s * (larg / 2 + 0.06), 0.52, 0, M("breu"), 0, pai=g))
    piv = vazio(dobra * larg / 2, 0.02, 0, 0, "folha", g)
    f = folha_porta(larg, alt, mat, piv, -dobra, maca)
    piv.rotation_euler[2] = rad(aberta) * dobra
    return {"g": g, "folha": piv, "dobra": dobra, "fundo": la}


def folha_porta(larg, alt, mat, pai, s, maca=True):
    cx = s * larg / 2
    caixa(larg - 0.01, 0.03, alt - 0.02, cx, 0, 0.01, mat, 0.003, pai=pai)
    for px in (-1, 1): caixa(0.11, 0.045, alt - 0.02, cx + px * (larg / 2 - 0.06), 0, 0.01, mat, 0.006, pai=pai)
    for zz, hh in ((0.01, 0.2), (0.95, 0.13), (alt - 0.15, 0.14)): caixa(larg - 0.22, 0.041, hh, cx, 0, zz, mat, 0.006, pai=pai)
    caixa(0.09, 0.037, alt - 0.1, cx, 0, 0.05, mat, 0.006, pai=pai)
    for zz, hh in ((0.27, 0.62), (1.14, alt - 1.35)):
        for px in (-1, 1): caixa(larg / 2 - 0.21, 0.04, hh, cx + px * (larg / 4 - 0.03), 0, zz, mat, 0.016, pai=pai)
    if maca:
        for yy in (-1, 1):
            bola(0.03, cx + s * (larg / 2 - 0.06), yy * 0.06, 1.05, M("latao"), pai=pai); caixa(0.05, 0.012, 0.18, cx + s * (larg / 2 - 0.06), yy * 0.026, 0.96, M("latao"), 0.003, pai=pai)
    return pai


def corredor_atras(x0, lado, dy, ya, yb, forca, direta=True):
    """O pedaço do Corredor que aparece por uma porta aberta, na planta do quarto vizinho: assoalho, passadeira, papel e rodapé da parede da frente, fechado em volta.
    x0 = a face de lá da parede da porta; lado = +1 se ele fica para +x, −1 se para −x; dy = y do Corredor menos y do quarto. A luz é a da lâmpada dele, no
    grupo "out": apagar a do quarto não a apaga. direta=False: ela só bate na parede da frente, sem entrar no quarto."""
    c = lambda v: x0 + (v if lado > 0 else v - 1.5); fim = c(1.5 if lado > 0 else 0.0); ym, cy = (ya + yb) / 2, yb - ya; g = vazio(nome="corredor_atras")
    caixa(1.5, cy, 0.02, c(0.75), ym, -0.0205, textura("piso_cor", "old_wooden_floor_02", 2.0, (0.78, 0.62, 0.48), giro=90, rel=1.2, sujeira=0.45, suj_esc=0.9), 0, pai=g)
    caixa(0.02, cy, 3.1, fim + lado * 0.01, ym, 0, textura("papel_cor", "decrepit_wallpaper", 2.3, (0.98, 0.93, 0.83), rel=0.6, sujeira=0.4, suj_esc=0.8, desl=(0.3, 0.2, 0.1)), 0, pai=g)
    caixa(0.02, cy, 0.17, fim - lado * 0.01, ym, 0, M("escura_y"), 0.004, pai=g); caixa(1.7, cy, 0.02, c(0.75), ym, 3.1, M("breu"), 0, pai=g)
    for y in (ya, yb): caixa(1.7, 0.02, 3.1, c(0.75), y, 0, M("breu"), 0, pai=g)
    if ya < 0: caixa(0.02, -ya, 3.1, x0 + lado * 0.01, ya / 2, 0, M("breu"), 0, pai=g)
    tapete(c(0.75), 3.45 - dy, 0.82, 5.7, foto_mat("passadeira2", os.path.join(RAIZ, "build", "tex", "passadeira.png"), None, "UV", "FLAT", 1.15, rugos=0.98, rel=0.3), 0).parent = g
    l = ponto(c(0.75), 3.75 - dy, 2.55, forca, "out", 0.06, (1.0, 0.82, 0.6), "vizinho_luz") if direta else area(c(0.75), 3.75 - dy, 2.2, forca, (lado, 0, -0.55), 0.4, "out", (1.0, 0.82, 0.6), nome="vizinho_luz")
    l.parent = g; return g


def fora_mat(noite, cor, grupo, corte, vista="fora_noite.png"):
    """O que se vê pela janela: céu de lua, galhos, o telhado do vizinho (ou a vista própria do cômodo). O brilho médio é o mesmo do vidro liso. corte = (u0, v0, du, dv) na imagem."""
    nome = f"fora_{noite}_{grupo}_{corte}_{vista}"
    if nome in _mats: return _mats[nome]
    im = imagem(os.path.join(RAIZ, "build", "tex", vista)); lum = sum(_media(im)) / 3; m = bpy.data.materials.new("fora"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; N.clear(); o = N.new("ShaderNodeOutputMaterial"); e = N.new("ShaderNodeEmission")
    t = N.new("ShaderNodeTexImage"); t.image = im; t.extension = "EXTEND"; nt.links.new(coord(nt, "UV", (corte[2], corte[3], 1), (0, 0, 0), (corte[0], corte[1], 0)), t.inputs["Vector"]); nt.links.new(mistura(nt, t.outputs["Color"], tuple(c / lum for c in cor), 1.0), e.inputs["Color"])
    e.inputs["Strength"].default_value = noite; nt.links.new(e.outputs[0], o.inputs["Surface"]); _mats[nome] = m; return m


def janela(lado, pos, L, P, larg=1.0, alt=1.45, z=0.9, noite=0.02, cor_noite=(0.45, 0.52, 0.66), vidros=(2, 3), mat=None, grupo="out", fora=None, vista="fora_noite.png"):
    """Janela de guilhotina num vão já aberto na casca. noite = brilho do vidro (céu/poste lá fora). fora = pedaço de fora_noite.png que aparece no vidro."""
    mat = mat or madeira("esquadria", (0.17, 0.1, 0.06), (0.09, 0.05, 0.03), rugos=0.6)
    r = {"S": 180, "N": 0, "W": 90, "E": -90}[lado]
    x, y = {"S": (pos, 0.0), "N": (pos, P), "W": (0.0, pos), "E": (L, pos)}[lado]
    g = vazio(x, y, z, r, "janela")
    for s in (-1, 1): caixa(0.09, 0.17, alt + 0.1, s * (larg / 2 + 0.04), 0.05, -0.05, mat, 0.006, pai=g)
    caixa(larg + 0.26, 0.2, 0.08, 0, 0.045, alt, mat, 0.008, pai=g); caixa(larg + 0.24, 0.24, 0.05, 0, 0.03, -0.05, mat, 0.008, pai=g)
    nx, nz = vidros
    for i in range(1, nx): caixa(0.028, 0.035, alt, -larg / 2 + larg * i / nx, 0.07, 0, mat, 0.003, pai=g)
    for k in range(1, nz): caixa(larg, 0.035, 0.045 if k == nz // 2 + nz % 2 else 0.028, 0, 0.07, alt * k / nz - 0.014, mat, 0.003, pai=g)
    pl = plano(larg, alt, 0, 0.1, alt / 2, luz_mat(f"ceu_{noite}_{grupo}", noite, cor_noite), 90, 0, g, "vidraca"); pl.lightgroup = grupo
    if fora: pl.data.materials[0] = fora_mat(noite, cor_noite, grupo, fora, vista)
    pl.visible_shadow = False
    return g


def quadro(x, y, z, larg, alt, rz, img=None, mold="escura", esp=0.035, torto=0.0, mat_img=None, vidro_=False):
    """Quadro centrado em (x, y, z); a frente é −Y girada por rz."""
    g = vazio(x, y, z, rz, "quadro"); m = M(mold); e = 0.045 if larg > 0.3 else 0.03
    gi = vazio(0, 0, 0, 0, "gira", g); gi.rotation_euler[1] = rad(torto)
    for s in (-1, 1):
        caixa(e, esp, alt + 2 * e, s * (larg / 2 + e / 2), 0, -alt / 2 - e, m, 0.008, pai=gi); caixa(larg, esp, e, 0, 0, (alt / 2 if s > 0 else -alt / 2 - e), m, 0.008, pai=gi)
    caixa(larg, 0.01, alt, 0, 0.012, -alt / 2, M("breu"), 0, pai=gi)
    mi = mat_img or (foto_mat("img_" + os.path.basename(img), img, rugos=0.3) if img else M("papel"))
    plano(larg, alt, 0, -0.003, 0, mi, 90, 0, gi, "imagem")
    return g


def cortina(x0, x1, y, topo, alt, mat, prega=0.14, fundo=0.08, pai=None, nome="cortina", semente=1, abre=1.0, franz=0.0):
    """Cortina pesada de pregas irregulares. abre < 1 junta o pano no lado x0."""
    rnd = random.Random(semente); L = x1 - x0; n = max(3, int(L / prega)); fas = [rnd.uniform(-0.5, 0.5) for _ in range(n + 3)]

    def f(u, v):
        s = u * n; i = int(s); t = s - i
        am = fundo * (0.55 + 0.45 * v) * (1 + 0.35 * fas[i % len(fas)] * (1 - t) + 0.35 * fas[(i + 1) % len(fas)] * t)
        x = x0 + L * abre * u + 0.02 * math.sin(9 * v + 5 * u) * v
        return (x, y + am * 0.5 * math.sin(2 * math.pi * s + fas[i % len(fas)] * 0.8 * v), topo - alt * v)
    return grade(nome, max(24, n * 14), 14, f, mat, pai, 0.008)


def tapete(x, y, larg, comp, mat, rz=0, z=0.006, onda=0.004, semente=3, dobra=None):
    rnd = random.Random(semente); a, b = rnd.uniform(0, 6), rnd.uniform(0, 6)
    g = vazio(x, y, z, rz, "tapete")

    def f(u, v):
        px, py = (u - 0.5) * larg, (v - 0.5) * comp
        h = onda * (math.sin(px * 5 + a) * math.sin(py * 4 + b) + 1)
        if dobra: px, py, h = dobra(u, v, px, py, h)
        return (px, py, h)
    grade("pano_tapete", 90, 70, f, mat, g, 0.012)
    return g


def flor_seca(x, y, z, viva=False, n=9, semente=11, pai=None, esc=1.0):
    """Ramo num vaso: viva = viçosa (1979); seca = escura e caída."""
    rnd = random.Random(semente); g = vazio(x, y, z, 0, "flores", pai)
    talo = liso("talo_v", (0.12, 0.2, 0.07), 0.8) if viva else liso("talo_s", (0.09, 0.06, 0.035), 0.95)
    pet = liso("petala_v", (0.85, 0.8, 0.76), 0.7) if viva else liso("petala_s", (0.16, 0.1, 0.06), 0.95)
    folha = liso("folha_v", (0.1, 0.2, 0.06), 0.6) if viva else liso("folha_s", (0.12, 0.08, 0.045), 0.95)
    for k in range(n):
        a = 2 * math.pi * k / n + rnd.uniform(-0.3, 0.3); ab = rnd.uniform(0.25, 0.75) if viva else rnd.uniform(0.7, 1.35); c = rnd.uniform(0.2, 0.32) * esc
        pts = []; p = Vector((math.cos(a) * 0.02, math.sin(a) * 0.02, 0)); ang = 0.1
        for i in range(6):
            pts.append(tuple(p)); ang += ab * (0.18 if viva else 0.42); p = p + Vector((math.cos(a) * math.sin(ang), math.sin(a) * math.sin(ang), math.cos(ang))) * c / 5
        tubo(pts, 0.003 * esc, talo, g)
        q = Vector(pts[-1])
        if viva:
            for j in range(9):
                b = 2 * math.pi * j / 9; r = 0.022 * esc
                bola(0.018 * esc, q.x + math.cos(b) * r, q.y + math.sin(b) * r, q.z + 0.006 * (j % 3), pet, sz=0.6, pai=g, seg=10)
            bola(0.017 * esc, q.x, q.y, q.z + 0.012, pet, pai=g, seg=10)
        else:
            for j in range(5):
                b = 2 * math.pi * j / 5; bola(0.012 * esc, q.x + math.cos(b) * 0.01, q.y + math.sin(b) * 0.01, q.z - 0.012, pet, sx=0.6, sy=0.6, sz=1.7, pai=g, seg=8)
        for j in range(2):
            i = 2 + j; w = Vector(pts[i]); b = a + rnd.uniform(-1.3, 1.3)
            fo = plano(0.045 * esc, 0.018 * esc, w.x + math.cos(b) * 0.02, w.y + math.sin(b) * 0.02, w.z, folha, rnd.uniform(-50, 50), math.degrees(b), g, ry=rnd.uniform(-50, 50))
    return g


# ── mudanças reversíveis (anomalias) ───────────────────────────────
def _segura():
    """O que a montagem do cômodo criou e ainda não está em objeto nenhum (um material guardado para uma cena de mais tarde) não pode ir embora na faxina."""
    for col in (bpy.data.materials, bpy.data.meshes, bpy.data.images, bpy.data.curves, bpy.data.hair_curves, bpy.data.node_groups, bpy.data.textures):
        for b in col:
            if not b.users: b.use_fake_user = True


def faxina():
    """Solta da memória o que só a cena que acabou usava: malhas, cabelos, materiais e fotos das figuras. O que os ajudantes guardam para usar de novo (_mats, _imgs, _modelos) fica.
    Sem isto, cada figura carregada continuava ocupando lugar, e um cômodo com muitas delas passava de 5 GB."""
    for b in [*_mats.values(), *_imgs.values(), *(me for pecas, *_ in _modelos.values() for _, me, _ in pecas)]:
        try: b.use_fake_user = True
        except ReferenceError: pass
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)


class Muda:
    """Guarda o que mudou para desfazer exatamente."""
    def __init__(s): s.lista = []; s.novas = False; s.nomes = set(); s.criou = []; _segura()

    def tocados(s):
        """Os nomes de tudo o que foi escondido, movido ou criado desde a última vez que se desfez."""
        return s.nomes | {o.name for g in s.criou for o in [g] + filhos(g)}

    def _g(s, f): s.lista.append(f)

    def mover(s, o, d=(0, 0, 0), giro=(0, 0, 0), abs_=False):
        s.nomes |= {x.name for x in [o] + filhos(o)}; l, r = o.location.copy(), o.rotation_euler.copy(); s._g(lambda: (setattr(o, "location", l), setattr(o, "rotation_euler", r)))
        o.location = Vector(d) if abs_ else o.location + Vector(d)
        o.rotation_euler = Euler([r[i] + rad(giro[i]) for i in range(3)])

    def escala(s, o, e):
        s.nomes |= {x.name for x in [o] + filhos(o)}; a = o.scale.copy(); s._g(lambda: setattr(o, "scale", a)); o.scale = e

    def esconder(s, *objs):
        for g in objs:
            for o in [g] + filhos(g):
                a = o.hide_render; s._g(lambda o=o, a=a: setattr(o, "hide_render", a)); o.hide_render = True; s.nomes.add(o.name)

    def mostrar(s, *objs):
        for g in objs:
            for o in [g] + filhos(g):
                a = o.hide_render; s._g(lambda o=o, a=a: setattr(o, "hide_render", a)); o.hide_render = False; s.nomes.add(o.name)

    def luz(s, o, energia):
        a = o.data.energy; s._g(lambda: setattr(o.data, "energy", a)); o.data.energy = energia

    def material(s, o, m, i=0):
        a = o.data.materials[i]; s._g(lambda: o.data.materials.__setitem__(i, a)); o.data.materials[i] = m

    def novo(s, *objs):
        """Peças criadas só para esta anomalia: somem no fim."""
        s.novas = True; s.criou += objs
        for g in objs:
            def tira(g=g):
                try: l = filhos(g) + [g]
                except ReferenceError: return                                            # já saiu junto com outra peça
                for o in l: bpy.data.objects.remove(o, do_unlink=True)
            s._g(tira)
        return objs[0] if len(objs) == 1 else objs

    def desfazer(s):
        for f in reversed(s.lista): f()
        s.lista = []; s.nomes = set(); s.criou = []
        if s.novas: s.novas = False; faxina()


def esconde(*objs):
    for g in objs:
        for o in [g] + filhos(g): o.hide_render = True


def mostra(*objs):
    for g in objs:
        for o in [g] + filhos(g): o.hide_render = False


def historia(G):
    """Cenas em arquivo próprio: lore_<comodo>.py (a história da casa), novas_<comodo>.py (rodada 7), r8_<comodo>.py (rodada 8) e r9_<comodo>.py (rodada 9), cada um com ANOM, NOITES, QUADROS, PODE, SO_LUZ.
    O cômodo chama historia(globals()) na última linha, e elas entram junto com as dele."""
    import importlib
    com = G["__name__"].replace("comodo_", "")
    for nome in ("lore_" + com, "novas_" + com, "r8_" + com, "r9_" + com):
        if not os.path.isfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), nome + ".py")): continue
        m = importlib.import_module(nome)
        for d in ("ANOM", "NOITES", "QUADROS", "SO_LUZ"): G.setdefault(d, {}).update(getattr(m, d, {}))
        G["PODE"] = [*G.get("PODE", []), *getattr(m, "PODE", [])]
    if os.path.isfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sutis.py")): importlib.import_module("sutis").registra(G, com)
