"""Gente do jogo: corpos do MakeHuman (CC0), pano com simulação de tecido e cabelo em mechas.
A regra é a da seção 9.4: silhueta errada antes de detalhe. Tudo em metros, frente −Y, pés em z = 0."""
import bmesh
import numpy as np
from base import *
import carne
import mhumano as MH

# corpo do MakeHuman (frente +X, esquerda +Y) → cômodo (frente −Y, esquerda +X)
R_BASE = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]], float)
LADOS = ("L", "R")


# ── corpo ──────────────────────────────────────────────────────────
class Corpo(MH.Human):
    def __init__(s, spec, altura):
        super().__init__(spec)
        k = altura / s.lm["height"]
        s.V0 = s.V0 * k; s.J = {n: v * k for n, v in s.J.items()}; s.V = s.V0; s._dirty = True; s.lm = s._landmarks(); s.k = k
        if spec.get("male", 0) < 0.5 and spec.get("age", 30) > 14: s._peito_liso()

    def _peito_liso(s, raio=0.052, voltas=60):
        """Debaixo do pano o peito é uma curva só: sem a ponta, que marcava a blusa. Vale para a pele e para a malha de apoio onde as roupas se prendem."""
        B = MH.base(); V = s.V0; z0, z1 = float(s.J[s.bones["spine03"]["head"]][2]), float(s.J[s.bones["neck01"]["head"]][2]); corpo = np.array(sorted({i for f in B["f"]["body"] for i in f}))
        for lado in (1, -1):
            q = corpo[(V[corpo, 1] * lado > 0.035) & (V[corpo, 1] * lado < 0.14) & (V[corpo, 2] > z0) & (V[corpo, 2] < z1 - 0.06)]; c = V[q[V[q, 0].argmax()]].copy(); d = np.linalg.norm(V - c, axis=1); perto = d < raio * 1.35; viz = {}
            for fs in (B["f"]["body"], B["f"].get("helper-tights", [])):
                for f in fs:
                    if all(perto[i] for i in f):
                        for i, j in zip(f, f[1:] + f[:1]): viz.setdefault(i, set()).add(j); viz.setdefault(j, set()).add(i)
            ids = np.array([i for i in viz if d[i] < raio]); w = np.clip(1 - d[ids] / raio, 0, 1) ** 0.5
            for _ in range(voltas): m = np.array([V[list(viz[i])].mean(0) for i in ids]); V[ids] += (m - V[ids]) * (0.6 * w)[:, None]

    def alongar(s, osso, f):
        p, q = s.joint(osso), s.joint(osso, "tail"); d = q - p; n = np.linalg.norm(d); d = d / n
        A = np.eye(3) + (f - 1) * np.outer(d, d); S = np.eye(4); S[:3, :3] = A; S[:3, 3] = p - A @ p
        T = np.eye(4); T[:3, 3] = d * n * (f - 1)
        sub = s._sub(osso); s.M[osso] = S @ s.M[osso]
        for b in sub[1:]: s.M[b] = T @ s.M[b]
        s._dirty = True

    def gira(s, osso, eixo, graus): s.rotate(osso, MH._rot(eixo, rad(graus)))

    def braco(s, lado, ponta, polo=(-0.4, 0.5, -0.5)):
        """polo = para onde o cotovelo aponta; o y vale "para fora" dos dois lados (o arm() já espelha o direito: um y negativo punha o cotovelo dentro do tronco)."""
        s.arm(lado, ponta, (polo[0], abs(polo[1]), polo[2]), False)

    def dedos(s, lado, k): s.grip(lado, k)

    def dedos_longos(s, f):
        for l in LADOS:
            for d in range(1, 6):
                for seg in range(1, 4): s.alongar(f"finger{d}-{seg}.{l}", f)

    def assenta(s, z=0.0):
        """Desce o corpo até o pé tocar o chão."""
        V = s.skin(); m = V[MH.B_body_idx()][:, 2].min(); T = np.eye(4); T[2, 3] = z - m
        for b in s.M: s.M[b] = T @ s.M[b]
        s._dirty = True

    def pos(s, v): return Vector(R_BASE @ np.asarray(v, float))
    def junta(s, osso, fim="head"): return s.pos(s.joint(osso, fim))


def mira(H, d, tomba=0.0, quanto=1.0):
    """Só a cabeça: vira para a direção d (no corpo, frente +X), seja onde for."""
    ang = lambda v: (math.degrees(math.atan2(v[1], v[0])), math.degrees(math.asin(max(-1, min(1, v[2] / np.linalg.norm(v))))))
    fr = lambda: H.M["head"][:3, :3] @ np.array([1.0, 0, 0])
    y1, p1 = ang(d); y0, _ = ang(fr()); dy = ((y1 - y0 + 180) % 360 - 180) * quanto
    for o, k in (("neck01", 0.22), ("neck02", 0.30), ("head", 0.48)): H.gira(o, (0, 0, 1), dy * k)
    dp = (p1 - ang(fr())[1]) * quanto
    for o, k in (("neck02", 0.35), ("head", 0.65)): lat = H.M["head"][:3, :3] @ np.array([0, 1.0, 0]); H.gira(o, tuple(lat / np.linalg.norm(lat)), -dp * k)
    if tomba: f = fr(); H.gira("head", tuple(f / np.linalg.norm(f)), tomba)


