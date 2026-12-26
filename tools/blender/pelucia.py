"""O coelho de pelúcia do Davi: brinquedo velho, de pelo curto encardido, gasto onde a mão pega, remendado à mão. A boca foi rasgada de bochecha a bochecha e costurada de novo.
Sentado, frente = −Y, 49 cm com a orelha em pé. A forma e os fios são feitos uma vez só e ficam em build/moldes/coelho_<pose>.npz; sem o arquivo, a cena faz de novo.
Refazer: blender -b --python tools/blender/pelucia.py"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base as B_
from base import *

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "build", "moldes")
POSES = {k: Matrix.LocRotScale(Vector((0, -0.004, 0.196)), Euler(tuple(map(rad, r))), None) for k, r in (("caido", (-20, 17, 5)), ("reto", (-4, 3, 0)))}            # a cabeça: caída para um lado, com o rosto erguido, ou firme, olhando em frente
MEIO = Vector((0, -0.012, 0.050))                                                                        # o centro dela
RASGO = [(1.02 * t, -0.027 + 0.030 * t * t) for t in np.linspace(-1, 1, 41)]                             # a boca: (volta em torno da cabeça, altura)
ORELHAS = ([((-0.030, 0.006, 0.098), (1, 0.25, 0), 0.016), ((-0.044, 0.008, 0.155), (1, 0.28, 0.05), 0.024), ((-0.053, 0.006, 0.210), (1, 0.20, 0.10), 0.028), ((-0.050, -0.006, 0.254), (1, 0.05, 0.12), 0.026), ((-0.037, -0.032, 0.281), (1, -0.05, 0.10), 0.020), ((-0.027, -0.056, 0.274), (1, -0.1, 0.05), 0.008)],
           [((0.034, 0.004, 0.096), (0.95, 0.35, 0), 0.017), ((0.056, 0.006, 0.140), (0.70, 0.30, -0.5), 0.024), ((0.088, -0.002, 0.152), (0.25, -0.70, -0.45), 0.026), ((0.114, -0.014, 0.118), (0.15, -0.97, 0.05), 0.029), ((0.124, -0.024, 0.060), (0.20, -0.96, 0.10), 0.027), ((0.121, -0.028, 0.012), (0.25, -0.95, 0.12), 0.009)])


def _suave(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def _nz(p, k, d=(0, 0, 0)): d = Vector(d); return np.array([noise.noise(Vector(tuple(q)) * k + d) for q in p])


def _funde(CAB):
    """Corpo, cabeça, braços e pernas de enchimento murcho numa casca só. → pontos, faces e a parte de cada face (0 corpo, 1 cabeça, 2 braços, 3 pernas, 4 pés)"""
    from gente import segmento, volume
    P, G = [], []

    def el(c, r, M=Matrix(), g=1): o = bola(1.0, 0, 0, 0, None, seg=26); o.modifiers.clear(); o.matrix_world = M @ Matrix.LocRotScale(Vector(c), None, Vector(r)); P.append(o); G.append(g)

    def se(a, b, ra, rb, g): P.append(segmento(a, b, ra, rb, lados=22)); G.append(g)
    c = torno([(0.001, 0.002), (0.058, 0.003), (0.087, 0.020), (0.099, 0.056), (0.095, 0.100), (0.078, 0.146), (0.057, 0.184), (0.045, 0.208), (0.030, 0.220), (0.001, 0.222)], 0, 0.004, 0, None, 34); c.modifiers.clear(); c.scale = (1, 0.88, 1); P.append(c); G.append(0); el((0.004, -0.030, 0.056), (0.074, 0.060, 0.052), g=0)
    el((0, -0.006, 0.054), (0.076, 0.070, 0.066), CAB); el((0, 0.004, 0.078), (0.060, 0.058, 0.050), CAB)
    for s in (-1, 1): el((s * 0.036, -0.036, 0.030), (0.040, 0.040, 0.034), CAB); el((s * 0.016, -0.070, 0.028), (0.0225, 0.0215, 0.0190), CAB)
    el((0, -0.066, 0.042), (0.021, 0.026, 0.024), CAB); el((0, -0.052, 0.010), (0.028, 0.026, 0.018), CAB)
    for s in (-1, 1):
        k = 0.100 if s > 0 else 0.078; se((s * 0.050, -0.026, 0.046), (s * 0.082, -0.118, 0.037), 0.040, 0.034, 3); se((s * 0.082, -0.118, 0.037), (s * k, -0.192, 0.040), 0.034, 0.030, 3); el((s * (k + 0.002), -0.212, 0.052), (0.035, 0.027, 0.050), g=4)
        se((s * 0.058, -0.002, 0.172), (s * 0.112, -0.030, 0.116), 0.023, 0.022, 2); se((s * 0.112, -0.030, 0.116), (s * 0.124, -0.066, 0.052), 0.022, 0.022, 2); se((s * 0.124, -0.066, 0.052), (s * 0.110, -0.100, 0.028), 0.024, 0.027, 2)
    o = volume(P, 0.0040, "coelho_f", 5); v = np.array([tuple(q.co) for q in o.data.vertices]); f = np.array([tuple(p.vertices) for p in o.data.polygons]); at = np.zeros(len(f), np.int32); o.data.attributes["peca"].data.foreach_get("value", at); bpy.data.objects.remove(o, do_unlink=True); return v, f, np.array(G)[at]


def _normais(v, f):
    n = np.zeros_like(v); a = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]])
    for k in range(4): np.add.at(n, f[:, k], a)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


def _na_cabeca(T, CAB, a, z):
    """Ponto e normal da pele do rosto na volta a (radianos, 0 = frente) e na altura z acima do centro da cabeça."""
    c = CAB @ (MEIO + Vector((0, 0, z))); d = CAB.to_3x3() @ Vector((math.sin(a), -math.cos(a), 0)); h = T.ray_cast(c + d * 0.16, -d); return h[0], h[1]


def _perto(p, L):
    """Distância de cada ponto à linha L."""
    a, b = L[:-1], L[1:]; ab = b - a; m = np.full(len(p), 9.0)
    for i in range(len(a)): t = np.clip(((p - a[i]) @ ab[i]) / (ab[i] @ ab[i] + 1e-12), 0, 1); m = np.minimum(m, np.linalg.norm(p - a[i] - t[:, None] * ab[i], axis=1))
    return m


def _orelha(ctrl, CAB, nv=44, nu=11):
    """Folha de pano dupla, em concha, ao longo de uma espinha. → pontos (nv × 2nu × 3) no espaço do coelho e a tangente da espinha"""
    c = np.array([q[0] for q in ctrl]); l = np.array([q[1] for q in ctrl], float); w = np.array([q[2] for q in ctrl]); t = np.linspace(0, len(c) - 1, nv); i = np.minimum(t.astype(int), len(c) - 2); f = (t - i)[:, None]; X = np.vstack([2 * c[0] - c[1], c, 2 * c[-1] - c[-2]]); j = i + 1
    s = 0.5 * (2 * X[j] + (X[j + 1] - X[j - 1]) * f + (2 * X[j - 1] - 5 * X[j] + 4 * X[j + 1] - X[np.minimum(j + 2, len(X) - 1)]) * f ** 2 + (3 * X[j] - X[j - 1] - 3 * X[j + 1] + X[np.minimum(j + 2, len(X) - 1)]) * f ** 3); g = f * f * (3 - 2 * f); l = l[i] * (1 - g) + l[i + 1] * g; w = (w[i, None] * (1 - g) + w[i + 1, None] * g)[:, 0]
    d = np.gradient(s, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); l -= (l * d).sum(1, keepdims=True) * d; l /= np.linalg.norm(l, axis=1, keepdims=True); n = np.cross(l, d); u = np.sin(np.linspace(-1, 1, nu) * math.pi / 2); fr = []                   # n aponta para a frente (o lado de dentro)
    for k in range(nv): cup = 0.30 * w[k] * (1 - u ** 2); e = 0.0042 * np.sqrt(1 - u ** 2) + 0.0006; b = s[k] + l[k] * (u * w[k])[:, None] - n[k] * cup[:, None]; fr.append(np.concatenate([b + n[k] * e[:, None], (b - n[k] * e[:, None])[::-1]]))
    P = np.array(fr); q = np.array(CAB); return P @ q[:3, :3].T + q[:3, 3], d @ q[:3, :3].T


def _cor(p, n):
    """A cor de cada fio pela raiz: bege encardido, poeira embaixo, a mancha velha que desce da boca."""
    a, b, c = _nz(p, 13), _nz(p, 37, (4, 1, 7)), _nz(p, 90, (2, 8, 3)); cor = np.array((0.720, 0.655, 0.540)) * (1 + 0.16 * a + 0.10 * c)[:, None]; su = _suave(-0.05, 0.42, 0.55 * a + 0.45 * b) * 0.46 + 0.45 * _suave(0.05, 0.0, p[:, 2]) + 0.25 * _suave(0.2, -0.8, n[:, 2]); cor *= 1 - np.clip(su, 0, 0.85)[:, None] * np.array((0.52, 0.60, 0.68))
    x = p[:, 0] - 0.018 * _suave(0.10, 0.22, p[:, 2]); m = np.exp(-(x / 0.034) ** 2) * _suave(0.075, 0.150, p[:, 2]) * _suave(0.262, 0.232, p[:, 2]) * (n[:, 1] < 0.1) * _suave(-0.42, 0.10, b + 0.5 * c + 0.25); return cor * (1 - np.clip(m, 0, 0.95)[:, None] * np.array((0.62, 0.80, 0.84)))


def _faz(pose="caido"):
    """Casca com nós de enchimento e costuras afundadas, orelhas e os fios do pelo, tudo pronto para guardar."""
    CAB = POSES[pose]; v, f, g = _funde(CAB); n = _normais(v, f); gv = np.zeros(len(v), int); gv[f.ravel()] = np.repeat(g, 4); I = np.array(CAB.inverted()); h = v @ I[:3, :3].T + I[:3, 3]; cab = gv == 1; rng = np.random.default_rng(7)
    v = v + n * (0.0030 * _nz(v, 21) + 0.0014 * _nz(v, 55, (3, 3, 3)))[:, None]; cost = np.where(cab, np.exp(-(h[:, 0] / 0.0034) ** 2) * (h[:, 2] > 0.052), np.where(gv == 0, np.exp(-((v[:, 0] - 0.002) / 0.0034) ** 2) * (n[:, 1] < 0), 0)); v = v - n * (0.0036 * cost)[:, None]
    T = BVHTree.FromPolygons([tuple(q) for q in v], [tuple(map(int, q)) for q in f]); boca = np.array([tuple(_na_cabeca(T, CAB, a, z)[0]) for a, z in RASGO]); larg = 0.0078 * np.sqrt(np.clip(1 - np.linspace(-1, 1, len(boca)) ** 2, 0, 1)) + 0.0012; db = np.where(cab, _perto(v, boca), 9.0)
    v = v - n * (0.0070 * np.exp(-(db / 0.0068) ** 2))[:, None]; n = _normais(v, f); T = BVHTree.FromPolygons([tuple(q) for q in v], [tuple(map(int, q)) for q in f]); olho = np.array([tuple(_na_cabeca(T, CAB, a, z)[0]) for a, z in ((-0.50, 0.017), (0.50, 0.011))]); nariz = np.array(tuple(_na_cabeca(T, CAB, 0, 0.004)[0]))
    # onde nasce pelo
    N0 = 62000; tr = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); gt = np.concatenate([g, g]); a, b, c = v[tr[:, 0]], v[tr[:, 1]], v[tr[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1); i = rng.choice(len(tr), N0, p=ar / ar.sum()); r = rng.random((N0, 2)); r = np.where(r.sum(1, keepdims=True) > 1, 1 - r, r); p = a[i] + (b[i] - a[i]) * r[:, :1] + (c[i] - a[i]) * r[:, 1:]
    nr = n[tr[i, 0]] * (1 - r.sum(1, keepdims=True)) + n[tr[i, 1]] * r[:, :1] + n[tr[i, 2]] * r[:, 1:]; nr /= np.linalg.norm(nr, axis=1, keepdims=True); gp = gt[i]; hp = p @ I[:3, :3].T + I[:3, 3]
    dn = np.linalg.norm(p - nariz, axis=1); bo = np.where(gp == 1, _perto(p, boca), 9.0); ol = np.min([np.linalg.norm(p - q, axis=1) for q in olho], 0); sola = (gp == 4) & (nr[:, 1] < -0.72); rem = (gp == 0) & (np.abs(p[:, 0] - 0.020) < 0.030) & (np.abs(p[:, 2] - 0.078) < 0.034) & (nr[:, 1] < 0)
    gasto = np.clip(_suave(0.10, 0.42, _nz(p, 17, (9, 2, 5)) + 0.25 * _nz(p, 60)) + 0.85 * np.exp(-(dn / 0.026) ** 2) + 0.7 * (gp == 2) * _suave(0.045, 0.020, p[:, 2]) + 0.6 * (gp == 4) * _suave(0.075, 0.100, p[:, 2]) + 0.5 * (gp == 0) * np.exp(-((p[:, 0] / 0.05) ** 2 + ((p[:, 2] - 0.13) / 0.04) ** 2)) * (nr[:, 1] < 0), 0, 1)
    fica = (bo > 0.0105) & (ol > 0.0200) & ~sola & ~rem & (dn > 0.0085) & (rng.random(N0) > 0.55 * gasto); p, nr, gp, hp, dn, gasto, bo = (q[fica] for q in (p, nr, gp, hp, dn, gasto, bo))
    fl = np.select([gp[:, None] == 1, gp[:, None] == 2, gp[:, None] >= 3], [(p - nariz) / (dn[:, None] + 1e-9) + np.array((0, 0, -0.35)), np.broadcast_to((0, -0.35, -0.9), p.shape), np.broadcast_to((0, -0.95, -0.25), p.shape)], np.broadcast_to((0, 0, -1.0), p.shape)).astype(float)
    comp = np.where(gp == 1, 0.0060 + 0.0045 * _suave(0.03, 0.09, dn), 0.0092) * (1 - 0.72 * gasto) * _suave(0.0, 0.014, bo + 0.004)
    # orelhas: só as costas e a beira têm pelo
    O = [_orelha(q, CAB) for q in ORELHAS]; ps, ns, fs = [p], [nr], [fl]
    for P, d in O:
        nv, nu = P.shape[0], P.shape[1]; k = rng.integers(0, nv - 1, 5200); j = rng.integers(nu // 2 - 1, nu, 5200); a, b = rng.random((5200, 1)), rng.random((5200, 1)); j2 = (j + 1) % nu; q = (P[k, j] * (1 - a) + P[k + 1, j] * a) * (1 - b) + (P[k, j2] * (1 - a) + P[k + 1, j2] * a) * b; m = np.cross(P[k + 1, j] - P[k, j], P[k, j2] - P[k, j]); m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-12
        ce = P[k].mean(1); m *= np.sign(((q - ce) * m).sum(1, keepdims=True) + 1e-9); ps.append(q); ns.append(m); fs.append(d[k] + 0.25 * rng.normal(0, 1, (5200, 3)))
    no = len(ps[1]) * 2; p, nr, fl = np.concatenate(ps), np.concatenate(ns), np.concatenate(fs); comp = np.concatenate([comp, rng.uniform(0.0050, 0.0080, no)]); fl -= (fl * nr).sum(1, keepdims=True) * nr; fl /= np.linalg.norm(fl, axis=1, keepdims=True) + 1e-9
    # tufos embaraçados: cada fio se deita no sentido do pelo e procura a ponta do tufo dele
    comp = comp * rng.uniform(0.70, 1.15, len(p)); em = rng.normal(0, 0.42, (len(p), 3)); t = np.linspace(0, 1, 4)[None, :, None]; L = comp[:, None, None]; F = p[:, None] + (nr[:, None] * 0.66 * t + (fl[:, None] + em[:, None]) * 0.72 * t ** 1.6) * L; ce = rng.choice(len(p), 5200, replace=False); q = np.empty(len(p), int)
    for a in range(0, len(p), 1500): q[a:a + 1500] = ((p[a:a + 1500, None] - p[ce][None]) ** 2).sum(-1).argmin(1)
    puxa = np.linalg.norm(F[ce][q][:, -1] - F[:, -1], axis=1) < 0.014; F += (F[ce][q][:, -1:] - F[:, -1:]) * (0.46 * puxa)[:, None, None] * t ** 1.5; cor = _cor(p, nr)
    os.makedirs(PASTA, exist_ok=True); D = dict(v=v.astype("f4"), f=f.astype("i4"), g=g.astype("i1"), F=F.astype("f4"), cor=cor.astype("f4"), boca=boca.astype("f4"), larg=larg.astype("f4"), o0=O[0][0].astype("f4"), o1=O[1][0].astype("f4")); np.savez_compressed(os.path.join(PASTA, f"coelho_{pose}.npz"), **D); return D


def _pelo_mat():
    if "coelho_pelo" in B_._mats: return B_._mats["coelho_pelo"]
    m, nt, N, L, b = novo_mat("coelho_pelo"); a = N.new("ShaderNodeAttribute"); a.attribute_name = "cor"; h = N.new("ShaderNodeHairInfo"); c = mistura(nt, a.outputs["Color"], rampa(nt, h.outputs["Intercept"], 0.0, 0.75, (0.84, 0.81, 0.78), (1, 1, 1)), 1.0); c = mistura(nt, c, rampa(nt, h.outputs["Random"], 0.0, 1.0, (0.90, 0.89, 0.87), (1, 1, 1)), 0.8)
    L.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.85; b.inputs["Specular IOR Level"].default_value = 0.12; b.inputs["Sheen Weight"].default_value = 0.2; B_._mats["coelho_pelo"] = m; return m


def _projeta(T, cx, cz, w, h, n=9, sobe=0.0022, y0=-0.30):
    """Pedaço de pano (n × n) assentado na frente do corpo. → grade de pontos"""
    G = []
    for j in range(n):
        for i in range(n): q = T.ray_cast(Vector((cx + (i / (n - 1) - 0.5) * w, y0, cz + (j / (n - 1) - 0.5) * h)), Vector((0, 1, 0))); G.append(q[0] + q[1] * sobe if q[0] else (G[-1] if G else Vector((cx, 0, cz))))
    return G


def coelho(x, y, z, rz, pai=None, esc=1.0, pose="caido"):
    """Coelho de pelúcia velho, sentado. Um olho é de vidro; o outro, um botão de casaco pendurado pela linha. Os dois devolvem a luz do infravermelho."""
    from carne import fitas
    from cavalinho import _fios
    CAB, arq = POSES[pose], os.path.join(PASTA, f"coelho_{pose}.npz"); D = dict(np.load(arq).items()) if os.path.exists(arq) else _faz(pose); g = vazio(x, y, z, rz, "coelho", pai); g.scale = (esc,) * 3; rnd = random.Random(8); R = rnd.uniform; v, f, gf = D["v"], D["f"], D["g"]
    fundo_ = pano("pelucia", (0.560, 0.495, 0.395), 0.5, 260, 0.4); feltro = pano("pelucia_o", (0.330, 0.235, 0.195), 0.7, 220, 0.5); fundo_o = pano("pelucia_s", (0.045, 0.030, 0.025), 0.7, 220, 0.3); linha = liso("coelho_linha", (0.62, 0.55, 0.42), 0.75); esc_ = liso("coelho_linha_e", (0.035, 0.022, 0.017), 0.7); breu = pano("coelho_breu", (0.012, 0.008, 0.007), 0.3, 90, 0.2)
    o = malha("pelucia", [tuple(map(float, q)) for q in v], [tuple(map(int, q)) for q in f], fundo_, True, g); o.data.materials.append(feltro); T = BVHTree.FromPolygons([tuple(q) for q in v], [tuple(map(int, q)) for q in f])
    n = _normais(v.astype(float), f); mi = ((gf == 4) & (n[f].mean(1)[:, 1] < -0.70)).astype("i4"); o.data.polygons.foreach_set("material_index", mi); o.data.update()
    for P in (D["o0"], D["o1"]):                                                       # orelhas: feltro por dentro, pelo por fora
        nv, nu = P.shape[:2]; fc = [(k * nu + j, k * nu + (j + 1) % nu, (k + 1) * nu + (j + 1) % nu, (k + 1) * nu + j) for k in range(nv - 1) for j in range(nu)]; q = malha("orelha", [tuple(map(float, r)) for r in P.reshape(-1, 3)], fc, feltro, True, g); q.data.materials.append(fundo_); q.data.polygons.foreach_set("material_index", np.array([0 if j < nu // 2 - 1 else 1 for k in range(nv - 1) for j in range(nu)], "i4")); q.data.update()
    pl = fitas(D["F"], 0.00046, _pelo_mat(), np.random.default_rng(3), nome="pelo", pai=g, ponta=0.35); at = pl.data.attributes.new("cor", "FLOAT_COLOR", "CURVE"); at.data.foreach_set("color", np.column_stack([D["cor"], np.ones(len(D["cor"]))]).astype("f4").ravel())
    # a boca: rasgo escuro e pontos de barbante, uns inteiros, uns arrebentados
    bo, la = [Vector(tuple(map(float, q))) for q in D["boca"]], D["larg"]; cen = CAB @ MEIO; ne = [(q - cen).normalized() for q in bo]; ta = [(bo[min(i + 1, len(bo) - 1)] - bo[max(i - 1, 0)]).normalized() for i in range(len(bo))]; up = [a.cross(b).normalized() for a, b in zip(ta, ne)]; up = [u if u.z > 0 else -u for u in up]
    malha("rasgo", [tuple(q + u * (s * float(w)) - e * (0.0030 if abs(s) > 0.5 else 0.0062)) for q, u, e, w in zip(bo, up, ne, la) for s in (-1, 0, 1)], [(3 * i + k, 3 * i + k + 1, 3 * i + k + 4, 3 * i + k + 3) for i in range(len(bo) - 1) for k in (0, 1)], breu, True, g); ls = []
    for i in range(2, len(bo) - 2, 2):
        q, u, e, w, t = bo[i], up[i], ne[i], float(la[i]) + 0.0042, ta[i]; k = R(-0.0028, 0.0028); a, b = q + u * w + t * k, q - u * w - t * k
        if i in (12, 28): ls += [[a - e * 0.004, a + e * 0.0030, a - u * 0.004 + e * 0.0060 + t * 0.002, a - u * 0.011 + e * 0.0050 + t * 0.004], [b - e * 0.004, b + e * 0.0028, b - u * 0.005 + e * 0.0040, b - u * 0.014 + e * 0.0030 - t * 0.003]]
        else: ls.append([a - e * 0.005, a + e * 0.0022, q + e * R(0.0022, 0.0040), b + e * 0.0022, b - e * 0.005])
    _fios("boca_l", [[tuple(q) for q in l] for l in ls], 0.00150, linha, g)
    # focinho: nariz de couro gasto e o risco bordado até a boca
    a, na = _na_cabeca(T, CAB, 0, 0.006); no = bola(0.0088, 0, 0, 0, liso("coelho_nariz", (0.030, 0.019, 0.015), 0.42, brilho=0.5), sx=1.35, sy=0.62, sz=0.86, pai=g, seg=20); no.location = a - na * 0.0005; no.rotation_euler = CAB.to_euler(); _fios("focinho_l", [[tuple(q[0] + q[1] * 0.0012) for q in [_na_cabeca(T, CAB, 0.012 * k, z) for z in (0.000, -0.007, -0.014, -0.020)]] for k in (-1, 0, 1)], 0.0010, esc_, g)
    # olho de vidro e o botão pendurado
    for a, z_ in ((-0.50, 0.017), (0.50, 0.011)):
        ps = [_na_cabeca(T, CAB, a + 0.265 * k * math.cos(w), z_ + 0.0195 * k * math.sin(w)) for k in (0.0, 0.55, 1.0) for w in ([0.0] if not k else [2 * math.pi * i / 22 for i in range(22)])]; malha("orbita", [tuple(q + n_ * 0.0011) for q, n_ in ps], [(0, 1 + i, 1 + (i + 1) % 22) for i in range(22)] + [(1 + i, 23 + i, 23 + (i + 1) % 22, 1 + (i + 1) % 22) for i in range(22)], fundo_o, True, g)
    ir = luz_mat("olho_ir", 9.0, (1, 1, 1)); vd = liso("coelho_vidro", (0.020, 0.010, 0.006), 0.05, brilho=1.0); p0, n0 = _na_cabeca(T, CAB, -0.50, 0.017); e = bola(0.0128, 0, 0, 0, vd, sz=0.55, pai=g, seg=24); e.location = p0 + n0 * 0.0005; e.rotation_euler = n0.to_track_quat("Z", "Y").to_euler(); B = [p0 + n0 * 0.0085]
    q = Matrix.LocRotScale(p0, n0.to_track_quat("Z", "Y"), None); tubo([tuple(q @ Vector((0.0136 * math.cos(k * math.pi / 9), 0.0136 * math.sin(k * math.pi / 9), 0.0022))) for k in range(18)], 0.0022, fundo_o, g, "palpebra", True)
    p1, n1 = _na_cabeca(T, CAB, 0.50, 0.011); ce = p1 + n1 * 0.0065 + Vector((0.001, 0, -0.0055)); M = Matrix.LocRotScale(ce, (n1 + Vector((0.10, 0, -0.32))).normalized().to_track_quat("Z", "Y"), None); bt = torno([(0.001, -0.0016), (0.0135, -0.0016), (0.0152, 0), (0.0148, 0.0016), (0.0125, 0.0018), (0.0112, 0.0007), (0.001, 0.0007)], 0, 0, 0, liso("coelho_botao", (0.040, 0.024, 0.017), 0.28, brilho=0.6), 30, g); bt.matrix_local = M
    fu = [(-0.0032, -0.0032), (0.0032, 0.0032), (-0.0032, 0.0032), (0.0032, -0.0032)]; _fios("botao_l", [[tuple(M @ Vector((*fu[k], -0.002))), tuple(M @ Vector((*fu[k], 0.0016))), tuple(M @ Vector((0, 0, 0.0026))), tuple(M @ Vector((*fu[k + 1], 0.0016))), tuple(M @ Vector((*fu[k + 1], -0.002)))] for k in (0, 2)] + [[tuple(p1 - n1 * 0.002 + Vector((k * 0.002, 0, 0.004))), tuple(p1 + n1 * 0.004 + Vector((k * 0.002, 0, 0.003))), tuple(ce)] for k in (-1, 1)] + [[tuple(ce), tuple(ce + n1 * 0.006 + Vector((0.004, 0, -0.012))), tuple(ce + n1 * 0.003 + Vector((0.002, 0, -0.034)))]], 0.0009, linha, g); B.append(M @ Vector((0, 0, 0.0034)))
    for q, r in zip(B, (0.0072, 0.0056)): b = bola(r, *q, ir, pai=g, seg=10); b.lightgroup = "ir"; b.visible_shadow = False; b.visible_glossy = False
    # remendo de chita na barriga, preso com pontos largos, e o rasgo do ombro com o enchimento saindo
    n_ = 11; G = _projeta(T, 0.020, 0.078, 0.066, 0.072, n_); uv = [(0.3 + 0.165 * (i / (n_ - 1)), 0.4 + 0.18 * (j / (n_ - 1))) for j in range(n_) for i in range(n_)]; ch = os.path.join(B_.RAIZ, "build", "tex", "chita.png"); fc = [(j * n_ + i, j * n_ + i + 1, (j + 1) * n_ + i + 1, (j + 1) * n_ + i) for j in range(n_ - 1) for i in range(n_ - 1)]
    mr = foto_mat("coelho_remendo", ch, None, "UV", "FLAT", 0.9, 0.95) if os.path.exists(ch) else feltro; malha("remendo", [tuple(q) for q in G], fc, mr, True, g, uv); bd = [G[i] for i in range(n_)] + [G[j * n_ + n_ - 1] for j in range(1, n_)] + [G[(n_ - 1) * n_ + i] for i in range(n_ - 2, -1, -1)] + [G[j * n_] for j in range(n_ - 2, 0, -1)]; me_ = sum(bd, Vector()) / len(bd)
    ls = [[tuple(q + (me_ - q).normalized() * 0.006 + Vector((0, -0.0008, 0))), tuple(q + Vector((R(-0.001, 0.001), -0.0034, R(-0.001, 0.001)))), tuple(q - (me_ - q).normalized() * 0.005 + Vector((0, 0.0006, 0)))] for q in bd[::2]]
    for k in range(9): q = T.ray_cast(Vector((0.002, -0.3, 0.128 + 0.0075 * k)), Vector((0, 1, 0))); c = q[0] if q[0] else Vector((0, -0.08, 0.13)); s = 0.006 + R(0, 0.002); ls.append([tuple(c + Vector((-s, 0.001, 0.002 * (-1) ** k))), tuple(c + Vector((0, -0.0026, 0))), tuple(c + Vector((s, 0.001, -0.002 * (-1) ** k)))])
    _fios("costura_l", ls, 0.0011, linha, g); c = Vector((0.073, -0.022, 0.166)); st = []
    for _ in range(420): d = Vector((R(-0.2, 1), R(-1, 0.1), R(-0.5, 0.8))).normalized(); q = c + Vector((R(-0.012, 0.012), R(-0.007, 0.007), R(-0.012, 0.012))); w = Vector((R(-1, 1), R(-1, 1), R(-1, 1))) * 0.006; l = R(0.006, 0.019); st.append([tuple(q), tuple(q + d * l * 0.4 + w * 0.5), tuple(q + d * l * 0.75 - w * 0.4), tuple(q + d * l + w + Vector((0, 0, -0.003)))])
    fitas(np.array(st, "f4"), 0.00050, pano("coelho_palha", (0.50, 0.43, 0.29), 0.1, 60, 0.2), np.random.default_rng(5), nome="enchimento", pai=g, ponta=0.5); return g


if __name__ == "__main__":
    for p_ in POSES: D_ = _faz(p_); print("COELHO", p_, len(D_["v"]), "pontos", len(D_["F"]), "fios", flush=True)
