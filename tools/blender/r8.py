"""Rodada 8: peças comuns das cenas novas (r8_<comodo>.py). As figuras são as do elenco; aqui elas ganham o que uma pessoa não faz: a cabeça que dá a volta, o pescoço que cresce, o corpo que afunda no chão,
gente em pé no teto. Cada cena é uma linha da tabela ANOM: C.g(...) põe a figura virada para a câmera e devolve o grupo; as funções daqui mexem nele depois de posto.
Medidas da figura: frente −Y, pés em z = 0. Rodar deitado: rx = −90 de costas, +90 de bruços; ry = 180 em pé no teto."""
from base import *
from comum import *
from mobilia import *
from medo import *
from elenco import figura, _pecas
import numpy as np, random, os

Q = lambda n, a=0.0: [round(a + (1 - a) * k / (n - 1), 3) for k in range(n)]
V = lambda n: [round(-1 + 2 * k / (n - 1), 3) for k in range(n)]                        # vaivém: de −1 a 1


def suave(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def trecho(q, a, b): return suave((q - a) / (b - a))


def deita_parede(frente, cima):
    """rx, ry e rz de quem está com a frente e o alto da cabeça nestas direções do cômodo: deitado na parede, em pé nela, atravessado."""
    f, c = Vector(frente).normalized(), Vector(cima).normalized(); y = -f; x = y.cross(c); e = Matrix((x, y, c)).transposed().to_euler(); return dict(rx=math.degrees(e.x), ry=math.degrees(e.y), rz=math.degrees(e.z))


class Cena:
    """As figuras de um cômodo: todas olham para a câmera dele."""
    def __init__(s, cam): s.cam = cam

    def g(s, m, nome, x, y, giro=0.0, z=0.0, v=0, luz=0.20, alto=1.2, e=1.0, rz=None, rx=0.0, ry=0.0, expo=1.0, pai=None):
        f = figura(nome, x, y, z, 0, v, pai); f.rotation_euler = (rad(rx), rad(ry), rad((olha_camera(s.cam, x, y) if rz is None else rz) + giro)); f.scale = (e,) * 3; m.novo(f)
        if luz: clareia(m, f, s.cam, luz, expo, alvo=(x, y, z + alto) if pai is None else None)
        return f


# ── o que uma pessoa não faz ───────────────────────────────────────
def _pts(o):
    if o.type != "CURVE": return pontos(o)
    return np.array([p.co[:3] for s in o.data.splines for p in (s.bezier_points or s.points)], np.float32)


def _poe(o, P):
    if o.type != "CURVE": return poe_pontos(o, P)
    k = 0
    for s in o.data.splines:
        bz = len(s.bezier_points) > 0
        for p in (s.bezier_points if bz else s.points):
            d = Vector(P[k]) - Vector(p.co[:3]); k += 1
            if bz: p.handle_left += d; p.handle_right += d; p.co += d
            else: p.co = (*P[k - 1], p.co[3])


def cada(g, f):
    """f(pontos nas medidas da figura, nome da peça) → pontos. Vale para pele, pano, cabelo e olhos da variante à mostra."""
    bpy.context.view_layer.update(); inv = g.matrix_world.inverted()
    for o in _pecas(g):
        o.data = o.data.copy(); mt = np.array(inv @ o.matrix_world); mi = np.linalg.inv(mt); P = _pts(o)
        if len(P): _poe(o, f(P @ mt[:3, :3].T + mt[:3, 3], o.name.split(".")[0]) @ mi[:3, :3].T + mi[:3, 3])


def pescoco(g):
    """O pé do pescoço, achado pelos olhos: (x, y, z) na figura em pé."""
    bpy.context.view_layer.update(); inv = g.matrix_world.inverted(); P = [np.array(inv @ o.matrix_world)[:3] @ np.r_[p, 1] for o in _pecas(g) if o.name.startswith("olho") for p in _pts(o)[::7]]
    if not P: raise SystemExit("sem olhos para achar o pescoço de %s: %s" % (g.name, sorted({o.name.split('.')[0] for o in _pecas(g)})))
    c = np.mean(P, 0); return np.array([c[0], c[1] + 0.085, c[2] - 0.165])


def _peso(P, n, c, a, b, raio=0.24): t = np.clip((P[:, 2] - (c[2] + a)) / (b - a), 0, 1); t = t * t * (3 - 2 * t); r = np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]); return np.ones(len(P)) if n.startswith(("cabelo", "couro", "touca", "chapeu", "mechas")) and P[:, 2].max() > c[2] + 0.1 else t * np.clip((raio + 0.10 - r) / 0.10, 0, 1)