def _malha_grupo(H, grupos, nome, mat, filtro=None, folga=0.0, pai=None, suave=True):
    """Pedaço da malha do corpo, na pose. Se o material é pele (pele_mat), sai a pele de foto certa para a idade, com o relevo do rosto."""
    B = MH.base(); V = (R_BASE @ H.skin().T).T; par = [(f, u) for g in grupos for f, u in zip(B["f"][g], B["fuv"][g])]; pl = mat.name.split(".")[0] in carne.PELES; fundo = None
    if pl: q = mat.name.split(".")[0]; H.cava = carne.CAVA.get(q, 0.08); mat = carne.pele(q, carne.quem(H)); D, fundo = carne.relevo(H, H.cava); V = V + (R_BASE @ (H.M["head"][:3, :3] @ D.T)).T
    if filtro: par = [(f, u) for f, u in par if all(filtro(i) for i in f)]
    faces = [f for f, _ in par]; us = sorted({i for f in faces for i in f}); mp = {i: k for k, i in enumerate(us)}
    o = malha(nome, [tuple(V[i]) for i in us], [tuple(mp[i] for i in f) for f in faces], mat, suave, pai)
    if par: o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", B["uv"][[k for _, u in par for k in u]].astype(np.float32).ravel())
    o["pontos"] = us                                                                   # de que ponto do corpo veio cada ponto da malha
    if pl: o.data.attributes.new("fundo", "FLOAT", "POINT").data.foreach_set("value", fundo[us].astype(np.float32))
    if folga:
        o.data.update(); no = np.empty(len(us) * 3, np.float32); o.data.vertices.foreach_get("normal", no); co = np.array([V[i] for i in us]) + no.reshape(-1, 3) * folga
        o.data.vertices.foreach_set("co", co.astype(np.float32).ravel()); o.data.update()
    return o


def pele_mat(nome="pele_velha", cor=(0.46, 0.40, 0.36), veias=0.5, rugos=0.5):
    """Só anota a pele pedida: quem escolhe a foto (idade, homem ou mulher) é _malha_grupo, que conhece o corpo."""
    carne.PELES[nome] = (cor, veias, rugos)
    if nome not in base_mats(): base_mats()[nome] = novo_mat(nome)[0]
    return base_mats()[nome]


def base_mats():
    import base
    return base._mats


def corpo_malha(H, mat, pai=None, nome="corpo", sem=None):
    """sem = os pontos que a roupa cobre (trajes.por_baixo): não se desenham."""
    fica = {i for f in MH.base()["f"]["body"] if any(k not in sem for k in f) for i in f} if sem else None      # uma volta a mais, por baixo da barra da roupa
    o = _malha_grupo(H, ["body"], nome, mat, fica.__contains__ if sem else None, pai=pai)
    if getattr(H, "cava", None) is not None and pai is not None and np.abs(H.M["jaw"][:3, :3] - H.M["head"][:3, :3]).max() > 0.06: carne.dentes(H, pai)      # boca aberta: há dentes lá dentro
    return o


olhos, arregala = carne.olhos, carne.arregala


# ── pano ───────────────────────────────────────────────────────────
def _campo(v, f, lo, n, vx):
    """Distância com sinal (em voxels, dentro positivo) de cada ponto da grade à casca de uma peça fechada, medida nas três direções dos eixos: na superfície ela é exata."""
    from mathutils.bvhtree import BVHTree
    bv = BVHTree.FromPolygons([tuple(p) for p in v], f); perto = np.full(n, 9.0, np.float32); voto = np.zeros(n, np.int8); i0 = np.maximum(np.floor((v.min(0) - lo) / vx).astype(int) - 2, 0); i1 = np.minimum(np.ceil((v.max(0) - lo) / vx).astype(int) + 3, n)
    for e in range(3):
        b, c = (e + 1) % 3, (e + 2) % 3; eixo = lo[e] + vx * np.arange(i0[e], i1[e]); d = Vector((0, 0, 0)); d[e] = 1.0
        for p in range(i0[b], i1[b]):
            for q in range(i0[c], i1[c]):
                o = Vector((0, 0, 0)); o[e] = v[:, e].min() - 0.05; o[b] = lo[b] + vx * p + 1.7e-4; o[c] = lo[c] + vx * q + 2.3e-4; hs = []
                while len(hs) < 40:
                    h = bv.ray_cast(o, d)[0]
                    if h is None: break
                    hs.append(h[e]); o[e] = h[e] + 1e-4
                if not hs: continue
                hs = np.array(hs); ix = [0, 0, 0]; ix[e] = slice(i0[e], i1[e]); ix[b] = p; ix[c] = q; ix = tuple(ix)
                perto[ix] = np.minimum(perto[ix], np.abs(eixo[:, None] - hs).min(1) / vx); voto[ix] += (np.searchsorted(hs, eixo) % 2).astype(np.int8) if len(hs) % 2 == 0 else 0
    return np.where(voto >= 2, 1.0, -1.0) * np.minimum(perto, 4.0)


def _casca_de(F, lo, vx, nome):
    """A malha onde o campo troca de sinal: um ponto por cubinho cortado (no meio dos cortes das arestas dele), uma face de quatro lados por aresta cortada. É uma casca fechada, miúda e uniforme."""
    n = np.array(F.shape); S = F > 0; cel = lambda M, q: M[q[0]:n[0] - 1 + q[0], q[1]:n[1] - 1 + q[1], q[2]:n[2] - 1 + q[2]]; so = np.zeros((*(n - 1), 3)); ct = np.zeros(n - 1)
    for a in [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]:
        for e in range(3):
            if a[e]: continue
            b = tuple(a[k] + (k == e) for k in range(3)); fa, fb = cel(F, a), cel(F, b); m = (fa > 0) != (fb > 0); t = np.where(m, fa / np.where(m, fa - fb, 1), 0)
            for k in range(3): so[..., k] += m * (a[k] + (t if k == e else 0))
            ct += m
    at = ct > 0; ix = -np.ones(n - 1, int); ix[at] = np.arange(int(at.sum())); V = lo + (np.argwhere(at) + so[at] / ct[at][:, None]) * vx; faces = []
    for e in range(3):
        u, w = (e + 1) % 3, (e + 2) % 3; a = S.take(range(n[e] - 1), e); b = S.take(range(1, n[e]), e); g = np.argwhere(a != b); g = g[(g[:, u] > 0) & (g[:, w] > 0) & (g[:, u] < n[u] - 1) & (g[:, w] < n[w] - 1)]; d = a[tuple(g.T)]; c4 = []
        for du, dw in ((1, 1), (0, 1), (0, 0), (1, 0)): h = g.copy(); h[:, u] -= du; h[:, w] -= dw; c4.append(ix[tuple(h.T)])
        c4 = np.stack(c4, 1); c4[~d] = c4[~d][:, ::-1]; faces.append(c4)
    me = bpy.data.meshes.new(nome); me.from_pydata([tuple(q) for q in V], [], np.concatenate(faces).tolist()); me.update(); return _novo(nome, me)


