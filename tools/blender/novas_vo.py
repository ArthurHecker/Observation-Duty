"""Quarto da Vó: as aparições da rodada 7. Cada função muda o cômodo parado (`comodo_vo.monta`) e desfaz sozinha no fim.
q de 0 a 1 nas que acontecem uma vez; número do quadro nas que se repetem."""
from comodo_vo import *
import comodo_vo as C
import base, json
import numpy as np
from mathutils.bvhtree import BVHTree
from mobilia import vara, aluminio, crucifixo, marca, veste_cor

OLHO = Vector(CAM["pos"])
suave = lambda t: (lambda k: k * k * (3 - 2 * k))(max(0.0, min(1.0, t)))
r7 = lambda n: os.path.join(TEX, f"r7_vo_{n}.png")
prende = lambda x, a, b: max(a, min(b, x))


def peca(g, nome): return next(o for o in filhos(g) if o.name.split(".")[0] == nome)     # a parte de um móvel que tem esse nome


def claro(objs, k):
    """Claridade de frente, como a de uma lanterna fraca do lado da câmera, já na cor de cada peça: quem tem o abajur pelas costas não vira um borrão preto. Não é uma lâmpada: uma luz a mais mudaria o grão do quarto inteiro, e a cena passaria a valer a imagem toda."""
    feitos = {}
    for o in objs:
        if o.type not in ("MESH", "CURVES", "CURVE"): continue
        o.lightgroup = "amb"
        for sl in o.material_slots:
            a = sl.material
            if not a or not a.use_nodes or a.name.startswith("olho_ir"): continue
            if a.name not in feitos:
                b = feitos[a.name] = a.copy(); b.cycles.emission_sampling = "NONE"; nt = b.node_tree
                for p in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
                    if p.inputs["Emission Strength"].default_value > 0 and max(p.inputs["Emission Color"].default_value[:3]) > 0: continue
                    c = p.inputs["Base Color"]; lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5; f = nt.nodes.new("ShaderNodeMath"); f.operation = "MULTIPLY_ADD"; f.inputs[1].default_value = -0.85 * k; f.inputs[2].default_value = k; nt.links.new(lw.outputs["Facing"], f.inputs[0]); nt.links.new(f.outputs[0], p.inputs["Emission Strength"])
                    if c.is_linked: nt.links.new(c.links[0].from_socket, p.inputs["Emission Color"])
                    else: p.inputs["Emission Color"].default_value = c.default_value[:]
            sl.material = feitos[a.name]


def piso(N, x, y):
    """A altura do chão ali: assoalho, tapete (com o contorno do alçapão marcado) ou, na noite do tapete enrolado, a tampa do alçapão."""
    d = max(abs(x - 2.75), abs(y - 2.80)) - 0.41
    if "circulo" in N: return 0.037 if d < 0.01 else 0.0
    return 0.021 + 0.017 / (1 + math.exp(min(50.0, d * 60))) if abs(x - 2.9) < 1.32 and abs(y - 2.9) < 1.12 else 0.0


def curva(P_, fecha=False, por=24):
    """Catmull-Rom por esses pontos, já em passos iguais: devolve em(s) → ponto e o comprimento."""
    P_ = [np.array(p, float) for p in P_]; n = len(P_); g = (lambda i: P_[i % n]) if fecha else (lambda i: P_[prende(i, 0, n - 1)]); Q = []
    for k in range(n if fecha else n - 1):
        p0, p1, p2, p3 = g(k - 1), g(k), g(k + 1), g(k + 2)
        for t in np.arange(por) / por: Q.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    Q.append(P_[0] if fecha else P_[-1]); Q = np.array(Q); ac = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); T = float(ac[-1])
    return (lambda s: np.array([np.interp(s % T if fecha else s, ac, Q[:, i]) for i in range(Q.shape[1])])), T


# ── relevo de rosto por baixo de pano ───────────────────────────────
def _molde(x, y, z, rz, esc, inclina=0.0):
    """Uma cabeça de verdade (figura vo_rosto, olhos na origem) só para os raios: devolve a superfície e onde ficou a boca, e some."""
    f = figura("vo_rosto", x, y, z, rz, 0); f.scale = (esc,) * 3; f.rotation_euler[0] = rad(inclina); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V, F = [], []
    for o in filhos(f):
        if o.type != "MESH": continue
        e = o.evaluated_get(dg); me = e.to_mesh(); k = len(V); V += [o.matrix_world @ p.co for p in me.vertices]; F += [[k + i for i in p.vertices] for p in me.polygons]; e.to_mesh_clear()
    r = f.children[0]; boca = r.matrix_world @ Vector(r.get("boca", (0.0, -0.01, -0.105))); [bpy.data.objects.remove(o, do_unlink=True) for o in filhos(f) + [f]]; return BVHTree.FromPolygons(V, F), boca


def _borra(a, n):
    for _ in range(n): c = a.copy(); c[1:-1, 1:-1] = 0.5 * a[1:-1, 1:-1] + 0.125 * (a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, :-2] + a[1:-1, 2:]); a = c
    return a


def _estica(h, tira, fundo, voltas=70):
    """Pano esticado por cima do relevo h (−9 onde não há nada): fora dele desce aos poucos; nas covas dos olhos e da boca entra até `fundo`."""
    b = np.maximum(h, 0.0)
    for _ in range(voltas): b = np.maximum(h, tira * (np.roll(b, 1, 0) + np.roll(b, -1, 0) + np.roll(b, 1, 1) + np.roll(b, -1, 1)) / 4); b[0] = b[-1] = 0; b[:, 0] = b[:, -1] = 0
    return _borra(b - _borra(np.where(h > -5, np.minimum(fundo, b - h), 0.0), 2), 2)


