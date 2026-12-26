"""Uma pele só, fechada, por fora de várias peças de pano sobrepostas.
Peças soltas simplificadas uma a uma atravessam umas às outras e viram manchas; aqui o conjunto vira um volume, a casca de fora é
extraída e volta para cima do pano original (as dobras ficam) antes de simplificar."""
import numpy as np, bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def triangulos(o, dg):
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3)
    T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", T); bpy.data.meshes.remove(me); return V, T.reshape(-1, 3)


def _pontos(V, T, passo):
    """Pontos espalhados em cada triângulo, a menos de um passo uns dos outros."""
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; L = np.maximum(np.linalg.norm(B - A, axis=1), np.maximum(np.linalg.norm(C - A, axis=1), np.linalg.norm(C - B, axis=1))); n = np.clip(np.ceil(L / passo).astype(int), 1, 60); saida = []
    for k in np.unique(n):
        q = n == k; i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing="ij"); m = i + j <= k; u, v = (i[m] / k)[None, :, None], (j[m] / k)[None, :, None]; saida.append((A[q][:, None] * (1 - u - v) + B[q][:, None] * u + C[q][:, None] * v).reshape(-1, 3))
    return np.concatenate(saida)


def _viz(a):
    """Dilata uma casa nas seis direções."""
    o = a.copy(); o[1:] |= a[:-1]; o[:-1] |= a[1:]; o[:, 1:] |= a[:, :-1]; o[:, :-1] |= a[:, 1:]; o[:, :, 1:] |= a[:, :, :-1]; o[:, :, :-1] |= a[:, :, 1:]; return o


def _cubo(a):
    for e in range(3): s = np.moveaxis(a, e, 0); o = s.copy(); o[1:] |= s[:-1]; o[:-1] |= s[1:]; a = np.moveaxis(o, 0, e)
    return a


def _dilata(a, r):
    for k in range(r): a = _viz(a) if k % 2 == 0 else _cubo(a)
    return a


def _borra(d, n=2):
    for _ in range(n):
        for e in range(3): s = np.moveaxis(d, e, 0); o = s.copy(); o[1:-1] = (s[:-2] + 2 * s[1:-1] + s[2:]) / 4; d = np.moveaxis(o, 0, e)
    return d


def _rede(d, lo, h):
    """Malha de quadrados na passagem por 0,5 (surface nets)."""
    s = d > 0.5; soma = np.zeros([k - 1 for k in d.shape] + [3], np.float32); conta = np.zeros([k - 1 for k in d.shape], np.int32); cruz = []
    for e in range(3):
        a, b = [slice(None)] * 3, [slice(None)] * 3; a[e], b[e] = slice(0, -1), slice(1, None); a, b = tuple(a), tuple(b); q = np.argwhere(s[a] != s[b]); i = tuple(q.T); da, db = d[a][i], d[b][i]; p = q.astype(np.float32); p[:, e] += (0.5 - da) / np.where(np.abs(db - da) < 1e-6, 1, db - da)
        u, v = [k for k in range(3) if k != e]; ok = (q[:, u] > 0) & (q[:, v] > 0) & (q[:, u] < d.shape[u] - 1) & (q[:, v] < d.shape[v] - 1); q, p, dentro = q[ok], p[ok], s[a][i][ok]; cel = []
        for du, dv in ((-1, -1), (0, -1), (0, 0), (-1, 0)): c = q.copy(); c[:, u] += du; c[:, v] += dv; np.add.at(soma, tuple(c.T), p); np.add.at(conta, tuple(c.T), 1); cel.append(c)
        cruz.append((e, cel, dentro))
    ids = np.full(conta.shape, -1, np.int64); m = conta > 0; ids[m] = np.arange(m.sum()); V = soma[m] / conta[m][:, None] * h + lo; F = []
    for e, cel, dentro in cruz: f = np.stack([ids[tuple(c.T)] for c in cel], 1); vira = dentro if e != 1 else ~dentro; f[~vira] = f[~vira][:, ::-1]; F.append(f)
    return V, np.concatenate(F)


def _alisa(V, F, n, k):
    a = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); a = np.concatenate([a, a[:, ::-1]]); g = np.bincount(a[:, 0], minlength=len(V))[:, None]
    for _ in range(n):
        s = np.zeros_like(V); np.add.at(s, a[:, 0], V[a[:, 1]]); V = V + k * (s / np.maximum(g, 1) - V)
    return V


def _beira(V, F, voltas=30):
    """A borda da casca seguia a grade, em degraus (dava para ver em volta da máscara): alisa só o contorno."""
    a = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); u, c = np.unique(np.sort(a, 1), axis=0, return_counts=True); u = u[c == 1]; g = np.bincount(u.ravel(), minlength=len(V)); b = np.flatnonzero(g == 2)
    u = np.concatenate([u, u[:, ::-1]]); V = V.copy()
    for _ in range(voltas): s = np.zeros_like(V); np.add.at(s, u[:, 0], V[u[:, 1]]); V[b] += 0.5 * (s[b] / 2 - V[b])
    return V