def volume(objs, voxel=0.016, nome="volume", alisa=6, apaga=True):
    """Une várias peças fechadas numa superfície só (malha uniforme, boa para simular tecido). É feito aqui porque o remalhador por voxels do Blender depende do OpenVDB, que nem toda instalação tem: sem ele, o modificador não avisa e não faz nada."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); pecas = []
    for o in objs:
        ev = o.evaluated_get(dg); me = ev.to_mesh(); me.transform(o.matrix_world); me.calc_loop_triangles(); pecas.append((np.array([tuple(v.co) for v in me.vertices]), [tuple(t.vertices) for t in me.loop_triangles])); ev.to_mesh_clear()
    if len(objs) == 1:                                                                 # uma peça só: não há o que fundir, só alisar
        me = bpy.data.meshes.new_from_object(objs[0].evaluated_get(dg)); me.transform(objs[0].matrix_world); o = _novo(nome, me)
        if alisa: s = o.modifiers.new("lis", "SMOOTH"); s.iterations = alisa; s.factor = 0.6; aplica(o)
        if apaga: bpy.data.objects.remove(objs[0], do_unlink=True)
        return o
    lo = np.min([v.min(0) for v, _ in pecas], 0) - voxel * 4; n = np.ceil((np.max([v.max(0) for v, _ in pecas], 0) - lo) / voxel).astype(int) + 5; F = np.full(n, -9.0, np.float32); dona = np.zeros(n, np.int16)
    for k, (v, f) in enumerate(pecas): c = _campo(v, f, lo, n, voxel); dona[c > F] = k; F = np.maximum(F, c)
    o = _casca_de(F, lo, voxel, nome); c = np.array([tuple(q.center) for q in o.data.polygons]); o.data.attributes.new("peca", "INT", "FACE").data.foreach_set("value", dona[tuple(np.rint((c - lo) / voxel).astype(int).T)].astype(np.int32))      # de que peça veio cada face
    if alisa: s = o.modifiers.new("lis", "SMOOTH"); s.iterations = alisa; s.factor = 0.5; aplica(o)
    if apaga:
        for x in objs: bpy.data.objects.remove(x, do_unlink=True)
    return o


def _novo(nome, me):
    o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); return o


def aplica(o):
    """Fixa os modificadores na malha."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg); mats = list(o.data.materials)
    o.modifiers.clear(); o.data = me
    if not me.materials:
        for m in mats: me.materials.append(m)
    return o


