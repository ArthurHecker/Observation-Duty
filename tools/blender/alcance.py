"""Onde, na imagem, aparece o que uma cena mexeu: o contorno dos objetos escondidos, movidos ou criados, visto da câmera com raios.
A comparação de imagens (assa.caixas) perde o que é escuro na frente do escuro: meia televisão ficava no lugar."""
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
PASSO, FOLGA = 6, 8                                                                      # pixels entre um raio e outro; margem em volta


def _raios(nomes, W, H):
    objs = [o for o in (bpy.data.objects.get(n) for n in nomes) if o and not o.hide_render and o.type in ("MESH", "CURVE", "FONT", "SURFACE", "META")]
    if not objs: return None
    sc = bpy.context.scene; cam = sc.camera; velho = {o: o.hide_viewport for o in sc.objects}
    try:
        for o in sc.objects:
            if o.hide_viewport != o.hide_render: o.hide_viewport = o.hide_render
        bpy.context.view_layer.update(); dep = bpy.context.evaluated_depsgraph_get(); alvo = {o.name for o in objs}; xs, ys = [], []
        for o in objs:
            for c in o.evaluated_get(dep).bound_box:
                p = world_to_camera_view(sc, cam, o.matrix_world @ Vector(c))
                if p.z <= 0.05: xs += [0, W]; ys += [0, H]                                # rente à lente ou atrás dela: pode ser em qualquer lugar
                else: xs.append(p.x * W); ys.append((1 - p.y) * H)
        x0, x1, y0, y1 = (int(max(0, min(m, v))) for v, m in ((min(xs), W), (max(xs), W), (min(ys), H), (max(ys), H)))
        if x1 - x0 < 1 or y1 - y0 < 1: return None
        passo = max(3, PASSO if (x1 - x0) * (y1 - y0) < 260000 else PASSO * 2); org = cam.matrix_world.translation; q = [v.copy() for v in cam.data.view_frame(scene=sc)]; m = cam.matrix_world      # cantos: direita-cima, direita-baixo, esquerda-baixo, esquerda-cima
        lx, rx, ty, by, z = q[3].x, q[0].x, q[0].y, q[1].y, q[0].z; ax, ay = [], []
        for y in range(y0, y1 + 1, passo):
            for x in range(x0, x1 + 1, passo):
                d = (m @ Vector((lx + (rx - lx) * x / W, ty + (by - ty) * y / H, z)) - org).normalized(); ok, *_, o, _m = sc.ray_cast(dep, org, d)
                if ok and o.name in alvo: ax.append(x); ay.append(y)
        if not ax: return None
        return [max(0, min(ax) - passo), max(0, min(ay) - passo), min(W, max(ax) + passo), min(H, max(ay) + passo)]
    finally:
        for o, h in velho.items():
            try:
                if o.hide_viewport != h: o.hide_viewport = h
            except ReferenceError: pass


def depois(m, W, H):
    """Com a cena ainda montada: onde aparece o que ela pôs ou moveu."""
    return _raios(m.tocados(), W, H)


def antes(nomes, W, H):
    """Com a cena já desfeita: onde aparecia o que ela tirou do lugar."""
    return _raios(nomes, W, H)


def folga(r, W, H): return [max(0, r[0] - FOLGA), max(0, r[1] - FOLGA), min(W, r[2] + FOLGA), min(H, r[3] + FOLGA)]
