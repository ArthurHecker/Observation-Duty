"""Corpo humano do MakeHuman (malha, alvos, esqueleto e pesos em CC0): mistura de idade, peso e altura, e pose pelo esqueleto.
Núcleo trazido do projeto Crumbs, aqui em metros de verdade. O que faltar em mh/ é baixado uma vez do repositório oficial.
Coordenadas do corpo: frente +X, esquerda +Y, cima +Z."""
import gzip, json, math, os, urllib.request
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "mh")
SRC = "https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/"
SCALE = 0.1  # decímetro do MakeHuman -> metro


def _file(rel):
    """Texto de um arquivo do MakeHuman (guardado comprimido em tools/blender/mh/)."""
    path = os.path.join(DATA, rel.replace("/", "__") + ".gz")
    if not os.path.exists(path):
        os.makedirs(DATA, exist_ok=True)
        with urllib.request.urlopen(SRC + rel, timeout=90) as r:
            raw = r.read()
        with gzip.open(path, "wb", compresslevel=9) as f:
            f.write(raw)
        print("MakeHuman: baixado", rel)
    with gzip.open(path, "rb") as f:
        return f.read().decode("utf-8")


_BASE = {}


def base():
    if _BASE:
        return _BASE
    vs, faces, g, uv, fuv = [], {}, None, [], {}
    for line in _file("3dobjs/base.obj").splitlines():
        if line.startswith("v "):
            vs.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("g "):
            g = line.split()[1]
        elif line.startswith("vt "):
            uv.append([float(x) for x in line.split()[1:3]])
        elif line.startswith("f "):
            faces.setdefault(g, []).append(tuple(int(t.split("/")[0]) - 1 for t in line.split()[1:]))
            fuv.setdefault(g, []).append(tuple(int(t.split("/")[1]) - 1 for t in line.split()[1:]))
    sk = json.loads(_file("rigs/default.mhskel"))
    wt = json.loads(_file("rigs/default_weights.mhw"))["weights"]
    n = len(vs)
    W = {}
    wsum = np.zeros(n)
    for b, lst in wt.items():
        if not lst:
            continue
        idx = np.array([i for i, _ in lst], dtype=np.int64)
        w = np.array([x for _, x in lst])
        W[b] = (idx, w)
        np.add.at(wsum, idx, w)
    # osso dominante de cada vértice (para recortar as roupas por região)
    best = np.full(n, -1.0)
    dom = np.array([""] * n, dtype=object)
    for b, (idx, w) in W.items():
        m = w > best[idx]
        best[idx[m]] = w[m]
        dom[idx[m]] = b
    _BASE.update({"v": np.array(vs), "f": faces, "uv": np.array(uv), "fuv": fuv, "bones": sk["bones"], "joints": sk["joints"], "w": W, "wsum": wsum, "dom": dom})
    return _BASE


def target(name):
    idx, d = [], []
    for line in _file("targets/" + name).splitlines():
        if not line or line[0] == "#":
            continue
        p = line.split()
        if len(p) >= 4:
            idx.append(int(p[0]))
            d.append([float(p[1]), float(p[2]), float(p[3])])
    return np.array(idx, dtype=np.int64), np.array(d).reshape(-1, 3)


def _split3(v, lo="min", mid="average", hi="max"):
    if v < 0.5:
        return {lo: 1.0 - v / 0.5, mid: v / 0.5}
    return {mid: 1.0 - (v - 0.5) / 0.5, hi: (v - 0.5) / 0.5}


def _ages(years):
    pts = [(1.0, "baby"), (11.0, "child"), (25.0, "young"), (90.0, "old")]
    y = min(max(years, 1.0), 90.0)
    for (a0, n0), (a1, n1) in zip(pts, pts[1:]):
        if y <= a1:
            t = (y - a0) / (a1 - a0)
            return {n0: 1.0 - t, n1: t}
    return {"old": 1.0}


