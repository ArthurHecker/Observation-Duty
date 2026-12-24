"""Mapa do chão ocupado de um cômodo, visto de cima: que móvel toma cada pedaço (para tools/confere_gente.py ver se alguém, parado ou andando, atravessa algum).
    blender -b --factory-startup -P chao.py -- <comodo> [noites=1,2,3]      → build/chao/<comodo>_n<noite>.npz"""
import sys, os, importlib, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, base
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; kv = dict(a.split("=", 1) for a in A if "=" in a); nome = [a for a in A if "=" not in a][0]; NOITES = [int(x) for x in kv.get("noites", "1,2,3").split(",")]
base.cena_nova(); mod = importlib.import_module("comodo_" + nome); N0 = getattr(mod, "NOITE_MIN", 1)
CEL = 0.02; X0, Y0, X1, Y1 = (-6.5, -1.5, 6.5, 13.0) if nome == "frente" else (-0.5, -0.5, 6.0, 7.5); W, H = int((X1 - X0) / CEL), int((Y1 - Y0) / CEL)
ZA, ZB = (0.55, 1.75) if nome == "frente" else (0.07, 1.70)                            # entre a canela e a cabeça: tapete, sal e lustre não contam


def raiz(o):
    while o.parent: o = o.parent
    return o


def pontos(v, t):
    """Pontos a cada 1,5 cm em cima dos triângulos."""
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; z = np.stack([a[:, 2], b[:, 2], c[:, 2]], 1); ok = (z.max(1) > ZA) & (z.min(1) < ZB); a, b, c = a[ok], b[ok], c[ok]
    n = np.ceil(np.maximum(np.linalg.norm(b - a, axis=1), np.maximum(np.linalg.norm(c - a, axis=1), np.linalg.norm(c - b, axis=1))) / 0.015).astype(int).clip(1, 400); out = [a, b, c]
    for k in np.unique(n):
        if k < 2: continue
        q = n == k; i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); s = i + j <= k; u, w = (i[s] / k)[None, :, None], (j[s] / k)[None, :, None]
        for lote in np.array_split(np.nonzero(q)[0], max(1, q.sum() * s.sum() // 400000 + 1)):
            p = a[lote][:, None] * (1 - u - w) + b[lote][:, None] * u + c[lote][:, None] * w; p = p.reshape(-1, 3); out.append(p[(p[:, 2] > ZA) & (p[:, 2] < ZB)])
    p = np.concatenate(out); return p[(p[:, 2] > ZA) & (p[:, 2] < ZB)]


def mapa(noite):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); G = {}
    for o in bpy.context.scene.objects:
        if o.type not in ("MESH", "CURVE") or o.hide_render or not o.visible_camera: continue
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        if me is None or not len(me.vertices): continue
        me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); mw = np.array(ev.matrix_world, np.float32); ev.to_mesh_clear()
        if not len(t): continue
        v = v.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
        if v[:, 2].max() < ZA or v[:, 2].min() > ZB: continue
        p = pontos(v, t.reshape(-1, 3)); i = ((p[:, 0] - X0) / CEL).astype(int); j = ((p[:, 1] - Y0) / CEL).astype(int); ok = (i >= 0) & (i < W) & (j >= 0) & (j < H)
        if ok.any(): g = G.setdefault(raiz(o).name, np.zeros((H, W), bool)); g[j[ok], i[ok]] = True
    d = os.path.join(base.RAIZ, "build", "chao"); os.makedirs(d, exist_ok=True); ks = sorted(G)
    np.savez_compressed(os.path.join(d, f"{nome}_n{noite}.npz"), nomes=np.array(ks), grade=np.packbits(np.stack([G[k] for k in ks]), axis=2), larg=W, x0=X0, y0=Y0, cel=CEL); print(f"CHAO {nome} {noite}: {len(ks)} coisas, {time.time() - t0:.0f} s", flush=True)


t0 = time.time()
for noite in range(N0, max(NOITES) + 1):
    if noite == N0: R = mod.monta(**({"ano": 1998} if nome == "vo" else {}))
    if noite in getattr(mod, "ESTADOS", {}): mod.ESTADOS[noite](R)
    if noite in NOITES: mapa(noite)
