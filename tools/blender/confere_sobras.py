"""Confere se alguma coisa ocupa o lugar de outra: em cada cômodo, noite e anomalia, mede quanto um objeto entra no outro.
    blender -b --factory-startup -P confere_sobras.py -- <comodo> [noites=1,2,3] [so=id,id] [min=1.5] [base=1]
Escreve uma linha por par que se atravessa mais que `min` centímetros, e por objeto que sai pela parede ou pelo chão.
Peça de um mesmo móvel (mesmo pai) não conta. O que é para encostar (pano na mesa, quadro na parede) fica em PODE."""
import sys, os, json, importlib, itertools, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, base
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; kv = dict(a.split("=", 1) for a in A if "=" in a); nome = [a for a in A if "=" not in a][0]
MIN = float(kv.get("min", 1.5)) / 100; so = kv["so"].split(",") if "so" in kv else None; NOITES = [int(x) for x in kv.get("noites", "1,2,3").split(",")]
CAT = {a["id"]: a for a in json.load(open(os.path.join(base.RAIZ, "project", "data", "anomalies.json"), encoding="utf-8"))}
base.cena_nova(); mod = importlib.import_module("comodo_" + nome); N0 = getattr(mod, "NOITE_MIN", 1)
IGNORA = ("graos", "sal", "circulo_sal", "poca", "mancha", "papel", "franja", "luz", "area", "foco", "casca", "Point", "raiz", "arruda", "sangue", "sujeira", "fumaca", "teia")
PODE = [tuple(sorted(p)) for p in getattr(mod, "PODE", [])]; FORA = getattr(mod, "FORA", ())


def raiz(o):
    while o.parent: o = o.parent
    return o


def junta():
    """{raiz: (vértices, polígonos)} de tudo o que aparece, com os modificadores aplicados."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); G = {}
    for o in bpy.context.scene.objects:
        if o.type not in ("MESH", "CURVE") or o.hide_render: continue
        r = raiz(o); k = r.name; b = k.split(".")[0]
        if b.startswith(IGNORA) or o.name.split(".")[0].startswith(IGNORA) or not o.visible_camera: continue
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        if me is None: continue
        mw = ev.matrix_world; v, f = G.setdefault(k, ([], [])); n = len(v); v += [mw @ x.co for x in me.vertices]; f += [tuple(i + n for i in p.vertices) for p in me.polygons]; ev.to_mesh_clear()
    return G


def caixa_de(v): return Vector([min(p[i] for p in v) for i in range(3)]), Vector([max(p[i] for p in v) for i in range(3)])


def dentro(t, p):
    """Ponto dentro da malha: maioria de três raios com número ímpar de batidas."""
    n = 0
    for d in (Vector((0.013, 0.021, 1)), Vector((1, 0.017, 0.029)), Vector((0.023, 1, 0.011))):
        d = d.normalized(); o = p.copy(); c = 0
        for _ in range(60):
            h = t.ray_cast(o, d)
            if h[0] is None: break
            c += 1; o = h[0] + d * 1e-4
        n += c % 2
    return n >= 2


def fundo(ga, gb, ta, tb, a, b):
    """Maior profundidade (m) de um ponto de A dentro de B, ou o contrário."""
    m = 0.0; onde = None
    for (v, _), t, (lo, hi) in ((ga, tb, b), (gb, ta, a)):
        c = [p for p in v if all(lo[i] - 0.002 <= p[i] <= hi[i] + 0.002 for i in range(3))]
        if len(c) > 500: c = c[::len(c) // 500 + 1]
        for p in c:
            q = t.find_nearest(p)
            if q[0] is None or q[3] <= max(m, MIN): continue
            if dentro(t, p): m = q[3]; onde = p
    return m, onde


def mede(G, rot, so_de=None):
    T = {k: BVHTree.FromPolygons(v, f) for k, (v, f) in G.items() if f}; C = {k: caixa_de(G[k][0]) for k in T}; saida = []
    for a, b in itertools.combinations(sorted(T), 2):
        if so_de is not None and a not in so_de and b not in so_de: continue
        (al, ah), (bl, bh) = C[a], C[b]
        if any(al[i] > bh[i] - 0.004 or bl[i] > ah[i] - 0.004 for i in range(3)): continue
        if tuple(sorted((a.split(".")[0], b.split(".")[0]))) in PODE: continue
        if not T[a].overlap(T[b]):
            if not (all(bl[i] - 0.001 <= al[i] and ah[i] <= bh[i] + 0.001 for i in range(3)) or all(al[i] - 0.001 <= bl[i] and bh[i] <= ah[i] + 0.001 for i in range(3))): continue
        f, onde = fundo(G[a], G[b], T[a], T[b], C[a], C[b])
        if f > MIN: saida.append((f, a, b, onde))
    for f, a, b, p in sorted(saida, key=lambda s: -s[0]): print("SOBRA %-26s %-16s × %-16s %5.1f cm  em (%.2f, %.2f, %.2f)" % (rot, a, b, f * 100, *p), flush=True)
    if hasattr(mod, "L") and nome not in ("frente", "guarita"):
        for k in T:
            if so_de is not None and k not in so_de: continue
            b = k.split(".")[0]
            if b in FORA or b.startswith(("porta", "janela", "arco", "vidraca")): continue
            lo, hi = C[k]; s = max(-lo[0], -lo[1], hi[0] - mod.L, hi[1] - mod.P, hi[2] - mod.H, -lo[2] - 0.0)
            if s > MIN and max(hi - lo) < 3.0: print("PAREDE %-25s %-16s sai %.1f cm  caixa (%.2f %.2f %.2f)–(%.2f %.2f %.2f)" % (rot, k, s * 100, *lo, *hi), flush=True)
    return len(saida)


t0 = time.time(); total = 0; R = None
for noite in range(N0, max(NOITES) + 1):
    if noite == N0: R = mod.monta(**({"ano": 1998} if nome == "vo" else {}))
    if noite in getattr(mod, "ESTADOS", {}): mod.ESTADOS[noite](R)
    if noite not in NOITES: continue
    G0 = junta()
    if not so: total += mede(G0, f"noite {noite}")
    if "base" in kv: continue
    for aid, func in mod.ANOM.items():
        nn = getattr(mod, "NOITES", {}).get(aid) or CAT.get(aid, {}).get("noites", [])
        if noite not in nn or (so and aid not in so): continue
        if noite != min(n for n in nn if n >= N0) and not so: continue
        qs = getattr(mod, "QUADROS", {}).get(aid, [0])
        for q in dict.fromkeys((qs[0], qs[len(qs) // 2], qs[-1])):
            m = base.Muda(); func(R, m, q); G = junta()
            mudou = {k for k in G if k not in G0 or len(G[k][0]) != len(G0[k][0]) or any((x - y).length > 1e-4 for x, y in zip(G[k][0][::7], G0[k][0][::7]))}
            total += mede(G, f"{aid} n{noite} q{q}", mudou); m.desfazer()
print("CONFERIDO %s: %d par(es) em %.0f s" % (nome, total, time.time() - t0), flush=True)