def _luz_relevo(b, du, dv, l):
    """Claridade de um relevo visto de frente: l = de onde vem a luz (direita, cima, frente). Devolve a luz e o quanto cada ponto é cova."""
    gv, gu = np.gradient(b, dv, du); n = np.stack([-gu, -gv, np.ones_like(b)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); l = np.array(l, float); l /= np.linalg.norm(l); e = b.copy()
    for _ in range(90): e[1:-1, 1:-1] = (e[:-2, 1:-1] + e[2:, 1:-1] + e[1:-1, :-2] + e[1:-1, 2:]) / 4
    return np.clip(n @ l, 0, 1), np.clip((e - b) / 0.012, 0, 1)


def _pinta(o, val, so_luz=False):
    """A claridade já calculada vai na malha: a lâmpada do quarto pega esse relevo pelas costas."""
    at = o.data.color_attributes.new("luz", "FLOAT_COLOR", "POINT"); v = val.astype(np.float32).ravel(); at.data.foreach_set("color", np.stack([v, v, v, np.ones_like(v)], -1).ravel())
    mt, nt, Nn, Ln, b = base.novo_mat("relevo_luz"); a = Nn.new("ShaderNodeAttribute"); a.attribute_name = "luz"; b.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1) if so_luz else (0.032, 0.031, 0.030, 1); b.inputs["Roughness"].default_value = 0.95; b.inputs["Specular IOR Level"].default_value = 0.0 if so_luz else 0.1
    Ln.new(a.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.0; mt.cycles.emission_sampling = "NONE"; o.data.materials.clear(); o.data.materials.append(mt); o.lightgroup = "lamp"; return o


# ── criado-mudo ─────────────────────────────────────────────────────
def _biblia(N, m, q=0):
    """A Bíblia do criado-mudo aberta, as folhas passando sozinhas, uma atrás da outra."""
    cr = N["criado"]; m.esconder(peca(cr, "biblia")); m.mover(peca(cr, "xicara"), (0.225, 0.190, 0)); z = peca(cr, "biblia").location.z; g = vazio(1.85, 0.684, z, -6, "biblia_aberta"); m.novo(g); W, A = 0.160, 0.108
    alto = lambda t: 0.013 + 0.021 * math.sin(min(1.0, abs(t) * 2.3) * math.pi / 2) ** 0.8 - 0.006 * t * t; nx, ny = 46, 30

    def f(u, v):
        i, j = round(u * nx), round(v * ny); U, V = prende((i - 1) / (nx - 2), 0, 1), prende((j - 1) / (ny - 2), 0, 1); return ((2 * U - 1) * W, (2 * V - 1) * A, 0.007 if i in (0, nx) or j in (0, ny) else alto(2 * U - 1))
    caixa(0.338, 0.234, 0.007, 0, 0, 0, liso("capa_biblia", (0.020, 0.016, 0.014), 0.5), 0.003, pai=g); grade("miolo", nx, ny, f, foto_mat("biblia_aberta", r7("biblia"), None, "UV", "FLAT", 1.0, 0.9), g)
    tubo([(0.004, 0.100, 0.017), (0.006, 0.02, 0.018), (0.014, -0.06, 0.028), (0.022, -0.108, 0.030), (0.026, -0.121, 0.012)], 0.0032, liso("fita_biblia", (0.05, 0.012, 0.012), 0.6), g); fo = foto_mat("biblia_folha", r7("folha"), None, "UV", "FLAT", 1.0, 0.9)
    for fase in (0.0, 0.5):
        fi = math.pi * (((q + 0.5) / 12 + fase) % 1.0); x, zz = 0.0, alto(0); c = [(x, zz)]; n = 16
        for k in range(n): a = fi - math.sin(fi) * 0.95 * ((k + 0.5) / n) ** 1.2; x += math.cos(a) * 0.152 / n; zz += math.sin(a) * 0.152 / n; c.append((x, max(zz, alto(min(1, abs(x) / W)) + 0.003)))
        grade("folha", n, 6, lambda u, v, c=c: (c[round(u * n)][0], (2 * v - 1) * A * 0.985, c[round(u * n)][1]), fo, g)
    claro(filhos(g), 0.030)


def _dentadura(N, m, q=0.5):
    """No lugar da moringa, uma dentadura grande em cima da toalhinha, que abre e fecha devagar, virada para a câmera."""
    cr = N["criado"]; mo = peca(cr, "moringa"); m.esconder(mo); m.mover(peca(cr, "biblia"), (-0.022, 0, 0)); m.mover(peca(cr, "xicara"), (0, -0.012, 0)); g = vazio(1.910, 0.915, mo.location.z, 0, "copo_dentadura"); m.novo(g)
    d = vazio(0, 0, 0.088, C.olha(1.910, 0.915, OLHO.x, OLHO.y), "dentadura", g); d.rotation_euler[0] = rad(-34); d.scale = (1.42,) * 3; ge = liso("gengiva_d", (0.38, 0.20, 0.18), 0.3, brilho=0.7); de = liso("dente_d", (0.86, 0.84, 0.78), 0.22, brilho=0.7); ang = 5 + 27 * prende(q, 0, 1)
    for s in (1, -1):
        h = vazio(0, 0.078, 0, 0, "maxilar", d); h.rotation_euler[0] = rad(-s * ang / 2); arco = lambda t: (0.062 * math.sin(t), -0.052 - 0.064 * math.cos(t)); tubo([(*arco(rad(a)), s * 0.030) for a in range(-88, 89, 16)], 0.0155, ge, h)
        for a in range(-75, 76, 15): t = rad(a); x, y = arco(t); alt = 0.030 if abs(a) < 40 else 0.026; caixa(0.0150, 0.013, alt, x, y, 0.001 if s > 0 else -0.001 - alt, de, 0.004, rz=a, pai=h)
    claro(filhos(d), 0.090)


# ── porta ───────────────────────────────────────────────────────────
def _trincos(N, m, q=0):
    """Cinco trincos grandes, uma corrente e um cadeado na porta, do lado de dentro."""
    g = vazio(L, 0.875, 0, -90, "trincos"); m.novo(g); a = aluminio(); e = liso("ferrolho_claro", (0.62, 0.61, 0.58), 0.28, 0.2, brilho=0.7); pf = liso("parafuso_t", (0.05, 0.05, 0.05), 0.5)
    for z in (0.30, 0.60, 1.38, 1.69, 2.00):
        caixa(0.250, 0.008, 0.096, -0.155, -0.0066, z - 0.048, a, 0.002, pai=g); caixa(0.072, 0.008, 0.096, 0.050, -0.0392, z - 0.048, a, 0.002, pai=g); cil(0.0145, 0.365, -0.098, -0.060, z, e, "X", 16, pai=g)
        for x in (-0.235, -0.080): caixa(0.030, 0.066, 0.062, x, -0.0437, z - 0.031, a, 0.004, pai=g)
        caixa(0.036, 0.036, 0.062, 0.050, -0.0615, z - 0.031, a, 0.004, pai=g); cil(0.008, 0.050, -0.155, -0.088, z, a, "Y", 10, pai=g); bola(0.019, -0.155, -0.118, z, e, pai=g, seg=14)
        for x, y in ((-0.268, -0.0112), (-0.042, -0.0112), (0.026, -0.0438), (0.076, -0.0438)):
            for s in (-0.036, 0.036): cil(0.0055, 0.003, x, y, z + s, pf, "Y", 8, pai=g)
    z = 0.90; em, T = curva([(-0.185, z), (-0.13, z - 0.050), (-0.06, z - 0.075), (0.005, z - 0.050), (0.050, z)]); caixa(0.060, 0.008, 0.080, -0.185, -0.0066, z - 0.040, a, 0.002, pai=g); cil(0.007, 0.055, -0.185, -0.036, z, e, "Y", 10, pai=g); caixa(0.060, 0.008, 0.080, 0.050, -0.0392, z - 0.040, a, 0.002, pai=g); cil(0.007, 0.030, 0.050, -0.056, z, e, "Y", 10, pai=g)
    n = 8
    for k in range(n):
        s = T * (k + 0.5) / n; p = em(s); t = em(min(T, s + 0.01)) - em(max(0, s - 0.01)); t = Vector((t[0], 0, t[1])).normalized(); l = Vector((0, 1, 0)) if k % 2 else Vector((-t.z, 0, t.x)); c = Vector((p[0], -0.062, p[1]))
        tubo([tuple(c + t * (0.027 * math.cos(w)) + l * (0.016 * math.sin(w))) for w in [j * math.pi / 5 for j in range(10)]], 0.0058, e, g, "elo", True)
    y, zc = -0.066, z - 0.150; tubo([(-0.082, y, zc + 0.01), (-0.082, y, zc + 0.045), (-0.060, y, zc + 0.076), (-0.038, y, zc + 0.045), (-0.038, y, zc + 0.01)], 0.0065, e, g); caixa(0.078, 0.034, 0.066, -0.060, y, zc - 0.056, M("latao"), 0.006, pai=g); cil(0.007, 0.004, -0.060, y - 0.018, zc - 0.025, M("breu"), "Y", 10, pai=g)
    claro(filhos(g), 0.030)


# ── chão ────────────────────────────────────────────────────────────
def _sapato(x, y, rz, z=0.0):
    """Sapato de homem de duas cores, bico e calcanhar pretos. Frente para −Y."""
    g = vazio(x, y, z, rz, "sapato_dele"); pt = liso("verniz_preto", (0.013, 0.012, 0.011), 0.24, brilho=0.7); br = liso("couro_branco", (0.70, 0.67, 0.60), 0.42, brilho=0.4); K = 0.335; ip = lambda t, a, b: float(np.interp(t, a, b)); yy = lambda t: (0.5 - t) * K
    la = lambda t: ip(t, [0, .03, .10, .28, .46, .64, .78, .89, .96, 1], [.010, .026, .037, .036, .037, .050, .050, .038, .022, .003]); ba = lambda t: ip(t, [0, .27, .42, .6, 1], [.036, .033, .018, .012, .016]); al = lambda t: ip(t, [0, .04, .2, .40, .52, .70, .86, .95, 1], [.040, .060, .058, .064, .056, .042, .034, .024, .004])
    for a, b, mt in ((0, 0.27, pt), (0.27, 0.66, br), (0.66, 1, pt)): grade("couro", 20, 14, lambda u, v, a=a, b=b: (lambda t: (-math.cos(math.pi * u) * la(t), yy(t), ba(t) + max(0.0, math.sin(math.pi * u)) ** 0.55 * al(t)))(a + (b - a) * v), mt, g)
    grade("sola", 8, 34, lambda u, v: ((2 * u - 1) * (la(v) + 0.004), yy(v), ba(v) - 0.002), pt, g, 0.010); caixa(0.068, 0.088, 0.030, 0, yy(0.145), 0, pt, 0.006, pai=g); bo = []
    for k in range(28): w = 2 * math.pi * k / 28; t = 0.225 - 0.190 * math.sin(w); xx = 0.0285 * math.cos(w); bo.append((xx, yy(t), ba(t) + al(t) * max(0.05, 1 - (xx / la(t)) ** 2) ** 0.275 + 0.003))
    malha("boca_s", [(0, yy(0.225), ba(0.225) + al(0.225) + 0.004)] + bo, [(0, 1 + k, 1 + (k + 1) % 28) for k in range(28)], M("breu"), True, g); tubo(bo, 0.0048, br, g, ciclico=True)
    for k in range(4): t = 0.455 + 0.042 * k; h = ba(t) + al(t) + 0.003; tubo([(-0.019, yy(t), h - 0.004), (0, yy(t + 0.008), h), (0.019, yy(t), h - 0.004)], 0.003, pt, g)
    return g


def _sapatos(N, m, q=0):
    """O mesmo par de sapatos de homem, seis vezes, da porta até logo atrás dos chinelos dela: um passo por par, e o último já às costas de quem calçava."""
    P = [(2.035, 2.975, 193), (2.200, 2.950, 187)]
    for t in (0.20, 0.38, 0.56, 0.75, 0.94):
        x, y = 2.12 + 1.83 * t, 2.96 - 1.56 * t; P += [(x - 0.062, y - 0.073, 229 + 4), (x + 0.062, y + 0.073, 229 - 4)]
    S = [_sapato(x, y, rz, piso(N, x, y)) for x, y, rz in P]; m.novo(*S); claro([o for g in S for o in filhos(g)], 0.050)


def _fita(nome, P_, larg, mt, mede, n, chao, d0, k0, pai=None, esp=0.008):
    """Tira de pano por um caminho; os k0 primeiros pontos caem da cadeira, de frente para d0; o resto segue o chão. mede = quantos metros a imagem cobre."""
    em, T = curva(P_); s0 = 0.0; Pk = [np.array(p, float) for p in P_]
    for a, b in zip(Pk[:k0], Pk[1:k0]): s0 += float(np.linalg.norm(b - a))

    def f(u, v):
        s = v * T; p = em(s); d = em(min(T, s + 0.05)) - em(max(0, s - 0.05)); d = np.array([d[0], d[1]]); k = suave((s - s0) / 0.12); d = d / (np.linalg.norm(d) + 1e-9) * k + np.array(d0) * (1 - k); d /= np.linalg.norm(d); w = (u - 0.5) * larg; x, y = p[0] + d[1] * w, p[1] - d[0] * w
        return (x, y, max(p[2], max(chao(x + a, y + b) for a, b in ((0, 0), (0.03, 0), (-0.03, 0), (0, 0.03), (0, -0.03))) + 0.007) + 0.005 * k * (1 + math.sin(s * 19 + u * 3)))
    o = grade(nome, 12, n, f, mt, pai, esp); uv = o.data.uv_layers[0].data
    for l in uv: l.uv.y *= -T / mede
    return o


def _trico(N, m, q=0):
    """As agulhas tricotam sozinhas em cima da cadeira; o cachecol desce, atravessa o quarto e passa por baixo da porta."""
    pv = N["cadeira"]["piv"]; bpy.context.view_layer.update(); W = pv.matrix_world.copy(); g = vazio(nome="trico"); m.novo(g); ag = liso("agulha_t", (0.78, 0.76, 0.70), 0.3, brilho=0.6); a, b, s = [(0, 0, 0), (12, -3, 0.024), (4, 9, 0), (-6, 11, -0.020)][int(q) % 4]
    for lado, ang, y in ((1, 17 + a, -0.182), (-1, 17 + b, -0.204)):
        d = Vector((lado * math.cos(rad(ang)), 0, math.sin(rad(ang)))); c = Vector((-0.045 * lado + s, y, 0.915)); p, r = W @ (c - d * 0.235), W @ (c + d * 0.205); vara(p, r, 0.0085, ag, g); bola(0.019, *p, ag, pai=g, seg=14)
    local = [(0, -0.193, 0.925), (0, -0.196, 0.80), (0, -0.215, 0.66), (0, -0.265, 0.607), (0, -0.330, 0.600), (0, -0.378, 0.540), (0, -0.392, 0.36), (0, -0.405, 0.16), (0, -0.450, 0.055), (0, -0.540, 0.03)]; P_ = [tuple(W @ Vector(p)) for p in local] + [(x, y, 0.0) for x, y in ((2.52, 2.92), (2.40, 2.52), (2.62, 2.10), (3.10, 1.94), (3.55, 1.66), (4.05, 1.44), (4.40, 1.32), (4.590, 1.27))]
    d0 = W.to_3x3() @ Vector((0, -1, 0)); _fita("cachecol", P_, 0.30, foto_mat("trico_l", r7("trico"), None, "UV", "FLAT", 1.0, 0.95, rel=0.5), 0.46, 330, lambda x, y: piso(N, x, y), (d0.x, d0.y), len(local), g)
    nx, ny = 2.70, 3.40; z = piso(N, nx, ny) + 0.090; la = pano("novelo_l", (0.66, 0.64, 0.59), 0.5, 60, 0.1); bola(0.086, nx, ny, z, la, pai=g); rnd = random.Random(4)
    for k in range(16):
        e = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized(); u = e.orthogonal().normalized(); v = e.cross(u); h = rnd.uniform(-0.035, 0.035); r = math.sqrt(0.088 ** 2 - h * h); tubo([tuple(Vector((nx, ny, z)) + e * h + (u * math.cos(w) + v * math.sin(w)) * r) for w in [j * math.pi / 8 for j in range(16)]], 0.0040, la, g, "fio", True, 3)
    t = W @ Vector((0.10, -0.21, 0.90)); tubo([(nx - 0.05, ny + 0.03, z + 0.07), (nx - 0.10, ny + 0.03, z + 0.20), (t.x + 0.05, t.y - 0.02, 0.72), tuple(t)], 0.0045, la, g); claro(filhos(g), 0.025)


def _maquina(N, m, q=0):
    """Uma máquina de fotografia antiga, de fole e flash de prato, armada num tripé e apontada para a cadeira."""
    cx, cy = 3.68, 2.72; b = N["cadeira"]["base"].location; rz = C.olha(cx, cy, b.x, b.y); K = 1.18; g = vazio(cx, cy, piso(N, cx, cy), rz, "maquina_foto"); g.scale = (K,) * 3; m.novo(g); mt = madeira("tripe_m", (0.62, 0.47, 0.30), (0.42, 0.30, 0.18), 2, 0.5); pr = liso("couro_maq", (0.020, 0.019, 0.018), 0.55); cr = liso("cromo_maq", (0.62, 0.62, 0.61), 0.22, 0.35, brilho=0.8)
    for w in (100, 220, 340):
        a = rad(w - rz); c, s = math.cos(a), math.sin(a); p = lambda t: (c * (0.035 + 0.315 * t), s * (0.035 + 0.315 * t), 1.09 * (1 - t) + 0.012 * t)
        for d in (-0.018, 0.018): vara((p(0)[0] - s * d, p(0)[1] + c * d, p(0)[2]), (p(0.56)[0] - s * d, p(0.56)[1] + c * d, p(0.56)[2]), 0.0135, mt, g)
        vara(p(0.46), p(1), 0.0150, mt, g); cil(0.021, 0.035, *p(0.55), cr, lados=14, pai=g); bola(0.016, *p(1), pr, pai=g, seg=12)
    cil(0.055, 0.045, 0, 0, 1.10, cr, pai=g); cil(0.018, 0.09, 0, 0, 1.15, pr, pai=g); vara((0, 0.03, 1.13), (0.02, 0.30, 1.02), 0.009, pr, g); caixa(0.25, 0.11, 0.215, 0, 0.05, 1.185, pr, 0.012, pai=g); caixa(0.258, 0.014, 0.224, 0, -0.002, 1.1805, cr, 0.003, pai=g); caixa(0.150, 0.235, 0.014, 0, -0.118, 1.183, pr, 0.003, pai=g)
    for x in (-0.055, 0.055): caixa(0.010, 0.225, 0.008, x, -0.118, 1.197, cr, 0.001, pai=g)
    for k in range(13): t = k / 12; w = 0.170 - 0.055 * t - (0.016 if k % 2 else 0); caixa(w, 0.0125, w, 0, -0.012 - 0.150 * t, 1.293 - w / 2, pr, 0.002, pai=g)
    caixa(0.150, 0.014, 0.165, 0, -0.178, 1.205, cr, 0.004, pai=g); cil(0.050, 0.050, 0, -0.208, 1.293, pr, "Y", 28, pai=g); cil(0.055, 0.012, 0, -0.232, 1.293, cr, "Y", 28, pai=g); bola(0.041, 0, -0.232, 1.293, liso("lente_maq", (0.02, 0.022, 0.03), 0.04, brilho=1.0), sy=0.40, pai=g)
    caixa(0.060, 0.070, 0.045, -0.055, 0.045, 1.400, cr, 0.006, pai=g); cil(0.016, 0.300, 0.160, 0.02, 1.330, cr, pai=g); torno([(0.020, 0), (0.055, 0.007), (0.090, 0.026), (0.112, 0.056), (0.110, 0.058), (0.086, 0.030), (0.020, 0.010)], 0.160, 0.0, 1.490, liso("prato_flash", (0.80, 0.80, 0.78), 0.16, 0.4, brilho=0.9), 32, g, rx=90); bola(0.026, 0.160, -0.035, 1.490, liso("bulbo_flash", (0.90, 0.90, 0.86), 0.12, brilho=0.9), pai=g, seg=16)
    claro(filhos(g), 0.060)


def _terco(N, m, q=0):
    """Um terço do tamanho do quarto, estendido no chão em volta do tapete, com a cruz para a porta."""
    g = vazio(nome="terco_gigante"); m.novo(g); mt = liso("conta_terco", (0.62, 0.55, 0.43), 0.28, brilho=0.7); fio = liso("cordao_terco", (0.34, 0.30, 0.23), 0.6)
    em, T = curva([(2.95, 1.62), (3.55, 1.58), (4.02, 1.72), (4.06, 2.10), (4.24, 2.60), (4.34, 3.20), (4.32, 3.90), (4.08, 4.32), (3.40, 4.40), (2.70, 4.45), (2.00, 4.44), (1.62, 4.12), (1.50, 3.60), (1.50, 3.12), (1.62, 2.74), (1.86, 2.42), (1.88, 2.00), (2.10, 1.70), (2.50, 1.62)], True); e = T / 60; vao = 1.5 * e; base_ = N["cadeira"]["base"]; c, s_ = math.cos(base_.rotation_euler.z), math.sin(base_.rotation_euler.z)

    def livre(x, y, r):                                                              # nenhuma conta dentro do balanço da cadeira
        dx, dy = x - base_.location.x, y - base_.location.y; a, b = dx * c + dy * s_, -dx * s_ + dy * c; return abs(abs(a) - 0.30) > r + 0.030 or abs(b) > 0.56 + r
    contas = [(vao + d * (9 * e + 2 * vao) + i * e, 0.052) for d in range(5) for i in range(10)] + [(vao + d * (9 * e + 2 * vao) + 9 * e + vao, 0.068) for d in range(4)]
    for s, r in contas:
        x, y = em(s)
        if livre(x, y, r): bola(r, x, y, piso(N, x, y) + r, mt, pai=g, nome="conta", seg=18)
    tubo([(*p, piso(N, *p) + 0.010) for p in [em(T * k / 190) for k in range(190)]], 0.0075, fio, g, "cordao", True, 2); d = Vector((0.256, -0.966, 0)); o = Vector((2.95, 1.62, 0)); torno([(0.0, 0), (0.092, 0), (0.092, 0.014), (0.080, 0.018), (0.0, 0.020)], o.x, o.y, 0, M("latao"), 30, g); bola(0.045, o.x, o.y, 0.018, M("latao"), sx=0.7, sz=0.35, pai=g)
    for t, r in ((0.185, 0.068), (0.335, 0.052), (0.445, 0.052), (0.555, 0.052), (0.705, 0.068)): p = o + d * t; bola(r, p.x, p.y, r, mt, pai=g, nome="conta", seg=18)
    a, b = o + d * 0.05, o + d * 0.83; tubo([(a.x, a.y, 0.012), (b.x, b.y, 0.012)], 0.0075, fio, g, "cordao"); p = o + d * 1.12; cz = crucifixo(p.x, p.y, 0.003, 0, 0.62)["g"]; cz.rotation_euler = (rad(-90), 0, rad(14.8)); m.novo(cz); claro(filhos(g) + filhos(cz), 0.025)


def _raizes(N, m, q=0):
    """A cadeira criou raízes: saem dos pés de balanço, sobem pelas pernas e entram pelo assoalho."""
    b = N["cadeira"]["base"]; g = vazio(nome="raizes"); m.novo(g); mt = madeira("raiz_clara", (0.200, 0.145, 0.092), (0.080, 0.055, 0.035), 0, 0.85); rnd = random.Random(12); cx, cy, rz = b.location.x, b.location.y, b.rotation_euler.z; c, s = math.cos(rz), math.sin(rz); mu = lambda a, d: (cx + a * c - d * s, cy + a * s + d * c); foge = [] if "circulo" in N else [(o.location.x, o.location.y) for o in N["chinelos"]]

    def raiz(x, y, z, ang, comp, r, galhos=2):
        n = max(6, int(comp / 0.085)); pts = []; passo = comp / n; lado = rnd.choice((-1, 1))
        for k in range(n + 1):
            t = k / n; pts.append((x, y, max(piso(N, x, y) + r * (0.35 + 0.35 * abs(math.sin(k * 1.9))) * (1 - 0.6 * t), z * (1 - 4 * t)) if k < n else -0.05)); ang += lado * 0.10 + rnd.uniform(-0.42, 0.42); x2, y2 = x + math.cos(ang) * passo, y + math.sin(ang) * passo
            if y2 > 4.60: ang = -ang; y2 = 4.60 - (y2 - 4.60)
            for px, py in foge:
                d = math.hypot(x2 - px, y2 - py)
                if d < 0.21: x2, y2 = px + (x2 - px) / d * 0.21, py + (y2 - py) / d * 0.21
            x, y = x2, y2
        o = tubo(pts, r, mt, g, "raiz", res=4)
        for k, p in enumerate(o.data.splines[0].points): p.radius = max(0.14, 1 - (k / n) ** 0.85 * 0.88) * rnd.uniform(0.88, 1.15)
        for k in range(galhos): i = rnd.randint(2, max(2, n - 3)); p = pts[i]; raiz(p[0], p[1], 0, ang + rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.1), comp * (1 - i / n) * rnd.uniform(0.7, 1.0), r * (1 - i / n * 0.7) * 0.75, 0)
    for lado in (-1, 1):
        for d, comp in ((-0.50, 1.05), (-0.34, 0.80), (-0.10, 0.95), (0.16, 0.75), (0.34, 0.95), (0.50, 0.70)): x, y = mu(lado * 0.30, d); raiz(x, y, 0.06, rz + math.atan2(d * 1.5, lado * 0.55) + rnd.uniform(-0.2, 0.2), comp * rnd.uniform(0.9, 1.15), rnd.uniform(0.026, 0.036))
    for a, d, h in ((-0.30, -0.275, 0.86), (0.30, -0.275, 0.62), (-0.30, 0.10, 0.50), (0.30, 0.12, 0.88)):         # as que sobem enroladas
        v0 = rnd.uniform(0, 6); L_ = []
        for k in range(26): t = k / 25; w = v0 + t * 9.5; r = 0.046 + 0.22 * max(0, 0.14 - t) / 0.14; L_.append((*mu(a + r * math.cos(w), d + 0.10 * t * (d > 0) + r * math.sin(w)), max(0.02, h * t)))
        o = tubo(L_, 0.021, mt, g, "raiz", res=4)
        for k, p in enumerate(o.data.splines[0].points): p.radius = 1 - 0.72 * k / 26
    claro(filhos(g), 0.030)


