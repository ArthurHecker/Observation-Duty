"""Quem só aparece na câmera fantasma. Cada figura é montada no lugar dela do cômodo e vista pela câmera de lá, com o fundo transparente:
assim o corpo tem a perspectiva certa e senta de verdade na cadeira. Quem termina o recorte é tools/arte/fantasmas.py.
    blender -b --factory-startup -P assombra.py -- [id …] [esc=1.5] [am=28]
Saída: build/assombra/<id>_<q>.png (os buracos do rosto em vermelho) e <id>.json (retângulo na imagem, distância)."""
import importlib, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base
from base import *
import bmesh
import gente as G, gente2 as G2
import carne
import mhumano as MH
import numpy as np
from gente import Corpo, LADOS, R_BASE, mira, senta, assento, junta_pes, corpo_malha, _camisola, _vestido_sentado, veste, cabelo, cabelo_mat, cachos, _braco_len
from bpy_extras.object_utils import world_to_camera_view

SAI = os.path.join(base.RAIZ, "build", "assombra")
T = {}                                                                                 # tons: num fantasma só há claro, meio e escuro


def tom(k):
    """Pele, pano e couro de verdade, em cinza: quem os vê é a câmera fantasma."""
    if k not in T:
        if k == "pele": T[k] = G.pele_mat("pele_cal", (0.80, 0.785, 0.77), 0.75, 0.55)
        elif k in ("claro", "meio", "escuro"): T[k] = G.camisola_mat("fan_" + k, ({"claro": 0.64, "meio": 0.32, "escuro": 0.13}[k],) * 3, 0.55)
        else: c, r = {"branco": (0.72, 0.8), "couro": (0.07, 0.4)}[k]; T[k] = liso("fan_" + k, c, r)
    return T[k]


