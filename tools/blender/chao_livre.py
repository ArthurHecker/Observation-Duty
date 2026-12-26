"""Por onde uma pessoa consegue andar em cada cômodo, e na frente de que ela para: project/data/chao.json. É daqui que o ladrão tira o caminho, sorteado a cada roubo.
    blender -b --factory-startup -P tools/blender/chao_livre.py -- <comodo> …
Uma grade de 10 cm: um raio desce de 1,75 m em cada quadradinho; se bate num móvel antes do chão, ali não se pisa. 0: não dá, 1: só de lado, espremido, 2: passa à vontade. Os pontos de parada ficam encostados nos móveis, de frente
para eles, à vista da câmera: [x, y, rz, movimento, altura do móvel]. movimento: revira (baixo, de joelhos) | mesa (na altura da mão) | pega (alto).
Na Frente o chão tem degraus: vai também a altura de cada quadradinho (z, em cm) e o canto da grade (o). cam: posição, os três eixos e a lente, para o jogo saber onde a pessoa
aparece na imagem sem abrir a placa."""
import importlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from base import *
from mathutils.bvhtree import BVHTree
ARQ = os.path.join(RAIZ, "project", "data", "chao.json"); PASSO, RAIO, JUSTO, DE = 0.10, 0.23, 0.145, 1.75
# por onde se entra e se sai: do lado de dentro da porta, ou o canto debaixo da câmera, que ela não vê
PORTAS = {"sala": {"frente": (0.32, 1.10), "*": (4.92, 3.15)}, "cozinha": {"*": (4.20, 0.45), "jardim": (0.34, 1.30)}, "corredor": {"*": (0.75, 0.30), "vo": (0.33, 5.0), "davi": (1.17, 3.4)}, "davi": {"*": (0.34, 0.50)}, "vo": {"*": (4.26, 1.30)}, "porao": {"*": (3.70, 0.45)}, "frente": {"*": (5.30, 1.00), "gramado": (5.30, 4.60), "casa": (-0.60, 0.42)}}
# frestas em que se passa de lado, raspando num móvel: de um ponto a outro, em linha reta
FRESTAS = {"sala": [((1.66, 1.76), (1.10, 2.68))]}
FORA = {"frente": (-3.8, 0.2, 5.6, 6.8)}                                                  # o pedaço de fora que se mede: x0, y0, x1, y1
# na Frente eles não abrem gaveta: forçam a porta, espiam a janela da Sala e vigiam a rua
PARADAS = {"frente": [[-0.60, 0.50, 0, "revira", 0.5], [-3.30, 1.64, 270, "espia", 1.2], [0.60, 1.30, 180, "vigia", 1.0], [-1.90, 2.90, 180, "vigia", 1.0], [0.30, 3.30, 200, "vigia", 1.0]]}


def chao_de(c):
    """A altura do chão em (x, y): zero dentro de casa; na Frente, alpendre, dois degraus e gramado."""
    if c != "frente": return lambda x, y: 0.0
    import exterior as E
    def f(x, y):
        if y < 2.06: return E.PISO
        if abs(x + 0.6) < 0.76 and y < 2.65: return E.PISO - 0.14 * (1 + int((y - 2.005) / 0.31))
        return E.altura(x, y)
    return f


