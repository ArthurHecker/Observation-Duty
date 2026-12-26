"""O cavalinho de balanço do Davi: madeira entalhada, pintada de tordilho e já gasta, com sela, rédeas e crina de fios. Frente = +X, pivô no chão, 98 cm até a ponta da orelha.
A forma é fundida de várias peças uma vez só e fica em build/moldes/cavalinho.npz; sem o arquivo, a cena funde de novo (meio minuto).
Refazer: blender -b --python tools/blender/cavalinho.py"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base as B_
from base import *

ARQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "build", "moldes", "cavalinho.npz")
CORPO_Y, CABECA_Y = 0.84, 0.74                                                          # o cavalo é mais alto do que largo


def _funde():
    """Tronco, pescoço, cabeça e pernas numa casca só, alisada como madeira lixada. → pontos e faces"""
    from gente import segmento, volume
    P = []

    def s(a, b, ra, rb, ky=1.0):
        o = segmento(a, b, ra, rb, lados=20); o.matrix_world = Matrix.Diagonal((1, ky, 1, 1)) @ Matrix.LocRotScale(o.location, o.rotation_euler, o.scale); P.append(o)
    k, c = CORPO_Y, CABECA_Y
    s((-0.185, 0, 0.545), (-0.165, 0, 0.540), 0.142, 0.140, k); s((-0.16, 0, 0.530), (0.17, 0, 0.535), 0.128, 0.130, k); s((0.08, 0, 0.510), (-0.04, 0, 0.500), 0.128, 0.128, k); s((0.195, 0, 0.550), (0.205, 0, 0.540), 0.130, 0.122, k)
    s((0.185, 0, 0.620), (0.300, 0, 0.815), 0.108, 0.066, 0.78); s((0.135, 0, 0.665), (0.275, 0, 0.880), 0.060, 0.046, 0.62)                  # pescoço e crista
    s((0.312, 0, 0.880), (0.392, 0, 0.848), 0.066, 0.063, c); s((0.375, 0, 0.822), (0.352, 0, 0.800), 0.060, 0.052, 0.66)                     # nuca e queixada
    s((0.395, 0, 0.850), (0.520, 0, 0.778), 0.055, 0.037, c); s((0.520, 0, 0.776), (0.556, 0, 0.760), 0.038, 0.034, 0.92); s((0.372, 0, 0.790), (0.498, 0, 0.712), 0.036, 0.023, 0.86)      # focinho e, por baixo, a mandíbula aberta
    for y in (-1, 1):
        s((0.405, y * 0.036, 0.884), (0.440, y * 0.034, 0.866), 0.013, 0.010); s((0.548, y * 0.022, 0.775), (0.560, y * 0.022, 0.765), 0.014, 0.012)                                            # arco do olho e a asa da narina
        s((0.195, y * 0.062, 0.480), (0.262, y * 0.090, 0.315), 0.062, 0.036); s((0.262, y * 0.090, 0.315), (0.276, y * 0.104, 0.185), 0.036, 0.024); s((0.276, y * 0.104, 0.185), (0.300, y * 0.110, 0.125), 0.024, 0.026); s((0.262, y * 0.090, 0.320), (0.266, y * 0.092, 0.300), 0.039, 0.036)
        s((-0.195, y * 0.066, 0.500), (-0.165, y * 0.084, 0.372), 0.080, 0.050); s((-0.165, y * 0.084, 0.372), (-0.268, y * 0.098, 0.268), 0.050, 0.031); s((-0.268, y * 0.098, 0.268), (-0.262, y * 0.106, 0.175), 0.031, 0.024); s((-0.262, y * 0.106, 0.175), (-0.244, y * 0.110, 0.125), 0.024, 0.026)
    o = volume(P, 0.0085, "cavalo_f", 9); v = np.array([tuple(q.co) for q in o.data.vertices], "f4"); f = np.array([tuple(p.vertices) for p in o.data.polygons], "i4"); bpy.data.objects.remove(o, do_unlink=True)
    os.makedirs(os.path.dirname(ARQ), exist_ok=True); np.savez_compressed(ARQ, v=v, f=f); return v, f


def _pinta(v):
    """Tordilho: manchinhas claras em fundo cinza na anca, no lombo e no pescoço; pernas e focinho escuros; a tinta falta onde a mão pega."""
    rnd = random.Random(12); luz, cinza, preto, pau = (np.array(c) for c in ((0.60, 0.57, 0.51), (0.215, 0.205, 0.195), (0.050, 0.045, 0.042), (0.25, 0.155, 0.088))); s = 0.050
    centro = np.array([(-0.42 + s * i + rnd.uniform(-0.014, 0.014), 0.15 * lado * 0 + s * j + rnd.uniform(-0.014, 0.014), 0.30 + s * k + rnd.uniform(-0.014, 0.014)) for i in range(18) for j in range(-3, 4) for k in range(12) for lado in (1,)]); cor = np.zeros((len(v), 3))
    for a in range(0, len(v), 2000): b = v[a:a + 2000]; cor[a:a + 2000, 0] = np.sqrt(((b[:, None] - centro[None]) ** 2).sum(-1)).min(1)
    d = cor[:, 0].copy(); x, y, z = v.T; m = np.clip((d - 0.013) / 0.011, 0, 1); r = np.array([noise.noise(Vector(tuple(q)) * 7.0) for q in v]); r2 = np.array([noise.noise(Vector(tuple(q)) * 23.0 + Vector((5, 1, 9))) for q in v]); r3 = np.array([noise.noise(Vector(tuple(q)) * 60.0) for q in v])
    onde = np.clip((z - 0.40 + 0.10 * r) / 0.13, 0, 1) * np.clip(1.25 - np.clip((x - 0.30) / 0.09, 0, 2), 0, 1); c = luz * (1 - (m * onde)[:, None]) + cinza * (m * onde)[:, None]
    e = np.clip((0.37 - z + 0.05 * r) / 0.14, 0, 1) * np.clip((z - 0.115) / 0.05, 0.25, 1); foc = np.clip((x - 0.50 + 0.02 * r) / 0.035, 0, 1) * (z > 0.6); q = np.maximum(e * 0.90, foc * 0.88); c = c * (1 - q[:, None]) + preto * q[:, None]
    g = np.clip((r2 * 0.62 + r3 * 0.38 + 0.34 * r - 0.30 + 0.16 * ((z > 0.66) & (x < 0.34)) + 0.10 * (z < 0.16)) / 0.035, 0, 1); return c * (1 - g[:, None]) + pau * g[:, None]


def _tinta():
    if "cavalo_tinta" in B_._mats: return B_._mats["cavalo_tinta"]
    m, nt, N, L, b = novo_mat("cavalo_tinta"); a = N.new("ShaderNodeVertexColor"); a.layer_name = "cor"; n = ruido(nt, coord(nt, "Object"), 9.0, 8, 0.6); L.new(mistura(nt, a.outputs["Color"], rampa(nt, n, 0.30, 0.66, (0.60, 0.55, 0.48), (1, 1, 1)), 0.75), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.40
    b.inputs["Specular IOR Level"].default_value = 0.35; B_._mats["cavalo_tinta"] = m; return m


def _fios(nome, linhas, r, mat, pai):
    """Muitos fios num objeto só: cada linha é uma lista de pontos; a ponta afina."""
    cu = bpy.data.curves.new(nome, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 1; cu.resolution_u = 5; cu.materials.append(mat)
    for l in linhas:
        s = cu.splines.new("NURBS"); s.points.add(len(l) - 1); s.use_endpoint_u = True; s.order_u = min(4, len(l))
        for i, (p, q) in enumerate(zip(s.points, l)): p.co = (*q, 1); p.radius = 1.0 if i < len(l) - 1 else 0.25
    o = bpy.data.objects.new(nome, cu); bpy.context.scene.collection.objects.link(o); o.parent = pai; return o


def cavalinho(x, y, rz):
    b = vazio(x, y, 0, rz, "cav_base"); p = vazio(0, 0, 0, 0, "cav", b); d = np.load(ARQ) if os.path.exists(ARQ) else None; v, f = (d["v"], d["f"]) if d is not None else _funde(); rnd = random.Random(6); R = rnd.uniform
    e = madeira("cav_e", (0.10, 0.055, 0.032), (0.05, 0.028, 0.017), 0, 0.4); ti = _tinta(); o = malha("cavalo", [tuple(map(float, q)) for q in v], [tuple(int(i) for i in q) for q in f], ti, True, p); at = o.data.color_attributes.new("cor", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.column_stack([_pinta(np.array(v, float)), np.ones(len(v))]).astype("f4").ravel()); s_ = o.modifiers.new("sub", "SUBSURF"); s_.levels = s_.render_levels = 1
    # balanço: dois arcos de tábua e três travessas
    for s in (-1, 1):
        V = []; n = 40
        for i in range(n + 1):
            t = -0.56 + 1.12 * i / n; z = 0.022 + 0.118 * (abs(t) / 0.56) ** 2.3; inc = math.atan(0.118 * 2.3 / 0.56 * (abs(t) / 0.56) ** 1.3) * (1 if t > 0 else -1); fim = 1 - 0.45 * max(0, (abs(t) - 0.50) / 0.06)
            for a, c in ((-0.013, -0.017), (-0.009, -0.021), (0.009, -0.021), (0.013, -0.017), (0.013, 0.017), (0.009, 0.021), (-0.009, 0.021), (-0.013, 0.017)): V.append((t - math.sin(inc) * c * fim, s * 0.128 + a, z + math.cos(inc) * c * fim))
        malha("arco", V, [(8 * i + k, 8 * i + 8 + k, 8 * i + 8 + (k + 1) % 8, 8 * i + (k + 1) % 8) for i in range(n) for k in range(8)] + [tuple(range(8)), tuple(8 * n + k for k in range(8))[::-1]], e, False, p)
    for xx, l in ((0.305, 0.10), (-0.245, 0.10), (0.03, 0.06)): caixa(l, 0.33, 0.018, xx, 0, 0.074 if abs(xx) > 0.1 else 0.044, e, 0.004, pai=p)
    pr = liso("cav_casco", (0.022, 0.020, 0.018), 0.35, brilho=0.5); [torno([(0.034, 0), (0.036, 0.004), (0.028, 0.044), (0.001, 0.046)], cx, s * 0.110, 0.092, pr, 18, p) for cx in (0.308, -0.240) for s in (-1, 1)]
    # cabeça: orelhas, olhos de vidro arregalados, narinas e os dentes na boca aberta
    for s in (-1, 1):
        o = grade("orelha", 14, 8, lambda u, t: (0.020 * (1 - t) ** 0.7 * math.cos(u * 6.2832) + (0.010 * math.sin(math.pi * t) if math.cos(u * 6.2832) > 0.2 else 0) * -1, 0.0165 * (1 - t) ** 0.6 * math.sin(u * 6.2832), 0.082 * t), ti, p); o.location = (0.322, s * 0.034, 0.925); o.rotation_euler = (rad(-s * 16), rad(12), 0); ca = o.data.color_attributes.new("cor", "FLOAT_COLOR", "POINT"); ca.data.foreach_set("color", np.tile(np.array((0.20, 0.19, 0.18, 1.0), "f4"), len(o.data.vertices)))
        bola(0.0150, 0.4175, s * 0.0405, 0.862, liso("cav_branco", (0.62, 0.58, 0.50), 0.25, brilho=0.6), sy=0.62, pai=p, seg=18); bola(0.0098, 0.4215, s * 0.0452, 0.861, liso("cav_iris", (0.006, 0.0055, 0.005), 0.05, brilho=1.0), sy=0.62, pai=p, seg=16); bola(0.0066, 0.5630, s * 0.0215, 0.7665, pr, sx=0.7, pai=p, seg=12)
        for i in range(5): t = i / 4; caixa(0.0095, 0.0050, 0.012, 0.500 + 0.050 * t, s * (0.0265 - 0.007 * t ** 2), 0.727 - 0.010 * t, liso("cav_dente", (0.58, 0.53, 0.40), 0.4), 0.0015, pai=p, ry=rad(0)); caixa(0.0085, 0.0045, 0.010, 0.455 + 0.038 * t, s * (0.0200 - 0.005 * t ** 2), 0.744 - 0.021 * t, liso("cav_dente", (0.58, 0.53, 0.40), 0.4), 0.0015, pai=p)
    grade("ceu_boca", 8, 4, lambda u, t: (0.395 + 0.135 * u, (t - 0.5) * 0.042, 0.782 - 0.056 * u), liso("cav_boca", (0.060, 0.012, 0.010), 0.4), p); cil(0.012, 0.30, 0.262, 0, 0.770, e, "Y", 14, pai=p)
    # arreios: couro escuro
    co = liso("cav_couro", (0.045, 0.024, 0.016), 0.42, brilho=0.45); ax = Vector((0.866, 0, -0.5)); up = Vector((0.5, 0, 0.866)); el = lambda c, ry, ru: [tuple(Vector(c) + Vector((0, ry * math.cos(a), 0)) + up * (ru * math.sin(a))) for a in [2 * math.pi * k / 14 for k in range(14)]]
    tubo(el((0.480, 0, 0.7995), 0.0345, 0.0445), 0.0045, co, p, "focinheira", True); tubo(el((0.368, 0, 0.862), 0.0525, 0.0690), 0.0045, co, p, "testeira", True); [tubo([(0.480, s * 0.036, 0.798), (0.430, s * 0.045, 0.826), (0.372, s * 0.054, 0.862)], 0.0042, co, p) for s in (-1, 1)]
    [tubo([(0.478, s * 0.036, 0.782), (0.415, s * 0.088, 0.725), (0.300, s * 0.112, 0.690), (0.180, s * 0.085, 0.715), (0.085, s * 0.030, 0.712)], 0.0042, co, p, res=8) for s in (-1, 1)]
    # manta com franja, sela com arção e as correias do estribo
    ry, rz_, zc = 0.128 * CORPO_Y, 0.130, 0.530; an = lambda u, a: math.radians((u - 0.5) * 2 * a); cx_ = lambda q, k: (math.sin(q) * (ry + k), zc + math.cos(q) * (rz_ + k)); vm = pano("sela", (0.17, 0.045, 0.040), 0.4, 60, 0.35)
    grade("manta", 40, 14, lambda u, t: ((t - 0.5) * 0.25, *cx_(an(u, 104), 0.0065 + 0.0025 * math.sin(t * 23 + u * 5))), vm, p, 0.006)
    sela = lambda u, t: ((t - 0.5) * 0.185, *cx_(an(u, 62 - 16 * abs(2 * t - 1) ** 2), 0.016 + (0.034 * abs(2 * t - 1) ** 3.2) * max(0.0, math.cos(an(u, 62) * 1.35)) + 0.006 * math.cos(an(u, 62)))); g = grade("sela", 30, 22, sela, co, p, 0.012); s_ = g.modifiers.new("sub", "SUBSURF"); s_.levels = s_.render_levels = 1
    grade("cilha", 40, 2, lambda u, t: (0.012 + 0.026 * t, *cx_(u * 6.2832, 0.0125)), co, p, 0.004)
    for s in (-1, 1): q = rad(78) * s; yy, zz = cx_(q, 0.018); tubo([(0.030, yy, zz), (0.033, yy + s * 0.012, zz - 0.07), (0.036, yy + s * 0.012, zz - 0.135)], 0.0042, co, p); tubo([(0.036 + 0.020 * math.sin(a), yy + s * 0.012, zz - 0.158 - 0.022 * math.cos(a)) for a in [2 * math.pi * k / 10 for k in range(10)]], 0.0028, M("latao"), p, "estribo", True)
    fr = [[(t, *cx_(rad(104) * s, 0.008)), (t + R(-0.003, 0.003), cx_(rad(104) * s, 0.010)[0], cx_(rad(104) * s, 0)[1] - R(0.018, 0.030))] for s in (-1, 1) for t in np.linspace(-0.122, 0.122, 46)]; _fios("franja", fr, 0.0013, pano("franja_s", (0.42, 0.36, 0.24), 0.2, 60, 0.4), p)
    # crina, topete e rabo: fio por fio, caindo mais para um lado
    cr = pano("crina", (0.045, 0.036, 0.030), 0.3, 30, 0.2); ls = []
    for i in range(210):
        t = i / 209; a = Vector((0.330 - 0.215 * t, 0, 0.930 - 0.205 * t ** 1.15)); s = -1 if rnd.random() < 0.80 else 1; w = (0.052 + 0.045 * t); L = R(0.13, 0.215); j = R(-0.012, 0.012); ls.append([tuple(a + Vector((0, s * 0.004, 0))), tuple(a + Vector((-0.010 + j, s * (0.022 + R(0, 0.012)), 0.010 + R(-0.004, 0.008)))), tuple(a + Vector((-0.012 + j, s * (w + R(0, 0.012)), -0.050))), tuple(a + Vector((-0.010 + 2 * j, s * (w + 0.012 + R(-0.004, 0.012)), -0.62 * L - 0.02))), tuple(a + Vector((-0.004 + 3 * j, s * (w + 0.012 + R(-0.008, 0.016)), -L)))])
    for i in range(46): yy = R(-0.017, 0.017); ls.append([(0.338, yy * 0.5, 0.934), (0.375, yy, 0.934 + R(0, 0.008)), (0.418, yy * 1.5, 0.904), (0.448 + R(-0.012, 0.012), yy * 1.9, 0.868 + R(-0.008, 0.004))])
    for i in range(170): yy = R(-0.020, 0.020); k = R(-0.03, 0.03); ls.append([(-0.312, yy * 0.4, 0.618), (-0.352, yy, 0.640), (-0.392 + k * 0.3, yy * 1.4, 0.560), (-0.402 + k, yy * 2.0, 0.430), (-0.372 + k * 1.4, yy * 1.8 + R(-0.015, 0.015), R(0.240, 0.330))])
    _fios("crina", ls, 0.0019, cr, p); return dict(base=b, piv=p)


if __name__ == "__main__": print("CAVALINHO", len(_funde()[0]), "pontos", flush=True)