def _duas_cadeiras(N, m, q=5):
    """Uma segunda cadeira de balanço de frente para a dela: as duas balançam juntas, como numa conversa."""
    k = C.cadeira_balanco(2.52, 1.84, 188, False); m.novo(k["base"]); k["base"].location.z = 0.0 if "circulo" in N else 0.016; C._balanca(N, m, q); k["piv"].location.z = 0.024 * abs(q) / 9; k["piv"].rotation_euler[0] = rad(q)


def _tapete_sobe(N, m, q=1.0):
    """Alguém empurra a tampa do alçapão por baixo do tapete: o pano sobe, para, cede um pouco e sobe mais."""
    a = rad(float(np.interp(q, [k / 7 for k in range(8)], [5, 11, 17, 14, 21, 27, 24, 34]))); t = N["tapete"]; m.esconder(next(o for o in t.children if o.name.startswith("pano_tapete"))); rnd = random.Random(3); A, B = rnd.uniform(0, 6), rnd.uniform(0, 6); yf, tg = 3.2 - 0.8 * math.cos(a), math.tan(a)

    def f(u, v):
        px, py = (u - 0.5) * 2.6, (v - 0.5) * 2.2; x, y = 2.9 + px, 2.9 + py; cx, cy = prende(x, 2.35, 3.15), prende(y, yf, 3.2); he = (3.2 - cy) * tg; d = math.hypot(x - cx, y - cy); s = he * max(0.0, 1 - d / (0.10 + 0.62 * he)) ** 1.6
        if d > 0.01: s += 0.012 * math.sin(math.atan2(y - cy, x - cx) * 11) * min(1.0, s / 0.06)
        return (px, py, 0.004 * (math.sin(px * 5 + A) * math.sin(py * 4 + B) + 1) + 0.016 / (1 + math.exp(min(60.0, (max(abs(px + 0.15), abs(py + 0.1)) - 0.41) * 90))) + s)
    o = grade("pano_que_sobe", 150, 126, f, N["tapete_mat"], None, 0.012); o.location = t.location; o.rotation_euler = t.rotation_euler; m.novo(o)