def casca(panos, tampas, outros=(), h=0.011, r=3, tris=5600):
    """panos: objetos que viram a pele. tampas: o que só fecha buraco (o corpo por dentro). outros: peças que já cobrem o que têm perto (máscara, luva, bota). Devolve (malha simplificada, KD da malha densa, normais)."""
    dg = bpy.context.evaluated_depsgraph_get(); G = [triangulos(o, dg) for o in panos]; Q = [triangulos(o, dg) for o in tampas]; P = np.concatenate([_pontos(V, T, h * 0.6) for V, T in G + Q])
    lo = P.min(0) - h * (r + 5); lo[2] = -h * (r + 5); hi = P.max(0) + h * (r + 5); n = np.ceil((hi - lo) / h).astype(int) + 1; oc = np.zeros(n, bool); oc[tuple(((P - lo) / h + 0.5).astype(int).T)] = True; chao = int(round(-lo[2] / h)); piso = oc.copy(); piso[:, :, :chao] = True
    livre = ~_dilata(piso, r); f = np.zeros_like(oc); f[:, :, -1] = livre[:, :, -1]
    while True:
        g = _viz(f) & livre
        if g.sum() == f.sum(): break
        f = g
    fora = _dilata(f, r) & ~oc; fora[:, :, :chao] = True; V, F = _rede(_borra((~fora).astype(np.float32)), lo.astype(np.float32), h)
    # só a maior ilha
    pai = np.arange(len(V))
    while True:
        m = pai[F].min(1); nv = pai.copy(); [np.minimum.at(nv, F[:, k], m) for k in range(4)]; nv = nv[nv]
        if (nv == pai).all(): break
        pai = nv
    q, c = np.unique(pai, return_counts=True); bom = pai == q[c.argmax()]; F = F[bom[F].all(1)]; novo = np.cumsum(bom) - 1; V = V[bom]; F = novo[F]
    # de volta para cima do pano: as dobras voltam, os remendos ficam lisos
    todos = np.concatenate([V_ for V_, _ in G]); of = np.cumsum([0] + [len(V_) for V_, _ in G[:-1]]); bv = BVHTree.FromPolygons(todos.astype(float).tolist(), np.concatenate([T + o for (_, T), o in zip(G, of)]).astype(int).tolist()); D = np.full(len(V), 9.0)
    for i, v in enumerate(V):
        a = bv.find_nearest(Vector(v), 0.05)
        if a[0] is not None:
            D[i] = a[3]
            if a[3] < h * 1.7: V[i] = v + (np.array(a[0]) - v) * 0.88
    V = _alisa(V, F, 2, 0.35)
    # mão, pé e rosto saem: as luvas, as botas e a máscara já cobrem. O resto do remendo (o pescoço) fica, como pano
    X = [triangulos(o, dg) for o in outros]
    if X:
        ox = np.cumsum([0] + [len(V_) for V_, _ in X[:-1]]); bx = BVHTree.FromPolygons(np.concatenate([V_ for V_, _ in X]).astype(float).tolist(), np.concatenate([T + o for (_, T), o in zip(X, ox)]).astype(int).tolist())
        alto = float(V[:, 2].max()) - 0.42                                             # no rosto a folga é maior: a borda do capuz fica aberta em volta da máscara
        perto = np.array([D[i] > 0.018 and bx.find_nearest(Vector(v), 0.048 if v[2] > alto else 0.022)[0] is not None for i, v in enumerate(V)]); F = F[~perto[F].all(1)]
    F = F[~((V[F][:, :, 2] < 0.012).all(1))]; us = np.unique(F); mp = np.full(len(V), -1); mp[us] = np.arange(len(us)); V, F = V[us], mp[F]; V = _beira(V, F)
    me = bpy.data.meshes.new("casca"); me.from_pydata(V.astype(float).tolist(), [], F.astype(int).tolist()); me.update(); from mathutils.kdtree import KDTree
    nd = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("normal", nd); nd = nd.reshape(-1, 3); kd = KDTree(len(V)); [kd.insert(Vector(v), i) for i, v in enumerate(V)]; kd.balance()
    vol = float((V[F[:, 0]] * np.cross(V[F[:, 1]], V[F[:, 2]])).sum())                    # sinal do volume: as faces olham para fora?
    if vol < 0: me.flip_normals(); me.update(); nd = -nd
    o = bpy.data.objects.new("casca", me); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new("d", "DECIMATE"); d.ratio = min(1.0, tris / (2 * len(F))); bpy.context.view_layer.update(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    print("CASCA", len(F), "quadros →", sum(len(p.vertices) - 2 for p in m2.polygons), "tri", flush=True); bpy.data.objects.remove(o, do_unlink=True); return m2, kd, nd
