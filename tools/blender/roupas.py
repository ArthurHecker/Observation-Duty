"""Roupas largadas no chão. Cada peça é cortada e costurada como de verdade (frente e costas, mangas, aberta na gola, nos punhos e na barra), pendurada por um ponto e solta: as dobras são as da queda.
A queda é calculada uma vez e guardada em build/roupas/<nome>.npz; sem o arquivo, a cena calcula de novo.
Refazer uma peça: blender -b --python tools/blender/roupas.py -- camisola"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import filhos, malha, rad

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "build", "roupas")

# comprimento, meia-largura da barra até o ombro [(altura, meia-largura)], manga (comprimento, meia-largura do punho, caída em graus), gola (meia-largura), por onde pende (x, y; None = cai aberta, de braços abertos) e a semente
PECAS = {
    "camisola": (1.06, ((0.0, 0.40), (0.45, 0.31), (0.78, 0.25), (1.0, 0.205)), (0.46, 0.060, 42), 0.085, (0.19, 1.04), 1),
    "vestido": (1.00, ((0.0, 0.46), (0.40, 0.33), (0.62, 0.21), (0.80, 0.25), (1.0, 0.200)), (0.22, 0.085, 35), 0.095, None, 2),
    "blusa": (0.58, ((0.0, 0.25), (0.40, 0.235), (0.75, 0.25), (1.0, 0.200)), (0.50, 0.055, 30), 0.080, None, 3),
    "saia": (0.66, ((0.0, 0.48), (0.55, 0.30), (1.0, 0.175)), None, 1.0, (0.16, 0.64), 4),
}


def _molde(nome, malha_=0.026):
    """A peça aberta na mesa: vértices (x, y, z = ±meio vão), faces e as coordenadas da estampa, em metros."""
    comp, lado, manga, gola, _p, sem = PECAS[nome]; ha, la = zip(*lado); ht = lambda v: float(np.interp(v, ha, la)); nv = round(comp / malha_); nu = max(8, 2 * round(ht(0.5) / malha_)); na = round(0.21 / malha_); pos, uv, ind, fac = [], [], {}, []

    def pt(chave, x, y, s, vao):
        k = (*chave, s if vao > 0 else 0)
        if k not in ind: ind[k] = len(pos); pos.append((x, y, s * vao)); uv.append((x + (1.4 if s < 0 else 0), y))
        return ind[k]

    def corpo(i, j, s):
        u, v = 2 * i / nu - 1, j / nv; x = u * ht(v); y = v * comp - 0.045 * v ** 6 * max(0.0, abs(u) - gola / ht(1)) / (1 - gola / ht(1) + 1e-6)
        costura = (abs(u) > 0.999 and not (manga and j > nv - na)) or (j == nv and manga and abs(x) > gola); return pt(("c", i, j), x, y, s, 0 if costura else 0.012 * (1 - u * u) + 0.004)

    def braco(d, k, l, s):
        """d = lado, k = da axila ao ombro, l = ao longo da manga."""
        j = nv - na + k; v = j / nv; a = (d * ht(v), v * comp - (0.045 * v ** 6)); t = l / nl; c, sn = math.cos(rad(manga[2])), math.sin(rad(manga[2])); m = (d * (ht(1) + c * manga[0]), comp - 0.045 - 0.10 - sn * manga[0]); w = (2 * k / na - 1) * manga[1]; b = (m[0] + d * sn * w, m[1] + c * w)
        if l == 0: return corpo(nu if d > 0 else 0, j, s)
        return pt(("m", d, k, l), a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, s, 0 if k in (0, na) else 0.010)
    nl = round(manga[0] / malha_) if manga else 0
    for s in (1, -1):
        q = lambda a, b, c, d: fac.append((a, b, c, d) if s > 0 else (d, c, b, a))
        for i in range(nu):
            for j in range(nv): q(corpo(i, j, s), corpo(i + 1, j, s), corpo(i + 1, j + 1, s), corpo(i, j + 1, s))
        for d in ((1, -1) if manga else ()):
            for k in range(na):
                for l in range(nl):
                    f = (braco(d, k, l, s), braco(d, k, l + 1, s), braco(d, k + 1, l + 1, s), braco(d, k + 1, l, s)); q(*(f if d > 0 else f[::-1]))
    return np.array(pos), [f for f in fac if len(set(f)) == 4], np.array(uv)


def faz(nome):
    """Pendura pelo ponto, solta e deixa assentar. → caminho do arquivo."""
    from gente import aplica, simula
    comp, _l, _m, _g, pega, sem = PECAS[nome]; v, f, uv = _molde(nome); rnd = random.Random(sem); fa = [rnd.uniform(0, 6.28) for _ in range(6)]; g = rad(40 * sem)
    onda = 0.05 * np.sin(v[:, 0] * 9 + fa[0]) * np.cos(v[:, 1] * 5 + fa[1]) + 0.02 * np.sin(v[:, 1] * 17 + fa[2]) * np.sin(v[:, 0] * 15 + fa[3])
    if pega:                                                                           # em pé, já meio amarrotada, presa por um ponto; depois solta inclinada: cai para um lado, não em cima de si
        px, py = pega; o = malha("roupa_sim", [(float(x), float(z + w), float(y) + 0.6) for (x, y, z), w in zip(v, onda)], f, None, True, uvs=[tuple(q) for q in uv]); simula(o, [], 26, lambda c: 1.0 if math.hypot(c.x - px, c.z - py - 0.6) < 0.045 else 0.0, massa=0.16, tensao=10, dobra=0.10, qualidade=5, folga=0.005, auto=True)
        zs = min(q.co.z for q in o.data.vertices); cx = sum(q.co.x for q in o.data.vertices) / len(o.data.vertices); cy = sum(q.co.y for q in o.data.vertices) / len(o.data.vertices)
        for q in o.data.vertices: x, y, z = q.co.x - cx, q.co.y - cy, q.co.z - zs + 0.02; q.co = (x * math.cos(g) - y * math.sin(g) + 0.30 * z, x * math.sin(g) + y * math.cos(g) + 0.10 * z, z)
    else:                                                                              # deitada no ar, com ondas fundas: ao pousar, o pano que sobra vira ruga
        t = 0.5 + 0.5 * np.clip(np.abs(v[:, 0]) / 0.6, 0, 1); h = (onda * 1.5 + 0.045 * np.sin(v[:, 0] * 21 + v[:, 1] * 8 + fa[4]) + 0.03 * np.sin(v[:, 1] * 26 - v[:, 0] * 6 + fa[5])) * t
        o = malha("roupa_sim", [(float(x), float(y), float(z + w) + 0.24 + 0.10 * abs(float(x))) for (x, y, z), w in zip(v, h)], f, None, True, uvs=[tuple(q) for q in uv])
    chao = malha("roupa_chao", [(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [(0, 1, 2, 3)], None, False); simula(o, [chao], 52, None, massa=0.16, tensao=10, dobra=0.10, qualidade=6, folga=0.005, auto=True, atrito=20.0); bpy.data.objects.remove(chao, do_unlink=True)
    p = np.array([tuple(q.co) for q in o.data.vertices]); p[:, 0] -= 0.5 * (p[:, 0].min() + p[:, 0].max()); p[:, 1] -= 0.5 * (p[:, 1].min() + p[:, 1].max()); p[:, 2] -= np.percentile(p[:, 2], 0.5); os.makedirs(PASTA, exist_ok=True); c = os.path.join(PASTA, nome + ".npz")
    np.savez_compressed(c, p=p.astype("f4"), f=np.array(f, "i4"), uv=uv.astype("f4")); bpy.data.objects.remove(o, do_unlink=True); return c


def largada(m, nome, x, y, rz, mat, sobre=(), chao=0.004, esc=1.0):
    """A peça já caída, com o meio em (x, y), acompanhando o relevo do que está embaixo (sobre = tapete…)."""
    from gente import veste
    c = os.path.join(PASTA, nome + ".npz"); d = np.load(c if os.path.exists(c) else faz(nome)); p, cs, sn = d["p"] * esc, math.cos(rad(rz)), math.sin(rad(rz)); bpy.context.view_layer.update(); dep = bpy.context.evaluated_depsgraph_get(); V, F = [], []
    for o in [q for s in sobre for q in filhos(s)]:
        if o.type == "MESH" and not o.hide_render: e = o.evaluated_get(dep); k = len(V); V += [e.matrix_world @ q.co for q in e.data.vertices]; F += [[k + i for i in q.vertices] for q in e.data.polygons]
    bv = BVHTree.FromPolygons(V, F) if F else None; W = []
    for a, b, h in p:
        X, Y = x + float(a) * cs - float(b) * sn, y + float(a) * sn + float(b) * cs; r = bv.ray_cast(Vector((X, Y, 1.2)), Vector((0, 0, -1)))[0] if bv else None; W.append((X, Y, float(h) + max(chao, r.z + 0.003 if r else 0.0)))
    o = malha("roupa_largada", W, [tuple(int(i) for i in f) for f in d["f"]], None, True, uvs=[tuple(map(float, q)) for q in d["uv"]]); veste(o, mat, 0.0028, 2); m.novo(o); return o


if __name__ == "__main__":
    for n in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else PECAS: print("ROUPA", n, faz(n), flush=True)