# ── parede da esquerda e parede da porta ────────────────────────────
def _santinhos(N, m, q=0):
    """Os três santinhos sumiram: ficou a marca limpa de cada moldura no papel encardido, e o prego."""
    m.esconder(*N["santinhos"]); g = vazio(nome="marcas_santos"); m.novo(g); lp = foto_mat("papel_limpo", "parede.png", (0.62, 0.55), "Object", "BOX", 1.65, mundo=True); po = liso("poeira_marca", (0.085, 0.076, 0.062), 0.95); n = 56
    for s in N["santinhos"]:
        y, z = s.location.y, s.location.z
        for nome, x, a, b, mt in (("mancha_po", 0.0012, 0.176, 0.225, po), ("mancha_limpa", 0.0024, 0.162, 0.210, lp)): o = malha(nome, [(x, y, z)] + [(x, y + a * math.cos(2 * math.pi * k / n), z + b * math.sin(2 * math.pi * k / n)) for k in range(n)], [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], mt, False, g); o.visible_shadow = False
        cil(0.006, 0.035, 0.017, y, z + 0.200, M("ferro"), "X", 10, pai=g); bola(0.010, 0.036, y, z + 0.200, M("ferro"), sx=0.5, pai=g, seg=10)


def _papel_olhos(N, m, q=0):
    """As flores do papel de parede são olhos, e todos olham para o mesmo lado."""
    k = int(round((prende(q, -1, 1) + 1) * 2)); nivel = {1.925: (0.55, 1.10, 1.65, 2.20, 2.75), 2.20: (0.825, 1.375, 2.475), 2.475: (0.55, 1.10, 1.65, 2.20, 2.75), 2.75: (0.825, 2.475), 3.025: (0.55, 1.10, 1.65, 2.20, 2.75), 3.30: (0.825, 1.375, 1.925, 2.475)}
    for y, zz in nivel.items():
        for z in zz: marca(m, r7(f"olho_{k}"), L - 0.005, y, z, 0.315, 0.206, 90, -90, 0.8)


