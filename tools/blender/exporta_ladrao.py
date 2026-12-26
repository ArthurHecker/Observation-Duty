"""O ladrão que anda pelas câmeras em tempo real: a malha leve, com um esqueleto de 17 ossos, e os movimentos dele.
    blender -b --factory-startup -P tools/blender/exporta_ladrao.py -- <0|1|tv> …      as malhas: project/assets/figuras/ladrao0.glb, ladrao1.glb, ladrao_tv.glb
    blender -b --factory-startup -P tools/blender/exporta_ladrao.py -- clipes           os movimentos: project/data/ladrao.json
Cada vértice leva até dois ossos: UV = os números deles, COLOR.b = quanto vale o primeiro (COLOR.r = cor do pano, COLOR.g = oclusão). Quem move é o shader ladrao.gdshader.
Um quadro de movimento é, para cada osso, a matriz 3 × 4 que leva da pose neutra (a da malha) à pose do quadro, já nos eixos do Godot. O jogo só mistura quadros vizinhos."""
import os, sys, copy, json, base64, struct, math, random
import bmesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from base import *
import gente2 as G2
from gente import Corpo, R_BASE, junta_pes
from gente3 import _ladrao, _veste_ladrao
import mhumano as MH

OSSOS = [("quadril", "root"), ("tronco", "spine05"), ("peito", "spine02"), ("pescoco", "neck01"), ("cabeca", "head"), ("braco_e", "upperarm01.L"), ("ante_e", "lowerarm01.L"), ("mao_e", "wrist.L"), ("braco_d", "upperarm01.R"), ("ante_d", "lowerarm01.R"), ("mao_d", "wrist.R"),
         ("coxa_e", "upperleg01.L"), ("perna_e", "lowerleg01.L"), ("pe_e", "foot.L"), ("coxa_d", "upperleg01.R"), ("perna_d", "lowerleg01.R"), ("pe_d", "foot.R")]
NOMES = [a for a, _ in OSSOS]; REP = {b: k for k, (_, b) in enumerate(OSSOS)}
K4 = np.eye(4); K4[:3, :3] = [[0, 1, 0], [0, 0, 1], [1, 0, 0]]                          # corpo (x frente, y esquerda, z cima) → Godot (x esquerda, y cima, z frente)
SAI = os.path.join(RAIZ, "project", "assets", "figuras")


# ── poses ──────────────────────────────────────────────────────────
PADRAO = dict(inclina=7.0, curva=8.0, torce=0.0, coxa=(4.0, 4.0), joelho=(9.0, 9.0), pe=(0.0, 0.0), abre=5.0, nuca=2.0, cabeca=(0.0, 0.0), mao_e=(0.10, 0.12, -0.46), mao_d=(0.33, -0.02, -0.20), polo_e=(-0.8, 0.5, -0.2), polo_d=(-0.6, 0.6, -0.7), rola=0.0)


def poe(H, p):
    """Ângulos em graus. coxa: para a frente; joelho: dobrado; pe: a ponta para baixo; mao_*: do ombro até o punho, na frente do corpo (x frente, y para fora, z cima)."""
    q = {**PADRAO, **p}
    for k, (l, s) in enumerate((("L", 1), ("R", -1))):
        f, j, e = q["coxa"][k], q["joelho"][k], q["pe"][k]
        H.gira("upperleg01." + l, (1, 0, 0), s * q["abre"]); H.gira("upperleg01." + l, (0, 1, 0), -f); H.gira("lowerleg01." + l, (0, 1, 0), j); H.gira("foot." + l, (0, 1, 0), f - j + e)
    H.gira("spine05", (0, 1, 0), q["inclina"]); H.gira("spine02", (0, 1, 0), q["curva"]); H.gira("spine05", (0, 0, 1), q["torce"] * 0.5); H.gira("spine02", (0, 0, 1), q["torce"] * 0.5)
    c, s_ = math.cos(rad(q["torce"])), math.sin(rad(q["torce"])); R = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]])
    for l, s, m, po in (("L", 1, q["mao_e"], q["polo_e"]), ("R", -1, q["mao_d"], q["polo_d"])): H.braco(l, H.joint("upperarm01." + l) + R @ np.array([m[0], s * m[1], m[2]]), po)
    H.gira("neck01", (0, 1, 0), q["nuca"]); H.gira("neck01", (0, 0, 1), q["cabeca"][0] * 0.4); H.gira("head", (0, 0, 1), q["cabeca"][0] * 0.6); H.gira("head", (0, 1, 0), q["cabeca"][1]); H.assenta(); return H


