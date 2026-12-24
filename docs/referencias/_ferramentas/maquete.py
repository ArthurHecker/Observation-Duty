"""Maquetes 3D dos cômodos (referência de design, NÃO é o jogo).
blender -b --factory-startup -P maquete.py -- <comodo> <saida.png> [ela]
comodos: sala cozinha corredor vo davi porao
"""
import bpy, math, sys, random
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:]
ROOM, OUT = ARGS[0], ARGS[1]
ELA = "ela" in ARGS[2:]
EMPE = "empe" in ARGS[2:]
ANO79 = "1979" in ARGS[2:]
PORTRAITS = ARGS[ARGS.index("--fotos") + 1].split(",") if "--fotos" in ARGS else []
TEX = ARGS[ARGS.index("--tex") + 1] if "--tex" in ARGS else ""
PITCH = float(ARGS[ARGS.index("--pitch") + 1]) if "--pitch" in ARGS else 40.0
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


# ── materiais ──────────────────────────────────────────────────────
def mat(name, col, rough=0.7, metal=0.0, emit=None, es=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = es
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha; m.blend_method = "BLEND"
    return m


def _mix(nt, a, b, fac, mode="MULTIPLY"):
    m = nt.nodes.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = mode
    m.inputs[0].default_value = fac
    nt.links.new(a, m.inputs[6]); nt.links.new(b, m.inputs[7])
    return m.outputs[2]


def wood(name, c1, c2, plank_w=0.16, plank_l=1.8, rot90=False, rough=0.55):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    bsdf = N["Principled BSDF"]; bsdf.inputs["Roughness"].default_value = rough
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping")
    if rot90: mp.inputs["Rotation"].default_value[2] = math.pi / 2
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    br = N.new("ShaderNodeTexBrick"); br.offset = 0.37
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Color1"].default_value = (*c1, 1); br.inputs["Color2"].default_value = (*c2, 1)
    br.inputs["Mortar"].default_value = (0.02, 0.015, 0.01, 1); br.inputs["Mortar Size"].default_value = 0.004
    br.inputs["Brick Width"].default_value = plank_l; br.inputs["Row Height"].default_value = plank_w
    L.new(mp.outputs["Vector"], br.inputs["Vector"])
    wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 5; wv.inputs["Distortion"].default_value = 9
    wv.inputs["Detail"].default_value = 3
    L.new(mp.outputs["Vector"], wv.inputs["Vector"])
    col = _mix(nt, br.outputs["Color"], wv.outputs["Color"], 0.35)
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    col = _mix(nt, col, nz.outputs["Color"], 0.25)
    L.new(col, bsdf.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35
    L.new(br.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def wallpaper(name, c1, c2, stains=0.3):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    bsdf = N["Principled BSDF"]; bsdf.inputs["Roughness"].default_value = 0.85
    tc = N.new("ShaderNodeTexCoord")
    wv = N.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 9; wv.inputs["Distortion"].default_value = 0.6
    L.new(tc.outputs["Object"], wv.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (*c1, 1); ramp.color_ramp.elements[1].color = (*c2, 1)
    L.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 8
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    st = N.new("ShaderNodeValToRGB"); st.color_ramp.elements[0].position = 0.45; st.color_ramp.elements[1].position = 0.62
    st.color_ramp.elements[0].color = (0.25, 0.22, 0.18, 1); st.color_ramp.elements[1].color = (1, 1, 1, 1)
    L.new(nz.outputs["Fac"], st.inputs["Fac"])
    L.new(_mix(nt, ramp.outputs["Color"], st.outputs["Color"], stains), bsdf.inputs["Base Color"])
    return m


def ground(name, c1, c2, scale=3.0, voronoi=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    bsdf = N["Principled BSDF"]; bsdf.inputs["Roughness"].default_value = 0.95
    tc = N.new("ShaderNodeTexCoord")
    t = N.new("ShaderNodeTexVoronoi" if voronoi else "ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale
    L.new(tc.outputs["Object"], t.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (*c1, 1); ramp.color_ramp.elements[1].color = (*c2, 1)
    L.new(t.outputs["Distance" if voronoi else "Fac"], ramp.inputs["Fac"]); L.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6
    L.new(t.outputs["Distance" if voronoi else "Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def stone(name="pedra"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.95
    tc = N.new("ShaderNodeTexCoord")
    v = N.new("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = 3.2
    L.new(tc.outputs["Object"], v.inputs["Vector"])
    rp = N.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = 0.008; rp.color_ramp.elements[1].position = 0.05
    rp.color_ramp.elements[0].color = (0.07, 0.065, 0.06, 1); rp.color_ramp.elements[1].color = (0.2, 0.19, 0.17, 1)
    L.new(v.outputs["Distance"], rp.inputs["Fac"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    L.new(_mix(nt, rp.outputs["Color"], nz.outputs["Color"], 0.6), b.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8
    L.new(rp.outputs["Color"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def img_mat(path, rough=0.45):
    m = bpy.data.materials.new("foto"); m.use_nodes = True; N = m.node_tree.nodes
    tx = N.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path)
    m.node_tree.links.new(tx.outputs["Color"], N["Principled BSDF"].inputs["Base Color"])
    N["Principled BSDF"].inputs["Roughness"].default_value = rough
    return m


def stain_mat(name="mancha", dens=0.5, col=(0.02, 0.017, 0.014)):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 1
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 10
    L.new(tc.outputs["Generated"], nz.inputs["Vector"])
    gr = N.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
    mp = N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (-0.5, -0.5, 0); mp.inputs["Scale"].default_value = (2, 2, 2)
    L.new(tc.outputs["Generated"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], gr.inputs["Vector"])
    mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY"
    L.new(nz.outputs["Fac"], mx.inputs[0]); L.new(gr.outputs["Fac"], mx.inputs[1])
    rp = N.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = 0.12 - dens * 0.08; rp.color_ramp.elements[1].position = 0.2
    L.new(mx.outputs[0], rp.inputs["Fac"]); L.new(rp.outputs["Color"], b.inputs["Alpha"])
    m.blend_method = "BLEND"; m.shadow_method = "NONE"
    return m


M = dict(
    dark_wood=wood("madeira_escura", (0.16, 0.09, 0.05), (0.12, 0.07, 0.04), 0.1, 0.9, rough=0.5),
    floor=wood("piso", (0.30, 0.19, 0.11), (0.21, 0.13, 0.07)),
    iron=mat("ferro", (0.06, 0.06, 0.06), 0.45, 0.8),
    white=mat("pano_branco", (0.78, 0.76, 0.72), 0.9),
    cloth=mat("tecido", (0.28, 0.24, 0.2), 0.95),
    leather=mat("couro", (0.08, 0.06, 0.05), 0.4),
    mattress=ground("colchao", (0.25, 0.2, 0.14), (0.62, 0.58, 0.5), 2.2),
    ceiling=mat("teto", (0.55, 0.53, 0.5), 0.9),
    glass=mat("vidro", (0.6, 0.65, 0.7), 0.05, alpha=0.25),
    night=mat("noite_janela", (0.02, 0.02, 0.03), 1.0, emit=(0.45, 0.5, 0.6), es=0.1),
    flame=mat("chama", (1, 0.6, 0.2), 1.0, emit=(1.0, 0.55, 0.2), es=18),
    bulb=mat("lampada", (1, 0.9, 0.7), 1.0, emit=(1.0, 0.85, 0.6), es=25),
    clay=mat("barro", (0.42, 0.24, 0.14), 0.9),
    porcelain=mat("porcelana", (0.8, 0.8, 0.78), 0.25),
    skin=mat("pele", (0.62, 0.58, 0.55), 0.6),
    hair=mat("cabelo", (0.55, 0.55, 0.53), 0.9),
    hair_d=mat("cabelo_escuro", (0.16, 0.16, 0.15), 0.9),
    black=mat("breu", (0.005, 0.005, 0.005), 1.0),
    stain=stain_mat(),
    paper=mat("papel", (0.8, 0.78, 0.7), 0.9),
)


# ── primitivas e grupos ────────────────────────────────────────────
def _fin(o, m, bev):
    if bev:
        b = o.modifiers.new("bv", "BEVEL"); b.width = bev; b.segments = 2; b.limit_method = "ANGLE"
    o.data.materials.append(m)
    return o


def box(dx, dy, dz, x, y, z, m, bev=0.006, rz=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + dz / 2))
    o = bpy.context.object; o.scale = (dx, dy, dz); o.rotation_euler[2] = math.radians(rz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _fin(o, m, bev)


def cyl(r, h, x, y, z, m, axis="Z", v=20, bev=0.0, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=v, location=(x, y, z))
    else:
        bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=h, vertices=v, location=(x, y, z))
    o = bpy.context.object
    if axis == "X": o.rotation_euler[1] = math.pi / 2
    if axis == "Y": o.rotation_euler[0] = math.pi / 2
    return _fin(o, m, bev)


def sph(r, x, y, z, m, sx=1, sy=1, sz=1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, z), segments=24, ring_count=12)
    o = bpy.context.object; o.scale = (sx, sy, sz)
    bpy.ops.object.shade_smooth()
    return _fin(o, m, 0)


def plane(w, h, x, y, z, m, rx=90, rz=0):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z))
    o = bpy.context.object; o.scale = (w, h, 1)
    o.rotation_euler = (math.radians(rx), 0, math.radians(rz))
    return _fin(o, m, 0)


class G:
    """Grupo de peças com posição e giro próprios (móvel)."""
    def __init__(s, x, y, rz=0, z=0):
        bpy.ops.object.empty_add(location=(x, y, z)); s.e = bpy.context.object
        s.e.rotation_euler[2] = math.radians(rz)

    def add(s, o):
        loc = o.location.copy(); o.parent = s.e; o.location = loc; return o

    def sub(s, x, y, z, rx=0, ry=0, rz=0):
        c = G.__new__(G); bpy.ops.object.empty_add(location=(0, 0, 0)); c.e = bpy.context.object
        c.e.parent = s.e; c.e.location = (x, y, z); c.e.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
        return c

    def box(s, *a, **k): return s.add(box(*a, **k))
    def cyl(s, *a, **k): return s.add(cyl(*a, **k))
    def sph(s, *a, **k): return s.add(sph(*a, **k))
    def plane(s, *a, **k): return s.add(plane(*a, **k))


def cut(target, dx, dy, dz, x, y, z):
    c = box(dx, dy, dz, x, y, z, M["black"], bev=0)
    c.display_type = "WIRE"; c.hide_render = True
    b = target.modifiers.new("furo", "BOOLEAN"); b.object = c; b.operation = "DIFFERENCE"; b.solver = "EXACT"
    return c


# ── móveis ─────────────────────────────────────────────────────────
def sofa(x, y, rz, m=M["leather"], w=2.0):
    g = G(x, y, rz)
    g.box(w, 0.85, 0.42, 0, 0, 0.0, m, 0.03)
    g.box(w, 0.22, 0.5, 0, 0.32, 0.42, m, 0.04)
    for sx in (-1, 1): g.box(0.18, 0.85, 0.62, sx * (w / 2 - 0.09), 0, 0.0, m, 0.04)
    for i in range(3): g.box(w / 3 - 0.08, 0.62, 0.12, (i - 1) * w / 3, -0.06, 0.42, m, 0.04)
    for sx in (-1, 1): g.box(0.12, 0.02, 0.18, sx * 0.4, -0.12, 0.85, M["white"], 0)   # toalhinhas
    return g


def armchair(x, y, rz, m=M["cloth"]):
    g = G(x, y, rz)
    g.box(0.8, 0.8, 0.42, 0, 0, 0, m, 0.03); g.box(0.8, 0.18, 0.62, 0, 0.31, 0.42, m, 0.04)
    for sx in (-1, 1): g.box(0.14, 0.8, 0.6, sx * 0.33, 0, 0, m, 0.04)
    g.box(0.28, 0.02, 0.22, 0, 0.2, 0.95, M["white"], 0)
    return g


def table(x, y, rz, w=1.3, d=0.8, h=0.76, m=M["dark_wood"], cloth=False):
    g = G(x, y, rz)
    g.box(w, d, 0.04, 0, 0, h - 0.04, m, 0.01)
    for sx in (-1, 1):
        for sy in (-1, 1): g.box(0.06, 0.06, h - 0.04, sx * (w / 2 - 0.06), sy * (d / 2 - 0.06), 0, m, 0.005)
    if cloth: g.box(w + 0.2, d + 0.2, 0.01, 0, 0, h, M["white"], 0.004)
    return g


def chair(x, y, rz, m=M["dark_wood"]):
    g = G(x, y, rz)
    g.box(0.44, 0.42, 0.04, 0, 0, 0.44, m, 0.005)
    for sx in (-1, 1):
        for sy in (-1, 1): g.box(0.04, 0.04, 0.44, sx * 0.19, sy * 0.18, 0, m, 0)
        g.box(0.04, 0.04, 0.52, sx * 0.19, 0.18, 0.48, m, 0)
    for k in range(3): g.box(0.38, 0.03, 0.05, 0, 0.18, 0.62 + k * 0.13, m, 0)
    return g


def cabinet(x, y, rz, w=1.0, d=0.45, h=1.9, m=M["dark_wood"], glass=True, plates=True):
    g = G(x, y, rz)
    g.box(w, d, h, 0, 0, 0, m, 0.01); g.box(w + 0.06, d + 0.04, 0.06, 0, 0, h, m, 0.01)
    if glass:
        g.box(w - 0.12, 0.01, h - 0.9, 0, -d / 2 - 0.006, 0.8, M["black"], 0)
        for k in range(3): g.box(w - 0.14, 0.3, 0.015, 0, -0.05, 0.85 + k * 0.32, m, 0)
        if plates:
            for k in range(3):
                for i in range(4): g.cyl(0.08, 0.01, -0.33 + i * 0.22, -0.18, 0.98 + k * 0.32, M["porcelain"], axis="Y")
        g.box(w - 0.12, 0.01, h - 0.9, 0, -d / 2 - 0.012, 0.8, M["glass"], 0)
    return g


def clock(x, y, rz):
    g = G(x, y, rz)
    g.box(0.5, 0.3, 2.05, 0, 0, 0, M["dark_wood"], 0.01); g.box(0.58, 0.34, 0.1, 0, 0, 2.05, M["dark_wood"], 0.01)
    g.cyl(0.17, 0.02, 0, -0.16, 1.75, M["porcelain"], axis="Y")
    g.box(0.3, 0.01, 0.9, 0, -0.155, 0.55, M["black"], 0)
    g.cyl(0.07, 0.01, 0, -0.17, 0.7, M["iron"], axis="Y"); g.box(0.012, 0.01, 0.5, 0, -0.17, 0.75, M["iron"], 0)
    return g


def frame(x, y, z, w, h, rz, img=None):
    g = G(x, y, rz, z)
    g.box(w + 0.08, 0.03, h + 0.08, 0, 0, -(h + 0.08) / 2, M["dark_wood"], 0.004)
    g.plane(w, h, 0, -0.017, 0, img_mat(img) if img else M["paper"], rx=90)
    return g


def door(x, y, rz, w=0.9, h=2.3, ajar=False):
    g = G(x, y, rz)
    g.box(w + 0.16, 0.06, h + 0.08, 0, 0, 0, M["dark_wood"], 0.005)
    if ajar:
        g.box(w, 0.07, h, 0, 0.0, 0.0, M["black"], 0)
        p = g.box(w, 0.05, h, 0, 0, 0, M["dark_wood"], 0.004); p.location.x -= 0.0
        p.rotation_euler[2] = math.radians(-25); p.location.y -= 0.2; p.location.x -= 0.04
    else:
        g.box(w, 0.08, h, 0, -0.01, 0, M["dark_wood"], 0.004)
        for zz in (0.35, 1.3):
            g.box(w - 0.3, 0.1, 0.75, 0, -0.012, zz, wood("almofada", (0.13, 0.08, 0.04), (0.1, 0.06, 0.03)), 0.01)
        g.sph(0.03, w / 2 - 0.1, -0.07, 1.05, M["iron"])
    g.box(w + 0.16, 0.06, 0.4, 0, 0, h + 0.06, M["dark_wood"], 0.005)     # bandeira
    g.box(w, 0.07, 0.3, 0, 0, h + 0.1, M["night"], 0)
    return g


def window(wall, x, y, rz, w=1.1, h=1.4, z=0.9, curtains=True):
    cut(wall, w, 0.6, h, x, y, z) if wall else None
    g = G(x, y, rz, z)
    g.box(w, 0.04, h, 0, 0.15, 0, M["night"], 0)
    for k in (-1, 0, 1): g.box(0.04, 0.08, h, k * w / 2, 0, 0, M["dark_wood"], 0)
    g.box(w, 0.08, 0.04, 0, 0, h / 2, M["dark_wood"], 0); g.box(w + 0.1, 0.12, 0.05, 0, -0.03, 0, M["dark_wood"], 0)
    g.box(w, 0.08, 0.04, 0, 0, h - 0.02, M["dark_wood"], 0)
    if curtains:
        for sx in (-1, 1):
            c = g.box(0.35, 0.05, h + 0.45, sx * (w / 2 + 0.05), -0.12, -0.25, M["cloth"], 0.02)
            d = c.modifiers.new("onda", "DISPLACE"); t = bpy.data.textures.new("ondas", "WOOD"); t.noise_scale = 0.05
            d.texture = t; d.strength = 0.05
            c.modifiers.new("sub", "SUBSURF").levels = 2
            c.modifiers.move(1, 0) if len(c.modifiers) > 2 else None
    return g


def pendant(x, y, z_ceil, drop=0.7, energy=40, col=(1.0, 0.82, 0.6)):
    cyl(0.005, drop, x, y, z_ceil - drop / 2, M["black"])
    sph(0.032, x, y, z_ceil - drop - 0.04, M["bulb"])
    bpy.ops.object.light_add(type="POINT", location=(x, y, z_ceil - drop - 0.12))
    l = bpy.context.object.data; l.energy = energy; l.color = col; l.shadow_soft_size = 0.08
    return l


def lamp_light(x, y, z, energy, col=(1.0, 0.7, 0.4), size=0.05):
    bpy.ops.object.light_add(type="POINT", location=(x, y, z))
    l = bpy.context.object.data; l.energy = energy; l.color = col; l.shadow_soft_size = size
    return l


def candle(g, x, y, z, h=0.18):
    g.cyl(0.018, h, x, y, z + h / 2, M["white"], v=10)
    g.sph(0.012, x, y, z + h + 0.02, M["flame"], sz=1.8)


def iron_bed(x, y, rz, w=1.4, l=2.0, stain=False, small=False):
    g = G(x, y, rz)
    hh = 1.2 if not small else 0.9
    for sx in (-1, 1):
        g.cyl(0.025, hh, sx * w / 2, l / 2, hh / 2, M["iron"], v=10)
        g.cyl(0.025, 0.8, sx * w / 2, -l / 2, 0.4, M["iron"], v=10)
    for k in range(7): g.cyl(0.012, hh - 0.3, -w / 2 + (k + 1) * w / 8, l / 2, (hh - 0.3) / 2 + 0.2, M["iron"], v=8)
    g.cyl(0.02, w, 0, l / 2, hh, M["iron"], axis="X", v=10); g.cyl(0.02, w, 0, -l / 2, 0.8, M["iron"], axis="X", v=10)
    g.box(w, l, 0.06, 0, 0, 0.36, M["iron"], 0)
    g.box(w - 0.05, l - 0.05, 0.2, 0, 0, 0.42, M["mattress"], 0.05)
    if stain:
        g.plane(0.9, 0.7, 0.05, 0.1, 0.63, M["stain"], rx=0)
    return g


def rocking_chair(x, y, rz):
    g = G(x, y, rz)
    m = M["dark_wood"]
    g.box(0.5, 0.48, 0.04, 0, 0, 0.42, m, 0.005)
    for sx in (-1, 1):
        g.box(0.04, 0.04, 0.42, sx * 0.22, -0.2, 0.02, m, 0); g.box(0.04, 0.04, 1.05, sx * 0.22, 0.22, 0.02, m, 0)
        bpy.ops.curve.primitive_bezier_curve_add()
        c = bpy.context.object; c.data.bevel_depth = 0.028; c.data.dimensions = "3D"
        p = c.data.splines[0].bezier_points
        for q in p: q.handle_left_type = q.handle_right_type = "FREE"
        p[0].co = (sx * 0.22, -0.5, 0.12); p[0].handle_left = (sx * 0.22, -0.6, 0.2); p[0].handle_right = (sx * 0.22, -0.25, 0.0)
        p[1].co = (sx * 0.22, 0.5, 0.12); p[1].handle_left = (sx * 0.22, 0.25, 0.0); p[1].handle_right = (sx * 0.22, 0.6, 0.2)
        c.data.materials.append(m); g.add(c)
    for k in range(5): g.box(0.03, 0.02, 0.55, -0.16 + k * 0.08, 0.22, 0.48, m, 0)
    g.box(0.5, 0.04, 0.06, 0, 0.22, 1.05, m, 0.005)
    g.box(0.36, 0.3, 0.06, 0, 0.0, 0.46, M["white"], 0.01)
    return g


def oratorio(x, y, rz):
    g = G(x, y, rz)
    table_g = g
    g.box(0.9, 0.45, 0.8, 0, 0, 0, M["dark_wood"], 0.01)
    g.box(0.96, 0.5, 0.01, 0, 0, 0.8, M["white"], 0)
    g.box(0.5, 0.3, 0.6, 0, 0.05, 0.81, M["dark_wood"], 0.01)
    g.box(0.42, 0.02, 0.5, 0, -0.1, 0.86, M["black"], 0)
    for i, sx in enumerate((-0.12, 0, 0.12)):
        g.cyl(0.035, 0.22, sx, -0.02, 0.92 + (0.03 if i == 1 else 0), M["porcelain"], v=12, r2=0.025)
        g.sph(0.028, sx, -0.02, 1.07 + (0.03 if i == 1 else 0), M["porcelain"])
    for k in range(6): candle(g, -0.4 + k * 0.16, -0.16, 0.81, 0.08 + 0.05 * random.random())
    g.box(0.06, 0.01, 0.26, 0, 0.18, 1.48, M["dark_wood"], 0); g.box(0.18, 0.01, 0.05, 0, 0.18, 1.62, M["dark_wood"], 0)
    return g


def wardrobe(x, y, rz, w=1.1, h=1.9):
    g = G(x, y, rz)
    g.box(w, 0.55, h, 0, 0, 0, M["dark_wood"], 0.01); g.box(w + 0.06, 0.6, 0.08, 0, 0, h, M["dark_wood"], 0.01)
    g.box(0.01, 0.01, h - 0.2, 0, -0.28, 0.1, M["black"], 0)
    for sx in (-1, 1): g.sph(0.02, sx * 0.06, -0.29, 1.0, M["iron"])
    return g


def figure_ela(x, y, rz, tilt=48):
    """A velha: alta demais (~2,2 m), magra, camisola branca, cabeça tombada de lado,
    cabelo grisalho escuro caindo reto sobre o rosto, braços compridos até abaixo do joelho."""
    g = G(x, y, rz)
    g.cyl(0.25, 1.05, 0, 0, 0.525, M["white"], v=28, r2=0.16)             # saia da camisola
    g.cyl(0.16, 0.55, 0, 0, 1.32, M["white"], v=24, r2=0.13)              # tronco magro
    g.sph(0.15, 0, 0, 1.6, M["white"], sx=1.35, sy=0.7, sz=0.45)          # ombros ossudos
    for sx in (-1, 1):
        g.cyl(0.024, 1.08, sx * 0.21, -0.01, 1.06, M["skin"], v=10)        # braços compridos demais
        g.sph(0.036, sx * 0.21, -0.01, 0.47, M["skin"], sx=0.6, sz=2.0)    # mãos abaixo do joelho
    h = g.sub(0.0, 0.0, 1.66, 0, tilt, 0)                                 # pescoço e cabeça tombam juntos
    h.cyl(0.032, 0.24, 0, 0, 0.12, M["skin"], v=10)
    h.sph(0.1, 0, -0.01, 0.33, M["skin"], sx=0.9, sy=1.0, sz=1.25)
    h.sph(0.11, 0, 0.01, 0.37, M["hair_d"], sx=0.95, sy=1.0, sz=1.1)
    hx = 0.33 * math.sin(math.radians(tilt)); hz = 1.66 + 0.33 * math.cos(math.radians(tilt))
    for k in range(16):                                                   # cabelo cai reto, com a gravidade
        ox = hx + (k - 7.5) * 0.017; ln = 0.55 + 0.25 * random.random()
        g.box(0.016, 0.02, ln, ox, -0.085 - 0.01 * random.random(), hz + 0.02 - ln, M["hair_d"], 0)
    return g


# ── texturas tiradas da foto (quarto da Vó) ────────────────────────
def img_tex(name, file, size=(1.0, 1.0), proj="BOX", coords="Object", rough=0.85, gain=1.0, stains=0.0,
            alpha=False, tint=(1, 1, 1)):
    """Imagem repetida pelo objeto (size = metros por repetição). stains = manchas de mofo/umidade por cima."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / size[0], 1 / size[1], 1 / size[1])
    L.new(tc.outputs[coords], mp.inputs["Vector"])
    tx = N.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(f"{TEX}/{file}")
    tx.projection = proj; tx.projection_blend = 0.25 if proj == "BOX" else 0
    L.new(mp.outputs["Vector"], tx.inputs["Vector"])
    col = tx.outputs["Color"]
    g = N.new("ShaderNodeMix"); g.data_type = "RGBA"; g.blend_type = "MULTIPLY"; g.inputs[0].default_value = 1
    L.new(col, g.inputs[6]); g.inputs[7].default_value = (gain * tint[0], gain * tint[1], gain * tint[2], 1); col = g.outputs[2]
    if stains > 0:
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.3; nz.inputs["Detail"].default_value = 9
        L.new(tc.outputs["Object"], nz.inputs["Vector"])
        st = N.new("ShaderNodeValToRGB"); st.color_ramp.elements[0].position = 0.42; st.color_ramp.elements[1].position = 0.6
        st.color_ramp.elements[0].color = (0.18, 0.15, 0.11, 1); st.color_ramp.elements[1].color = (1, 1, 1, 1)
        L.new(nz.outputs["Fac"], st.inputs["Fac"])
        col = _mix(nt, col, st.outputs["Color"], stains)
    L.new(col, b.inputs["Base Color"])
    if alpha:
        L.new(tx.outputs["Color"], b.inputs["Alpha"]); m.blend_method = "BLEND"; m.shadow_method = "HASHED"
    return m


def curtain(x0, x1, y, z_top, h, m, folds=0.16, depth=0.07, rz=0, at=None):
    """Cortina pesada de pregas: malha ondulada (as dobras pegam luz e sombra)."""
    import bmesh
    me = bpy.data.meshes.new("cortina"); bm = bmesh.new()
    nx, nz = max(8, int((x1 - x0) / 0.02)), 6
    verts = [[bm.verts.new((x0 + (x1 - x0) * i / nx,
                            y + depth * 0.5 * math.sin(2 * math.pi * ((x1 - x0) * i / nx) / folds) * (0.6 + 0.4 * k / nz),
                            z_top - h * k / nz)) for i in range(nx + 1)] for k in range(nz + 1)]
    for k in range(nz):
        for i in range(nx):
            bm.faces.new((verts[k][i], verts[k][i + 1], verts[k + 1][i + 1], verts[k + 1][i]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("cortina", me); bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    for f in o.data.polygons: f.use_smooth = True
    sol = o.modifiers.new("esp", "SOLIDIFY"); sol.thickness = 0.01
    if at is not None:
        o.location = at; o.rotation_euler[2] = math.radians(rz)
    return o


def floor_lamp(x, y, on=True, energy=22):
    """Abajur de pé com cúpula (o da foto, ao lado da janela)."""
    g = G(x, y, 0)
    g.cyl(0.16, 0.03, 0, 0, 0.015, M["dark_wood"], v=24)
    g.cyl(0.018, 1.5, 0, 0, 0.78, M["dark_wood"], v=12)
    g.cyl(0.05, 0.06, 0, 0, 0.5, M["dark_wood"], v=14)
    shade = mat("cupula", (0.85, 0.78, 0.62), 0.9, emit=(1.0, 0.8, 0.55), es=2.2 if on else 0.0)
    g.cyl(0.22, 0.3, 0, 0, 1.66, shade, v=28, r2=0.13)
    if on: lamp_light(x, y, 1.6, energy, (1.0, 0.75, 0.45), 0.12)
    return g


def sconce(x, y, z, rz, on=True, energy=8):
    """Arandela de parede com 'vela' elétrica (a da direita da foto)."""
    g = G(x, y, rz, z)
    g.box(0.1, 0.03, 0.16, 0, 0, -0.08, M["iron"], 0.004)
    g.box(0.03, 0.16, 0.02, 0, -0.08, -0.02, M["iron"], 0)
    g.cyl(0.035, 0.03, 0, -0.17, 0.0, M["iron"], v=12)
    g.cyl(0.014, 0.13, 0, -0.17, 0.08, M["white"], v=10)
    g.sph(0.018, 0, -0.17, 0.17, M["bulb"] if on else M["white"], sz=1.6)
    if on:
        th = math.radians(rz)
        lamp_light(x + 0.17 * math.sin(th), y - 0.17 * math.cos(th), z + 0.17, energy, (1.0, 0.7, 0.4), 0.05)
    return g


def etagere(x, y, rz, fresh=False):
    """Mesinha de dois andares com flores, relógio pequeno e porta-retrato (canto da foto)."""
    g = G(x, y, rz)
    m = M["dark_wood"]
    w, d = 0.72, 0.36
    for sx in (-1, 1):
        for sy in (-1, 1): g.cyl(0.02, 0.98, sx * (w / 2 - 0.03), sy * (d / 2 - 0.03), 0.49, m, v=10)
    for zz in (0.22, 0.6, 0.98): g.box(w, d, 0.03, 0, 0, zz, m, 0.006)
    g.box(w, 0.02, 0.18, 0, d / 2 - 0.01, 0.98, m, 0)                    # espelhinho/encosto
    # porta-retrato no andar do meio
    g.box(0.16, 0.02, 0.2, -0.12, 0.02, 0.63, m, 0.004)
    g.plane(0.12, 0.15, -0.12, 0.008, 0.73, img_mat(f"{TEX}/q3.png") if TEX else M["paper"], rx=90)
    # relógio pequeno
    g.box(0.12, 0.08, 0.14, 0.2, 0.0, 0.63, m, 0.01); g.cyl(0.04, 0.01, 0.2, -0.045, 0.7, M["porcelain"], axis="Y", v=16)
    # vaso com flores (em 1979 vivas; em 1998 secas e caídas)
    g.cyl(0.06, 0.2, -0.05, 0.0, 1.1, M["porcelain"], v=16, r2=0.045)
    flower = mat("flor", (0.82, 0.78, 0.72), 0.8) if fresh else mat("flor_seca", (0.12, 0.08, 0.05), 0.95)
    stem = mat("talo", (0.2, 0.25, 0.12), 0.9) if fresh else mat("talo_seco", (0.1, 0.07, 0.04), 0.95)
    random.seed(11)
    for k in range(9):
        a = k / 9 * 2 * math.pi; ln = 0.28 + 0.1 * random.random()
        droop = 0.15 if fresh else 0.9 + 0.5 * random.random()
        sx_, sy_ = math.cos(a) * 0.05, math.sin(a) * 0.05
        tip = (-0.05 + sx_ * (1 + droop * 3), sy_ * (1 + droop * 3), 1.2 + ln * (1.0 - 0.75 * droop))
        o = g.cyl(0.006, ln, (-0.05 + tip[0]) / 2, tip[1] / 2, (1.2 + tip[2]) / 2, stem, v=6)
        o.rotation_euler = (math.atan2(-tip[1], 0.001 + abs(tip[2] - 1.2)) * (1 if fresh else 1.6), math.atan2(tip[0] + 0.05, 0.001 + abs(tip[2] - 1.2)) * (1 if fresh else 1.6), 0)
        g.sph(0.035 if fresh else 0.025, tip[0], tip[1], tip[2], flower, sz=0.8 if fresh else 0.6)
    if not fresh:
        for k in range(6):
            g.box(0.03, 0.02, 0.004, -0.3 + random.random() * 0.6, -0.1 + random.random() * 0.2, 1.0, flower, 0)
    return g


def rocking_chair2(x, y, rz, shawl=True):
    """Cadeira de balanço alta, com braços (a da foto)."""
    g = G(x, y, rz)
    m = M["dark_wood"]
    g.box(0.52, 0.5, 0.05, 0, 0, 0.42, m, 0.006)
    for sx in (-1, 1):
        g.box(0.045, 0.045, 0.42, sx * 0.23, -0.21, 0.02, m, 0)
        g.box(0.05, 0.05, 1.25, sx * 0.23, 0.22, 0.02, m, 0.004)              # pés de trás sobem até o encosto
        g.box(0.06, 0.5, 0.04, sx * 0.27, -0.0, 0.68, m, 0.008)               # braço
        g.box(0.035, 0.035, 0.24, sx * 0.26, -0.21, 0.45, m, 0)               # apoio do braço
        bpy.ops.curve.primitive_bezier_curve_add()
        c = bpy.context.object; c.data.bevel_depth = 0.026; c.data.dimensions = "3D"
        p = c.data.splines[0].bezier_points
        for q in p: q.handle_left_type = q.handle_right_type = "FREE"
        p[0].co = (sx * 0.23, -0.52, 0.1); p[0].handle_left = (sx * 0.23, -0.62, 0.18); p[0].handle_right = (sx * 0.23, -0.25, -0.01)
        p[1].co = (sx * 0.23, 0.55, 0.1); p[1].handle_left = (sx * 0.23, 0.28, -0.01); p[1].handle_right = (sx * 0.23, 0.65, 0.18)
        c.data.materials.append(m); g.add(c)
    for k in range(7): g.box(0.025, 0.02, 0.7, -0.18 + k * 0.06, 0.22, 0.5, m, 0)   # varetas do encosto
    g.box(0.52, 0.05, 0.1, 0, 0.22, 1.2, m, 0.01); g.box(0.46, 0.04, 0.05, 0, 0.22, 0.48, m, 0)
    if shawl:   # o xale de crochê dela, pendurado no encosto
        s = g.box(0.4, 0.05, 0.42, 0.04, 0.26, 0.82, img_tex("xale", "colcha.png", (0.25, 0.25), gain=1.25) if TEX else M["white"], 0.02)
        s.rotation_euler[0] = math.radians(6)
    return g


def figure_seated(chair, bizarre=False):
    """Ela sentada na cadeira. Normal = a foto de 1979. bizarre = alta demais, cabeça tombada, braços até o chão."""
    g = chair
    gown = M["white"]; skin = M["skin"]
    tall = 1.25 if bizarre else 1.0
    g.box(0.44, 0.5, 0.17, 0, -0.08, 0.47, gown, 0.07)                       # colo
    sk = g.box(0.46, 0.16, 0.5, 0, -0.36, -0.02, gown, 0.05)                  # camisola caindo até o chão
    sk.rotation_euler[0] = math.radians(-6)
    g.box(0.5, 0.2, 0.06, 0, -0.42, 0.0, gown, 0.03)                          # barra no chão
    for sx in (-1, 1): g.box(0.08, 0.12, 0.05, sx * 0.1, -0.5, 0.0, M["porcelain"], 0.02)   # pés
    g.cyl(0.165, 0.5 * tall, 0, 0.1, 0.6 + 0.25 * tall, gown, v=24, r2=0.13)  # tronco
    g.sph(0.15, 0, 0.1, 0.6 + 0.5 * tall, gown, sx=1.3, sy=0.75, sz=0.45)     # ombros
    top = 0.6 + 0.5 * tall
    if not bizarre:
        for sx in (-1, 1):
            g.cyl(0.042, 0.32, sx * 0.19, 0.08, top - 0.18, gown, v=10)            # braço
            fa = g.cyl(0.036, 0.3, sx * 0.13, -0.06, top - 0.36, gown, v=10); fa.rotation_euler[0] = math.radians(70)
            g.sph(0.04, sx * 0.05, -0.2, 0.66, skin, sx=1.2)                      # mãos juntas no colo
        g.cyl(0.04, 0.12, 0, 0.1, top + 0.05, skin, v=10)
        g.sph(0.095, 0, 0.08, top + 0.19, skin, sx=0.9, sz=1.15)                   # cabeça
        for k in range(18):                                                       # cabelo branco, permanente
            a = k / 18 * 2 * math.pi; r = 0.08
            g.sph(0.045, r * math.cos(a), 0.1 + r * math.sin(a) * 0.9, top + 0.27 + 0.03 * math.sin(3 * a), M["hair"])
        g.sph(0.07, 0, 0.12, top + 0.3, M["hair"], sx=1.2, sz=0.8)
        for sx in (-1, 1): g.sph(0.014, sx * 0.032, -0.006, top + 0.2, M["black"])   # olhos
    else:
        for sx in (-1, 1):                                                         # braços compridos demais, até o chão
            g.cyl(0.026, 1.25, sx * 0.31, 0.02, top - 0.62, skin, v=10)
            for f in range(4):
                g.box(0.008, 0.008, 0.12, sx * 0.31 + (f - 1.5) * 0.012, 0.02, -0.0, skin, 0)
        grey = mat("cabelo_grisalho", (0.26, 0.26, 0.25), 0.9)
        h = g.sub(0.0, 0.1, top + 0.02, 18, 62, 0)                                 # pescoço longo, cabeça tombada
        h.cyl(0.03, 0.3, 0, 0, 0.15, skin, v=10)
        h.sph(0.095, 0, -0.01, 0.38, skin, sx=0.9, sz=1.2)
        h.sph(0.105, 0, 0.0, 0.41, grey, sx=1.0, sz=1.08)
        random.seed(5)
        hx = 0.4 * math.sin(math.radians(62)); hz = top + 0.02 + 0.4 * math.cos(math.radians(62))
        for k in range(22):                                                        # cabelo cai reto sobre o rosto
            ox = hx + (k - 10.5) * 0.014; ln = 0.7 + 0.35 * random.random()
            g.box(0.013, 0.02, ln, ox, 0.02 - 0.12 * random.random(), hz - ln + 0.08, grey, 0)
    return g


# ── cascas de cômodo ───────────────────────────────────────────────
def shell(W, D, H=3.0, wall=None, floor=None, ceil=True, base=True):
    wall = wall or wallpaper("parede", (0.62, 0.58, 0.5), (0.52, 0.48, 0.4))
    floor = floor or M["floor"]
    box(W, D, 0.04, W / 2, D / 2, -0.04, floor, 0)
    walls = {
        "S": box(W + 0.2, 0.1, H, W / 2, -0.05, 0, wall, 0),
        "N": box(W + 0.2, 0.1, H, W / 2, D + 0.05, 0, wall, 0),
        "W": box(0.1, D, H, -0.05, D / 2, 0, wall, 0),
        "E": box(0.1, D, H, W + 0.05, D / 2, 0, wall, 0),
    }
    if ceil: box(W, D, 0.05, W / 2, D / 2, H, M["ceiling"], 0)
    if base:
        box(W, 0.02, 0.14, W / 2, D - 0.01, 0, M["dark_wood"], 0); box(0.02, D, 0.14, 0.01, D / 2, 0, M["dark_wood"], 0)
    return walls


def camera(pos, target, lens=15, pitch=None):
    """Câmera no alto do canto. A direção vem do alvo; a inclinação para baixo é fixa (PITCH graus), como nas
    câmeras do gênero: bem de cima, mostrando o chão e o cômodo inteiro."""
    pitch = PITCH if pitch is None else pitch
    bpy.ops.object.camera_add(location=pos); c = bpy.context.object
    d = Vector(target) - Vector(pos); d.z = 0; d.normalize()
    d = Vector((d.x * math.cos(math.radians(pitch)), d.y * math.cos(math.radians(pitch)), -math.sin(math.radians(pitch))))
    c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    c.data.lens = lens; c.data.sensor_width = 36; sc.camera = c


def world(strength=0.03, col=(0.4, 0.45, 0.55)):
    w = bpy.data.worlds.new("mundo"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (*col, 1); bg.inputs["Strength"].default_value = strength


def foto(i):
    return PORTRAITS[i % len(PORTRAITS)] if PORTRAITS else None


# ── cômodos ────────────────────────────────────────────────────────
def r_sala():
    W, D, H = 5.2, 4.2, 3.1
    w = shell(W, D, H)
    window(w["N"], 2.7, D + 0.02, 0, 1.2, 1.5, 0.85)
    door(0.02, 1.1, 90); cut(w["E"], 0.6, 1.3, 2.4, W, 3.2, 0)       # porta da frente (oeste), arco p/ corredor (leste)
    box(0.12, 1.3, 0.14, W - 0.06, 3.2, 2.4, M["dark_wood"], 0)
    box(1.0, 1.3, 2.4, W + 0.6, 3.2, 0, M["black"], 0)
    sofa(1.35, D - 0.5, 0); armchair(0.9, 1.9, 135); armchair(2.6, 1.6, -135)
    table(1.6, 2.6, 0, 0.9, 0.55, 0.45, cloth=False); box(0.4, 0.4, 0.005, 1.6, 2.6, 0.45, M["white"], 0)
    cyl(0.06, 0.25, 1.6, 2.6, 0.58, M["porcelain"], r2=0.04)
    box(2.6, 1.8, 0.008, 1.65, 2.5, 0.0, ground("tapete", (0.12, 0.05, 0.04), (0.32, 0.18, 0.12), 9, True), 0)
    cabinet(0.25, 3.2, 90, 1.0); clock(4.2, D - 0.2, 0)
    t = table(3.3, D - 0.3, 0, 0.5, 0.4, 0.7); box(0.36, 0.3, 0.35, 3.3, D - 0.3, 0.7, M["dark_wood"], 0.01)  # rádio
    for i, (x, z, ww, hh) in enumerate([(0.8, 2.45, 0.45, 0.6), (1.45, 2.5, 0.5, 0.65), (2.0, 2.35, 0.35, 0.45)]):
        frame(x, D - 0.02, z, ww, hh, 0, foto(i))
    frame(0.02, 2.0, 2.4, 0.5, 0.6, 90, foto(3))
    pendant(2.4, 2.2, H, 0.8, 35)
    lamp_light(3.0, D - 0.4, 1.2, 8)
    camera((W - 0.2, 0.2, 2.9), (1.6, 2.9, 0.3), 16, pitch=36)


def r_cozinha():
    W, D, H = 4.6, 3.8, 3.0
    w = shell(W, D, H, wall=wallpaper("azulejo", (0.66, 0.66, 0.62), (0.58, 0.58, 0.55), 0.35))
    g = G(1.0, D - 0.4, 0)                                            # fogão a lenha
    g.box(1.3, 0.7, 0.82, 0, 0, 0, mat("alvenaria", (0.5, 0.48, 0.44), 0.95), 0.02)
    g.box(1.3, 0.7, 0.04, 0, 0, 0.82, M["iron"], 0.005)
    g.cyl(0.08, 2.2, 0.45, 0.25, 1.95, M["iron"], v=14)
    for k in range(3): g.cyl(0.12, 0.08, -0.3 + k * 0.3, 0, 0.9, M["iron"], v=14)
    cabinet(2.5, D - 0.25, 0, 1.1, 0.45, 2.0, glass=True)
    window(w["N"], 3.7, D + 0.02, 0, 0.9, 1.1, 1.1, curtains=False)
    box(1.2, 0.6, 0.9, 3.75, D - 0.3, 0, mat("pia", (0.7, 0.7, 0.68), 0.3), 0.01)
    g = G(0.4, 2.9, 90)                                               # geladeira antiga
    g.box(0.7, 0.68, 1.6, 0, 0, 0, mat("geladeira", (0.82, 0.82, 0.8), 0.25), 0.12)
    g.box(0.04, 0.05, 0.25, 0.25, -0.36, 1.1, M["iron"], 0.01)
    door(0.02, 1.3, 90, 0.85, 2.2)
    cyl(0.17, 0.55, 0.45, 1.95, 1.05, M["clay"], v=20); box(0.4, 0.4, 0.8, 0.45, 1.95, 0, M["dark_wood"], 0.01)
    table(2.3, 1.8, 0, 1.3, 0.85, cloth=True)
    for (cx, cy, r) in [(1.5, 1.8, 90), (3.1, 1.8, -90), (2.3, 1.15, 180), (2.3, 2.45, 0)]: chair(cx, cy, r)
    cyl(0.09, 0.14, 2.2, 1.85, 0.84, M["iron"], v=14)
    pendant(2.3, 1.8, H, 0.9, 30)
    camera((W - 0.2, 0.2, 2.85), (1.3, 2.9, 0.3), 16, pitch=37)


def r_corredor():
    W, D, H = 1.5, 7.0, 3.1
    w = shell(W, D, H)
    cut(w["S"], 1.1, 0.4, 2.5, W / 2, 0, 0)
    box(3, 2, 2.5, W / 2, -1.2, 0, M["black"], 0)
    lamp_light(W / 2, -0.8, 2.0, 6, (0.9, 0.8, 0.7), 0.5)                # luz fraca da sala lá no fim
    door(0.02, 5.0, 90); door(0.02, 2.0, 90); door(W - 0.02, 3.4, -90, ajar=True)
    frame(W - 0.02, 5.2, 2.1, 0.4, 0.5, -90, foto(0)); frame(0.02, 3.5, 2.1, 0.35, 0.45, 90, foto(1))
    box(0.08, 0.02, 0.45, W - 0.02, 1.4, 1.6, M["dark_wood"], 0, rz=90); box(0.02, 0.25, 0.07, W - 0.03, 1.4, 1.92, M["dark_wood"], 0)
    table(0.25, 3.5, 90, 0.7, 0.35, 0.8); box(0.18, 0.12, 0.1, 0.25, 3.5, 0.8, M["black"], 0.01)
    box(0.8, 5.5, 0.008, W / 2, 3.4, 0, ground("passadeira", (0.1, 0.04, 0.03), (0.25, 0.12, 0.08), 12, True), 0)
    pendant(W / 2, 3.6, H, 0.6, 25)
    camera((W / 2, D - 0.15, 2.95), (W / 2, 0.5, 0.6), 15, pitch=27)


def r_vo():
    """Quarto da Vó = a foto de 1979 (rodada1/04_quarto_vo), visto do alto do canto sudoeste.
    Esquerda: cama com colcha de renda. Fundo: janela de renda, cortina pesada, abajur de pé, a cadeira de balanço
    sobre o tapete (o alçapão está embaixo). Direita do fundo: quadrinhos e a mesinha com flores.
    Parede da direita: o retrato grande, a arandela e a porta do corredor.
    1998 (padrão): tudo igual, só que 19 anos depois: mofo, papel descolando, flores secas, retrato coberto de luto,
    a cadeira vazia. Variantes: ela (sentada, bizarra) · empe (alta, em pé no tapete) · 1979 (a foto: ela viva)."""
    W, D, H = 4.6, 5.0, 3.1
    wallm = img_tex("papel_damasco", "parede.png", (0.62, 0.55), stains=0.0 if ANO79 else 0.75, gain=0.95) if TEX \
        else wallpaper("parede_vo", (0.5, 0.46, 0.38), (0.42, 0.38, 0.3), 0.85)
    w = shell(W, D, H, wall=wallm)
    box(0.02, D, 0.16, W - 0.01, D / 2, 0, M["dark_wood"], 0)                      # rodapé da direita
    # janela de renda (fundo, à esquerda)
    window(w["N"], 0.68, D + 0.02, 0, 0.8, 1.45, 0.85, curtains=False)
    lace = img_tex("renda", "renda.png", (0.42, 0.7), coords="UV", proj="FLAT", rough=0.9, gain=1.1, alpha=True) if TEX else M["white"]
    for k, xx in enumerate((0.43, 0.93)):
        plane(0.5, 1.95, xx, D - 0.09, 1.5, lace, rx=90)
    bpy.ops.object.light_add(type="AREA", location=(0.68, D + 0.8, 1.7)); lt = bpy.context.object
    lt.rotation_euler = (math.radians(-90), 0, 0); lt.data.energy = 60 if not ANO79 else 30; lt.data.size = 1.0
    lt.data.color = (0.75, 0.82, 1.0)                                              # luar / poste lá fora
    # varão e cortina pesada
    cyl(0.014, 2.7, 1.4, D - 0.12, 2.78, M["iron"], axis="X", v=10)
    heavy = mat("cortina_pesada", (0.66, 0.64, 0.6) if ANO79 else (0.5, 0.48, 0.44), 0.95)
    curtain(1.12, 2.62, D - 0.16, 2.76, 2.74, heavy, 0.14, 0.09)
    curtain(0.02, 0.2, D - 0.16, 2.76, 2.74, heavy, 0.1, 0.06)
    # abajur de pé entre a janela e a cortina
    floor_lamp(1.36, D - 0.42, on=True, energy=30 if ANO79 else 16)
    # cama (esquerda, na frente), colcha de renda
    colcha = img_tex("colcha", "colcha.png", (0.55, 0.55), gain=1.0 if ANO79 else 0.78, stains=0 if ANO79 else 0.35) if TEX else M["white"]
    g = G(0.8, 1.32, 0)
    g.box(1.42, 2.05, 0.34, 0, 0, 0.0, M["dark_wood"], 0.01)
    g.box(1.5, 2.12, 0.3, 0, 0.0, 0.32, colcha, 0.05)
    g.box(1.56, 0.04, 0.52, 0, -1.03, 0.08, colcha, 0.01)                          # a colcha cai pelo pé
    g.box(1.5, 0.08, 1.15, 0, -1.04 + 2.1, 0.0, M["dark_wood"], 0.01) if False else None
    for sx in (-1, 1):
        g.box(0.04, 2.12, 0.5, sx * 0.77, 0.0, 0.1, colcha, 0.01)                  # laterais caindo
    hb = G(0.8, 0.25, 0); hb.box(1.5, 0.07, 1.15, 0, 0, 0, M["dark_wood"], 0.012)   # cabeceira (perto da câmera)
    hb.box(1.3, 0.08, 0.5, 0, -0.005, 0.55, wood("almofada_cab", (0.14, 0.08, 0.04), (0.1, 0.06, 0.03)), 0.02)
    g.box(0.62, 0.36, 0.13, -0.36, -0.78, 0.6, colcha, 0.06); g.box(0.62, 0.36, 0.13, 0.36, -0.78, 0.6, colcha, 0.06)   # travesseiros sob a colcha
    # crucifixo acima da cabeceira
    box(0.03, 0.02, 0.34, 0.03, 1.4, 1.5, M["dark_wood"], 0, rz=90); box(0.02, 0.18, 0.03, 0.03, 1.4, 1.74, M["dark_wood"], 0)
    # baú ao pé da cama e os chinelos dela ao lado da cadeira
    bg = G(0.8, 2.66, 0); bg.box(1.0, 0.48, 0.46, 0, 0, 0, M["dark_wood"], 0.015)
    bg.box(1.02, 0.5, 0.05, 0, 0, 0.44, M["dark_wood"], 0.01)
    for sx in (-0.3, 0.3): bg.box(0.05, 0.5, 0.47, sx, 0, 0, M["iron"], 0)
    for k, (cx, cy) in enumerate([(1.72, 3.32), (1.86, 3.28)]):
        box(0.1, 0.24, 0.035, cx, cy, 0.012, M["porcelain"], 0.015, rz=12 + 8 * k)
    # tapete (o alçapão está embaixo) e a cadeira de balanço sobre ele
    rug = img_tex("tapete", "tapete.png", (1.4, 0.55), coords="Generated", proj="FLAT", rough=0.95) if TEX else M["cloth"]
    rugo = box(2.6, 2.2, 0.012, 2.9, 2.9, 0.0, rug, 0.0)
    rug.node_tree.nodes["Mapping"].inputs["Scale"].default_value = (2, 2, 1)
    box(0.82, 0.82, 0.006, 2.75, 2.8, -0.002, M["black"], 0)                      # contorno do alçapão (escondido)
    chair = rocking_chair2(2.25, 3.75, 14, shawl=not (ELA or ANO79))
    if ELA or ANO79: figure_seated(chair, bizarre=ELA and not ANO79)
    if not ANO79:                                                                   # mancha escura onde ela morreu
        plane(0.9, 0.8, 2.3, 3.3, 0.016, stain_mat("mancha_tapete", 0.6), rx=0)
    if EMPE: figure_ela(2.85, 2.65, 205)
    # parede do fundo, à direita: quadrinhos + mesinha com flores + quadro maior
    frame(3.05, D - 0.02, 2.2, 0.3, 0.38, 0, f"{TEX}/q1.png" if TEX else None)
    frame(3.5, D - 0.02, 2.14, 0.26, 0.34, 0 if ANO79 else 7, f"{TEX}/q2.png" if TEX else None)
    frame(3.92, D - 0.02, 1.82, 0.36, 0.42, 0, f"{TEX}/q3.png" if TEX else None)
    etagere(3.92, D - 0.22, 0, fresh=ANO79)
    # parede da direita: retrato grande (coberto de luto em 1998), arandela, porta do corredor
    frame(W - 0.02, 3.75, 2.25, 0.5, 0.7, -90, f"{TEX}/retrato.png" if TEX else None)
    if not ANO79:
        lu = curtain(-0.34, 0.34, 0, 0, 0.62, mat("crepe_luto", (0.035, 0.034, 0.033), 1.0), 0.08, 0.06, rz=-90, at=(W - 0.08, 3.75, 2.66))   # pano de luto
        lu.rotation_euler[1] = math.radians(-6)
    sconce(W - 0.02, 2.75, 1.62, -90, on=True, energy=6 if not ANO79 else 10)
    door(W - 0.02, 1.3, -90, 0.85, 2.25)
    # papel de parede descolando e a mancha da parede (só 1998)
    if not ANO79:
        for (x, y, z, rx_, rz_) in [(W - 0.1, 4.6, 2.35, 18, -90), (0.08, 4.2, 2.5, 22, 90), (3.2, D - 0.08, 0.55, -25, 0)]:
            st = box(0.28, 0.006, 0.55, x, y, z, wallm, 0, rz=rz_); st.rotation_euler[0] = math.radians(rx_)
        plane(1.0, 1.3, W - 0.012, 4.45, 1.25, stain_mat("mancha_parede", 0.7), rx=90, rz=-90)
    pendant(2.5, 2.6, H, 0.55, 6 if not ANO79 else 0, (0.9, 0.85, 0.75))
    camera((0.32, 0.3, 2.9), (2.6, 3.5, 0.0), 15, pitch=33)


def r_davi():
    W, D, H = 3.6, 3.4, 3.0
    w = shell(W, D, H, wall=wallpaper("parede_davi", (0.6, 0.62, 0.6), (0.54, 0.56, 0.54), 0.45))
    iron_bed(0.75, D - 1.1, 0, 0.95, 1.8, small=True)
    g = G(0.75, D - 0.9, 0)                                              # coelho de pelúcia
    g.sph(0.1, 0, 0, 0.72, M["paper"]); g.sph(0.08, 0, -0.03, 0.88, M["paper"])
    for sx in (-1, 1): g.sph(0.025, sx * 0.04, -0.02, 1.0, M["paper"], sz=3.0)
    wardrobe(2.8, D - 0.3, 0, 1.1)
    window(w["W"], -0.02, 1.4, 90, 0.9, 1.2, 1.0)
    g = G(2.3, 1.4, 30)                                                  # cavalinho de balanço
    g.box(0.6, 0.18, 0.25, 0, 0, 0.35, M["dark_wood"], 0.04); g.box(0.15, 0.14, 0.3, 0.3, 0, 0.55, M["dark_wood"], 0.03)
    for sx in (-1, 1): g.box(0.8, 0.04, 0.05, 0, sx * 0.12, 0.05, M["dark_wood"], 0.02)
    for k in range(6): box(0.08, 0.08, 0.08, 1.5 + random.random() * 0.8, 0.8 + random.random() * 0.8, 0, M["porcelain" if k % 2 else "cloth"], 0.01)
    for k in range(4):
        frame(1.6 + k * 0.35, D - 0.02, 1.4 + (k % 2) * 0.1, 0.26, 0.2, 0,
              None)
    box(0.35, 0.25, 0.18, 2.8, D - 0.3, 1.98, M["dark_wood"], 0.01)       # caixinha de música
    pendant(1.8, 1.7, H, 0.7, 12)
    camera((W - 0.2, 0.2, 2.85), (0.9, 2.5, 0.3), 16, pitch=37)


def r_porao():
    W, D, H = 4.2, 3.8, 2.2
    w = shell(W, D, H, wall=stone(),
              floor=ground("terra", (0.1, 0.08, 0.06), (0.26, 0.2, 0.15), 5), base=False)
    for k in range(4): box(0.18, D, 0.2, 0.6 + k * 1.0, D / 2, H - 0.22, M["dark_wood"], 0.01)
    g = G(2.0, D - 0.5, 0)                                                # o altar
    g.box(1.4, 0.6, 0.75, 0, 0, 0, M["dark_wood"], 0.01)
    for k in range(4): g.cyl(0.1, 0.07, -0.5 + k * 0.33, 0, 0.79, M["clay"], v=16, r2=0.13)
    for k in range(7): candle(g, -0.6 + k * 0.2, -0.2, 0.75, 0.06 + 0.12 * random.random())
    for i in range(5): frame(0.9 + i * 0.55, D - 0.02, 1.45, 0.2, 0.26, 0, foto(i))   # os vigias, pregados
    g = G(2.3, 1.5, 0)                                                    # o poço, debaixo do alçapão
    st = stone("pedra_poco")
    g.cyl(0.62, 0.62, 0, 0, 0.31, st, v=32)
    g.cyl(0.47, 0.64, 0, 0, 0.32, M["black"], v=32)
    for k, (dx, rz_, tilt) in enumerate([(-0.3, 4, 0), (-0.05, -6, 28), (0.22, 10, -35), (0.45, 2, 0)]):
        b = g.box(0.18, 1.35, 0.04, dx, 0.0 if tilt == 0 else 0.15, 0.64, M["dark_wood"], 0.004, rz=rz_)
        b.rotation_euler[0] = math.radians(tilt)                           # tábuas pregadas, arrombadas de baixo
    g = G(3.6, 0.6, 0)                                                    # escada para o alçapão
    for sx in (-1, 1): g.box(0.05, 0.05, 2.3, sx * 0.22, 0, 0, M["dark_wood"], 0)
    for k in range(7): g.box(0.44, 0.04, 0.04, 0, 0, 0.25 + k * 0.3, M["dark_wood"], 0)
    lamp_light(3.6, 0.6, 2.4, 6, (0.7, 0.75, 0.85), 0.4)
    lamp_light(2.0, D - 0.9, 1.1, 5, (1.0, 0.5, 0.2), 0.3)
    camera((0.2, 0.2, 2.05), (2.6, 3.0, 0.4), 16, pitch=30)


AMB = {"porao": 0.05, "vo": 0.16}.get(ROOM, 0.18)
{"sala": r_sala, "cozinha": r_cozinha, "corredor": r_corredor, "vo": r_vo, "davi": r_davi, "porao": r_porao}[ROOM]()
world(AMB)

sc.render.engine = "BLENDER_EEVEE"
ee = sc.eevee
ee.taa_render_samples = 48; ee.use_gtao = True; ee.gtao_distance = 0.6; ee.use_soft_shadows = True
ee.shadow_cube_size = "1024"; ee.use_bloom = False
sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = 1.0
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("FEITO", OUT)