# ── o rosto ────────────────────────────────────────────────────────
def _elipse(c, eixos, raios, mat, pai):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0); m = Matrix([[*(eixos[j][i] * raios[j] for j in range(3)), c[i]] for i in range(3)] + [[0, 0, 0, 1]]); bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    me = bpy.data.meshes.new("oco"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("oco", me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); o.parent = pai; o.visible_shadow = False; o.visible_diffuse = False; return o


def para_camera(H, pos, rz, cam):
    """A direção da câmera, vista do corpo."""
    a = rad(rz); q = H.junta("head"); m = Vector((pos[0] + q.x * math.cos(a) - q.y * math.sin(a), pos[1] + q.x * math.sin(a) + q.y * math.cos(a), pos[2] + q.z)); d = Vector(cam) - m
    return R_BASE.T @ np.array([d.x * math.cos(-a) - d.y * math.sin(-a), d.x * math.sin(-a) + d.y * math.cos(-a), d.z])


# ── os corpos ──────────────────────────────────────────────────────
def _sob(H, o, partes, mat):
    """A pele que fica por baixo recebe o tom da roupa: onde o pano encosta, não aparece corpo."""
    c = G2._cats(); us = sorted({i for f in MH.base()["f"]["body"] for i in f}); o.data.materials.append(mat); k = len(o.data.materials) - 1
    for f in o.data.polygons:
        if all(c.get(us[v]) in partes for v in f.vertices): f.material_index = k


def _maior(o):
    """Tira os pedacinhos soltos que sobram do volume do vestido."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); visto, ilhas = set(), []
    for v in bm.verts:
        if v.index in visto: continue
        fila, ilha = [v], []; visto.add(v.index)
        while fila:
            a = fila.pop(); ilha.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in visto: visto.add(b.index); fila.append(b)
        ilhas.append(ilha)
    ilhas.sort(key=len, reverse=True); fora = [v for i in ilhas[1:] for v in i if len(i) < 0.2 * len(ilhas[0])]
    if fora: bmesh.ops.delete(bm, geom=fora, context="VERTS"); bm.to_mesh(o.data)
    bm.free(); return o


def _normais(V):
    F = [f for f in MH.base()["f"]["body"]]; n = np.zeros_like(V); a = np.array([f[:3] for f in F]); c = np.cross(V[a[:, 1]] - V[a[:, 0]], V[a[:, 2]] - V[a[:, 0]])
    for k in range(3): np.add.at(n, a[:, k], c)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def fitas(H, pai, camisa=None, folga=0.042, larg=0.030):
    """Suspensório e cinto: tiras que seguem o corpo em qualquer pose (o caminho é achado no corpo em pé)."""
    c = G2._cats(); ix = np.array([i for i in c if c[i] in ("torso", "hips", "uarm", "neck")]); V0 = np.asarray(H.V0); V = (R_BASE @ H.skin().T).T; n0, n = _normais(V0), _normais(V); zc = float(H.J[H.bones["spine04"]["head"]][2]) + 0.01; zo = float(H.joint0("upperarm01.L")[2]) if hasattr(H, "joint0") else float(H.J[H.bones["upperarm01.L"]["head"]][2])
    def acha(eixos, q, ok):
        j = ix[ok(n0[ix])]; d = np.linalg.norm(V0[j][:, eixos] - np.array(q), axis=1); k = np.argsort(d)[:7]; w = 1 / (d[k] + 0.006) ** 2; w /= w.sum(); m = (n[j[k]] * w[:, None]).sum(0); m /= np.linalg.norm(m); return (V[j[k]] * w[:, None]).sum(0) + m * folga, m
    def tira_(P, w):
        vs, fs = [], []
        for k, (p, m) in enumerate(P): t_ = P[min(k + 1, len(P) - 1)][0] - P[max(k - 1, 0)][0]; t_ = t_ / max(np.linalg.norm(t_), 1e-9); l = np.cross(t_, m); l /= np.linalg.norm(l); vs += [tuple(p - l * w / 2), tuple(p + l * w / 2)]
        fs = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(P) - 1)]; o = malha("fita", vs, fs, tom("couro"), True, pai); e = o.modifiers.new("e", "SOLIDIFY"); e.thickness = 0.005; e.offset = 0
    fr, tr, ci = (lambda m: m[:, 0] > 0.15), (lambda m: m[:, 0] < -0.15), (lambda m: m[:, 2] > 0.35)
    for s in (1, -1):
        q = [acha([1, 2], (s * 0.095, z), fr) for z in np.linspace(zc, zo - 0.01, 12)]; q += [acha([0, 1], (x, s * 0.095), ci) for x in (0.02, -0.02)]
        q += [acha([1, 2], (s * (0.095 - 0.165 * t_), zo - 0.01 + (zc - zo + 0.01) * t_), tr) for t_ in np.linspace(0, 1, 14)]; P = q
        for _ in range(2): P = [P[0]] + [((P[k - 1][0] + 2 * P[k][0] + P[k + 1][0]) / 4, P[k][1]) for k in range(1, len(P) - 1)] + [P[-1]]
        tira_(P, larg)
    m = V0[ix]; m = m[np.abs(m[:, 2] - zc) < 0.03]; cx = (m[:, 0].max() + m[:, 0].min()) / 2; A = np.linspace(0, 2 * math.pi, 41); P = []
    for a in A:
        d = np.array([math.cos(a), math.sin(a)]); j = ix[np.abs(V0[ix][:, 2] - zc) < 0.035]; g = V0[j][:, :2] - np.array([cx, 0]); r = g @ d; k = np.argsort(-(r - 1.2 * np.abs(g @ np.array([-d[1], d[0]]))))[:5]; m_ = n[j[k]].mean(0); m_ /= np.linalg.norm(m_); P.append((V[j[k]].mean(0) + m_ * folga, m_))
    for _ in range(4): P = [((P[k - 1 if k else -2][0] + 2 * P[k][0] + P[(k + 1) if k < len(P) - 1 else 1][0]) / 4, P[k][1]) for k in range(len(P))]
    P[-1] = P[0]; tira_(P, 0.045)
    if camisa is not None:                                                                 # daqui para baixo a camisa já é calça
        from mathutils.kdtree import KDTree
        k = KDTree(len(ix)); [k.insert(Vector(V[i]), int(i)) for i in ix]; k.balance(); camisa.data.materials.append(tom("escuro"))
        for f in camisa.data.polygons:
            if V0[k.find(f.center)[1]][2] < zc: f.material_index = 1


def _pe(H, abre=0.07, frente=0.02, k=0.97): G2.bracos_baixos(H, abre, frente, k)


def _cabeca(H, v, cab, boca, olho=1.0, sob=None, partes=("torso", "hips", "uarm", "uleg"), **k):
    """O rosto: órbitas fundas com olhos de verdade lá dentro e, quando percebe você, a boca aberta com os dentes. boca = 0: fechada."""
    if boca > 0: H.alongar("jaw", 1 + 0.16 * boca); H.gira("jaw", (0, 1, 0), 15 * boca); carne.arregala(H, 1.1)
    o = corpo_malha(H, tom("pele"), v, **k); carne.olhos(H, v, 0.0, jeito="ela" if boca > 0 else "morta", fundo=0.24)
    if sob: _sob(H, o, partes, tom(sob))
    if cab == "coque": carne.preso(H, cabelo_mat("fan_coque", (0.20,) * 3, 0.5), v)
    elif cab == "curto": G2.cabelo_curto(H, (0.32,) * 3, v, careca=0.35)
    elif cab == "crespo": cachos(H, cabelo_mat("fan_perm", (0.62, 0.62, 0.62), 0.15), 1500, pai=v)
    elif cab == "longo":
        om = [tuple(H.junta("upperarm01." + l)) for l in LADOS]; cabelo(H, cabelo_mat("fan_fio", (0.10, 0.10, 0.10), 0.5), 1100, (0.34, 0.50), 0.0044, 24, True, 5, v, [(om[0], 0.07), (om[1], 0.07)], queda=0.95, volume_=0.006, frente=0.35)


def rosa(pose="pe", olha=None, boca=1.35, tomba=0, colo=False, bracos=None):
    """Rosa, a mãe da Albertina: vestido escuro até o chão, avental claro, coque."""
    H = Corpo(dict(age=46, male=0.0, muscle=0.25, weight=0.22, height=0.55), 1.66); g = vazio(nome="rosa"); v = vazio(nome="v0", pai=g)
    if pose == "pe":
        junta_pes(H, 0.15)
        if colo:                                                                           # um embrulho de pano nos braços
            S = H.joint("spine02")
            H.braco("L", np.array([S[0] + 0.24, -0.10, S[2] - 0.02]), (-0.4, 0.9, -0.5)); H.braco("R", np.array([S[0] + 0.27, 0.12, S[2] - 0.13]), (-0.4, -0.9, -0.5)); [H.dedos(l, 0.6) for l in LADOS]
        elif bracos: bracos(H)
        else: _pe(H, 0.06, 0.03)
        H.gira("spine02", (0, 1, 0), 7); H.gira("neck01", (0, 1, 0), 16); H.assenta(); c = corpo_malha(H, tom("pele")); ve = _camisola(H, 0.05, 0.96, 0.95, 18, c, massa=0.28, pregas=0.022); veste(ve, tom("meio"), 0.004, 1, g); bpy.data.objects.remove(c, do_unlink=True)
        if colo:
            a, b = H.junta("wrist.L"), H.junta("wrist.R"); m = (a + b) / 2 + Vector((0, 0.02, 0.09)); e = (Vector((a.x - b.x, a.y - b.y, 0.10))).normalized(); n = Vector((0, 0, 1)); f = e.cross(n).normalized(); n = f.cross(e); o = _elipse(tuple(m), (tuple(e), tuple(f), tuple(n)), (0.27, 0.105, 0.10), tom("branco"), g); t = bpy.data.textures.new("dobra", "CLOUDS"); t.noise_scale = 0.07; d = o.modifiers.new("d", "DISPLACE"); d.texture = t; d.strength = 0.05; o.visible_shadow = True
    else:
        senta(H, 84, 82, 6); H.gira("spine05", (0, 1, 0), 6); H.gira("spine02", (0, 1, 0), 16); assento(H, 0.44); r = H.joint("root")
        for l, s in (("L", 1), ("R", -1)):
            q = H.joint("lowerleg01." + l); H.braco(l, np.array([r[0] + 0.50, s * 0.12, r[2] + (0.34 if l == "R" else 0.22)]) if pose == "roca" else np.array([r[0] + (q[0] - r[0]) * 0.7, s * 0.10, q[2] + 0.11]), (-0.6, s * 0.9, -0.35)); H.dedos(l, 0.5)
        H.gira("neck01", (0, 1, 0), 14); c = corpo_malha(H, tom("pele")); ve = _maior(_vestido_sentado(H, c, 0.10, 16, mangas=0.92)); veste(ve, tom("meio"), 0.004, 1, g); bpy.data.objects.remove(c, do_unlink=True)
    if olha is not None: mira(H, olha(H), tomba)
    _cabeca(H, v, "coque", boca if olha is not None else 0.5, sob="meio"); return g


def olavo(pose="pe", olha=None, boca=0.7, tomba=0, carga=False):
    """Olavo, o marido: camisa clara, suspensório, a cabeça caída de lado."""
    H = Corpo(dict(age=64, male=1.0, muscle=0.4, weight=0.45, height=0.55), 1.72); g = vazio(nome="olavo"); v = vazio(nome="v0", pai=g)
    if pose == "pe":
        junta_pes(H, 0.19)
        if carga: S = H.joint("upperarm01.R"); H.braco("R", S + np.array([0.07, -0.03, 0.17]), (-0.3, -0.9, -0.6)); H.braco("L", H.joint("upperarm01.L") + np.array([0.04, 0.10, -0.96 * _braco_len(H, "L")]), (-1.0, 0.3, 0)); [H.dedos(l, 0.6) for l in LADOS]
        else: _pe(H, 0.09, 0.02)
        H.gira("spine05", (0, 1, 0), 4); H.gira("spine02", (0, 1, 0), 8); H.gira("neck01", (0, 1, 0), 14); H.assenta()
    else:
        senta(H, 84, 82, 8); H.gira("spine05", (0, 1, 0), 5 if pose == "polt" else 14); H.gira("spine02", (0, 1, 0), 8 if pose == "polt" else 20); assento(H, 0.46); r = H.joint("root")
        for l, s in (("L", 1), ("R", -1)): q = H.joint("lowerleg01." + l); H.braco(l, np.array([r[0] + 0.32, s * 0.30, r[2] + 0.26]) if pose == "polt" else np.array([r[0] + (q[0] - r[0]) * 0.80, s * 0.12, q[2] + 0.12]), (-0.6, s * 0.9, -0.3)); H.dedos(l, 0.45)
        H.gira("neck01", (0, 1, 0), 10 if pose == "polt" else 26)
    H.gira("neck02", (1, 0, 0), tomba)
    if olha is not None: mira(H, olha(H), tomba * 0.7)
    import trajes as T_
    T_.traje(H, "male_casualsuit01", v, cima=(0.60,) * 3, baixo=(0.13,) * 3, suja=0.5); fitas(H, v, None, 0.026); G2.tenis(H, v, tom("couro"), tom("couro"))
    _cabeca(H, v, "curto", boca, sem=T_.por_baixo("male_casualsuit01")); return g


def doze(olha=None, boca=0.0, perto=False):
    """O Vigia 12: jaqueta, boné, a lanterna acesa na mão."""
    H = Corpo(dict(age=34, male=1.0, muscle=0.32, weight=0.32, height=0.6), 1.80); g = vazio(nome="doze"); v = vazio(nome="v0", pai=g); junta_pes(H, 0.20); _pe(H, 0.10, 0.02)
    S = H.joint("upperarm01.R"); H.braco("R", S + np.array([0.26, -0.05, -0.40]), (-0.6, -0.8, -0.4)); H.dedos("R", 0.9); H.gira("spine02", (0, 1, 0), 7); H.gira("neck01", (0, 1, 0), 18); H.assenta()
    if olha is not None: mira(H, olha(H), 10)
    import trajes as T_
    T_.traje(H, "male_casualsuit05", v, cima=(0.30,) * 3, baixo=(0.13,) * 3, suja=0.5); G2.tenis(H, v, tom("couro"), tom("couro")); _cabeca(H, v, "curto", boca, 1.1, sem=T_.por_baixo("male_casualsuit05"))
    M = H.M["head"][:3, :3]; fr, u = [Vector(R_BASE @ (M @ np.array(a))).normalized() for a in ((1.0, 0, 0), (0, 0, 1.0))]; t = H.junta("head") + u * 0.128 + fr * 0.022; la = u.cross(fr).normalized()       # boné: calota e aba
    _elipse(tuple(t), (tuple(fr), tuple(la), tuple(u)), (0.122, 0.098, 0.088), tom("escuro"), v).visible_shadow = True; _elipse(tuple(t + fr * 0.125 + u * 0.004), (tuple(fr), tuple(la), tuple(u)), (0.072, 0.078, 0.010), tom("escuro"), v).visible_shadow = True
    m = H.junta("wrist.R") + Vector((0, -0.09, -0.02)); d = Vector((0, -0.55, -0.60)).normalized(); tubo([tuple(m - d * 0.07), tuple(m + d * 0.04), tuple(m + d * 0.13)], 0.021, tom("couro"), v); q = m + d * 0.15; b = bola(0.032, q.x, q.y, q.z, luz_mat("fan_lanterna", 30, (1, 1, 1)), pai=v, seg=14); b.visible_shadow = False
    return g


def menina(pose="pe", olha=None, boca=1.2, tomba=0):
    """Uma criança de antes: camisola, cabelo comprido na frente do rosto."""
    H = Corpo(dict(age=8, male=0.1, muscle=0.3, weight=0.3, height=0.45), 1.22); g = vazio(nome="menina"); v = vazio(nome="v0", pai=g)
    if pose == "pe":
        junta_pes(H, 0.11); _pe(H, 0.05, 0.02); H.gira("neck01", (0, 1, 0), 18); H.assenta(); c = corpo_malha(H, tom("pele")); ve = _camisola(H, 0.22, 0.80, 0.9, 16, c, massa=0.22, pregas=0.022, voxel=0.012); veste(ve, tom("claro"), 0.003, 1, g); bpy.data.objects.remove(c, do_unlink=True)
    else:
        senta(H, 78, 74, 10 if pose == "cavalo" else 4); H.gira("spine02", (0, 1, 0), 8); assento(H, 0.0); r = H.joint("root"); S = H.joint("upperarm01.L")
        for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([r[0] + 0.30, s * 0.11, r[2] + 0.24]) if pose == "cavalo" else np.array([r[0] + 0.05, s * 0.15, S[2] + 0.12]), (-0.6, s * 0.9, -0.5)); H.dedos(l, 0.9)
        H.gira("neck01", (0, 1, 0), 14); c = corpo_malha(H, tom("pele")); ve = _maior(_vestido_sentado(H, c, -0.20, 14, mangas=0.70, voxel=0.012, solto=0.02)); veste(ve, tom("claro"), 0.003, 1, g); bpy.data.objects.remove(c, do_unlink=True)
    if olha is not None: mira(H, olha(H), tomba)
    _cabeca(H, v, "longo", boca if olha is not None else 0.0, sob="claro"); return g


def avo(olha=None, boca=1.0, z=0.44, tomba=0):
    """Dona Albertina como na foto de 1979: sentada, mãos no colo, cabelo branco armado."""
    H = Corpo(dict(age=74, male=0.0, muscle=0.3, weight=0.5, height=0.4), 1.56); g = vazio(nome="avo"); v = vazio(nome="v0", pai=g); senta(H, 82, 84, 0); H.gira("spine05", (0, 1, 0), -7); assento(H, z)
    G.maos_no_colo(H, 0.19); c = corpo_malha(H, tom("pele")); ve = _maior(_vestido_sentado(H, c, 0.15, 24, mangas=0.75, folga=0.022, solto=-0.012)); veste(ve, tom("claro"), 0.004, 1, g); bpy.data.objects.remove(c, do_unlink=True); G.maos_no_colo(H, fecha=0)
    if olha is None: H.gira("neck01", (0, 1, 0), 20); H.gira("head", (0, 1, 0), 12)
    else: mira(H, olha(H), tomba)
    _cabeca(H, v, "crespo", boca if olha is not None else 0.0, sob="claro"); return g


def luto(var=0, olha=None):
    """Quem veio ao velório: vestido preto, mantilha."""
    H = Corpo(dict(age=66, male=0.0, muscle=0.3, weight=0.5, height=0.5), 1.60); g = vazio(nome="luto"); v = vazio(nome="v0", pai=g); junta_pes(H, 0.16)
    for l, s in (("L", 1), ("R", -1)): r = H.joint("root"); H.braco(l, np.array([r[0] + 0.27 - 0.02 * (l == "L"), s * 0.035, r[2] + 0.17 + 0.03 * (l == "R")]), (-0.5, s * 0.9, -0.5)); H.dedos(l, 0.7)
    H.assenta(); c = corpo_malha(H, tom("pele")); ve = _camisola(H, 0.05, 0.96, 1.0, 14, c, massa=0.25, pregas=0.022); veste(ve, tom("escuro"), 0.004, 1, g); bpy.data.objects.remove(c, do_unlink=True); H.gira("neck01", (0, 1, 0), 18); H.gira("head", (0, 1, 0), 16)
    if olha is not None: mira(H, olha(H), (-14, 10, 0)[var % 3])
    _cabeca(H, v, None, 1.3 if olha is not None else 0.0, sob="escuro"); G2.cabelo_curto(H, (0.3,) * 3, v, 0.012); G2._veu(H, tom("escuro"), v, 0.74 + 0.08 * (var % 3), 46); return g


# ── quem, onde, e o que muda ───────────────────────────────────────
# q = 0 é como a pessoa está; q = 1 é depois que você a encarou: só a cabeça vira para a câmera.
def no(g, x, y, z, rz, pai=None):
    g.location = (x, y, z); g.rotation_euler[2] = rad(rz)
    if pai is not None: g.parent = pai
    return g


def olho_em(C, x, y, z, rz): return lambda H: para_camera(H, (x, y, z), rz, C["pos"])


def _um(corpo, x, y, z, rz):
    def f(C, q): no(corpo(olho_em(C, x, y, z, rz) if q else None), x, y, z, rz)
    return f


def _cadeira(rz, x, y):
    """O pivô da cadeira de balanço, igual ao de comodo_vo.cadeira_balanco: quem senta nela balança junto."""
    b = vazio(x, y, 0, rz, "cadeira"); return vazio(0, 0, 0, 0, "piv", b)


BAL = [-9, -6.6, -4.4, -2.2, 0, 2.2, 4.4, 6.6, 9]


def _embala(piv, eixo, sobe, a):
    """Inclina o que balança e devolve quem sabe inclinar de novo: o corpo é o mesmo em todos os quadros, e montá-lo leva quase um minuto."""
    def gira(a): piv.location.z = z0 + sobe * abs(a); piv.rotation_euler[eixo] = rad(a)
    z0 = piv.location.z; gira(a); return gira


def vo_balanca(C, q):
    lado, a = q; piv = _cadeira(14, 2.25, 3.75); g = avo(olho_em(C, 2.25, 3.75, 0, 14) if lado else None, z=0.545); g.parent = piv; return _embala(piv, 0, 0.024 / 9, a)


def vo_costas(C, q):
    """Noite 2: a cadeira está virada para a parede, e ela também. Quando percebe você, só a cabeça dá a volta."""
    import comodo_vo; lado, a = q; c = comodo_vo.cadeira_balanco(2.30, 4.02, 186, xale=False); piv = c["piv"]
    for o in [o for o in piv.children_recursive if o.type in ("MESH", "CURVE")]: o.is_holdout = True      # o encosto fica entre ela e a câmera
    g = avo(olho_em(C, 2.30, 4.02, 0, 186) if lado else None, z=0.545); g.parent = piv; return _embala(piv, 0, 0.024 / 9, a)


def vo_camera(C, q):
    import comodo_vo; r = comodo_vo.CADEIRA_CAMERA; g = avo(olho_em(C, 2.12, 3.62, 0, r), 1.3, 0.545, 22); g.parent = _cadeira(r, 2.12, 3.62)


AO_LADO = ((3.02, 3.58, 14 - 54.5), (1.42, 3.86, 14 + 43.5))                              # Rosa e Olavo: onde cada um está em relação a ela na foto, no chão do quarto


def vo_dois(C, q):
    """A noite da foto, na câmera fantasma: os dois sentados ao lado dela, como na foto de 1979. Quando percebem você, só as cabeças viram."""
    import comodo_vo, gente4; from elenco import figura
    comodo_vo.cadeira_balanco(2.25, 3.77, 14, xale=False); figura("albertina", 2.25, 3.77, 0.0, 14, 0); bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o.type in ("MESH", "CURVE", "CURVES")]: o.is_holdout = True      # ela é de verdade e está na imagem: tapa quem fica atrás
    for corpo, (x, y, rz) in zip((gente4.rosa_foto, gente4.olavo_foto), AO_LADO):
        cad = vazio(x, y, 0, rz, "cad"); modelo("painted_wooden_chair_02", 0, 0, 0, 0, alt=0.98, pai=cad, tom=0.42); no(corpo(*((olho_em(C, x, y, 0, rz), 13) if q else ())), x, y, 0, rz)


# ── o que quatro das cenas da história escondem (lore_*.py): na imagem comum só estão as coisas; na câmera fantasma, a pessoa que falta ──
def natal_celia(C, q):
    """Natal de 1979: a filha, com 19 anos, em pé ao lado da árvore, segurando a máquina que fez a última fotografia da mãe."""
    from gente4 import sapatos; from gente5b import _segura
    import trajes as T_
    x, y, rz = 3.25, 1.75, 84; H = Corpo(dict(age=20, male=0.0, muscle=0.35, weight=0.42, height=0.5), 1.62); g = vazio(nome="celia79"); v = vazio(nome="v0", pai=g); junta_pes(H, 0.12); H.gira("upperleg01.R", (0, 1, 0), -5); H.gira("lowerleg01.R", (0, 1, 0), 9); H.gira("foot.R", (0, 1, 0), -4); H.gira("spine02", (0, 1, 0), 3); H.assenta()
    m = H.junta("spine01"); m = Vector((m.x, m.y - 0.285, m.z + 0.015)); L, A, E = 0.128, 0.078, 0.042                  # a máquina, na altura do peito
    for l, s in (("L", 1), ("R", -1)): _segura(H, l, m + Vector((s * (L / 2 + 0.004), 0.012, -0.006)), (0.86, -s * 0.36, 0.30), (0.10, -s * 1.0, 0.10), 0.62, (-0.5, s * 0.62, -0.75))
    c, b, p = tom("couro"), tom("branco"), liso("fan_vidro", (0.03,) * 3, 0.12)
    caixa(L, E, A * 0.72, m.x, m.y, m.z - A / 2, c, 0.006, pai=g); caixa(L * 1.01, E * 1.02, A * 0.26, m.x, m.y, m.z + A * 0.22, b, 0.005, pai=g); caixa(0.030, 0.020, 0.030, m.x + 0.036, m.y, m.z + A * 0.48, b, 0.003, pai=g)      # o corpo, a tampa de metal e o cubo do flash
    o = torno([(0.0, 0.0), (0.026, 0.0), (0.026, 0.020), (0.021, 0.024), (0.021, 0.016), (0.0, 0.016)], m.x - 0.006, m.y - E / 2, m.z - 0.008, b, 28, g); o.rotation_euler[0] = rad(90); o = torno([(0.0, 0.0), (0.017, 0.0), (0.0, 0.004)], m.x - 0.006, m.y - E / 2 - 0.017, m.z - 0.008, p, 24, g); o.rotation_euler[0] = rad(90)
    tubo([(m.x + s * L / 2, m.y + 0.004, m.z + A * 0.30) if k in (0, 8) else (H.junta("neck01").x + s * (0.062 + 0.030 * abs(k - 4) / 4), H.junta("neck01").y + (0.050 if k == 4 else -0.055 - 0.030 * (abs(k - 4) - 1)), H.junta("neck01").z + (0.012 if k == 4 else 0.004 - 0.060 * (abs(k - 4) - 1))) for k in range(0, 9) for s in [1 if k < 4 else -1 if k > 4 else 0]], 0.0035, c, g)      # a alça, em volta do pescoço
    mira(H, olho_em(C, x, y, 0, rz)(H) if q else para_camera(H, (x, y, 0), rz, (4.47, 2.17, 1.60)), 4)
    T_.traje(H, "female_elegantsuit01", g, cima=(0.52,) * 3, baixo=(0.15,) * 3, suja=0.12, solta=0.003, liso_=0.90); _cabeca(H, v, "longo", 0.9 if q else 0.0, sem=T_.por_baixo("female_elegantsuit01")); sapatos(H, v); no(g, x, y, 0, rz)


def _tapa(antes):
    """O que entrou na cena depois de `antes` só tapa: já está na imagem da câmera."""
    bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o not in antes and o.type in ("MESH", "CURVE", "CURVES")]: o.is_holdout = True


def cadeira_voce(C, q):
    """A sua cadeira dentro do sal, e você nela, de costas. Quando percebe que está sendo olhado, vira só o rosto."""
    import exterior; from elenco import figura
    antes = set(bpy.data.objects); g = exterior.cadeira({}, 2.30, 0.62, 259); (g or [o for o in bpy.data.objects if o not in antes and o.name.startswith("cadeira_gua")][0]).location.z = 0.0; _tapa(antes); figura("vigia", 2.30, 0.62, 0.0, 259, 3 if q else 0)


def pratos_braco(C, q):
    """Do meio do tapete, onde fica o alçapão, sai um braço comprido demais e segura a beira do prato. Quando percebe você, vêm dois."""
    from elenco import figura
    antes = set(bpy.data.objects); plano(3.0, 3.0, 2.6, 2.6, 0.012, tom("escuro"), 0); _tapa(antes)
    for x, y, rz, comp, tomba, e in ((2.66, 2.66, 118, 1.7, -7, 1),) + (((2.52, 2.30, 40, 2.1, -9, -1),) if q else ()): b = vazio(x, y, 0.045, rz, "braco"); b.rotation_euler[0] = rad(tomba); f = figura("mao", 0, 0, 0, 0, 0, b); f.scale = (1.2 * e, comp, 1.2)


def porta_ademar(C, q):
    """A porta do quarto dos fundos do Ademar: pela fresta, quase na altura da verga, a coisa que ele levou para casa espia a cadeira vazia, com os dedos na beira da folha. Quando percebe você, o rosto deita e a boca abre."""
    from exterior import altura
    x, y, a, w, h = 1.56, 4.86, 24, 0.80, 2.04; z = altura(x, y); antes = set(bpy.data.objects); g = vazio(x, y, z, a, "porta_solta"); e = tom("escuro")          # as mesmas medidas de lore_frente._porta_fundos: aqui a porta só tapa
    for s in (-1, 1): caixa(0.105, 0.150, h + 0.02, s * (w / 2 + 0.056), 0, 0.0, e, 0, pai=g); caixa(0.085, 0.020, h + 0.05, s * (w / 2 + 0.050), -0.083, 0.0, e, 0, pai=g)
    caixa(w + 0.217, 0.150, 0.105, 0, 0, h + 0.02, e, 0, pai=g); caixa(w + 0.225, 0.020, 0.085, 0, -0.083, h + 0.035, e, 0, pai=g); abre = rad(-31); p = vazio(-w / 2 + 0.004, -0.045, 0.022, -31, "folha_a", g); folha_porta(w, h, e, p, 1); _tapa(antes)
    bx, by, vira = 0.10, 0.30, 20; H = Corpo(dict(age=80, male=0.5, muscle=0.05, weight=0.0, height=0.6), 1.92); [H.alongar(f"{o}.{l}", f) for l in LADOS for o, f in (("upperarm01", 1.25), ("upperarm02", 1.25), ("lowerarm01", 1.3), ("lowerarm02", 1.3))]; H.alongar("neck01", 1.35); H.alongar("neck02", 1.35); H.dedos_longos(1.7)
    junta_pes(H, 0.14); H.gira("spine05", (0, 1, 0), 9); H.gira("spine02", (0, 1, 0), 9); H.assenta()
    def corpo(q_, vetor=False):                                                          # do chão da porta para dentro do esqueleto (frente +X, esquerda +Y)
        dx, dy = (q_[0], q_[1]) if vetor else (q_[0] - bx, q_[1] - by); c, s = math.cos(rad(vira)), math.sin(rad(vira)); fx, fy = dx * c + dy * s, -dx * s + dy * c; return np.array([-fy, fx, q_[2]])
    f = np.array([math.cos(abre), math.sin(abre), 0.0]); n = np.array([-math.sin(abre), math.cos(abre), 0.0]); beira = np.array([-w / 2 + 0.004, -0.045, 0.0]) + f * w; W = beira - f * 0.075 + n * 0.075; W[2] = 1.36          # f = da dobradiça para a beira; n = o lado de dentro da folha
    H.braco("L", corpo(W), (-0.2, 0.7, -0.6)); t = corpo(f * 0.9 - n * 0.30 + np.array([0, 0, 0.30]), True); t /= np.linalg.norm(t); H.rotate("wrist.L", MH._between(H.joint("finger3-1.L") - H.joint("wrist.L"), t)); m = H._palm("L"); al = corpo(-n, True); al = al - t * (al @ t); H.rotate("wrist.L", MH._rot(t, math.atan2(np.cross(m, al) @ t, m @ al))); H.dedos("L", 0.62)
    S = H.joint("upperarm01.R"); H.braco("R", S + np.array([0.05, -0.06, -0.96 * _braco_len(H, "R")]), (-1.0, 0.25, 0)); H.dedos("R", 0.3); ca, sa = math.cos(rad(a)), math.sin(rad(a)); X, Y, rz = x + bx * ca - by * sa, y + bx * sa + by * ca, a + vira
    mira(H, para_camera(H, (X, Y, z), rz, C["pos"] if q else (2.16, 3.86, 0.55)), 34 if q else 12); g2 = vazio(nome="ademar"); v = vazio(nome="v0", pai=g2); _cabeca(H, v, "longo", 1.25 if q else 0.5, sob="escuro", partes=("torso", "hips", "uarm", "uleg", "lleg")); no(g2, X, Y, z, rz)


def davi_cavalo(C, q):
    """Uma menina no cavalinho."""
    lado, a = q; b = vazio(2.90, 1.26, 0, 218); piv = vazio(0, 0, 0, 0, "piv", b); g = menina("cavalo", olho_em(C, 2.90, 1.26, 0.68, 308) if lado else None); no(g, -0.02, 0, 0.678, 90, piv); return _embala(piv, 1, 0.021 / 11, a)


def frente_pneu(C, q):
    """E outra sentada no pneu."""
    lado, a = q; x, y = -3.75 + 2.30, 4.85 - 0.22; b = vazio(x, y, 3.10, 0); g = menina("pneu", olho_em(C, x, y, 0.60, 90) if lado else None); no(g, 0.03, 0, -2.42, 90, b); return _embala(b, 0, 0.0, a)


def sala_familia(C, q):
    """A família posando atrás da mesinha, como num retrato."""
    for k, (corpo, x, y, rz) in enumerate(((menina, 1.18, 2.88, 20), (rosa, 1.62, 2.93, 24), (olavo, 2.18, 2.97, 30), (luto, 2.74, 2.95, 34))): o = olho_em(C, x, y, 0, rz) if q else None; no(corpo(olha=o), x, y, 0, rz)


def sala_poltrona(C, q):
    """Olavo na poltrona dele. 0 = cochilando; 1 = olhando para você; 2 = vendo televisão."""
    x, y, rz = 0.98, 1.98, 112; o = None if q == 0 else (olho_em(C, x, y, 0, rz) if q == 1 else (lambda H: para_camera(H, (x, y, 0), rz, (0.47, 3.72, 0.85)))); no(olavo("polt", o, 1.1 if q == 1 else 0.3, 12 if q == 1 else 0), x, y, 0.0, rz)


def cor_doze(C, q):
    """O Doze, com a lanterna acesa, mais perto a cada visita."""
    x, y = ((0.64, 1.15), (0.88, 3.05), (0.74, 4.95))[q]; no(doze(olho_em(C, x, y, 0, 180), (0, 0.8, 1.5)[q]), x, y, 0.012, 180)


def cor_rodas(C, q):
    """Rosa, na cadeira de rodas."""
    x, y, rz = ((0.78, 1.05, 174), (0.70, 2.85, 188), (0.80, 4.72, 178))[q % 3 + (q > 2)]; no(rosa("colo", olho_em(C, x, y, 0.06, rz) if q in (1, 2) else None), x, y, 0.07, rz)      # 3 e 4: nos mesmos lugares de 1 e 2, sem olhar


def por_vigias(C, q):
    """Os quatro que vigiaram antes de você, em volta do poço."""
    for corpo, a in ((rosa, 28), (olavo, 72), (avo_pe, 114), (doze, 158)):
        x, y = 2.35 + 1.04 * math.cos(rad(a)), 1.72 + 1.04 * math.sin(rad(a)); rz = math.degrees(math.atan2(2.35 - x, y - 1.72)); no(corpo(olha=olho_em(C, x, y, 0, rz) if q else None), x, y, 0.02, rz)


def avo_pe(olha=None):
    """Dona Albertina de pé, no fim da vida."""
    H = Corpo(dict(age=84, male=0.0, muscle=0.15, weight=0.25, height=0.4), 1.52); g = vazio(nome="avo_pe"); v = vazio(nome="v0", pai=g); junta_pes(H, 0.15); _pe(H, 0.06, 0.04); H.gira("spine05", (0, 1, 0), 8); H.gira("spine02", (0, 1, 0), 18); H.gira("neck01", (0, 1, 0), 18); H.assenta()
    c = corpo_malha(H, tom("pele")); ve = _camisola(H, 0.12, 0.80, 0.9, 16, c, massa=0.24, pregas=0.022); veste(ve, tom("claro"), 0.004, 1, g); bpy.data.objects.remove(c, do_unlink=True)
    if olha is not None: mira(H, olha(H), 16)
    _cabeca(H, v, "crespo", 1.1 if olha is not None else 0.0, sob="claro"); return g


def frente_cortejo(C, q):
    """Quatro homens levando um caixão para fora, pelo caminho do jardim."""
    y0 = (3.55, 4.60, 5.65)[q]; z = 0.06; m = tom("escuro"); cx = vazio(-0.6, y0, 1.50 + z, 0, "caixao"); n = 24; lar = lambda t: 0.20 + 0.10 * math.exp(-((t - 0.68) / 0.22) ** 2) - 0.05 * (1 - t)      # mais largo nos ombros
    vs, fs = [], []
    for k in range(n + 1): t = k / n; w = lar(t); yy = -0.98 + 1.96 * t; vs += [(-w * 0.86, yy, 0), (w * 0.86, yy, 0), (w, yy, 0.30), (w * 0.62, yy, 0.40), (-w * 0.62, yy, 0.40), (-w, yy, 0.30)]
    for k in range(n): fs += [(k * 6 + j, k * 6 + (j + 1) % 6, (k + 1) * 6 + (j + 1) % 6, (k + 1) * 6 + j) for j in range(6)]
    fs += [tuple(range(6))[::-1], tuple(n * 6 + j for j in range(6))]; malha("caixao", vs, fs, tom("meio"), False, cx); caixa(0.045, 0.80, 0.02, 0, 0.10, 0.405, tom("branco"), 0.004, pai=cx); caixa(0.32, 0.045, 0.02, 0, 0.30, 0.405, tom("branco"), 0.004, pai=cx)
    for k, (dx, dy) in enumerate(((-0.33, 0.62), (0.33, 0.62), (-0.33, -0.58), (0.33, -0.58))): no(olavo(carga=True, olha=olho_em(C, -0.6 + dx, y0 + dy, z, 180) if q == 2 else None, boca=1.2 if q == 2 else 0.0), -0.6 + dx, y0 + dy, z, 180)


def gua_doze(C, q):
    """Na CAM 0: ele está de guarda atrás de você, encostado na sua cadeira, inteiro dentro da janela (mais para a esquerda, a coluna cobria o rosto)."""
    from exterior import GX0, GZ
    x, y, rz = GX0 + 1.72, 8.55, 78; no(doze(olho_em(C, x, y, GZ, rz) if q else None), x, y, GZ, rz)


FIG = {
    # quem está sentado, balançando, fiando: aparece junto com o que se mexe
    "vo_balanca": ("vo", vo_balanca, [(l, a) for l in (0, 1) for a in BAL]), "vo_camera": ("vo", vo_camera, [0]), "vo_costas": ("vo", vo_costas, [(l, a) for l in (0, 1) for a in BAL]), "vo_dois": ("vo", vo_dois, [0, 1]),
    "sala_celia79": ("sala", natal_celia, [0, 1]), "coz_voce": ("cozinha", cadeira_voce, [0, 1]), "vo_braco": ("vo", pratos_braco, [0, 1]), "frente_ademar": ("frente", porta_ademar, [0, 1]),
    "davi_cavalo": ("davi", davi_cavalo, [(l, a) for l in (0, 1) for a in (-11, -7.4, -3.7, 0, 3.7, 7.4, 11)]), "frente_pneu": ("frente", frente_pneu, [(l, a) for l in (0, 1) for a in (-26, -18, -9, 0, 9, 18, 26)]),
    "sala_roca": ("sala", _um(lambda o: rosa("roca", o), 3.42, 3.18, 0.0, 8), [0, 1]), "cor_rodas": ("corredor", cor_rodas, [0, 1, 2, 3, 4]), "sala_poltrona": ("sala", sala_poltrona, [0, 1, 2]),
    # quem não mexe em nada: só a câmera fantasma mostra
    "vo_olavo": ("vo", _um(lambda o: olavo("cama", o, 1.2), 0.93, 2.80, 0.15, 128), [0, 1]), "sala_familia": ("sala", sala_familia, [0, 1]), "coz_rosa": ("cozinha", _um(lambda o: rosa("pe", o, colo=True), 3.30, 2.78, 0.0, 18), [0, 1]), "cor_doze": ("corredor", cor_doze, [0, 1, 2]),
    "davi_vo": ("davi", _um(lambda o: avo(o, z=0.50), 1.16, 2.10, 0.0, 90), [0, 1]), "davi_menina": ("davi", _um(lambda o: menina("pe", o, 1.4), 2.42, 2.22, 0.0, 10), [0, 1]), "por_vigias": ("porao", por_vigias, [0, 1]),
    "frente_rosa": ("frente", _um(lambda o: rosa("pe", o), -0.38, 6.55, 0.06, 178), [0, 1]), "frente_cortejo": ("frente", frente_cortejo, [0, 1, 2]), "gua_doze": ("guarita", gua_doze, [0, 1]),
}


import assombra_casa
FIG.update(assombra_casa.fig(globals()))


def principal():
    A = sys.argv[sys.argv.index("--") + 1:]; kv = dict(a.split("=", 1) for a in A if "=" in a); ids = [a for a in A if "=" not in a] or [*FIG, PERTO]; K = float(kv.get("esc", 1.5)); am = int(kv.get("am", 28)); os.makedirs(SAI, exist_ok=True); t0 = time.time()
    if PERTO in ids: retrato(max(am, 24) if "am" not in kv else am, float(kv.get("esc", 1.0))); ids = [i for i in ids if i != PERTO]
    for i in ids:
        com, f, qs = FIG[i]; C = importlib.import_module("comodo_" + com).CAM; so = [int(x) for x in kv["q"].split(",")] if "q" in kv else range(len(qs)); caixas = []; gira = olhar = None
        for n in so:
            if gira and qs[n][0] == olhar: gira(qs[n][1])                                  # quem só balança: o mesmo corpo, noutro ângulo
            else: base.cena_nova(); base._mats.clear(); T.clear(); gira = f(C, qs[n]); gira = gira if callable(gira) else None; olhar = qs[n][0] if gira else None; camera(**{**C, "ir": 0})
            caixas.append(tira(i, n, K, am)); print("ASSOMBRA", i, n, "%.0fs" % (time.time() - t0), caixas[-1], flush=True)
        arq = os.path.join(SAI, i + ".json"); J = json.load(open(arq)) if os.path.isfile(arq) and "q" in kv else {"comodo": com, "q": {}}; J["q"].update({str(n): c for n, c in zip(so, caixas)}); J["v"] = [q[1] for q in qs if q[0] == 0] if isinstance(qs[0], tuple) else []; json.dump(J, open(arq, "w"))


PERTO = "ela_perto"


def retrato(am, K):
    """O rosto dela de perto, as mãos abertas: quem abre os olhos no fim dá com isto (tools/arte/fantasmas.py perto → assets/ela/vidro.webp). Vem mais luz de baixo que de cima."""
    from elenco import figura
    base.cena_nova(); base._mats.clear(); T.clear(); figura("ela_rua", 0, 0, 0, 0, 4); bpy.context.view_layer.update(); sc = bpy.context.scene; r = sc.render; c = sc.cycles
    M = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render]; olhos_ = [o for o in M if o.name.startswith("olho")]; alvo = sum((o.matrix_world @ (sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)) for o in olhos_), Vector()) / len(olhos_); alvo.z -= 0.035
    cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; cam.location = alvo + Vector((0.02, -0.95, -0.03)); cam.rotation_euler = (alvo - Vector(cam.location)).to_track_quat("-Z", "Y").to_euler(); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24; cd.lens = 24 * 0.95 / 0.47; cd.shift_y = -0.16
    r.engine = "CYCLES"; c.device = "CPU"; r.threads_mode = "FIXED"; r.threads = 2; c.samples = am; c.use_denoising = False; c.max_bounces = 4; c.diffuse_bounces = 2; c.sample_clamp_indirect = 3.0; r.film_transparent = True; c.pixel_filter_type = "BLACKMAN_HARRIS"; r.resolution_x, r.resolution_y, r.resolution_percentage = round(810 * K), round(1515 * K), 100; sc.view_settings.view_transform = "Standard"; sc.use_nodes = False; mundo(0.02, (1, 1, 1))
    for p, w, t in ((Vector((-0.55, -0.80, -0.55)), 7.0, 0.5), (Vector((0.75, -0.55, 0.45)), 3.2, 0.3), (Vector((-0.5, 0.7, 0.5)), 6.0, 0.4)):
        ld = bpy.data.lights.new("l", "AREA"); ld.energy = w; ld.size = t; o = bpy.data.objects.new("l", ld); sc.collection.objects.link(o); o.location = alvo + p; o.rotation_euler = (-p).to_track_quat("-Z", "Y").to_euler()
    r.filepath = os.path.join(SAI, PERTO + ".png"); r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; bpy.ops.render.render(write_still=True); print("ASSOMBRA", PERTO, flush=True)


def tira(nome, n, K, am):
    sc = bpy.context.scene; cam = sc.camera; L, A = round(1280 * K), round(720 * K); r = sc.render; c = sc.cycles
    r.engine = "CYCLES"; c.device = "CPU"; r.threads_mode = "FIXED"; r.threads = 2; c.samples = am; c.use_denoising = False; c.max_bounces = 3; c.diffuse_bounces = 1; c.sample_clamp_indirect = 3.0; r.film_transparent = True; c.pixel_filter_type = "BLACKMAN_HARRIS"; c.filter_width = 1.5
    r.resolution_x, r.resolution_y, r.resolution_percentage = L, A, 100; sc.view_settings.view_transform = "Standard"; r.use_compositing = False; sc.use_nodes = False
    for l in [o for o in bpy.data.objects if o.type == "LIGHT"]: bpy.data.objects.remove(l, do_unlink=True)
    bpy.context.view_layer.update(); P = []; dg = bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type == "CURVES" and not o.hide_render and not o.is_holdout: q = pontos(o); P += [world_to_camera_view(sc, cam, o.matrix_world @ Vector(v)) for v in q[::max(1, len(q) // 1500)]]; continue
        if o.type != "MESH" or o.hide_render or o.is_holdout: continue
        e = o.evaluated_get(dg); me = e.to_mesh(); k = max(1, len(me.vertices) // 1500); P += [world_to_camera_view(sc, cam, o.matrix_world @ me.vertices[i].co) for i in range(0, len(me.vertices), k)]; e.to_mesh_clear()
    xs, ys, zs = [p.x for p in P], [1 - p.y for p in P], [p.z for p in P]; mg = 14 / L; x0, x1, y0, y1 = max(0, min(xs) - mg), min(1, max(xs) + mg), max(0, min(ys) - mg * L / A), min(1, max(ys) + mg * L / A)
    px = [math.floor(x0 * L), math.floor(y0 * A), math.ceil(x1 * L), math.ceil(y1 * A)]; e = 0.02; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x = (px[0] + e) / L, min(1.0, (px[2] + e) / L); r.border_min_y, r.border_max_y = (A - px[3] + e) / A, min(1.0, (A - px[1] + e) / A)
    # luz de lugar nenhum: de cima, do lado da câmera, e um contorno por trás
    gente = [o for o in bpy.data.objects if o.type == "MESH" and not o.is_holdout]; alvo = sum((Vector(o.matrix_world.translation) for o in gente), Vector()) / max(1, len(gente)); alvo.z = max(alvo.z, 0.8); d = (cam.location - alvo); d.z = 0; d.normalize(); s = Vector((-d.y, d.x, 0)); mundo(0.10, (1, 1, 1))
    for p, w, t in ((alvo + d * 1.6 + s * 1.5 + Vector((0, 0, 1.7)), 60, 0.9), (alvo - d * 1.5 - s * 0.7 + Vector((0, 0, 1.6)), 95, 0.5), (alvo - s * 1.7 + Vector((0, 0, 0.7)), 16, 0.8)):
        ld = bpy.data.lights.new("l", "AREA"); ld.energy = w; ld.size = t; o = bpy.data.objects.new("l", ld); bpy.context.scene.collection.objects.link(o); o.location = p; o.rotation_euler = (alvo - p).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False
    for m in bpy.data.materials:
        if m.use_nodes and any(x.type == "EMISSION" for x in m.node_tree.nodes): m.cycles.emission_sampling = "NONE"
    arq = r.filepath = os.path.join(SAI, f"{nome}_{n}.png"); r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.image_settings.color_depth = "8"; r.image_settings.compression = 40; bpy.ops.render.render(write_still=True)
    tampa = [o for o in bpy.data.objects if o.is_holdout]
    if tampa:                                                                             # o que o móvel esconde não some de todo: é um fantasma, e a madeira deixa passar um pouco
        for o in tampa: o.hide_render = True
        r.filepath = arq + ".sem.png"; bpy.ops.render.render(write_still=True); atravessa(arq, r.filepath)
        for o in tampa: o.hide_render = False                                              # o próximo ângulo usa a mesma cena
    return dict(ret=[px[0] / L, px[1] / A, px[2] / L, px[3] / A], dist=round(float(np.median(zs)), 3), perto=round(min(zs), 3))


def atravessa(com, sem, k=0.34):
    a, b = [bpy.data.images.load(p) for p in (com, sem)]; x, y = [np.empty(len(i.pixels), np.float32) for i in (a, b)]; a.pixels.foreach_get(x); b.pixels.foreach_get(y); x, y = x.reshape(-1, 4), y.reshape(-1, 4)
    y[:, 3] = x[:, 3] + (y[:, 3] - x[:, 3]).clip(0, 1) * k; b.pixels.foreach_set(y.ravel()); b.filepath_raw = com; b.file_format = "PNG"; b.save(); os.remove(sem)


if __name__ == "__main__": principal()
