"""Rodada 9: as anomalias pequenas, lidas de tools/dados/sutis.txt. Um móvel ou objeto do próprio cômodo que mudou de lugar, virou, trocou com outro, sumiu ou apareceu repetido.
base.historia chama registra(); cada ação devolve a função da cena (N, m, q)."""
from base import *
import os, sys

LUZ = ("LIGHT", "CAMERA", "EMPTY")


def _lista(v):
    if isinstance(v, dict): return _lista(v.get("g"))
    if isinstance(v, (list, tuple)): return [o for x in v for o in _lista(x)]
    return [v] if isinstance(v, bpy.types.Object) else []


def acha(N, *refs):
    """Os objetos de cada nome; filho de outro que já está na lista sai (vai junto com ele)."""
    r = []
    for n in refs:
        if n[0] == "@":
            k, _, i = n[1:].partition(":"); v = N.get(k); g = _lista(v[int(i)] if i else v)
        else: g = [bpy.data.objects[n]] if n in bpy.data.objects else []
        if not g: raise SystemExit("sutis: não achei " + n)
        r += g
    return [o for o in r if not any(p in r for p in _pais(o))]


def _pais(o):
    while o.parent: o = o.parent; yield o


def medida(objs):
    bpy.context.view_layer.update()
    P = [o.matrix_world @ Vector(c) for g in objs for o in [g] + filhos(g) if o.type not in LUZ and not o.hide_render for c in o.bound_box]
    return (Vector([min(p[k] for p in P) for k in range(3)]), Vector([max(p[k] for p in P) for k in range(3)])) if P else None


def em_cima(g):
    """O que está apoiado no móvel vai junto com ele."""
    r = list(g); a, b = medida(g)
    soltos = [(o, medida([o])) for o in bpy.context.scene.objects if o.parent is None and o not in g and o.type not in ("LIGHT", "CAMERA")]
    for _ in range(2):
        for o, k in soltos:
            if k is None or o in r: continue
            c, d = k; x, y = (c.x + d.x) / 2, (c.y + d.y) / 2
            if a.x - 0.02 < x < b.x + 0.02 and a.y - 0.02 < y < b.y + 0.02 and c.z > a.z + 0.06 and d.x - c.x < (b.x - a.x) * 1.25 and d.y - c.y < (b.y - a.y) * 1.25 and c.z < b.z + 0.10: r.append(o); b.z = max(b.z, d.z)
    return r


def aplica(m, objs, T):
    bpy.context.view_layer.update()
    for o in objs:
        l, r, e, q = o.location.copy(), o.rotation_euler.copy(), o.scale.copy(), o.rotation_quaternion.copy(); m.nomes |= {x.name for x in [o] + filhos(o)}
        m._g(lambda o=o, l=l, r=r, e=e, q=q: (setattr(o, "location", l), setattr(o, "rotation_euler", r), setattr(o, "scale", e), setattr(o, "rotation_quaternion", q)))
        pai = o.parent.matrix_world @ o.matrix_parent_inverse if o.parent else Matrix()
        o.matrix_basis = pai.inverted() @ T @ o.matrix_world
    bpy.context.view_layer.update()


def foi(*nomes, d=(0, 0, 0), giro=0, roda=(0, 0, 0), deita=None, chao=None, sobe=0, centro=0):
    """d: quanto andou (m). giro: em volta de si mesmo. roda e deita: nos eixos do cômodo; quem deita fica no chão. chao: altura em que assenta. sobe: leva o que está em cima. centro: gira pelo meio (peça de parede)."""
    def f(N, m, q=0):
        g = acha(N, *nomes); g = em_cima(g) if sobe else g; a, b = medida(g); c = (a + b) / 2
        if not centro and not any(roda) and not deita: c.z = a.z
        rx, ry, rz = deita[0] if deita else roda[0], deita[1] if deita else roda[1], roda[2] + giro
        T = Matrix.Translation(c + Vector([*d, 0][:3])) @ Matrix.Rotation(rad(rz), 4, "Z") @ Matrix.Rotation(rad(ry), 4, "Y") @ Matrix.Rotation(rad(rx), 4, "X") @ Matrix.Translation(-c); aplica(m, g, T)
        z = chao if chao is not None else a.z if (deita or any(roda)) and not centro else None
        if z is not None: aplica(m, g, Matrix.Translation((0, 0, z - medida(g)[0].z)))
    return f


def some(*nomes): return lambda N, m, q=0: m.esconder(*acha(N, *nomes))


def troca(x, y, parede=0):
    """Um vai para o lugar do outro: pelo meio (parede) ou pelo pé."""
    def f(N, m, q=0):
        A, B = (acha(N, *(k if isinstance(k, tuple) else (k,))) for k in (x, y)); (a, b), (c, d) = medida(A), medida(B); u = (c + d) / 2 - (a + b) / 2
        if not parede: u.z = c.z - a.z
        aplica(m, A, Matrix.Translation(u)); aplica(m, B, Matrix.Translation(-u))
    return f


def _copia(o, pai=None):
    c = o.copy(); bpy.context.scene.collection.objects.link(c)
    if pai: c.parent = pai; c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    for k in o.children: _copia(k, c)
    return c


def mais(nome, d=(0, 0, 0), giro=0):
    def f(N, m, q=0):
        c = _copia(acha(N, nome)[0]); m.novo(c); a, b = medida([c]); p = (a + b) / 2
        aplica(m, [c], Matrix.Translation(p + Vector([*d, 0][:3])) @ Matrix.Rotation(rad(giro), 4, "Z") @ Matrix.Translation(-p))
    return f


def fichas(com):
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dados")
    if p not in sys.path: sys.path.append(p)
    import novas
    return [b for b in novas.le([com]) if "acao" in b]


def registra(G, com):
    F = fichas(com); jeitos = dict(foi=foi, some=some, troca=troca, mais=mais)
    for b in F: G.setdefault("ANOM", {})[b["id"]] = eval(b["acao"], {"__builtins__": {}}, jeitos); G.setdefault("NOITES", {})[b["id"]] = b["noites"]