def recorta(o, tira):
    """Apaga as faces em que tira(centro, normal) é verdade (abre barra, gola, manga)."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if tira(f.calc_center_median(), f.normal)], context="FACES"); bm.to_mesh(o.data); bm.free(); return o


def corta(o, ponto, normal, peca=None):
    """Corta reto a malha de volume(): tira o que passa do plano e põe a borda em cima dele (a malha miúda corta em escadinha). peca = só o que veio daquela peça (a ordem de quem chamou volume): a manga, e não o corpo encostado nela."""
    p, n = Vector(ponto), Vector(normal).normalized(); bm = bmesh.new(); bm.from_mesh(o.data); c = bm.faces.layers.int.get("peca"); fora = [f for f in bm.faces if (f.calc_center_median() - p).dot(n) > 0 and (peca is None or f[c] == peca)]
    vs = {v for f in fora for v in f.verts}; bmesh.ops.delete(bm, geom=fora, context="FACES")
    for v in vs:
        if v.is_valid and v.is_boundary: v.co -= n * (v.co - p).dot(n)
    bm.to_mesh(o.data); bm.free(); return o


def _preso(pes, zt):
    """Onde a roupa fica presa enquanto cai: só na gola, soltando aos poucos. No ombro ela assenta sozinha, sem bico."""
    return lambda co: max(0.0, min(1.0, (1.45 - math.hypot((co.x - pes.x) / 0.100, (co.y - pes.y) / 0.092)) / 0.55)) if co.z > zt else 0.0


def simula(pano_, colisores, quadros=45, fixa=None, massa=0.2, tensao=12.0, dobra=0.4, qualidade=6, folga=0.006, auto=False, vento=0.0, atrito=8.0):
    """Cai o tecido em cima dos corpos e congela a última pose. fixa(co) → peso do alfinete (0 a 1)."""
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, quadros
    for c in colisores:
        if "col" not in c.modifiers:
            m = c.modifiers.new("col", "COLLISION"); c.collision.thickness_outer = folga; c.collision.thickness_inner = 0.02; c.collision.cloth_friction = atrito; c.collision.damping = 0.6
    vg = None
    if fixa:
        vg = pano_.vertex_groups.new(name="alf")
        for v in pano_.data.vertices:
            w = fixa(v.co)
            if w > 0: vg.add([v.index], w, "REPLACE")
    cl = pano_.modifiers.new("tecido", "CLOTH"); s = cl.settings
    s.quality = qualidade; s.mass = massa; s.air_damping = 2.0; s.tension_stiffness = s.compression_stiffness = tensao; s.shear_stiffness = tensao * 0.4; s.bending_stiffness = dobra
    s.tension_damping = s.compression_damping = 6; s.shear_damping = 4; s.bending_damping = 0.6
    if vg: s.vertex_group_mass = "alf"; s.pin_stiffness = 4
    cs = cl.collision_settings; cs.collision_quality = 3; cs.distance_min = folga; cs.use_self_collision = auto; cs.self_distance_min = 0.004
    cl.point_cache.frame_start, cl.point_cache.frame_end = 1, quadros
    for f in range(1, quadros + 1): sc.frame_set(f)
    aplica(pano_); sc.frame_set(1)
    for v in pano_.vertex_groups: pano_.vertex_groups.remove(v)
    return pano_


def veste(o, mat, esp=0.004, sub=1, pai=None):
    o.data.materials.clear(); o.data.materials.append(mat)
    for f in o.data.polygons: f.use_smooth = True
    if sub: m = o.modifiers.new("sub", "SUBSURF"); m.levels = m.render_levels = sub
    if esp: m = o.modifiers.new("esp", "SOLIDIFY"); m.thickness = esp; m.offset = 0
    if pai is not None: o.parent = pai
    return o


def funil(centro, aneis, lados=96, nome="funil", pregas=0.0, sem=1, sobe=12, franzido=0.0):
    """Tubo fechado por anéis (z, rx, ry, dx, dy). pregas = fundura das dobras na barra (metros), sumindo para cima. franzido = pregas miúdas que nascem no peito, do pano costurado franzido."""
    rnd = random.Random(sem); fas = [rnd.uniform(0, 6.28) for _ in range(5)]; v, f = [], []; base_ = aneis; aneis = []
    for i in range(len(base_) - 1):                                                    # mais anéis, para a dobra ter malha
        for k in range(sobe): t = k / sobe; aneis.append(tuple(p + (q - p) * (t * t * (3 - 2 * t) if j else t) for j, (p, q) in enumerate(zip(base_[i], base_[i + 1]))))
    aneis.append(base_[-1]); z0, z1 = aneis[0][0], aneis[-1][0]
    for z, rx, ry, dx, dy in aneis:
        h = max(0.0, 1 - (z - z0) / (z1 - z0)); am = pregas * h ** 1.3; fz = franzido * max(0.0, min(1.0, (h - 0.10) / 0.16))
        for k in range(lados):
            a = 2 * math.pi * k / lados; d = am * (0.6 * math.sin(7 * a + fas[0] + h * 0.8) + 0.45 * math.sin(11 * a + fas[1] - h) + 0.3 * math.sin(17 * a + fas[2]) + 0.35 * math.sin(3 * a + fas[3]))
            if fz: d += fz * (0.62 * math.sin(24 * a + fas[4] + 1.7 * math.sin(2 * a + fas[1]) + h * 0.9) + 0.42 * math.sin(33 * a + fas[0] + 1.2 * math.sin(3 * a + fas[2]) - h * 0.6))
            v.append((centro[0] + dx + (rx + d) * math.cos(a), centro[1] + dy + (ry + d) * math.sin(a), z))
    for i in range(len(aneis) - 1):
        for k in range(lados): k2 = (k + 1) % lados; f.append((i * lados + k, i * lados + k2, (i + 1) * lados + k2, (i + 1) * lados + k))
    f.append(tuple(range(lados))[::-1]); f.append(tuple((len(aneis) - 1) * lados + k for k in range(lados)))
    return malha(nome, v, f, None, True)


def segmento(a, b, ra, rb, nome="seg", lados=16):
    """Cápsula de a até b (manga, perna de calça)."""
    a, b = Vector(a), Vector(b); d = b - a; o = torno([(0.001, -ra * 0.9), (ra * 0.7, -ra * 0.6), (ra, 0), (rb, d.length), (rb * 0.7, d.length + rb * 0.6), (0.001, d.length + rb * 0.9)], *a, None, lados, nome=nome)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.modifiers.clear()
    return o


def loft(secoes, lados=56, passos=7, nome="loft", expo=2.6, pregas=0.0):
    """Volume por seções transversais (centro, direção, meia-largura em X, meia-altura): saia de quem está sentado."""
    S = []
    for i in range(len(secoes) - 1):
        (c0, d0, a0, b0), (c1, d1, a1, b1) = secoes[i], secoes[i + 1]
        for k in range(passos): t = k / passos; S.append((Vector(c0).lerp(Vector(c1), t), Vector(d0).lerp(Vector(d1), t).normalized(), a0 + (a1 - a0) * t, b0 + (b1 - b0) * t))
    c, d, a, b = secoes[-1]; S.append((Vector(c), Vector(d).normalized(), a, b)); v, f = [], []
    for i, (c, d, a, b) in enumerate(S):
        n = Vector((1, 0, 0)).cross(d).normalized()
        for k in range(lados):
            t = 2 * math.pi * k / lados; ct, st = math.cos(t), math.sin(t); on = 1 + pregas * i / len(S) * math.sin(9 * t + 1.3)
            v.append(tuple(c + Vector((1, 0, 0)) * (a * on * math.copysign(abs(ct) ** (2 / expo), ct)) + n * (b * on * math.copysign(abs(st) ** (2 / expo), st))))
    for i in range(len(S) - 1):
        for k in range(lados): k2 = (k + 1) % lados; f.append((i * lados + k, i * lados + k2, (i + 1) * lados + k2, (i + 1) * lados + k))
    f.append(tuple(range(lados))[::-1]); f.append(tuple((len(S) - 1) * lados + k for k in range(lados)))
    o = malha(nome, v, f, None, True); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o


# ── cabelo ─────────────────────────────────────────────────────────
def cabelo_mat(nome, cor, var=0.35):
    if nome in base_mats(): return base_mats()[nome]
    m, nt, N, L, b = novo_mat(nome); g = N.new("ShaderNodeHairInfo")
    c = mistura(nt, tuple(x * (1 - var) for x in cor), tuple(min(1, x * (1 + var)) for x in cor), g.outputs["Random"], "MIX")
    L.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.36; b.inputs["Specular IOR Level"].default_value = 0.45
    base_mats()[nome] = m
    return m


def cabelo(H, mat, n=1500, comp=(0.5, 0.75), larg=0.0045, passos=26, rosto=True, semente=5, pai=None, esferas=(), queda=0.5, volume_=0.018, frente=1.0, nome="cabelo", filhos=11):
    """Mechas repartidas no meio, coladas no crânio até a orelha e depois soltas, caindo com a gravidade. rosto=True: as da frente descem pelo rosto."""
    rng = np.random.default_rng(semente); V = (R_BASE @ H.skin().T).T; p, nr = carne._raizes(H, carne.couro(H), n, rng)
    B = MH.base(); idx = np.array([i for i in MH.B_body_idx() if MH._cat(B["dom"][i]) == "head"]); cab = V[idx]; frente_d, lado_d, cima = carne.eixos(H); g = np.array([0, 0, -1.0])
    # a cabeça como elipsoide no referencial dela
    ax = np.stack([frente_d, lado_d, cima], 1); loc = (cab - cab.mean(0)) @ ax; ce = cab.mean(0) + ax @ ((loc.max(0) + loc.min(0)) / 2); ra = (loc.max(0) - loc.min(0)) / 2 + 0.004; e = (p - ce) @ ax / ra; virada = float(cima[2]) < 0.30; rz = float(np.sqrt(((ax[2] * ra) ** 2).sum()))      # virada: de cabeça para baixo, quem diz até onde o cabelo acompanha o crânio é a gravidade
    lado = np.sign(e[:, 1:2] + rng.normal(0, 0.05, (n, 1))); tras = np.clip(-e[:, :1] + 0.1, 0, 1); d = (lado_d * lado * (0.95 - 0.5 * tras) - frente_d * tras * 0.8) * (0.30 if virada else 1.0) + nr * 0.10 + (g * 1.6 if virada else -cima * 0.6) * np.clip(1 - e[:, 2:3], 0, 1)                      # penteado: do risco para os lados e para trás
    if rosto: q = (rng.random((n, 1)) < 0.62 * frente) & (e[:, :1] > 0.05); d = np.where(q, frente_d * 0.95 + lado_d * lado * 0.35 * rng.random((n, 1)) - cima * 0.1, d)
    d = d + rng.normal(0, 0.10, (n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); L_ = rng.uniform(*comp, (n, 1)); passo = L_ / passos; pts = [p.copy()]; vol = 1 + volume_ * (0.3 + 0.7 * rng.random((n, 1))) / ra.mean()
    for i in range(passos):
        q = min(1.0, queda * (0.16 + i / passos * 2.6)); d = d * (1 - q) + g * q + rng.normal(0, 0.035, (n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); p = p + d * passo
        e = (p - ce) @ ax / ra; k = np.linalg.norm(e, axis=1, keepdims=True); perto = (((p - ce)[:, 2:3] / rz if virada else e[:, 2:3]) > -0.55) & (k > vol); novo = np.where(k < vol, vol, np.where(perto, vol + (k - vol) * 0.35, k)); p = np.where(np.abs(novo - k) > 1e-6, ce + (e / np.maximum(k, 1e-4) * novo * ra) @ ax.T, p)      # nem dentro da cabeça nem armado
        if virada: w = p - ce; w[:, 2] = 0; p = p - np.where(perto, 0.0, 0.030) * w * rng.uniform(0.2, 1.8, (n, 1))                       # solto no ar, o cabelo pende para o meio
        for (sc, sr) in esferas:
            w = p - np.asarray(sc); k = np.linalg.norm(w, axis=1, keepdims=True); p = np.where(k < sr, np.asarray(sc) + w / np.maximum(k, 1e-4) * sr, p)
        d = p - pts[-1]; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; pts.append(p.copy())
    carne.touca(H, mat, pai); return carne.fitas(carne.feixe(np.stack(pts, 1), rng, filhos, 0.0085, 0.30, 0.0024), larg * 0.075, mat, rng, frente_d, nome, pai)                      # cada mecha vira um feixe de fios


def cachos(H, mat, n=1500, semente=3, pai=None):
    """Cabelo curto, crespo, de permanente (a Albertina viva, na foto)."""
    return carne.crespo(H, mat, pai, n, semente)


# ── ela ────────────────────────────────────────────────────────────
VELHA = dict(age=86, male=0.0, muscle=0.05, weight=0.05, height=0.6)


def contorno(H, z, folga=0.03, partes=("torso", "hips", "uleg", "lleg", "foot", "neck")):
    """Centro e meia-largura do corpo (sem os braços) na altura z: a roupa nasce por fora dele."""
    B = MH.base(); V = (R_BASE @ H.skin().T).T
    if not hasattr(H, "_cats"): ix = np.array(MH.B_body_idx()); H._cats = (ix, np.array([MH._cat(B["dom"][i]) for i in ix]))
    ix, ca = H._cats; P = V[ix[np.isin(ca, partes)]]; q = P[np.abs(P[:, 2] - z) < 0.035]
    if len(q) < 4: return None
    a, b = q[:, :2].min(0), q[:, :2].max(0); return (a + b) / 2, (b - a) / 2 + folga


def _camisola(H, barra=0.12, mangas=0.62, rodada=1.0, quadros=40, corpo_o=None, fixos=None, extra=(), voxel=0.0115, cintura=1.0, massa=0.22, pregas=0.034, franzido=0.011):
    """Camisola de algodão, franzida no peito: volume folgado em volta do corpo, cortado e simulado. mangas > 1: passa do cotovelo."""
    sL, sR = H.junta("upperarm01.L"), H.junta("upperarm01.R"); pes = H.junta("neck01"); quad = H.junta("root"); c = (sL + sR) / 2
    zt = max(sL.z, sR.z); peito = H.junta("spine02"); larg = abs(sL.x - sR.x) / 2
    an = []; niveis = [barra - 0.03, barra + (quad.z - barra) * 0.33, barra + (quad.z - barra) * 0.7, quad.z, quad.z + (zt - quad.z) * 0.35, quad.z + (zt - quad.z) * 0.7, zt - 0.07]
    for i, z in enumerate(niveis):
        (cx, cy), (rx, ry) = contorno(H, z, 0.03 + 0.05 * rodada * max(0, 1 - i / 4)); cresce = 1.12
        if i < 3 and an is not None:                                                    # a saia nunca é mais estreita que o quadril
            (hx, hy), (qx, qy) = contorno(H, quad.z, 0.03); rx, ry = max(rx, qx * (1 + 0.10 * rodada * (3 - i))), max(ry, qy * (1 + 0.10 * rodada * (3 - i)))
        an.append((z, rx * cresce, ry * cresce, cx, cy))
    an += [(zt + 0.035, larg * 0.75, 0.085, c.x, c.y), (zt + 0.085, 0.085, 0.075, pes.x, pes.y)]
    pecas = [funil((0, 0), an, 200, pregas=pregas, franzido=franzido)]
    fim = []
    for l in LADOS:
        a, b, w = H.junta("upperarm01." + l), H.junta("lowerarm01." + l), H.junta("wrist." + l); cima_ = Vector((math.copysign(0.004, a.x - c.x), 0, 0.012)); q = a + (b - a) * min(1.0, mangas); pecas.append(segmento(a + cima_, q, 0.070, 0.084 if mangas <= 1 else 0.074)); d = b - a
        if mangas > 1: q = b + (w - b) * (mangas - 1); pecas.append(segmento(b, q, 0.064, 0.076)); d = w - b
        fim.append((len(pecas) - 1, q, d))
    g = volume(pecas + list(extra), voxel, "camisola", 1); corta(g, (0, 0, barra), (0, 0, -1)); corta(g, (0, 0, zt + 0.078), (0, 0, 1), 0); [corta(g, q, d, k) for k, q, d in fim]      # a barra, a gola e a boca das mangas
    if quadros:
        simula(g, [corpo_o] + list(fixos or []), quadros, _preso(pes, zt), massa=massa, tensao=13, dobra=0.05, folga=0.007)
    return g


def _gola(o, H, larg=0.080, fundo=0.052):
    """Decote redondo na frente da camisola já caída, com a borda em cima da curva (a malha miúda corta em escadinha)."""
    nk = H.junta("neck01"); alto = max(H.junta("upperarm01." + l).z for l in LADOS) + 0.084; e = lambda p: ((p.x - nk.x) / larg) ** 2 + ((p.z - alto) / fundo) ** 2; recorta(o, lambda p, n: p.y < nk.y and e(p) < 1); bm = bmesh.new(); bm.from_mesh(o.data)
    for v in bm.verts:
        if v.is_boundary and v.co.y < nk.y and 0.5 < e(v.co) < 1.7: r = math.sqrt(e(v.co)); v.co.x = nk.x + (v.co.x - nk.x) / r; v.co.z = alto + (v.co.z - alto) / r
    bm.to_mesh(o.data); bm.free(); return o


def camisola_mat(nome="camisola", cor=(0.62, 0.6, 0.55), suja=0.55):
    if nome in base_mats(): return base_mats()[nome]
    m, nt, N, L, b = novo_mat(nome); v = coord(nt, "Object")
    c = mistura(nt, cor, rampa(nt, ruido(nt, v, 3.2, 9, 0.65), 0.36, 0.62, (0.5, 0.46, 0.4), (1, 1, 1)), suja)
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 0.10); L.new(v, mp.inputs["Vector"]); c = mistura(nt, c, rampa(nt, ruido(nt, mp.outputs[0], 34, 5, 0.6), 0.40, 0.62, (0.55, 0.50, 0.43), (1, 1, 1)), suja * 0.75)      # água suja que escorreu
    c = mistura(nt, c, rampa(nt, ruido(nt, v, 19, 6, 0.7), 0.30, 0.44, (0.50, 0.44, 0.36), (1, 1, 1)), suja * 0.8)
    g = N.new("ShaderNodeSeparateXYZ"); L.new(v, g.inputs[0]); r = rampa(nt, g.outputs[2], 0.05, 0.5, (0.42, 0.38, 0.32), (1, 1, 1)); c = mistura(nt, c, r, suja)
    L.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.92; b.inputs["Specular IOR Level"].default_value = 0.1
    bw = N.new("ShaderNodeBump"); bw.inputs["Strength"].default_value = 0.15; bw.inputs["Distance"].default_value = 0.003; L.new(ruido(nt, v, 140, 3), bw.inputs["Height"]); br = N.new("ShaderNodeBump"); br.inputs["Strength"].default_value = 0.55; br.inputs["Distance"].default_value = 0.012; L.new(ruido(nt, v, 21, 5, 0.55, 1.4), br.inputs["Height"]); L.new(br.outputs["Normal"], bw.inputs["Normal"]); L.new(bw.outputs["Normal"], b.inputs["Normal"])
    base_mats()[nome] = m
    return m


def _alonga_ela(H):
    """Uma pessoa de verdade, só um pouco comprida demais: o bastante para incomodar sem parecer desenho."""
    for o, f in (("upperleg01", 1.08), ("upperleg02", 1.08), ("lowerleg01", 1.09), ("lowerleg02", 1.09), ("upperarm01", 1.20), ("upperarm02", 1.20), ("lowerarm01", 1.26), ("lowerarm02", 1.26), ("wrist", 1.06)):
        for l in LADOS: H.alongar(f"{o}.{l}", f)
    for o, f in (("spine03", 1.10), ("spine02", 1.08), ("spine01", 1.08), ("neck01", 1.18), ("neck02", 1.20), ("neck03", 1.20)): H.alongar(o, f)
    H.dedos_longos(1.20)


def junta_pes(H, dist=0.17):
    """Fecha as pernas até os tornozelos ficarem a dist metros um do outro."""
    for l, s in (("L", 1), ("R", -1)):
        q, t = H.joint("upperleg01." + l), H.joint("foot." + l); at = math.atan2(t[1] - q[1], q[2] - t[2]); al = math.atan2(s * dist / 2 - q[1], q[2] - t[2]); H.gira("upperleg01." + l, (1, 0, 0), math.degrees(al - at)); H.gira("foot." + l, (1, 0, 0), -math.degrees(al - at))


def _braco_len(H, l): return sum(np.linalg.norm(H.joint(b, "tail") - H.joint(b)) for b in (f"upperarm01.{l}", f"upperarm02.{l}", f"lowerarm01.{l}", f"lowerarm02.{l}"))


def _cabeca(H, tomba, vira, lado, baixa):
    H.gira("neck01", (1, 0, 0), lado * tomba * 0.35); H.gira("neck02", (1, 0, 0), lado * tomba * 0.3)
    if vira: H.gira("neck02", (0, 0, 1), vira * 0.35); H.gira("head", (0, 0, 1), vira * 0.65)
    f = R_BASE.T @ np.array([0, 0, 0]); M = H.M["head"][:3, :3]; fr = M @ np.array([1.0, 0, 0]); H.gira("head", tuple(fr / np.linalg.norm(fr)), lado * tomba * 0.5)
    ld = M @ np.array([0, 1.0, 0]); H.gira("head", tuple(ld / np.linalg.norm(ld)), baixa)


def _variantes(H, g, variantes, tomba, lado, baixa, cab, ir, dedo):
    """Um corpo por variante: (graus da cabeça, dedos). O vestido é o mesmo."""
    import copy
    for i, (vira, dd) in enumerate(variantes):
        h = copy.deepcopy(H); _cabeca(h, tomba, vira, lado, baixa); v = vazio(nome=f"v{i}", pai=g)
        for l in LADOS: h.dedos(l, dedo + dd * (1 if l == "L" else 0.6))
        corpo_malha(h, pele_mat(), v)
        if ir: olhos(h, v, ir)
        omb = [tuple(h.junta("upperarm01." + l)) for l in LADOS]; pe = tuple(h.junta("spine01") + Vector((0, 0, 0.02)))
        cabelo(h, cabelo_mat("grisalho", (0.17, 0.165, 0.155)), cab, (0.42, 0.66), 0.0042, 20, True, 5, v, [(omb[0], 0.08), (omb[1], 0.08), (pe, 0.12)], queda=0.95, volume_=0.008)
        if i: esconde(v)
    return H


def ela_em_pe(tomba=46, vira=0.0, altura=1.72, nome="ela_em_pe", inclina=5, lado=1, quadros=32, cab=1500, ir=0.0, dedo=0.2, variantes=None):
    """Ela em pé: 2,1 m, magra, cabeça tombada de lado, cabelo no rosto, braços até abaixo do joelho.
    vira = quanto a cabeça gira para o lado da câmera (graus)."""
    H = Corpo(VELHA, altura); g = vazio(nome=nome); _alonga_ela(H); junta_pes(H)
    H.gira("spine02", (0, 1, 0), inclina); H.gira("neck01", (0, 1, 0), 14)
    for l, s in (("L", 1), ("R", -1)):
        S = H.joint("upperarm01." + l); T = _braco_len(H, l); H.braco(l, S + np.array([0.06, s * 0.13, -0.985 * T]), (-1.0, 0.25, 0))
    H.assenta(); c = corpo_malha(H, pele_mat()); cam = _camisola(H, 0.10, 0.42, 0.8, quadros, c, massa=0.2); veste(cam, camisola_mat(), 0.004, 1, g); bpy.data.objects.remove(c, do_unlink=True)
    _variantes(H, g, variantes or [(vira, 0)], tomba, lado, 10, cab, ir, dedo)
    return g, H


def senta(H, coxa=84, canela=80, abre=5):
    """Dobra quadril e joelho (graus). O corpo fica com o quadril na origem dele: depois use assento()."""
    for l, s in (("L", 1), ("R", -1)):
        H.gira("upperleg01." + l, (0, 1, 0), -coxa); H.gira("upperleg01." + l, (0, 0, 1), s * abre); H.gira("lowerleg01." + l, (0, 1, 0), canela); H.gira("foot." + l, (0, 1, 0), coxa - canela)


def assento(H, z, x=0.0):
    """Leva o traseiro para a altura z e o quadril para x (frente do corpo = +x)."""
    B = MH.base(); V = H.skin(); contorno(H, 0.5); ix, ca = H._cats; q = V[ix[ca == "hips"]]; T = np.eye(4); T[2, 3] = z - np.quantile(q[:, 2], 0.03); T[0, 3] = x - H.joint("root")[0]
    for b in H.M: H.M[b] = T @ H.M[b]
    H._dirty = True


def _vestido_sentado(H, corpo_o, barra=0.16, quadros=26, colis=(), folga=0.035, mangas=0.42, voxel=0.014, massa=0.25, solto=0.03, ponta=0.0):
    """Vestido de quem está sentado: tronco, coxas e canelas viram um volume só, que depois cai. ponta = quanto a barra avança para o bico do sapato ficar por dentro."""
    q = H.junta("root"); zt = max(H.junta("upperarm01.L").z, H.junta("upperarm01.R").z); an = []; tr = ("torso", "neck")
    for k in range(6):
        z = q.z + 0.05 + (zt - 0.07 - q.z - 0.05) * k / 5; r = contorno(H, z, folga, tr)
        if r: an.append((z, r[0][0], r[0][1], r[1][0], r[1][1]))
    an = [(z, rx, ry, cx, cy) for z, cx, cy, rx, ry in an]; sL, sR = H.junta("upperarm01.L"), H.junta("upperarm01.R"); c = (sL + sR) / 2; larg = abs(sL.x - sR.x) / 2; pes = H.junta("neck01")
    an = [(q.z - 0.09, an[0][1] * 1.1, an[0][2] * 1.1, an[0][3], an[0][4])] + an + [(zt + 0.035, larg * 0.75, 0.085, c.x, c.y), (zt + 0.085, 0.085, 0.075, pes.x, pes.y)]; pecas = [funil((0, 0), an, 64, sobe=4)]
    for l in LADOS: a, b = H.junta("upperarm01." + l), H.junta("lowerarm01." + l); pecas.append(segmento(a + Vector((math.copysign(0.004, a.x - c.x), 0, 0.012)), a + (b - a) * mangas, 0.070, 0.078))
    j = lambda o: (H.junta(o + ".L") + H.junta(o + ".R")) / 2; ab = lambda o: abs(H.junta(o + ".L").x - H.junta(o + ".R").x) / 2
    mq, mj, mf = j("upperleg01"), j("lowerleg01"), j("foot"); co = (mj - mq).normalized(); fr = Vector((0, -1, 0)); w = contorno(H, q.z + 0.02, folga, ("torso", "hips"))[1][0]; up = Vector((0, 0, 1))
    pecas.append(loft([(mq - co * 0.14 + up * 0.02, co, w * 0.9, 0.10 + solto), (mq + co * 0.03, co, w + 0.03, 0.125 + solto), (mj - co * 0.06, co, ab("lowerleg01") + 0.10 + solto, 0.085 + solto),
                       (mj + fr * (0.055 + solto) - up * 0.015, (co - up).normalized(), ab("lowerleg01") + 0.11 + solto, 0.09 + solto), (mj + fr * 0.03 - up * 0.13, -up, ab("lowerleg01") + 0.115 + solto, 0.105 + solto),
                       (Vector((mf.x, mf.y - 0.02 - ponta, barra - 0.04)), -up, max(ab("foot"), ab("lowerleg01")) + 0.14 + solto, 0.15 + solto + ponta)]))
    g = volume(pecas, voxel, "vestido", 4); corta(g, (0, 0, barra), (0, 0, -1)); corta(g, (0, 0, zt + 0.078), (0, 0, 1), 0)
    for k, l in enumerate(LADOS): p, q = H.junta("upperarm01." + l), H.junta("lowerarm01." + l); corta(g, p + (q - p) * mangas, q - p, k + 1)
    if quadros: simula(g, [corpo_o] + list(colis), quadros, _preso(pes, zt), massa=massa, tensao=13, dobra=0.05, folga=0.007)
    return g


def ela_sentada(tomba=42, vira=0.0, z_assento=0.44, nome="ela_sentada", quadros=24, cab=1500, ir=0.0, lado=-1, recosta=-6, variantes=None):
    """A pose da foto, só que errada: tronco e pescoço compridos demais, braços pendurados até o chão."""
    H = Corpo(VELHA, 1.62); g = vazio(nome=nome); _alonga_ela(H)
    for o, f in (("spine05", 1.25), ("spine04", 1.25)): H.alongar(o, f)
    senta(H, 86, 82, 3); H.gira("spine05", (0, 1, 0), recosta); H.gira("spine02", (0, 1, 0), 12); H.gira("neck01", (0, 1, 0), 16); assento(H, z_assento)
    for l, s in (("L", 1), ("R", -1)):
        S = H.joint("upperarm01." + l); T = _braco_len(H, l); z = max(0.16, S[2] - 0.985 * T); H.braco(l, np.array([S[0] + 0.04, s * 0.36, z]), (-1.0, 0.4, 0))
    c = corpo_malha(H, pele_mat()); v = _vestido_sentado(H, c, 0.12, quadros); veste(v, camisola_mat(), 0.004, 1, g); bpy.data.objects.remove(c, do_unlink=True)
    _variantes(H, g, variantes or [(vira, 0)], tomba, lado, 10, cab, ir, 0.12)
    return g, H


def maos_no_colo(H, alto=0.135, frente=0.62, lado=0.05, polo=(-0.6, 0.9, -0.35), fecha=0.5):
    """As mãos pousadas no colo de quem está sentado. alto = altura do punho acima do eixo da coxa: 0.19 enquanto o pano cai (senão ele cobre as mãos), 0.135 depois."""
    r = H.joint("root")
    for l, s in (("L", 1), ("R", -1)): q = H.joint("lowerleg01." + l); H.braco(l, np.array([r[0] + (q[0] - r[0]) * frente, s * lado, q[2] + alto]), polo); fecha and H.dedos(l, fecha)


def albertina_1979(olha=0.0, z_assento=0.44, nome="albertina", quadros=22, variantes=None):
    """Dona Albertina viva, 58 anos, como na foto: mãos no colo, vestido claro, cabelo branco armado. olha = 0 a 1: levanta a cabeça para a câmera."""
    import copy
    H = Corpo(dict(age=68, male=0.0, muscle=0.35, weight=0.55, height=0.4), 1.56); g = vazio(nome=nome)
    senta(H, 84, 80, 4); H.gira("spine05", (0, 1, 0), -7); assento(H, z_assento)
    maos_no_colo(H, 0.19); c = corpo_malha(H, pele_mat("pele_viva", (0.5, 0.42, 0.37), 0.15)); v = _gola(_vestido_sentado(H, c, 0.2, quadros, mangas=0.75), H, 0.076, 0.046); veste(v, pano("vestido_79", (0.62, 0.58, 0.5), 0.35, 60, 0.12), 0.004, 1, g); bpy.data.objects.remove(c, do_unlink=True)
    maos_no_colo(H, fecha=0)
    for i, ol in enumerate(variantes or [olha]):
        h = copy.deepcopy(H); h.gira("neck01", (0, 1, 0), 16 - 34 * ol); h.gira("head", (0, 0, 1), -30 * ol); h.gira("head", (0, 1, 0), 8 - 24 * ol); w = vazio(nome=f"v{i}", pai=g)
        corpo_malha(h, pele_mat("pele_viva", (0.5, 0.42, 0.37), 0.15), w); olhos(h, w); cachos(h, cabelo_mat("permanente", (0.6, 0.58, 0.54), 0.15), pai=w)
        if i: esconde(w)
    return g, H