def morph(spec):
    """Mistura dos alvos "macro" (como os controles do MakeHuman: gênero, idade, etnia, músculo,
    peso, altura) mais alvos extras (spec["targets"] = [(arquivo, peso)])."""
    V = base()["v"].copy()
    male = float(spec.get("male", 0.0))
    genders = {"female": 1.0 - male, "male": male}
    ages = _ages(float(spec.get("age", 25.0)))
    eth = spec.get("ethnic", {"caucasian": 1.0})
    mus = _split3(float(spec.get("muscle", 0.5)))
    wei = _split3(float(spec.get("weight", 0.5)))
    hgt = float(spec.get("height", 0.5))
    jobs = []
    for g, gw in genders.items():
        for a, aw in ages.items():
            for e, ew in eth.items():
                jobs.append(("macrodetails/%s-%s-%s.target" % (e, g, a), gw * aw * ew))
            for mn, mw in mus.items():
                for wn, ww in wei.items():
                    w = gw * aw * mw * ww
                    if not (mn == "average" and wn == "average"):  # (esse alvo é a malha base)
                        jobs.append(("macrodetails/universal-%s-%s-%smuscle-%sweight.target" % (g, a, mn, wn), w))
                    if abs(hgt - 0.5) > 0.01:
                        hn = "maxheight" if hgt > 0.5 else "minheight"
                        jobs.append(("macrodetails/height/%s-%s-%smuscle-%sweight-%s.target" % (g, a, mn, wn, hn), w * abs(hgt - 0.5) * 2.0))
    jobs += list(spec.get("targets", []))
    for name, w in jobs:
        if w < 0.01:
            continue
        idx, d = target(name)
        if len(idx):
            V[idx] += d * w
    return V