def torce(g, graus, c=None, a=-0.03, b=0.07):
    """A cabeça dá a volta no pescoço, sem o corpo se mexer. 180: olha para trás."""
    c = pescoco(g) if c is None else c
    def f(P, n): w = rad(graus) * _peso(P, n, c, a, b); x, y = P[:, 0] - c[0], P[:, 1] - c[1]; return np.stack([c[0] + x * np.cos(w) - y * np.sin(w), c[1] + x * np.sin(w) + y * np.cos(w), P[:, 2]], 1)
    cada(g, f)


def tomba(g, graus, frente=0.0, c=None, a=-0.03, b=0.07):
    """A cabeça cai para o lado (graus) e para a frente (frente > 0) ou para trás."""
    c = pescoco(g) if c is None else c
    def f(P, n):
        k = _peso(P, n, c, a, b); w, u = rad(graus) * k, rad(frente) * k; x, y, z = P[:, 0] - c[0], P[:, 1] - c[1], P[:, 2] - c[2]
        x, z = x * np.cos(w) + z * np.sin(w), -x * np.sin(w) + z * np.cos(w); y, z = y * np.cos(u) - z * np.sin(u), y * np.sin(u) + z * np.cos(u); return np.stack([x, y, z], 1) + c
    cada(g, f)


def cresce_pescoco(g, d, c=None, curva=0.0, altura=0.09, raio=None, sobe=0.0):
    """O pescoço estica d metros; curva joga a cabeça para a frente (−Y) no fim. raio: só o que está perto do eixo do pescoço sobe (quem está curvado tem os ombros mais altos que o pé do pescoço)."""
    c = pescoco(g) if c is None else c
    def f(P, n):
        k = _peso(P, n, c, 0.0, altura, 0.22); t = np.clip((P[:, 2] - c[2] - sobe) / altura, 0, 1) * (k > 0); t = np.where(k >= 0.999, 1.0, t) if raio is None else t; P = P.copy()
        if raio is not None and not n.startswith(("cabelo", "couro", "touca", "chapeu", "mechas")): r = np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]); t = t * np.maximum(np.clip((raio + 0.07 - r) / 0.07, 0, 1), np.clip((P[:, 2] - c[2] - sobe - altura - 0.02) / 0.04, 0, 1))
        elif raio is not None: t = np.ones(len(P))
        P[:, 2] += d * t; P[:, 1] -= curva * t * t; return P
    cada(g, f)


def dobra(g, graus, z0=1.0, larg=0.16, y0=0.02):
    """Dobra o corpo na altura z0: + para a frente, − para trás (as costas quebradas)."""
    def f(P, n): t = np.clip((P[:, 2] - z0 + larg / 2) / larg, 0, 1); w = rad(graus) * t * t * (3 - 2 * t); y, z = P[:, 1] - y0, P[:, 2] - z0; return np.stack([P[:, 0], y0 + y * np.cos(w) - z * np.sin(w), z0 + y * np.sin(w) + z * np.cos(w)], 1)
    cada(g, f)


def senta(g, graus, y0=0.0, z0=0.10, larg=0.22):
    """Quem está deitado (cabeça para +Y) ergue o tronco a partir de y0."""
    def f(P, n): t = np.clip((P[:, 1] - y0 + larg / 2) / larg, 0, 1); w = rad(graus) * t * t * (3 - 2 * t); y, z = P[:, 1] - y0, P[:, 2] - z0; return np.stack([P[:, 0], y0 + y * np.cos(w) - z * np.sin(w), z0 + y * np.sin(w) + z * np.cos(w)], 1)
    cada(g, f)