def mede(c):
    cena_nova(); mod = importlib.import_module("comodo_" + c); N = mod.monta(); mod.ESTADOS[2](N) if 2 in getattr(mod, "ESTADOS", {}) else None
    if c in FORA: [setattr(o, "hide_render", True) for k in ("mato", "cam0") for o in filhos(N[k])]
    bpy.context.view_layer.update(); cam = bpy.context.scene.camera; x0, y0, x1, y1 = FORA.get(c) or (0.0, 0.0, float(mod.L), float(mod.P)); chao = chao_de(c)
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new()
    for o in bpy.data.objects:
        if o.type not in ("MESH", "CURVE") or o.hide_render or o.name.startswith(("casca", "piso", "teto", "vidro", "feixe")): continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); bm.from_mesh(me); bpy.data.meshes.remove(me)
    bvh = BVHTree.FromBMesh(bm); bm.free(); nx, ny = int(round((x1 - x0) / PASSO)), int(round((y1 - y0) / PASSO)); alto = np.zeros((ny, nx), np.float32); base = np.zeros((ny, nx), np.float32)
    for j in range(ny):
        for i in range(nx):
            x, y = x0 + (i + 0.5) * PASSO, y0 + (j + 0.5) * PASSO; z = chao(x, y); h = 0.0
            for dx, dy in ((0, 0), (0.035, 0.035), (-0.035, -0.035)): q = bvh.ray_cast(Vector((x + dx, y + dy, z + DE)), Vector((0, 0, -1)), DE)[0]; h = max(h, q.z - z if q is not None else 0.0)
            alto[j, i] = h; base[j, i] = z
    cheio = alto > (0.17 if c in FORA else 0.06); X, Y = np.meshgrid(x0 + (np.arange(nx) + 0.5) * PASSO, y0 + (np.arange(ny) + 0.5) * PASSO)
    def folga(raio):
        r = int(math.ceil(raio / PASSO)); l = np.ones_like(cheio)
        for dj in range(-r, r + 1):
            for di in range(-r, r + 1):
                if math.hypot(di, dj) * PASSO > raio + 0.01: continue
                s = np.roll(np.roll(cheio, dj, 0), di, 1); s[:max(dj, 0)] = False; s[:, :max(di, 0)] = False
                if dj < 0: s[dj:] = False
                if di < 0: s[:, di:] = False
                l &= ~s
        return l
    livre, justo = folga(RAIO), folga(JUSTO)
    pode = (X > 0.17) & (X < x1 - 0.17) & (Y > 0.17) & (Y < y1 - 0.17) if c not in FORA else (Y > 2.70) | (Y < 1.80) | (abs(X + 0.6) < 0.62); livre &= pode; justo &= pode                          # do alpendre só se desce pelos degraus
    for (xa, ya), (xb, yb) in FRESTAS.get(c, ()):
        for k in range(41): u = k / 40; justo[int((ya + (yb - ya) * u - y0) / PASSO), int((xa + (xb - xa) * u - x0) / PASSO)] = True
    from bpy_extras.object_utils import world_to_camera_view
    r_ = bpy.context.scene.render; r_.resolution_x, r_.resolution_y = 1280, 720; o = cam.matrix_world.translation; eixos = [[round(float(cam.matrix_world[l][k]), 5) for l in range(3)] for k in range(3)]
    def ve(p):
        q = world_to_camera_view(bpy.context.scene, cam, Vector(p))
        if not (0.05 < q.x < 0.95 and 0.04 < q.y < 1.02 and q.z > 0): return False
        d = Vector(p) - o; b = bvh.ray_cast(o, d.normalized(), d.length)[0]; return b is None or (b - Vector(p)).length < 0.12
    # as paradas: encostado no móvel, de frente, o corpo e as mãos à vista
    cand = []
    for j in range(ny) if c not in PARADAS else ():
        for i in range(nx):
            if not livre[j, i]: continue
            x, y = X[j, i], Y[j, i]
            for g in range(0, 360, 45):
                dx, dy = math.cos(rad(g)), math.sin(rad(g)); hs = []
                for k in (0.34, 0.44, 0.54):
                    a, b = int((y + dy * k) / PASSO), int((x + dx * k) / PASSO)
                    if 0 <= a < ny and 0 <= b < nx: hs.append(alto[a, b])
                if len(hs) < 2 or min(hs[1:] + hs[:1]) < 0.25 or max(hs) - min(hs) > 0.35: continue
                h = float(np.median(hs)); v = sum(ve((x, y, z)) for z in (0.35, 1.0, 1.55)) + ve((x + dx * 0.4, y + dy * 0.4, h + 0.05))
                if v < 3: continue
                cand.append((x, y, g, h, v))
    pts = PARADAS.get(c, [])[:]
    if cand:
        A = np.array([(a[0], a[1]) for a in cand]); d = np.full(len(cand), 9.0); k = int(np.argmax([a[4] + 0.2 * (a[3] < 0.62) for a in cand]))
        for _ in range(9):
            a = cand[k]; pts.append([round(float(a[0]), 2), round(float(a[1]), 2), (a[2] + 90) % 360, "revira" if a[3] < 0.62 else "mesa" if a[3] < 1.08 else "pega", round(a[3], 2)]); d = np.minimum(d, np.hypot(A[:, 0] - a[0], A[:, 1] - a[1])); m = d + 0.06 * np.array([q[4] for q in cand]); k = int(m.argmax())
            if d[k] < 0.55: break
    e = {"passo": PASSO, "n": [nx, ny], "livre": ["".join(str(int(q) + int(k)) for q, k in zip(l, m)) for l, m in zip(livre, justo | livre)], "portas": {k: list(v) for k, v in PORTAS.get(c, {"*": (x1 / 2, 0.4)}).items()}, "pontos": pts,
         "cam": {"p": [round(float(v), 4) for v in o], "x": eixos[0], "y": eixos[1], "z": eixos[2], "f": round(cam.data.lens / cam.data.sensor_width, 5)}}
    if c in FORA: e["o"] = [x0, y0]; e["z"] = [[int(round(float(q) * 100)) for q in l] for l in base]
    import fcntl
    with open(ARQ + ".trava", "w") as tr:                                                   # um cômodo por processo: dois podem terminar juntos
        fcntl.flock(tr, fcntl.LOCK_EX); J = json.load(open(ARQ, encoding="utf-8")) if os.path.isfile(ARQ) else {}; J[c] = e
        with open(ARQ, "w", encoding="utf-8") as f: json.dump(J, f, ensure_ascii=False, separators=(",", ":"))
    print("CHAO", c, f"{int(livre.sum())} de {nx * ny} livres,", len(pts), "paradas", pts, flush=True)
    vis = np.zeros_like(livre)
    for j in range(ny):
        for i in range(nx): vis[j, i] = livre[j, i] and any(ve((X[j, i], Y[j, i], base[j, i] + z)) for z in (0.5, 1.1, 1.65))
    for j in range(ny - 1, -1, -2): print("CHAO ", f"{Y[j, 0]:5.2f} ", "".join(("+" if justo[j, i] else "#") if not livre[j, i] else "." if vis[j, i] else "o" for i in range(nx)), flush=True)      # o: pisa, mas a câmera não vê; +: só espremido


import bmesh
for a in sys.argv[sys.argv.index("--") + 1:]: mede(a)