# ------------------------------------------------------------------ álgebra
def _rot(axis, ang):
    a = np.asarray(axis, float)
    a = a / (np.linalg.norm(a) + 1e-12)
    x, y, z = a
    c, s = math.cos(ang), math.sin(ang)
    C = 1.0 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
                     [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
                     [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


def _between(a, b):
    a = np.asarray(a, float) / (np.linalg.norm(a) + 1e-12)
    b = np.asarray(b, float) / (np.linalg.norm(b) + 1e-12)
    ax = np.cross(a, b)
    s = np.linalg.norm(ax)
    c = float(np.dot(a, b))
    if s < 1e-9:
        if c > 0:
            return np.eye(3)
        p = np.cross(a, [1, 0, 0]) if abs(a[0]) < 0.9 else np.cross(a, [0, 1, 0])
        return _rot(p, math.pi)
    return _rot(ax, math.atan2(s, c))


def _about(R, p):
    M = np.eye(4)
    M[:3, :3] = R
    M[:3, 3] = np.asarray(p) - R @ np.asarray(p)
    return M


def _cat(bone):
    """Região do corpo de cada osso (para cortar as roupas)."""
    b = bone.split(".")[0]
    if b.startswith(("upperarm",)):
        return "uarm"
    if b.startswith(("lowerarm",)):
        return "larm"
    if b.startswith(("wrist", "metacarpal", "finger")):
        return "hand"
    if b.startswith("upperleg"):
        return "uleg"
    if b.startswith("lowerleg"):
        return "lleg"
    if b.startswith(("foot", "toe")):
        return "foot"
    if b.startswith(("neck",)):
        return "neck"
    if b.startswith(("head", "jaw", "eye", "levator", "oris", "temporalis", "tongue", "special", "orbicularis", "risorius")):
        return "head"
    if b.startswith(("pelvis", "root")):
        return "hips"
    return "torso"


def _sm(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


ARM_BONES = ("upperarm", "lowerarm", "wrist", "metacarpal", "finger")


class Human:
    """Uma pessoa do MakeHuman nas medidas do jogo. Lado "L" = +Y (braço do golpe), "R" = -Y."""

    def __init__(self, spec):
        B = base()
        self.spec = spec
        Vm = morph(spec)
        ymin = Vm[B_body_idx()].min(0)[1]
        # MakeHuman (x esquerda, y em cima, z frente; decímetros) -> jogo (x frente, y esquerda, z em cima)
        self.V0 = np.stack([Vm[:, 2], Vm[:, 0], Vm[:, 1] - ymin], 1) * SCALE
        self.J = {n: self.V0[np.array(v)].mean(0) for n, v in B["joints"].items()}
        self.bones = B["bones"]
        self.kids = {}
        for b, d in self.bones.items():
            self.kids.setdefault(d.get("parent"), []).append(b)
        self.M = {b: np.eye(4) for b in self.bones}
        self.V = self.V0
        self._dirty = True
        self.lm = self._landmarks()

    # ---------------------------------------------------------- pose
    def _sub(self, bone):
        out, st = [], [bone]
        while st:
            b = st.pop()
            out.append(b)
            st += self.kids.get(b, [])
        return out

    def joint(self, bone, end="head"):
        """Posição atual da junta (cabeça ou ponta do osso)."""
        p = self.J[self.bones[bone][end]]
        M = self.M[bone]
        return M[:3, :3] @ p + M[:3, 3]

    def apply(self, bone, M4):
        for b in self._sub(bone):
            self.M[b] = M4 @ self.M[b]
        self._dirty = True

    def rotate(self, bone, R, pivot=None):
        self.apply(bone, _about(R, self.joint(bone) if pivot is None else pivot))

    def scale_head(self, k):
        """Cabeça um pouco maior (k ~1,15): de longe, no celular, o rosto ainda se lê."""
        p = self.joint("head")
        M = np.eye(4)
        M[:3, :3] *= k
        M[:3, 3] = p - p * k
        self.apply("head", M)
        self.lm = self._landmarks()

    def arm(self, side, tip, pole=(-0.3, 0.6, -0.6), shrug=True):
        """Leva o punho (tip) até o ponto pedido; o cotovelo aponta para 'pole' (direção)."""
        sgn = 1.0 if side == "L" else -1.0
        up = "upperarm01." + side
        pole = (pole[0], pole[1] * sgn, pole[2])  # (o pole vem pensado para o lado L)
        lo = "lowerarm01." + side
        tip = np.asarray(tip, float)
        S = self.joint(up)
        if shrug and tip[2] > S[2]:
            # braço erguido: o ombro sobe junto (senão a axila amassa)
            k = min(1.0, (tip[2] - S[2]) / 0.12)
            self.rotate("clavicle." + side, _rot((1, 0, 0), sgn * 0.32 * k))
            S = self.joint(up)
        E = self.joint(lo)
        W = self.joint("wrist." + side)
        a = np.linalg.norm(E - S)
        b = np.linalg.norm(W - E)
        t = tip - S
        dist = min(max(np.linalg.norm(t), abs(a - b) + 1e-4), a + b - 1e-4)
        th = t / (np.linalg.norm(t) + 1e-12)
        cos_a = (a * a + dist * dist - b * b) / (2 * a * dist)
        sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
        pole = np.asarray(pole, float)
        pp = pole - th * np.dot(pole, th)
        pp /= np.linalg.norm(pp) + 1e-12
        Et = S + th * a * cos_a + pp * a * sin_a
        Wt = S + th * dist
        # braço: alinha o úmero e gira em volta dele até o antebraço cair no plano certo
        self.rotate(up, _between(E - S, Et - S), S)
        u = (Et - S) / a
        f = self.joint("wrist." + side) - self.joint(lo)
        g = Wt - Et
        fp = f - u * np.dot(f, u)
        gp = g - u * np.dot(g, u)
        if np.linalg.norm(fp) > 1e-6 and np.linalg.norm(gp) > 1e-6:
            ang = math.atan2(np.dot(np.cross(fp, gp), u), np.dot(fp, gp))
            self.rotate(up, _rot(u, ang), S)
        E2 = self.joint(lo)
        self.rotate(lo, _between(self.joint("wrist." + side) - E2, Wt - E2), E2)

    def _palm(self, side):
        W = self.joint("wrist." + side)
        I = self.joint("finger2-1." + side)
        P = self.joint("finger5-1." + side)
        n = np.cross(I - W, P - W) * (1.0 if side == "R" else -1.0)
        return n / (np.linalg.norm(n) + 1e-12)

    def grip(self, side, k=1.0):
        """Fecha os dedos (k = 1: mão fechada no cabo; 0,3: mão relaxada)."""
        for f in range(2, 6):
            for seg, ang in ((1, 1.25), (2, 1.3), (3, 0.9)):
                bn = "finger%d-%d.%s" % (f, seg, side)
                if bn not in self.bones:
                    continue
                n = self._palm(side)
                d = self.joint(bn, "tail") - self.joint(bn)
                self.rotate(bn, _rot(np.cross(d, n), ang * k))
        for seg, ang in ((2, 0.5), (3, 0.6)):
            bn = "finger1-%d.%s" % (seg, side)
            if bn in self.bones:
                n = self._palm(side)
                d = self.joint(bn, "tail") - self.joint(bn)
                self.rotate(bn, _rot(np.cross(d, n), ang * k))

    def hand(self, side):
        """Centro da palma (onde o cabo passa) e direção da mão (do punho para os dedos)."""
        W = self.joint("wrist." + side)
        M3 = self.joint("finger3-1." + side)
        n = self._palm(side)
        c = W * 0.45 + M3 * 0.55 + n * 0.006
        d = M3 - W
        return Vector(c), Vector(d / (np.linalg.norm(d) + 1e-12)), Vector(n)

    def skin(self):
        if not self._dirty:
            return self.V
        B = base()
        delta = np.zeros_like(self.V0)
        for b, M in self.M.items():
            if b not in B["w"] or np.allclose(M, np.eye(4)):
                continue
            idx, w = B["w"][b]
            v = self.V0[idx]
            vt = v @ M[:3, :3].T + M[:3, 3]
            np.add.at(delta, idx, w[:, None] * (vt - v))
        ws = B["wsum"]
        self.V = self.V0 + delta / np.where(ws > 1e-6, ws, 1.0)[:, None]
        self._dirty = False
        return self.V

    # ---------------------------------------------------------- medidas
    def _landmarks(self):
        V = self.skin()
        B = base()
        hb = B["dom"]
        head_idx = np.array([i for i in B_body_idx() if _cat(hb[i]) == "head"])
        H = V[head_idx]
        eyes = [V[np.array(sorted(set(i for f in B["f"][g] for i in f)))].mean(0) for g in ("helper-l-eye", "helper-r-eye")]
        ez = (eyes[0][2] + eyes[1][2]) * 0.5
        top = H[:, 2].max()
        cran = H[H[:, 2] > ez - 0.004]
        hc = np.array([(cran[:, 0].min() + cran[:, 0].max()) * 0.5, 0.0, (top + ez) * 0.5 + 0.002])
        R = (cran[:, 1].max() - cran[:, 1].min()) * 0.5
        lm = {"hc": Vector(hc), "R": R, "radii": Vector(((cran[:, 0].max() - cran[:, 0].min()) * 0.5, R, top - hc[2])),
              "top": top, "eyes": [Vector(e) for e in eyes], "eye_r": float(np.linalg.norm(
                  V[np.array(sorted(set(i for f in B["f"]["helper-l-eye"] for i in f)))] - eyes[0], axis=1).max())}
        tv = V[np.array(sorted(set(i for f in B["f"]["helper-upper-teeth"] for i in f)))]
        lm["mouth"] = Vector((tv[:, 0].max() + 0.003, 0.0, tv[:, 2].mean() - 0.002))
        for nm, bn, end in (("sh_l", "upperarm01.L", "head"), ("sh_r", "upperarm01.R", "head"), ("el_l", "lowerarm01.L", "head"),
                            ("el_r", "lowerarm01.R", "head"), ("wr_l", "wrist.L", "head"), ("wr_r", "wrist.R", "head"),
                            ("hip_l", "upperleg01.L", "head"), ("knee_l", "lowerleg01.L", "head"), ("ankle_l", "foot.L", "head"),
                            ("neck", "neck01", "head"), ("chin", "head", "head"), ("pelvis", "pelvis.L", "head")):
            lm[nm] = Vector(self.joint(bn, end))
        lm["waist"] = lm["pelvis"].z + 0.16 * (lm["sh_l"].z - lm["pelvis"].z)
        body = V[B_body_idx()]
        lm["chest_x"] = float(body[(body[:, 2] > lm["waist"] + 0.05) & (body[:, 2] < lm["sh_l"].z) & (np.abs(body[:, 1]) < 0.02)][:, 0].max())
        lm["height"] = float(body[:, 2].max())
        chest = body[(body[:, 2] > lm["waist"] + 0.04) & (body[:, 2] < lm["sh_l"].z - 0.02) & (np.abs(body[:, 1]) < 0.03)]
        lm["back_x"] = float(chest[:, 0].min())
        return lm


_BODY_IDX = []


def B_body_idx():
    if not _BODY_IDX:
        _BODY_IDX.extend(sorted(set(i for f in base()["f"]["body"] for i in f)))
    return _BODY_IDX