def _papel_na_roupa():
    """O papel da parede da porta visto através da roupa: cada ponto do pano mostra o pedaço de parede que ele tapa para a câmera."""
    mt = base._mats["papel_damasco"].copy(); mt.name = "papel_na_roupa"; nt = mt.node_tree; Nn, Ln = nt.nodes, nt.links; velhos = list(Nn); geo = Nn.new("ShaderNodeNewGeometry")

    def vm(op, a, b=None, esc=None):
        n = Nn.new("ShaderNodeVectorMath"); n.operation = op
        for i, v in ((0, a), (1, b)):
            if v is None: continue
            if isinstance(v, tuple): n.inputs[i].default_value = v
            else: Ln.new(v, n.inputs[i])
        if esc is not None: Ln.new(esc, n.inputs["Scale"])
        return n.outputs["Vector"]

    def mt_(op, a, b):
        n = Nn.new("ShaderNodeMath"); n.operation = op
        for i, v in ((0, a), (1, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: Ln.new(v, n.inputs[i])
        return n.outputs[0]

    def sep(v): n = Nn.new("ShaderNodeSeparateXYZ"); Ln.new(v, n.inputs[0]); return n.outputs
    c = tuple(OLHO); d = vm("SUBTRACT", geo.outputs["Position"], c); p = vm("ADD", vm("SCALE", d, esc=mt_("DIVIDE", L - OLHO.x, sep(d)[0])), c)
    for n in velhos:
        if n.type == "NEW_GEOMETRY":
            for l in list(n.outputs["Position"].links): Ln.new(p, l.to_socket)
    s = sep(p); u = Nn.new("ShaderNodeCombineXYZ"); Ln.new(mt_("SUBTRACT", 1.0, mt_("DIVIDE", s[1], 0.55)), u.inputs[0]); Ln.new(mt_("DIVIDE", s[2], 0.55), u.inputs[1])
    for n in velhos:
        if n.type == "TEX_IMAGE" and n.projection == "BOX": n.projection = "FLAT"; Ln.new(u.outputs[0], n.inputs["Vector"])
        if n.type == "BUMP": Ln.new(vm("NORMALIZE", vm("ADD", vm("MULTIPLY", geo.outputs["Normal"], (0.45, 0.45, 0.45)), (-0.55, 0.0, 0.0))), n.inputs["Normal"])
    return mt


def _costas_papel(N, m, q=0):
    """De costas para a parede, uma mulher vestida com o mesmo papel: só o rosto e as mãos aparecem."""
    m.esconder(N["cad_roupa"]); f = figura("vo_papel", L - 0.165, 0.50, 0, -90, 0); m.novo(f); veste_cor(f, "papel_", _papel_na_roupa()); claro([o for o in filhos(f) if not o.name.startswith("papel_")], 0.070)


# ── retrato e abajur ────────────────────────────────────────────────
def _pano_respira(N, m, q=0.5):
    """Debaixo do pano preto do retrato há um rosto maior que o de gente, e o pano entra e sai da boca aberta."""
    m.esconder(N["luto"]); yc, x0, esc = 3.75, 4.512, 1.70; zo = 2.290; bv, bo = _molde(4.440, yc, zo, -90, esc); y0, y1, z0, z1, nx, nz = 3.385, 4.115, 1.64, 2.605, 104, 138; h = np.full((nz + 1, nx + 1), -9.0); Y = y1 - (y1 - y0) * np.arange(nx + 1) / nx; Z = z0 + (z1 - z0) * np.arange(nz + 1) / nz
    for j, z in enumerate(Z):
        for i, y in enumerate(Y):
            k = bv.ray_cast(Vector((x0 - 0.6, y, z)), Vector((1, 0, 0)), 1.2)[0]; dentro = ((y - yc) / (0.066 * esc)) ** 2 + ((z - zo + 0.045 * esc) / (0.118 * esc)) ** 2 < 1
            if k is not None and (x0 - k.x > 0 or dentro): h[j, i] = max(-0.05, x0 - k.x)
    b = _estica(h, 0.986, 0.055); q = prende(q, 0, 1); zq = bo.z - 0.070 * esc
    for j in range(nz - 1, 0, -1):
        if Z[j] < zq: b[j] = np.maximum(b[j], b[j + 1] * 0.984)                    # do queixo para baixo o pano cai a prumo
    U = (np.arange(nx + 1) / nx - 0.5)[None]; V = ((Z - z0) / (z1 - z0))[:, None]; YY, ZZ = Y[None], Z[:, None]; lado = np.clip((0.5 - np.abs(U)) / 0.07, 0, 1); b = _borra(b, 2) * lado + (0.012 + 0.011 * np.sin(U * 33 + 0.8 * np.sin(V * 5))) * (1 - V) ** 0.8 * (1 - 0.55 * np.clip(b / 0.10, 0, 1))
    b = b + np.exp(-((YY - yc) / (0.034 * esc)) ** 2 - ((ZZ - bo.z) / (0.037 * esc)) ** 2) * (0.030 * (1 - q) - 0.042 * q); b = np.maximum(_borra(b, 2), 0.001); e, cv = _luz_relevo(b, (y1 - y0) / nx, (z1 - z0) / nz, (-0.50, 0.55, 0.67))
    o = grade("luto_rosto", nx, nz, lambda u, v: (x0 - float(b[round(v * nz), round(u * nx)]), y1 - (y1 - y0) * u, z0 + (z1 - z0) * v + 0.02 * math.sin(u * 9) * (1 - v)), M("breu"), None, 0.004); m.novo(o); _pinta(o, (0.004 + 0.17 * e ** 1.7 * (1 - 0.90 * cv)) * (0.28 + 0.72 * np.clip(b / 0.07, 0, 1)))


def _abajur_rosto(N, m, q=0):
    """Alguém está dentro da cúpula do abajur: o pano aceso marca o rosto, de boca aberta."""
    c = N["cupula"]; m._g(lambda: setattr(c, "visible_camera", True)); c.visible_camera = False; cx, cy = 1.36, P - 0.44; d = Vector((OLHO.x - cx, OLHO.y - cy, 0)).normalized(); fc = math.atan2(d.y, d.x); esc, zo = 1.26, 1.716; rb = lambda t: 0.236 - 0.106 * t; R = rb((zo - 1.5) / 0.31) + 0.016
    bv, bo = _molde(cx + d.x * R, cy + d.y * R, zo, math.degrees(math.atan2(d.x, -d.y)), esc, -17); nt_, nth = 62, 230; h = np.full((nt_ + 1, nth + 1), -9.0)
    for j in range(nt_ + 1):
        z = 1.5 + 0.31 * j / nt_
        for i in range(nth + 1):
            a = (i / nth - 0.5) * 2 * math.pi
            if abs(a) > 1.3: continue
            w = Vector((math.cos(fc + a), math.sin(fc + a), 0)); o_ = Vector((cx, cy, z)) + w * 0.7; k = bv.ray_cast(o_, -w, 0.7)[0]; dentro = (a / 0.40) ** 2 + ((z - zo + 0.045 * esc) / (0.118 * esc)) ** 2 < 1
            if k is not None: v = 0.7 - (k - o_).length - rb(j / nt_); h[j, i] = max(-0.045, v) if v > 0 or dentro else -9.0
    b = _estica(h, 0.972, 0.050); b = _borra(b * np.clip(np.minimum(np.arange(nt_ + 1), nt_ - np.arange(nt_ + 1)) / 5, 0, 1)[:, None], 1); e, cv = _luz_relevo(b, 0.19 * 2 * math.pi / nth, 0.31 / nt_, (-0.42, 0.50, 0.76)); t = (np.arange(nt_ + 1) / nt_)[:, None]
    o = grade("cupula_rosto", nth, nt_, lambda u, v: (lambda a, r: (cx + math.cos(a) * r, cy + math.sin(a) * r, 1.5 + 0.31 * v))(fc + (u - 0.5) * 2 * math.pi, rb(v) + float(b[round(v * nt_), round(u * nth)])), M("breu"), None); m.novo(o); _pinta(o, 1.30 * e ** 2.0 * (1 - 0.95 * cv) * (0.80 + 0.45 * np.exp(-((t - 0.35) / 0.40) ** 2)), True)
    for k in ("visible_shadow", "visible_diffuse", "visible_glossy", "visible_transmission"): setattr(o, k, False)


# ── cama ────────────────────────────────────────────────────────────
topo_cama = lambda x, y: 0.62 + 0.012 * math.sin((x - 0.86) * 9 + 1) * math.sin((y - 1.33) * 7) + 0.008 * math.sin((x - 0.86) * 23 + (y - 1.33) * 17)


def _cama_funda(N, m, q=0):
    """A colcha dobrada no pé da cama, o lençol esticado e, no colchão, a cova de alguém deitado encolhido."""
    m.esconder(N["colcha"], N["cobertor"], N["colchao"]); g = C.colcha_cama(pano("lencol_cova", (0.68, 0.665, 0.62), 0.25, 110, 0.12), False, "lencol_fundo"); m.novo(g); o = g.children[0]; Q = pontos(o).astype(float).copy()
    for esc, dy, dz in ((0.52, 1.190, 0.0), (0.46, 1.312, 0.036)): c = C.cobertor(N); c.scale = (1 - 0.3 * dz, esc, 1); c.location = (0.86 * 0.3 * dz, dy, dz); c.data.materials[0] = N["colcha"].children[0].data.materials[0]; m.novo(c); [setattr(l, "uv", (l.uv.x * 0.70, l.uv.y * 0.20)) for l in c.data.uv_layers[0].data]      # a colcha dobrada no pé
    S = [((0.40, 1.95), (0.40, 1.95), 0.105, 0.095), ((0.50, 1.89), (0.62, 1.82), 0.060, 0.080), ((0.68, 1.78), (0.91, 1.67), 0.165, 0.135), ((0.91, 1.67), (1.13, 1.54), 0.150, 0.145), ((1.15, 1.50), (1.04, 1.12), 0.084, 0.120), ((1.04, 1.12), (1.43, 1.06), 0.056, 0.100), ((1.43, 1.06), (1.53, 1.12), 0.042, 0.085), ((0.66, 1.68), (0.63, 1.39), 0.046, 0.090), ((0.63, 1.39), (0.83, 1.31), 0.040, 0.080)]
    topo_ = (Q[:, 2] > 0.55) & (Q[:, 0] > 0.125) & (Q[:, 0] < 1.595) & (Q[:, 1] < 2.35); f = np.zeros(len(Q)); perto = np.full(len(Q), 9.0)
    for a, b, r, d in S:
        a, b = np.array(a), np.array(b); ab = b - a; t = np.clip(((Q[:, :2] - a) @ ab) / max(1e-6, ab @ ab), 0, 1); k = np.linalg.norm(Q[:, :2] - a - t[:, None] * ab, axis=1) - r; w = np.clip(0.5 - k / 0.042, 0, 1); f = np.maximum(f, d * w * w * (3 - 2 * w)); perto = np.minimum(perto, k)
    borda = np.exp(-((perto - 0.040) / 0.028) ** 2) * (perto > 0); Q[:, 2] = np.where(topo_, Q[:, 2] - f + borda * (0.013 + 0.007 * np.sin(Q[:, 0] * 70 + Q[:, 1] * 55)), Q[:, 2]); poe_pontos(o, Q)
    v = np.where(topo_, 1 - 0.66 * np.clip(f / 0.085, 0, 1), 1.0).astype(np.float32); at = o.data.color_attributes.new("cova", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.stack([v, v, v, np.ones_like(v)], -1).ravel()); mt = o.data.materials[0].copy(); mt.name = "lencol_marcado"; nt = mt.node_tree; b = nt.nodes["Principled BSDF"]; a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "cova"
    nt.links.new(base.mistura(nt, b.inputs["Base Color"].links[0].from_socket, a.outputs["Color"], 1.0), b.inputs["Base Color"]); o.data.materials[0] = mt


def _buraco_gente(N, m, q=0):
    """Um buraco com o contorno de uma pessoa, recortado na colcha e no colchão, sem fundo."""
    m.esconder(N["cobertor"], N["colchao"]); o = N["colcha"].children[0]; mt = o.data.materials[0].copy(); mt.name = "colcha_recortada"; nt = mt.node_tree; t = nt.nodes.new("ShaderNodeTexImage"); t.image = base.imagem(r7("silhueta")); t.extension = "CLIP"
    nt.links.new(base.coord(nt, "Mundo", (1 / 1.49, 1 / 2.06, 1), (0, 0, 0), (-0.115 / 1.49, -0.30 / 2.06, 0)), t.inputs["Vector"]); s = nt.nodes.new("ShaderNodeMath"); s.operation = "SUBTRACT"; s.inputs[0].default_value = 1.0; nt.links.new(t.outputs["Color"], s.inputs[1]); nt.links.new(s.outputs[0], nt.nodes["Principled BSDF"].inputs["Alpha"]); m.material(o, mt)
    K = json.load(open(r7("silhueta")[:-4] + ".json")); n = len(K); g = vazio(nome="buraco_cama"); m.novo(g)

    def parede(nome, niveis, mat): malha(nome, [(x, y, max(0.178, topo_cama(x, y) + h)) for h in niveis for x, y in K], [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(niveis) - 1) for k in range(n)], mat, True, g)
    parede("papel_corte", (0.004, -0.030, -0.075), pano("corte_colchao", (0.15, 0.135, 0.105), 0.6, 60, 0.5)); parede("papel_corte_fundo", (-0.075, -0.120), liso("corte_escuro", (0.022, 0.020, 0.017), 0.95)); parede("papel_breu", (-0.120, -0.60), M("breu")); malha("papel_fundo", [(x, y, 0.179) for x, y in K], [tuple(range(n))], M("breu"), False, g)
    tubo([(x, y, topo_cama(x, y) + 0.005) for x, y in K[::2]], 0.0085, pano("barra_corte", (0.62, 0.60, 0.54), 0.4, 90, 0.2), g, "papel_barra", True, 3); rnd = random.Random(6); pa = liso("palha_corte", (0.34, 0.28, 0.17), 0.9); cx, cy = [sum(p[i] for p in K) / n for i in (0, 1)]
    for _ in range(90): i = rnd.randrange(n); a, b = K[i], K[(i + 3) % n]; t = Vector((b[0] - a[0], b[1] - a[1])).normalized(); d = Vector((-t.y, t.x)) * DENTRO; d = (d + t * rnd.uniform(-0.8, 0.8)) * rnd.uniform(0.02, 0.055); z = topo_cama(*a) - rnd.uniform(0.02, 0.07); tubo([(a[0], a[1], z), (a[0] + d.x, a[1] + d.y, z + rnd.uniform(-0.02, 0.012))], 0.0022, pa, g, "papel_palha", res=1)


DENTRO = 1                                                                              # o contorno do buraco anda no sentido contrário ao do relógio: a esquerda dele é o lado de dentro


def _tule():
    """Tule de mosquiteiro: quase transparente de frente, mais fechado de lado e nas pregas."""
    if "tule" in base._mats: return base._mats["tule"]
    mt = bpy.data.materials.new("tule"); mt.use_nodes = True; nt = mt.node_tree; Nn, Ln = nt.nodes, nt.links; Nn.clear(); o = Nn.new("ShaderNodeOutputMaterial"); d, t, tr = Nn.new("ShaderNodeBsdfDiffuse"), Nn.new("ShaderNodeBsdfTranslucent"), Nn.new("ShaderNodeBsdfTransparent"); a, b = Nn.new("ShaderNodeMixShader"), Nn.new("ShaderNodeMixShader")
    for n in (d, t): n.inputs["Color"].default_value = (0.86, 0.85, 0.80, 1)
    lw = Nn.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.42; k = Nn.new("ShaderNodeMath"); k.operation = "MULTIPLY_ADD"; k.inputs[1].default_value = 0.52; k.inputs[2].default_value = 0.13; Ln.new(lw.outputs["Facing"], k.inputs[0]); a.inputs[0].default_value = 0.5; Ln.new(d.outputs[0], a.inputs[1]); Ln.new(t.outputs[0], a.inputs[2]); Ln.new(k.outputs[0], b.inputs[0]); Ln.new(tr.outputs[0], b.inputs[1]); Ln.new(a.outputs[0], b.inputs[2]); Ln.new(b.outputs[0], o.inputs["Surface"]); base._mats["tule"] = mt; return mt


def _mosquiteiro(N, m, q=1.0):
    """Um mosquiteiro armado em cima da cama; dentro dele alguém deitado se senta devagar, de olhos fechados."""
    m.esconder(N["cobertor"]); s = suave(q); g = vazio(nome="mosquiteiro"); m.novo(g); tu = _tule(); X, Y, A, B = 0.905, 1.35, 0.865, 1.15; ax, ay, az = 0.86, 1.50, 1.96

    def f(u, v):
        a = 2 * math.pi * u; c, e = math.cos(a), math.sin(a); k = 1 / (abs(c) ** 5 + abs(e) ** 5) ** 0.2; t = min(1.0, v / 0.80); w = max(0.0, (v - 0.80) / 0.20); r = t ** 1.15; pr = 0.030 * math.sin(26 * a) + 0.016 * math.sin(43 * a + 1); x = (ax + 0.155 * c) * (1 - r) + (X + A * c * k) * r + pr * c * (0.25 + 0.75 * t); y = (ay + 0.155 * e) * (1 - r) + (Y + B * e * k) * r + pr * e * (0.25 + 0.75 * t)
        return (prende(x, 0.022, 1.80), prende(y, 0.05, 2.515), az - (az - 0.66) * t - 0.50 * w)
    grade("tule_m", 208, 40, f, tu, g); grade("tule_no", 60, 6, lambda u, v: (lambda a, r: (ax + math.cos(a) * r, ay + math.sin(a) * r, az + 0.17 * v))(2 * math.pi * u, 0.155 * (1 - v) ** 1.4 + 0.016 + 0.006 * math.sin(2 * math.pi * u * 14)), tu, g)
    br = liso("aro_mosq", (0.55, 0.52, 0.46), 0.5); tubo([(ax + 0.157 * math.cos(k * math.pi / 12), ay + 0.157 * math.sin(k * math.pi / 12), az) for k in range(24)], 0.0075, br, g, ciclico=True); tubo([(ax, ay, az + 0.15), (ax, ay, az + 0.6), (ax, ay, H)], 0.0055, br, g)
    fg = figura("afogada", 0.86, 1.42, 0.748, -24 * s, 0); fg.rotation_euler[0] = rad(-86 * (1 - s)); m.novo(fg); cb = N["cobertor"].data.materials[0]

    def colo(u, v): x, y = 0.40 + 0.92 * u, 1.42 - 1.10 * v; dx = abs(x - 0.86); return (x, y, 0.655 + 0.165 * math.exp(-(dx / 0.25) ** 4) * (1 - 0.30 * v) * (0.80 + 0.20 * suave(v * 6)) + 0.012 * math.exp(-((x - 0.86) / 0.035) ** 2) * -2 * min(1, v * 4) + 0.006 * math.sin(x * 21 + y * 13))
    grade("cobertor_colo", 60, 60, colo, cb, g, 0.02); claro(filhos(fg), 0.090)


def _bone_mesa(x, y, z, rz, g):
    """O boné escuro da firma, com o escudo claro. Aba para −Y."""
    b = vazio(x, y, z, rz, "bone_firma", g); p = pano("bone_f", (0.034, 0.036, 0.042), 0.3, 120, 0.15); torno([(0.092, 0), (0.097, 0.022), (0.092, 0.055), (0.070, 0.088), (0.035, 0.103), (0.0, 0.106)], 0, 0, 0, p, 28, b); bola(0.008, 0, 0, 0.107, p, pai=b, seg=10)
    grade("aba", 18, 6, lambda u, v: (lambda a, r: (math.sin(a) * r * 0.98, -math.cos(a) * r, 0.006 + 0.012 * math.cos(a) - 0.030 * v * math.cos(a) ** 2))((u - 0.5) * 2.5, 0.092 + 0.085 * v * max(0.0, math.cos((u - 0.5) * 2.5 * 1.18)) ** 0.5), liso("aba_f", (0.022, 0.022, 0.025), 0.35, brilho=0.6), b, 0.004)
    e = malha("escudo", [(px, -0.0985 - 0.002, pz) for px, pz in ((-0.026, 0.066), (0.026, 0.066), (0.026, 0.038), (0, 0.016), (-0.026, 0.038))], [(0, 4, 3, 2, 1)], liso("escudo_f", (0.72, 0.70, 0.62), 0.35, brilho=0.6), False, b); return b


def _cama_cheia(N, m, q=0):
    """Cinco vigias deitados lado a lado na cama dela, cobertos até o pescoço, de olhos abertos; o boné de cada um em cima do peito."""
    m.esconder(N["colcha"], N["cobertor"]); g = vazio(nome="cama_dos_cinco"); m.novo(g); br = pano("lencol_cinco", (0.68, 0.665, 0.62), 0.25, 110, 0.15); C.colcha_cama(br, False, "lencol_c5").parent = g; ys = [1.52 + (2 - k) * 0.31 for k in range(5)]
    f = figura("vo_cinco", 1.20, 1.52, 0.668, -90, 0); m.novo(f)

    def trav(u, v):
        x, y = 1.225 + 0.375 * u, 0.62 + 1.72 * v; a = max(0.0, (1 - abs(2 * u - 1) ** 3) * (1 - abs(2 * v - 1) ** 14)) ** 0.5; return (x, y, 0.632 + 0.082 * a - 0.034 * a * max(math.exp(-((y - k) / 0.080) ** 2 - ((x - 1.385) / 0.10) ** 2) for k in ys) + 0.004 * math.sin(y * 31 + x * 17))
    grade("travesseiro5", 22, 120, trav, pano("fronha_c", (0.74, 0.725, 0.68), 0.3, 110, 0.12), g, 0.004); alt = lambda x: float(np.interp(x, [0.06, 0.16, 0.28, 0.40, 0.52, 0.66, 0.85, 1.02, 1.12, 1.18], [0.09, 0.12, 0.21, 0.34, 0.24, 0.165, 0.185, 0.215, 0.220, 0.205]))

    def em_cima(x, y): return 0.650 + 0.040 + (alt(x) - 0.040) * max(math.exp(-(abs(y - k) / 0.152) ** 4) for k in ys) * suave((2.36 - y) / 0.10) + 0.006 * math.sin(x * 19 + y * 8) * math.sin(y * 23)

    def cobre(u, v, x0=1.185, x1=0.055, sobe=0.0):
        s = 0.42 + v * 2.42; x = x0 + (x1 - x0) * u; y = min(s, 2.375); cai = max(0.0, s - 2.375); z = em_cima(x, min(y, 2.36)) + sobe - (0.040 * suave((y - 2.26) / 0.11)) - cai; return (x, y + 0.035 * suave(cai / 0.05) + 0.012 * math.sin(x * 27) * min(1, cai * 5), z if u > 0.001 else 0.66 - cai)
    o = grade("colcha_c5", 70, 190, cobre, N["colcha"].children[0].data.materials[0], g, 0.010)
    for l in o.data.uv_layers[0].data: l.uv.x *= 1.13 / 2.61; l.uv.y *= 2.42 / 3.18
    grade("dobra_c5", 12, 190, lambda u, v: cobre(0.0011 + u, v, 1.192, 1.045 + 0.012 * math.sin(v * 40), 0.013), br, g, 0.006)
    for k, y in enumerate(ys): x = 0.90 + 0.02 * math.sin(k * 2.3); _bone_mesa(x, y, em_cima(x, y) - 0.004, C.olha(x, y, OLHO.x, OLHO.y) + (12, -8, 15, -14, 6)[k], g)
    claro(filhos(f), 0.050); claro([o for b in g.children if b.name.startswith("bone_firma") for o in filhos(b)], 0.080)


def _comprida(N, m, q=0):
    """Ela deitada no chão, comprida demais: a cabeça ao lado da cama, os pés na porta."""
    f = figura("vo_comprida", 4.40, 1.42, 0, 90, 0); m.novo(f); claro(filhos(f), 0.045)


ANOM = {"vo_biblia": _biblia, "vo_trincos": _trincos, "vo_sapatos": _sapatos, "vo_santinhos": _santinhos, "vo_colcha_buraco": _cama_funda, "vo_trico": _trico, "vo_tripe": _maquina, "vo_dentadura": _dentadura, "vo_terco": _terco, "vo_pano_respira": _pano_respira, "vo_raizes": _raizes, "vo_duas_cadeiras": _duas_cadeiras, "vo_buraco_gente": _buraco_gente, "vo_abajur_rosto": _abajur_rosto,
        "vo_papel_olhos": _papel_olhos, "vo_mosquiteiro": _mosquiteiro, "vo_cama_cheia": _cama_cheia, "vo_tapete_sobe": _tapete_sobe, "vo_comprida": _comprida, "vo_costas_papel": _costas_papel}
QUADROS = {"vo_biblia": [0, 1, 2, 3, 4, 5], "vo_trico": [0, 1, 2, 3], "vo_dentadura": [0, 0.25, 0.5, 0.75, 1.0], "vo_pano_respira": [0, 0.2, 0.4, 0.6, 0.8, 1.0], "vo_duas_cadeiras": [-8, -5.8, -3.8, -1.9, 1.9, 3.8, 5.8, 8], "vo_papel_olhos": [-1, -0.5, 0, 0.5, 1], "vo_mosquiteiro": [0, 0.24, 0.42, 0.60, 0.80, 1.0], "vo_tapete_sobe": [0, 1 / 7, 2 / 7, 3 / 7, 4 / 7, 5 / 7, 6 / 7, 1.0]}
NOITES = {"vo_biblia": [1, 2], "vo_trincos": [1, 2, 3], "vo_sapatos": [1, 2], "vo_santinhos": [1, 2, 3], "vo_colcha_buraco": [1, 2], "vo_trico": [1, 3], "vo_tripe": [1, 2, 3], "vo_dentadura": [1, 2, 3], "vo_terco": [1, 2], "vo_pano_respira": [1, 2, 3], "vo_raizes": [1, 2, 3], "vo_duas_cadeiras": [1, 3], "vo_buraco_gente": [1, 2, 3], "vo_abajur_rosto": [1, 2, 3],
          "vo_papel_olhos": [2, 3], "vo_mosquiteiro": [2, 3], "vo_cama_cheia": [2, 3], "vo_tapete_sobe": [2], "vo_comprida": [2, 3], "vo_costas_papel": [2, 3]}
PODE = [("cama_dos_cinco", "vo_cinco"), ("mosquiteiro", "afogada"), ("trico", "cadeira"), ("raizes", "cadeira"), ("mosquiteiro", "colcha"), ("copo_dentadura", "copo_dentadura"), ("cama_dos_cinco", "cama_dos_cinco")]