def neutra(i=0):
    """A pose em que a malha é gravada: braços e pernas afastados, para a manga não pegar o osso do tronco."""
    H = _ladrao(i); junta_pes(H, 0.26)
    for l, s in (("L", 1), ("R", -1)): H.braco(l, H.joint("upperarm01." + l) + np.array([0.04, s * 0.34, -0.40]), (-0.9, 0.3, -0.2)); H.dedos(l, 0.55 if l == "L" else 0.95)
    H.assenta(); return H


bump = lambda x, c, w: math.exp(-(((x - c + math.pi) % (2 * math.pi) - math.pi) / w) ** 2)
mix = lambda a, b, t: tuple(mix(x, y, t) for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * t


def junta_poses(a, b, t): A, B = {**PADRAO, **a}, {**PADRAO, **b}; return {k: mix(A[k], B[k], t) for k in A}


def passada(f, f0, amp, j0, jb, bal):
    """Uma perna em cada metade do ciclo. f = 0: a esquerda está na frente."""
    c, j, e = [], [], []
    for x in (f, f + math.pi):
        x %= 2 * math.pi; sobe = max(0.0, -math.sin(x)); c.append(f0 + amp * math.cos(x)); j.append(j0 + 6 * max(0.0, math.sin(x)) + jb * sobe ** 1.2 * (1.0 if x < 1.5 * math.pi else 0.92)); e.append(24 * bump(x, math.pi * 1.02, 0.55) - 14 * bump(x, math.pi * 1.93, 0.35))
    return dict(coxa=tuple(c), joelho=tuple(j), pe=tuple(e), torce=-bal * math.cos(f), cabeca=(bal * 0.8 * math.cos(f), 0.0))


def anda(f): p = passada(f, 13, 23, 15, 40, 6); s = math.cos(f); return {**p, "inclina": 9, "curva": 11, "mao_e": (0.12 - 0.15 * s, 0.10, -0.43 + 0.03 * abs(s)), "mao_d": (0.34, 0.00, -0.19 + 0.012 * math.cos(2 * f)), "nuca": -4}
def corre(f): p = passada(f, 22, 44, 28, 66, 10); s = math.cos(f); return {**p, "inclina": 15, "curva": 12, "mao_e": (0.16 - 0.26 * s, 0.05, -0.24 + 0.10 * -s), "mao_d": (0.18 + 0.24 * s, 0.05, -0.22 + 0.08 * s), "nuca": -12}
def carrega(f): p = passada(f, 11, 17, 17, 32, 0); return {**p, "inclina": -5, "curva": -2, "mao_e": (0.41, 0.07, -0.50 + 0.008 * math.cos(2 * f)), "mao_d": (0.41, 0.07, -0.50 + 0.008 * math.cos(2 * f)), "polo_e": (-0.6, 0.8, -0.5), "polo_d": (-0.6, 0.8, -0.5), "nuca": 4, "cabeca": (18, 4)}


PE_ = dict(coxa=(9.0, 2.0), joelho=(15.0, 11.0), inclina=8.0, curva=9.0)
JOELHO = dict(coxa=(76.0, 70.0), joelho=(158.0, 155.0), pe=(120.0, 118.0), abre=11.0, inclina=17.0, curva=11.0, nuca=12.0, cabeca=(0.0, 8.0), mao_e=(0.40, -0.02, -0.26), mao_d=(0.33, 0.02, -0.06), polo_e=(-0.3, 0.9, -0.7), polo_d=(-0.5, 0.9, -0.6))
def olha(u): a = -1 + 2 * u; return {**PE_, "torce": 24 * a, "cabeca": (16 * a, 0.0), "mao_d": (0.36, 0.02, -0.15)}
def agacha(u): u = u * u * (3 - 2 * u); p = junta_poses(PE_, JOELHO, u); d = math.sin(math.pi * u); p["inclina"] += 14 * d; p["pe"] = tuple(x * u ** 1.6 / max(u, 1e-3) if u else 0.0 for x in JOELHO["pe"]); return p
def revira(f): c, s = math.cos(f), math.sin(f); return {**JOELHO, "torce": 7 * s, "inclina": 17 + 3 * c, "mao_e": (0.42 + 0.07 * c, -0.02 + 0.09 * s, -0.27 + 0.06 * math.cos(2 * f)), "mao_d": (0.33, 0.02 - 0.02 * s, -0.06), "cabeca": (-6 * s, 9 + 4 * c)}
def mesa(f): c, s = math.cos(f), math.sin(f); return {**PE_, "inclina": 24 + 2 * c, "curva": 16, "torce": 8 * s, "nuca": 8, "cabeca": (-8 * s, 10), "mao_e": (0.44 + 0.06 * c, 0.02 + 0.12 * s, -0.36 + 0.035 * math.cos(2 * f)), "mao_d": (0.32, 0.02, -0.10)}
def pega(f): c, s = math.cos(f), math.sin(f); return {**PE_, "inclina": 5, "curva": 2, "torce": 9 + 5 * s, "nuca": -12, "cabeca": (0, -8 + 3 * c), "mao_e": (0.40 + 0.05 * c, 0.02 + 0.08 * s, 0.17 + 0.09 * c), "polo_e": (-0.3, 0.9, -0.8), "mao_d": (0.30, 0.03, -0.05)}
def susto(u): u = u * u * (3 - 2 * u); t = math.sin(math.pi * min(1.0, u * 1.4)); return junta_poses({**PE_, "mao_d": (0.33, 0.0, -0.18)}, dict(coxa=(-6.0, 20.0), joelho=(12.0, 26.0), inclina=-9.0, curva=-5.0, torce=-16.0, nuca=-10.0, cabeca=(-34.0, -10.0), mao_e=(0.34, 0.02, 0.06), polo_e=(-0.2, 0.9, -0.9), mao_d=(0.28, 0.08, -0.12)), u)


CLIPES = {"anda": (anda, 16, True), "corre": (corre, 12, True), "carrega": (carrega, 16, True), "olha": (olha, 9, False), "agacha": (agacha, 9, False), "revira": (revira, 12, True), "mesa": (mesa, 12, True), "pega": (pega, 12, True), "susto": (susto, 8, False)}


def clipes():
    H0 = _ladrao(0); N = neutra(0); inv = [np.linalg.inv(N.M[b]) for _, b in OSSOS]; out, info, ini = [], {}, 0; so = MH.B_body_idx(); c = G2._cats(); pes = [np.array([i for i in so if c[i] == "foot" and (H0.V0[i][1] > 0) == e]) for e in (True, False)]
    rel = lambda H: [K4 @ H.M[b] @ q @ K4.T for (_, b), q in zip(OSSOS, inv)]
    for nome, (f, n, laco) in CLIPES.items():
        base_, prev, vel = None, None, []
        for i in range(n):
            t = 2 * math.pi * i / n if laco else i / (n - 1); H = poe(copy.deepcopy(H0), f(t)); out.append(np.array([m[:3] for m in rel(H)], np.float32))
            if laco and nome in ("anda", "corre", "carrega"):                             # quanto o pé de apoio recua por quadro: é o que o corpo tem de andar para o pé não escorregar
                V = H.skin(); r = H.joint("root")[0]; q = [(V[k][:, 2].min(), V[k][:, 0].mean() - r) for k in pes]; ap = 0 if q[0][0] <= q[1][0] else 1
                if prev is not None and prev[0] == ap: vel.append(prev[1] - q[ap][1])
                prev = (ap, q[ap][1])
        info[nome] = {"ini": ini, "n": n, "laco": laco, **({"passada": round(float(np.median(vel)) * n, 4)} if vel else {})}; ini += n; print("CLIPE", nome, info[nome], flush=True)
    m = N.joint("wrist.R"); c_, d_, _ = N.hand("R"); K = K4[:3, :3]; j = {a: [round(float(x), 4) for x in K @ N.joint(b)] for a, b in OSSOS}
    p, d = lanterna(N); g = lambda v: [round(float(x), 4) for x in (v[0], v[2], -v[1])]
    J = {"ossos": NOMES, "juntas": j, "lanterna": {"p": g(p + d * 0.262), "d": g(d)}, "alto": round(float(N.skin()[so][:, 2].max()), 3), "clipes": info, "quadros": base64.b64encode(np.array(out, "<f4").tobytes()).decode()}
    json.dump(J, open(os.path.join(RAIZ, "project", "data", "ladrao.json"), "w"), separators=(",", ":")); print("CLIPES", len(out), "quadros", len(J["quadros"]) // 1024, "KB", flush=True); return N, np.array(out)


# ── malha ──────────────────────────────────────────────────────────
def lanterna(H):
    """Onde ela fica na mão direita fechada (eixos do cômodo): o cabo segue o antebraço."""
    c, d, n = H.hand("R"); a = H.junta("wrist.R") - H.junta("lowerarm01.R"); return Vector(R_BASE @ np.array(c)) + Vector((0, 0, 0)), Vector(a).normalized()


COR = {"traje_cima": (0.092, 0.31), "traje_baixo": (0.24, 0.070), "touca": (0.078, 0.070), "luva": (0.060, 0.060), "cano_tenis": (0.065, 0.065), "sola_tenis": (0.30, 0.30), "mochila": (0.15, 0.15), "lanterna": (0.10, 0.10), "lente": (1.0, 1.0), "olho": (0.80, 0.80), "tv": (0.13, 0.13), "tubo_tv": (0.035, 0.035)}
CABE = {"traje_cima": 2600, "traje_baixo": 1900, "touca": 900, "luva": 1100, "cano_tenis": 260, "sola_tenis": 200, "mochila": 260, "pele": 700, "tv": 420}


def pesos_do_corpo(H):
    B = MH.base(); n = len(H.V0); W = np.zeros((n, len(OSSOS)), np.float32)
    def dono(b):
        while b not in REP: b = H.bones[b].get("parent")
        return REP[b]
    for b, (ix, w) in B["w"].items():
        if b in H.bones: np.add.at(W[:, dono(b)], ix, w)
    return W / np.maximum(W.sum(1, keepdims=True), 1e-6)


def ossos_de(P, H, W, k=6):
    """Os dois ossos de cada ponto, pela pele mais próxima."""
    ix = np.array(MH.B_body_idx()); V = ((R_BASE @ H.skin().T).T)[ix].astype(np.float32); w = W[ix]; out = np.zeros((len(P), len(OSSOS)), np.float32)
    for a in range(0, len(P), 400): d = ((P[a:a + 400, None] - V[None]) ** 2).sum(2); j = np.argpartition(d, k, 1)[:, :k]; q = 1.0 / (np.take_along_axis(d, j, 1) + 1e-5); out[a:a + 400] = (w[j] * q[..., None]).sum(1) / q.sum(1, keepdims=True)
    return out


def malha_do(i, tv=False):
    from mathutils.bvhtree import BVHTree
    cena_nova(); H = neutra(i); g = vazio(nome="ladrao"); v = vazio(nome="v0", pai=g); _veste_ladrao(H, v, i, mochila=(i == 1), em_pe=True); p, d = lanterna(H); lat = d.cross(Vector((0, 0, 1))).normalized(); W = pesos_do_corpo(H)
    def cil(nome, a, b, r0, r1, seg=14):
        u = lat; w = d.cross(u); vs = [tuple(q + u * (r * math.cos(k)) + w * (r * math.sin(k))) for q, r in ((a, r0), (b, r1)) for k in [2 * math.pi * s / seg for s in range(seg)]]; o = malha(nome, vs, [(s, (s + 1) % seg, seg + (s + 1) % seg, seg + s) for s in range(seg)] + [tuple(range(seg - 1, -1, -1)), tuple(range(seg, 2 * seg))], liso("lan", 0.1), True, v); return o
    if not tv: cil("lanterna", p - d * 0.07, p + d * 0.17, 0.017, 0.018); cil("lanterna", p + d * 0.17, p + d * 0.255, 0.019, 0.033); cil("lente", p + d * 0.2555, p + d * 0.262, 0.029, 0.029)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene; todos = [o for o in filhos(g) if o.type in ("MESH", "CURVE")]; print("PEÇAS", *sorted({f"{o.name.split('.')[0]}/{(o.parent.name if o.parent else '')}" for o in todos}), flush=True)
    tudo = bmesh.new(); [tudo.from_mesh(m) for o in todos for m in [bpy.data.meshes.new_from_object(o.evaluated_get(dg))] if m.transform(o.matrix_world) or True]; bvt = BVHTree.FromBMesh(tudo); tudo.free(); rnd = random.Random(4); dirs = []
    while len(dirs) < 40:
        q = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))
        if q.length > 0.1: dirs.append(q.normalized())
    PP, NN, CC, OO, II = [], [], [], [], []; n0 = 0
    for o in todos:
        n = o.name.split(".")[0]; pais = set(); q = o
        while q is not None: pais.add(q.name.split(".")[0]); q = q.parent
        rot = "mochila" if "mochila" in pais else n; me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); t = bmesh.new(); t.from_mesh(me); so_fora = n not in ("lanterna", "lente") and rot != "mochila"
        if so_fora: G2._so_por_fora(t, bvt, dirs)
        for w in [w for w in t.verts if not w.link_faces]: t.verts.remove(w)
        bmesh.ops.remove_doubles(t, verts=t.verts, dist=0.0004); t.to_mesh(me); t.free()
        if not me.polygons: continue
        x = bpy.data.objects.new("t", me); sc.collection.objects.link(x); tn = sum(len(f.vertices) - 2 for f in me.polygons); alvo = CABE.get(rot, 700 if n.startswith(("pele", "corpo")) else 160)
        if tn > alvo: x.modifiers.new("d", "DECIMATE").ratio = max(0.01, alvo / tn)
        bpy.context.view_layer.update(); m2 = bpy.data.meshes.new_from_object(x.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(x, do_unlink=True); t = bmesh.new(); t.from_mesh(m2); bmesh.ops.triangulate(t, faces=t.faces); t.to_mesh(m2); t.free(); [setattr(f, "use_smooth", True) for f in m2.polygons]
        P_ = np.array([w.co for w in m2.vertices], np.float32); N_ = np.array([w.normal for w in m2.vertices], np.float32); T = np.array([f.vertices[:] for f in m2.polygons], np.uint32)
        if n in ("lanterna", "lente"): O = np.zeros((len(P_), len(OSSOS)), np.float32); O[:, NOMES.index("mao_d")] = 1
        elif rot == "mochila": O = np.zeros((len(P_), len(OSSOS)), np.float32); O[:, NOMES.index("peito")] = 1
        else: O = ossos_de(P_, H, W)
        cor = COR.get(rot, COR.get(n, (0.40, 0.40)))[i % 2]
        if n.startswith("olho"): cor = 0.80
        PP.append(P_); NN.append(N_); CC.append(np.full(len(P_), cor, np.float32)); OO.append(O); II.append(T + n0); n0 += len(P_)
    P_, N_, C, O, I = np.concatenate(PP), np.concatenate(NN), np.concatenate(CC), np.concatenate(OO), np.concatenate(II)
    if tv: P_, N_, C, O, I = poe_tv(i, H, P_, N_, C, O, I)
    bv = BVHTree.FromPolygons([tuple(map(float, q)) for q in P_], [tuple(map(int, f)) for f in I]); ao = np.ones(len(P_), np.float32)
    for k in range(len(P_)):
        n_ = Vector(N_[k]); s = tt = 0.0; o_ = Vector(P_[k]) + n_ * 0.008
        for q in dirs:
            c = q.dot(n_)
            if c <= 0.05: continue
            tt += c; s += c if bv.ray_cast(o_, q, 0.6)[0] is None else 0
        ao[k] = 0.35 + 0.65 * (s / max(tt, 1e-3))
    j = np.argsort(-O, 1)[:, :2]; w2 = np.take_along_axis(O, j, 1); w = w2[:, 0] / np.maximum(w2.sum(1), 1e-6); j[w > 0.985, 1] = j[w > 0.985, 0]
    # o segundo osso vale 1 - w: com 8 bits de cor, w fica entre 0,5 e 1
    return P_, N_, C, ao, w, j, I


def poe_tv(i, H, P_, N_, C, O, I):
    """A televisão vai presa ao peito, no lugar em que fica quando ele a carrega."""
    N0 = neutra(i); Q = poe(_ladrao(i), carrega(0.0)); b = dict(OSSOS)["peito"]; Rb = np.eye(4); Rb[:3, :3] = R_BASE; M = Rb @ N0.M[b] @ np.linalg.inv(Q.M[b]) @ Rb.T; r = Q.joint("root"); pc = R_BASE @ np.array([r[0] + 0.40, 0.0, 0.0]); z0 = 0.90; vs, fs, cs = [], [], []
    def cx(l, p, a, x, y, z, c, k=0.86):                                                  # caixa que afina para trás, como o tubo
        n = len(vs); vs.extend([(x + sx * l / 2 * (1 if sy < 0 else k), y + sy * p / 2, z + (sz * 0.5 + 0.5) * a * (1 if sy < 0 else k)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]); cs.extend([c] * 8); fs.extend([(n + a_, n + b_, n + c_) for a_, b_, c_ in ((0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3))])
    cx(0.50, 0.30, 0.40, 0, 0, 0, 0.17, 0.96); cx(0.34, 0.12, 0.28, 0, 0.20, 0.05, 0.10, 0.7); cx(0.345, 0.012, 0.29, -0.055, -0.153, 0.055, 0.028, 1.0); [cx(0.045, 0.022, 0.045, 0.185, -0.158, z, 0.34, 1.0) for z in (0.10, 0.19)]; cx(0.09, 0.012, 0.09, 0.185, -0.153, 0.27, 0.06, 1.0)
    V = np.array(vs, np.float32) + np.array([pc[0], pc[1], z0], np.float32); V = (M[:3, :3] @ V.T).T + M[:3, 3]; F = np.array(fs, np.uint32); D = V[F].reshape(-1, 3); n = np.cross(D[1::3] - D[0::3], D[2::3] - D[0::3]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); nn = np.repeat(n, 3, 0)
    o = np.zeros((len(D), len(OSSOS)), np.float32); o[:, NOMES.index("peito")] = 1; c = np.array(cs, np.float32)[F].reshape(-1)
    return np.concatenate([P_, D]).astype(np.float32), np.concatenate([N_, nn]).astype(np.float32), np.concatenate([C, c]), np.concatenate([O, o]), np.concatenate([I, np.arange(len(D), dtype=np.uint32).reshape(-1, 3) + len(P_)])


def grava(arq, P_, N_, C, ao, w, j, I):
    tr = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1).astype("<f4"); P2, N2 = tr(P_), tr(N_); N2 /= np.maximum(np.linalg.norm(N2, axis=1, keepdims=True), 1e-6); K = np.stack([C, ao, w, np.ones_like(w)], 1).clip(0, 1); K = (K * 65535).astype("<u2"); U = j.astype("<f4"); I = I.astype("<u4").ravel(); n = len(P2)
    partes = [P2.tobytes(), N2.tobytes(), K.tobytes(), U.tobytes(), I.tobytes()]; vis, o = [], 0
    for k, b in enumerate(partes): vis.append({"buffer": 0, "byteOffset": o, "byteLength": len(b), "target": 34963 if k == 4 else 34962}); o += len(b)
    J = {"asset": {"version": "2.0", "generator": "vigia13"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": "figura"}], "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2, "TEXCOORD_0": 3}, "indices": 4}]}], "buffers": [{"byteLength": o}], "bufferViews": vis,
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": n, "type": "VEC3", "min": P2.min(0).tolist(), "max": P2.max(0).tolist()}, {"bufferView": 1, "componentType": 5126, "count": n, "type": "VEC3"}, {"bufferView": 2, "componentType": 5123, "normalized": True, "count": n, "type": "VEC4"}, {"bufferView": 3, "componentType": 5126, "count": n, "type": "VEC2"}, {"bufferView": 4, "componentType": 5125, "count": len(I), "type": "SCALAR"}]}
    t = json.dumps(J, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4); B = b"".join(partes)
    with open(arq, "wb") as f: f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(B)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(B), b"BIN\0") + B)
    print("GLB", os.path.basename(arq), len(I) // 3, "tri", n, "pontos", os.path.getsize(arq) // 1024, "KB", flush=True)


for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []):
    if a == "clipes": clipes()
    elif a == "tv": grava(os.path.join(SAI, "ladrao_tv.glb"), *malha_do(0, True))
    elif a in ("0", "1"): grava(os.path.join(SAI, "ladrao%s.glb" % a), *malha_do(int(a)))