def estica(g, kx=1.0, kz=1.0, de=0.0):
    """Comprido demais: kz estica o que passa da altura de; kx afina ou alarga."""
    def f(P, n): P = P.copy(); P[:, 0] *= kx; P[:, 1] *= kx; P[:, 2] = np.where(P[:, 2] > de, de + (P[:, 2] - de) * kz, P[:, 2]); return P
    cada(g, f)


def veste_tudo(g, mat, so=None):
    """A figura inteira de um material só: gesso, cinza, breu."""
    for o in _pecas(g):
        if so and not o.name.startswith(so): continue
        o.data = o.data.copy()
        if not o.data.materials: o.data.materials.append(mat)
        for i in range(len(o.data.materials)): o.data.materials[i] = mat


def some(g, *nomes):
    for o in _pecas(g):
        if o.name.startswith(nomes): o.hide_render = True


# ── peças soltas ───────────────────────────────────────────────────
def fios(linhas, r, mat, pai=None, nome="fios", res=3):
    """Muitas linhas numa peça só."""
    cu = bpy.data.curves.new(nome, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 1; cu.resolution_u = res; cu.materials.append(mat)
    for pts in linhas:
        s = cu.splines.new("NURBS"); s.points.add(len(pts) - 1)
        for p, q in zip(s.points, pts): p.co = (*q[:3], 1); p.radius = q[3] if len(q) > 3 else 1
        s.use_endpoint_u = True; s.order_u = min(4, len(pts))
    o = bpy.data.objects.new(nome, cu); bpy.context.scene.collection.objects.link(o)
    if pai is not None: o.parent = pai
    return o


BREU = lambda: liso("cab_r8", (0.013, 0.012, 0.011), 0.42, brilho=0.5)


def cabeleira(m, x, y, z0, z1, larg=0.22, n=420, vento=0.0, sem=1, rz=0, onda=0.05, mat=None, fundo=0.35):
    """Cabelo comprido que desce de z0 até z1, repartido em mechas; vento empurra as pontas para o lado."""
    r = random.Random(sem); c, s = math.cos(rad(rz)), math.sin(rad(rz)); L_ = []
    for k in range(n):
        a = r.uniform(-1, 1); u = math.copysign(abs(a) ** 0.8, a) * larg; w = r.uniform(-1, 1) * larg * fundo; f = r.uniform(0, 6.28); fim = z1 + abs(r.gauss(0, 0.10)); me = round(a * 5) / 5 * larg; pts = []
        for i in range(8): t = i / 7; uu = u + (me - u) * 0.55 * t + onda * t * math.sin(3.1 * t + f * 0.4 + a * 2) + vento * t * t; ww = w * (1 - 0.4 * t) + onda * 0.4 * t * math.cos(2.7 * t + f); pts.append((x + uu * c - ww * s, y + uu * s + ww * c, z0 + (fim - z0) * t, 1 - 0.7 * t))
        L_.append(pts)
    o = fios(L_, 0.0021, mat or BREU(), None, "cabeleira"); m.novo(o); return o


def olhos(m, pares, r=0.013, dist=0.066, forca=5.0, rz=0, grupo="out", pisca=()):
    """Pares de olhos que brilham no escuro: [(x, y, z), …]. rz: para onde olham."""
    mt = luz_mat("olho_r8_%g" % forca, forca, (0.92, 0.96, 1.0)); g = vazio(nome="olhos_r8"); c, s = math.cos(rad(rz)), math.sin(rad(rz))
    for k, p in enumerate(pares):
        if k in pisca: continue
        for l in (-1, 1): b = bola(r, p[0] + l * dist / 2 * c, p[1] + l * dist / 2 * s, p[2], mt, 1, 0.5, 0.8, g, "olho_r8", 10); grupo_luz(b, grupo)
    m.novo(g); return g


def sangra(m, x, y, rx, ry, z=0.0045, sem=3, rz=0): o = poca(x, y, rx, ry, z, sem, rz, sangue_mat()); m.novo(o); return o


def caixao(x, y, z, rz=0, aberto=True, pai=None, tampa=None):
    """Caixão de tábua, de seis lados, cabeça para +Y, forrado de pano. aberto: a tampa fica encostada do lado (tampa = (x, y, z, rx, ry, rz) nas medidas do caixão)."""
    g = vazio(x, y, z, rz, "caixao", pai); md = madeira("mad_caixao", (0.20, 0.115, 0.066), (0.095, 0.052, 0.030), 2, 0.34); fo = pano("forro_caixao", (0.56, 0.54, 0.49), 0.3, 90, 0.5); la = M("latao")
    P_ = [(-0.17, -0.99), (0.17, -0.99), (0.325, 0.46), (0.205, 0.98), (-0.205, 0.98), (-0.325, 0.46)]; n = 6
    def casca(nome, k0, k1, z0, z1, mat, fundo, grossa, onde):
        v = [(a * k0, b * k0, z0) for a, b in P_] + [(a * k1, b * k1, z1) for a, b in P_]; f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + ([tuple(range(n))[::-1]] if fundo else [tuple(range(n, 2 * n))]); o = malha(nome, v, f, mat, False, onde); e = o.modifiers.new("esp", "SOLIDIFY"); e.thickness = grossa; e.offset = -1 if fundo else 1; return o
    casca("cx_caixao", 0.93, 1.0, 0.0, 0.33, md, True, 0.022, g); casca("cx_forro", 0.90, 0.962, 0.024, 0.322, fo, True, 0.004, g)
    for s in (-1, 1):
        for t in (0.16, 0.50, 0.84): a, b = Vector((s * 0.170, -0.99, 0.18)), Vector((s * 0.318, 0.46, 0.18)); c = a.lerp(b, t); d = (b - a).normalized(); tubo([tuple(c - d * 0.09), tuple(c - d * 0.085 + Vector((s * 0.045, 0, -0.03))), tuple(c + d * 0.085 + Vector((s * 0.045, 0, -0.03))), tuple(c + d * 0.09)], 0.0085, la, g)
    t = vazio(0, 0, 0.333, 0, "cx_tampa", g); casca("cx_tampa_m", 1.02, 0.80, 0.0, 0.075, md, False, 0.02, t); caixa(0.045, 0.62, 0.012, 0, 0.12, 0.076, la, 0.003, pai=t); caixa(0.26, 0.045, 0.012, 0, 0.30, 0.076, la, 0.003, pai=t)
    if aberto: a = tampa or (0.60, 0.0, 0.02, 0, -72, 0); t.location = a[:3]; t.rotation_euler = [rad(k) for k in a[3:]]
    return g


def anda(pts, t):
    """O ponto e o rumo (graus, frente −Y) em t (0 a 1) de um caminho de pontos (x, y)."""
    P = [Vector((*p[:2], 0)) for p in pts]; d = [(b - a).length for a, b in zip(P, P[1:])]; s = max(0.0, min(1.0, t)) * sum(d)
    for a, b, l in zip(P, P[1:], d):
        if s <= l or b is P[-1]: k = min(1.0, s / l); p = a + (b - a) * k; return p.x, p.y, math.degrees(math.atan2(b.x - a.x, -(b.y - a.y)))
        s -= l


def fichas(com, anom):
    """(NOITES, QUADROS) das cenas de anom, lidas das fichas do cômodo (tools/dados/novas/<comodo>.txt)."""
    import sys
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dados")
    if p not in sys.path: sys.path.append(p)
    import novas
    F = {b["id"]: b for b in novas.le([com])}; falta = [i for i in anom if i not in F]
    if falta: raise SystemExit("sem ficha: " + " ".join(falta))
    N_ = {i: F[i]["noites"] for i in anom}; k = {i: F[i]["quadros"] for i in anom if "quadros" in F[i]}
    return N_, {i: V(int(q[1:])) if q[0] == "v" else list(range(int(q[1:]))) if q[0] == "i" else Q(int(q)) for i, q in k.items()}
