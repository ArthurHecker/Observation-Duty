"""CAM 9 · Jardim dos fundos. Em cima da porta da cozinha, a 3 m, olhando para fora: a casa fica atrás da câmera, e a porta não aparece.
A horta com o espantalho no meio; à esquerda, o tanque, as três cruzes dos bichos, a árvore pelada e o banco; à direita, os vasos, o carrinho de mão, a casinha de cachorro e o galinheiro;
no fundo, a casinha de porta de coração, a cerca de tábuas com o portãozinho e os ciprestes. X = largura, Y = da casa para o mato."""
from exterior import *
from mobilia import *
from mobilia import _corpo

PLANTA = dict(mapa=(-9.0, 1.6, 10.0, 14.6), cerca=(-5.9, 6.6, 12.0), canteiro=(1.95, 0.95), horta=[(-1.25, 5.25), (1.30, 5.25), (-1.25, 7.35), (1.30, 7.35)],
              trilhas=[([(-0.6, 3.0), (-1.4, 3.8), (-2.34, 4.6), (-2.50, 6.0), (-2.48, 7.6), (-2.62, 9.8), (-2.60, 13.6)], 0.50), ([(-0.4, 3.0), (0.4, 4.25), (1.8, 4.45), (2.62, 4.8), (2.72, 6.3), (2.88, 9.5)], 0.44), ([(2.7, 6.6), (3.6, 6.8)], 0.46), ([(-2.4, 6.3), (2.65, 6.3)], 0.40), ([(0.03, 4.3), (0.03, 8.2)], 0.36)],
              gasto=[(-2.75, 4.05, 0.85, 0.42), (4.6, 6.85, 1.45, 0.50), (3.05, 4.75, 0.85, 0.50), (-3.7, 9.0, 0.90, 0.42), (2.9, 9.3, 0.75, 0.45), (-3.6, 6.9, 0.95, 0.60)], molhado=[(-2.85, 4.08, 0.70, 0.36, 0.62), (4.6, 7.9, 1.2, 0.7, 0.35)], folhas=(-4.2, 9.3, 2.6))
CAM = dict(pos=(0.0, 0.25, 2.95), alvo=(0.0, 9.0), lente=20.5, inclina=20.5, ir=520)
PIVO = 0.27
NOITE_MIN = 2
LOCAL = dict(amb=0.70, k=0.17, suave=1.38)
DIA = dict(out=0.22, media=116)                                                            # de dia a claridade vem do céu (amb), e não da lua
CALC, CALCY = 0.13, 3.15                                                                   # a calçada de cimento junto da casa: altura e até onde ela vai
PORTAO = (-2.60, 0.94)                                                                     # o portãozinho na cerca do fundo: meio e largura
ESPANTALHO = (0.03, 6.05)
TANQUE, ARVORE, BANCO, CASINHA, GALINHEIRO, CAO = (-3.20, 4.62), (-4.75, 10.0), (-3.75, 9.35), (2.95, 10.3), (4.60, 8.10), (3.75, 5.40)
CRUZES = [(-3.92, 6.95, 0.72, 6, (-3, 4), 3), (-3.42, 7.22, 0.62, 14, (2, -6), 6), (-2.95, 7.50, 0.68, 20, (-2, 3), 1)]
POSTE = (-5.10, 6.70)                                                                      # o poste de pau com a lâmpada do quintal
CLARA, ESCURA = (10, 11, 12, 13, 14, 15), (0, 1, 2, 3, 4, 5, 6, 7, 8, 9)                   # colunas de r7_jardim_tabua.png


def r7(nome): return os.path.join(TEX, "r7_jardim_%s.png" % nome)


def altura(x, y):
    """O chão do quintal não é liso: ondas de dois ou três centímetros, que somem perto da calçada."""
    return 0.026 * (math.sin(x * 1.3 + 0.7) * math.sin(y * 1.1 + 2) + 0.6 * math.sin(x * 3.1 + y) * math.sin(y * 2.7 - x * 0.6)) * max(0.0, min(1, (y - 3.0) / 0.8))


# ── ajudantes ─────────────────────────────────────────────────────
def T(x, y, z, w, t, h, col, r=(0, 0, 0), p=(0, 0, 0), v0=None):
    """Uma tábua: (x, y, z) = meio da ponta de baixo, w = largura, t = grossura, h = comprimento (em Z, antes do giro r). p = quanto sobem a quina esquerda, a direita e o meio da ponta de cima. v0 = de que altura da madeira ela saiu (None: do chão, com o pé sujo de terra)."""
    return (x, y, z, w, t, h, col, r, p, v0)


def mad_tabua(ganho=1.0): return foto_mat("tabua_j%.2f" % ganho, r7("tabua"), None, "UV", "FLAT", ganho, 0.92, rel=0.45)


def tabuas(nome, lista, pai=None, mat=None):
    """Várias tábuas velhas numa malha só, cada uma com o seu tom."""
    V, F, U = [], [], []
    for x, y, z, w, t, h, col, r, (a, b, c), v0 in lista:
        R = Euler([rad(q) for q in r]).to_matrix(); o = Vector((x, y, z)); hw, ht = w / 2, t / 2; P = [(-hw, 0), (hw, 0), (hw, h + b), (0, h + c), (-hw, h + a)]; e = 1.0 if v0 is None else min(1.0, (0.95 - v0) / (h / 2.2)); v1 = v0 or 0.004; la = max(w, 0.10)
        uv = lambda px, pz, d=0.0: ((col + 0.5 + 0.88 * px / la + d) / 16, v1 + pz / 2.2 * e); pt = lambda px, py, pz: tuple(o + R @ Vector((px, py, pz)))
        for s in (-1, 1): k = len(V); V += [pt(px, s * ht, pz) for px, pz in P]; U += [uv(*q) for q in P]; F.append(tuple(range(k, k + 5))[::-s])
        for i in range(5):
            (x0, z0), (x1, z1) = P[i], P[(i + 1) % 5]; k = len(V); V += [pt(x0, -ht, z0), pt(x0, ht, z0), pt(x1, ht, z1), pt(x1, -ht, z1)]; F.append((k, k + 1, k + 2, k + 3)); U += [uv(x0 * 0.8, z0), uv(x0 * 0.8, z0, 0.10 if x0 < 0 else -0.10), uv(x1 * 0.8, z1, 0.10 if x1 < 0 else -0.10), uv(x1 * 0.8, z1)]
    return malha(nome, V, F, mat or mad_tabua(), False, pai, U)


def furada(nome, w, h, esp, cx, cz, raio, pai, col=10, mat=None, n=56):
    """Chapa de tábuas em pé (base em z = 0, meio em x = 0, frente −Y) com um buraco de verdade: raio(ângulo) = do meio dele, (cx, cz), até a beira."""
    qs = [math.atan2(b - cz, a - cx) % (2 * math.pi) for a in (-w / 2, w / 2) for b in (0, h)]; an = sorted({round(2 * math.pi * k / n, 5) for k in range(n)} | {round(q, 5) for q in qs}); m = len(an); V, F, U = [], [], []

    def fora(a):
        c, s = math.cos(a), math.sin(a); t = min([(w / 2 - cx) / c if c > 1e-6 else 1e9, (-w / 2 - cx) / c if c < -1e-6 else 1e9, (h - cz) / s if s > 1e-6 else 1e9, -cz / s if s < -1e-6 else 1e9]); return cx + c * t, cz + s * t
    I = [(cx + math.cos(a) * raio(a), cz + math.sin(a) * raio(a)) for a in an]; O = [fora(a) for a in an]; uv = lambda x, z: ((col + (x + w / 2) / 0.142) / 16, 0.01 + z / 2.2)
    for y, s in ((-esp / 2, 1), (esp / 2, -1)):
        k = len(V); V += [(x, y, z) for x, z in O + I]; U += [uv(*q) for q in O + I]
        for i in range(m): j = (i + 1) % m; F.append((k + i, k + j, k + m + j, k + m + i)[::s])
    for L_, s in ((I, 1), (O, -1)):
        k = len(V); V += [(x, y, z) for y in (-esp / 2, esp / 2) for x, z in L_]; U += [uv(*q) for q in L_ + L_]
        for i in range(m): j = (i + 1) % m; F.append((k + i, k + j, k + m + j, k + m + i)[::s])
    return malha(nome, V, F, mat or mad_tabua(), False, pai, U)


def _coracao(r):
    """Raio de um coração de r de meia largura, por ângulo."""
    P = [(16 * math.sin(t) ** 3 / 16 * r, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) + 2.4) / 16 * r) for t in [2 * math.pi * k / 240 for k in range(240)]]

    def f(a):
        c, s = math.cos(a), math.sin(a); m = 1e9
        for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
            u0, u1 = -s * x0 + c * y0, -s * x1 + c * y1
            if u0 * u1 <= 0 and u0 != u1: k = u0 / (u0 - u1); d = c * (x0 + (x1 - x0) * k) + s * (y0 + (y1 - y0) * k); m = min(m, d) if d > 0 else m
        return m if m < 1e8 else r * 0.5
    return f


def _arco(w, h):
    """Raio de uma abertura em arco (w × h), medido do meio dela."""
    R = w / 2; z1 = h / 2 - R

    def f(a):
        c, s = math.cos(a), math.sin(a); t = 1e9
        if s < -1e-6: t = min(t, -h / 2 / s)
        if abs(c) > 1e-6: q = R / abs(c); t = min(t, q) if s * q <= z1 else t
        b = -s * z1; d = b * b - (z1 * z1 - R * R)
        if d > 0: q = -b + math.sqrt(d); t = min(t, q) if s * q >= z1 else t
        return t
    return f


def palhas(pai, x, y, z, d, n, comp, abre=0.35, semente=1, larg=0.007, nome="palha"):
    """Um feixe de palha saindo de (x, y, z) para o lado de d."""
    rnd = random.Random(semente); d = Vector(d).normalized(); V, F = [], []
    for _ in range(n):
        q = (d + Vector((rnd.gauss(0, abre), rnd.gauss(0, abre), rnd.gauss(0, abre)))).normalized(); c = comp * rnd.uniform(0.55, 1.15); l = q.cross(Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))).normalized() * larg * rnd.uniform(0.6, 1.1); p = Vector((x, y, z)) + Vector((rnd.gauss(0, 0.012), rnd.gauss(0, 0.012), rnd.gauss(0, 0.012))); k = len(V); m = p + q * c * 0.55 + Vector((0, 0, -0.04 * c)); f = p + q * c + Vector((0, 0, -0.22 * c))
        V += [tuple(p - l), tuple(p + l), tuple(m + l), tuple(m - l), tuple(f)]; F += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
    return malha(nome, V, F, liso("palha_j", (0.56, 0.47, 0.28), 0.85), False, pai)


# ── chão, cerca, mato ─────────────────────────────────────────────
def terreno_j(N):
    X0, Y0, X1, Y1 = PLANTA["mapa"]; N["jardim"] = grade("jardim", 170, 116, lambda u, v: (X0 + (X1 - X0) * u, Y0 + (Y1 - Y0) * v, altura(X0 + (X1 - X0) * u, Y0 + (Y1 - Y0) * v)), foto_mat("chao_j", r7("chao"), None, "UV", "FLAT", 1.0, 0.95, rel=1.1))
    esc = liso("chao_longe", (0.020, 0.021, 0.017), 1.0); caixa(60, 26, 0.02, 0, 27.5, -0.06, esc, 0); [caixa(20, 16, 0.02, s * 19 + 0.5, 7, -0.06, esc, 0) for s in (-1, 1)]
    cm = textura("cimento_j", "plastered_wall_04", 1.7, (0.86, 0.84, 0.80), rel=1.6, sujeira=0.65, suj_esc=1.3); ju = liso("junta", (0.030, 0.029, 0.027), 1.0); rnd = random.Random(6); g = vazio(nome="calcada"); x = -7.0; k = 0
    while x < 8:                                                                          # placas de cimento, cada uma um pouco fora do nível
        w = 1.42; c = caixa(w - 0.018, 3.6, 0.40, x + w / 2, CALCY - 1.8 + rnd.uniform(-0.012, 0.012), CALC - 0.40 + rnd.uniform(-0.006, 0.006), cm, 0.014, rz=rnd.uniform(-0.25, 0.25), pai=g); x += w; k += 1
    caixa(15, 3.55, 0.30, 0.5, CALCY - 1.8, CALC - 0.325, ju, 0, pai=g); N["calcada"] = g


def cerca(N):
    rnd = random.Random(31); x0, x1, y1 = PLANTA["cerca"]; gx, gw = PORTAO; g = vazio(nome="cerca"); L = []

    def fila(a, b, faz, h0, vao=None):
        x = a
        while x < b:
            w = rnd.uniform(0.125, 0.180)
            if vao and vao[0] - w < x < vao[1]: x = vao[1]; continue
            h = h0 + rnd.gauss(0, 0.045); q = rnd.random(); s = rnd.uniform(-0.03, 0.03); p = (s, -s, 0) if q < 0.6 else ((-0.05, -0.05, 0.02) if q < 0.86 else (rnd.uniform(-0.16, 0), rnd.uniform(-0.05, 0.02), rnd.uniform(-0.12, 0)))
            faz(x + w / 2, w - 0.010, h, rnd.choice(ESCURA), (rnd.gauss(0, 0.5), rnd.gauss(0, 0.8)), p); x += w + rnd.uniform(0.004, 0.014)
    fila(x0 - 0.1, x1, lambda c, w, h, col, r, p: L.append(T(c, y1 + rnd.uniform(-0.006, 0.006), -0.08, w, 0.022, h, col, (r[0], r[1], 0), p)), 1.80, (gx - gw / 2 - 0.15, gx + gw / 2 + 0.15))
    fila(3.6, y1, lambda c, w, h, col, r, p: L.append(T(x1 + rnd.uniform(-0.006, 0.006), c, -0.08, w, 0.022, h, col, (r[0], r[1], 90), p)), 1.80)
    for z in (0.44, 1.36):
        for a, b in ((x0 - 0.1, gx - gw / 2 - 0.06), (gx + gw / 2 + 0.06, 1.75), (1.72, x1)): L.append(T(a, y1 - 0.030, z, 0.075, 0.036, b - a, rnd.choice((2, 5, 7)), (0, 90 + rnd.uniform(-0.4, 0.4), 0), v0=0.24))
        for a, b in ((3.6, 7.8), (7.75, y1)): L.append(T(x1 - 0.030, a, z, 0.075, 0.036, b - a, rnd.choice((2, 5, 7)), (-90, 90, 0), v0=0.24))
    for x in (x0, -4.4, -1.2, 0.8, 2.7, 4.7, x1): L.append(T(x, y1 + 0.075, -0.2, 0.11, 0.11, 2.12 + rnd.uniform(-0.05, 0.05), rnd.choice((0, 3, 6)), (rnd.gauss(0, 0.6), rnd.gauss(0, 0.8), 0), (0, 0.02, 0.03)))
    tabuas("tabuas_cerca", L, g); N["cerca"] = g
    # do lado esquerdo, cerca baixa de varas em mourões tortos
    b = vazio(nome="cerca_baixa"); mv = madeira("vara_j", (0.24, 0.21, 0.17), (0.11, 0.095, 0.075), rugos=0.95); ys = [3.3, 5.0, 6.75, 8.5, 10.3, 11.9]
    for y in ys: tubo([(x0 + rnd.uniform(-0.02, 0.02), y, -0.15), (x0, y + rnd.uniform(-0.03, 0.03), 0.6), (x0 + rnd.uniform(-0.04, 0.04), y, 1.20 + rnd.uniform(-0.05, 0.06))], 0.055, mv, b, "mourao", res=3)
    for a, c in zip(ys, ys[1:]):
        for z in (0.42, 0.74, 1.04): tubo([(x0 + 0.055, a - 0.10, z + rnd.uniform(-0.03, 0.03)), (x0 + 0.065, (a + c) / 2, z + rnd.uniform(-0.05, 0.02)), (x0 + 0.055, c + 0.10, z + rnd.uniform(-0.03, 0.03))], 0.024, mv, b, "vara", res=3)
    N["cerca_baixa"] = b


def portaozinho(N):
    """Portão baixo de ripas claras, com a dobradiça à esquerda. Gira para o mato."""
    gx, gw = PORTAO; y = PLANTA["cerca"][2]; b = vazio(gx, y, 0, 0, "batente_portao"); rnd = random.Random(8); tabuas("batente", [T(s * (gw / 2 + 0.075), 0.02, -0.2, 0.13, 0.13, 1.92, 4, (0, s * 0.7, 0), (0, 0, 0.05)) for s in (-1, 1)], b)
    p = vazio(gx - gw / 2 + 0.005, y - 0.01, 0.07, 0, "portaozinho"); w = gw - 0.03; n = 6; q = w / n; L = [T(q * (k + 0.5), 0, 0, q - 0.030, 0.020, 1.16 + 0.03 * math.sin(k * 1.9), CLARA[k % 6], (0, rnd.gauss(0, 0.6), 0), (-0.045, -0.045, 0.03)) for k in range(n)]
    L += [T(0.0, 0.022, z, 0.085, 0.024, w, 12, (0, 90, 0), v0=0.3) for z in (0.22, 0.93)]; d = math.hypot(w - 0.08, 0.62); L.append(T(0.04, 0.024, 0.26, 0.075, 0.020, d, 13, (0, math.degrees(math.atan2(w - 0.08, 0.62)), 0), v0=0.3)); tabuas("ripas", L, p); fe = M("ferro")
    for z in (0.22, 0.93): caixa(0.22, 0.008, 0.032, 0.10, -0.014, z - 0.016, fe, 0.002, pai=p)
    tubo([(w - 0.02, -0.012, 0.86), (w + 0.05, -0.050, 0.90), (w + 0.10, -0.045, 0.86), (w + 0.05, -0.045, 0.80)], 0.007, pano("corda_j", (0.44, 0.38, 0.27), 0.8, 200, 0.3), p, "laco", True); N["portao"] = p


def _tufo(semente, n=16, alt=0.26):
    """Um tufo de capim: lâminas que sobem e caem para os lados."""
    rnd = random.Random(semente); V, F = [], []
    for _ in range(n):
        a = rnd.uniform(0, 6.28); r = abs(rnd.gauss(0, 0.045)); h = alt * rnd.uniform(0.5, 1.15); cai = rnd.uniform(0.15, 0.95) * h; w = rnd.uniform(0.004, 0.0085); b = a + rnd.gauss(0, 0.7); dx, dy = math.cos(b), math.sin(b); k = len(V); x, y = math.cos(a) * r, math.sin(a) * r
        for t, l in ((0, 1.0), (0.4, 0.95), (0.75, 0.6), (1, 0.05)): c = cai * t ** 2; z = h * (t - 0.25 * t * t); V += [(x + dx * c - dy * w * l, y + dy * c + dx * w * l, z), (x + dx * c + dy * w * l, y + dy * c - dx * w * l, z)]
        F += [(k + 2 * i, k + 2 * i + 1, k + 2 * i + 3, k + 2 * i + 2) for i in range(3)]
    return V, F


def capim(N):
    """Capim em tufos: junto das cercas, em volta da árvore, no pé das coisas. Nunca no meio do caminho nem em cima dos canteiros."""
    rnd = random.Random(12); x0, x1, y1 = PLANTA["cerca"]; g = vazio(nome="sujeira_capim"); ms = [liso("capim_%d" % k, c, 0.9) for k, c in enumerate(((0.155, 0.165, 0.095), (0.205, 0.205, 0.120), (0.110, 0.120, 0.070)))]; F_ = []
    for k in range(9): v, f = _tufo(40 + k, (14, 18, 24)[k % 3], (0.17, 0.25, 0.36)[k % 3]); o = malha("tufo", v, f, ms[(k * 2) % 3], False, g); F_.append(o.data); bpy.data.objects.remove(o, do_unlink=True)
    lh, ld = PLANTA["canteiro"]; tr = [(a, b, l) for pts, l in PLANTA["trilhas"] for a, b in zip(pts, pts[1:])]

    def dist(x, y, a, b): dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy))); return math.hypot(x - a[0] - dx * t, y - a[1] - dy * t)

    def livre(x, y):
        if y < CALCY + 0.05 or any(abs(x - a) < lh / 2 + 0.05 and abs(y - b) < ld / 2 + 0.05 for a, b in PLANTA["horta"]): return False
        if any(dist(x, y, a, b) < l * 0.62 for a, b, l in tr) and y < y1 + 0.5: return False
        return all((x - a) ** 2 + (y - b) ** 2 > r * r for a, b, r in LIVRE)
    P = []
    for _ in range(5600):
        x, y = rnd.uniform(-8.6, 8.8), rnd.uniform(3.2, 13.8)
        if not livre(x, y): continue
        d = min(abs(x - x0), abs(x - x1), abs(y - y1)); fora = x < x0 or x > x1 or y > y1; den = 0.5 + 0.5 * math.sin(x * 1.7 + 1) * math.sin(y * 1.3 + x * 0.5); q = 0.75 if fora else (0.80 * max(0, 1 - d / 0.65) + 0.10 * den ** 3)
        for a, b, r in ((*ARVORE, 0.75), (*TANQUE, 1.0), (CASINHA[0] - 0.2, CASINHA[1] - 0.2, 1.1), (*CAO, 0.85), (*GALINHEIRO, 1.6)): q = max(q, 0.42 * max(0, 1 - abs(math.hypot(x - a, y - b) - r) / 0.28))
        if rnd.random() < q: P.append((x, y, 1.0 + (0.7 if fora or d < 0.4 else 0.0) * rnd.random()))
    for x, y, s in P: o = bpy.data.objects.new("tufo", rnd.choice(F_)); bpy.context.scene.collection.objects.link(o); o.parent = g; o.location = (x, y, altura(x, y) - 0.012); o.rotation_euler = (0, 0, rnd.uniform(0, 6.28)); s *= rnd.uniform(0.75, 1.2); o.scale = (s, s, s * rnd.uniform(0.8, 1.15))
    N["capim"] = g


def folhas(N):
    """Folhas secas soltas embaixo da árvore e pelo caminho: enroladas, meio de pé, cada uma com a sua sombra."""
    rnd = random.Random(17); V, F = [], []; ax, ay, ar = PLANTA["folhas"]; lh, ld = PLANTA["canteiro"]
    for k in range(420):
        if k < 330: t = rnd.uniform(0, 6.28); q = abs(rnd.gauss(0, 0.65)); x, y = ax + ar * q * math.cos(t), ay + ar * q * math.sin(t)
        else: x, y = rnd.uniform(-5.6, 6.2), rnd.uniform(3.3, 11.6)
        if y < CALCY + 0.1 or y > 11.8 or x < PLANTA["cerca"][0] + 0.15 or any(abs(x - a) < lh / 2 + 0.04 and abs(y - b) < ld / 2 + 0.04 for a, b in PLANTA["horta"]) or any((x - a) ** 2 + (y - b) ** 2 < (r * 0.9) ** 2 for a, b, r in LIVRE): continue
        L = rnd.uniform(0.028, 0.055); W = L * rnd.uniform(0.35, 0.55); R = Euler((rnd.gauss(0, 0.35), rnd.gauss(0, 0.35), rnd.uniform(0, 6.28))).to_matrix(); c = rnd.uniform(0.3, 1.1) * W; o = Vector((x, y, altura(x, y) + 0.006 + 0.35 * W)); b = len(V)
        V += [tuple(o + R @ Vector(p)) for p in ((-L, 0, 0), (-L * 0.4, W, c), (L * 0.4, W * 0.9, c), (L, 0, 0.3 * c), (L * 0.4, -W * 0.9, c), (-L * 0.4, -W, c), (0, 0, 0))]; F += [(b, b + 1, b + 6), (b + 1, b + 2, b + 6), (b + 2, b + 3, b + 6), (b + 3, b + 4, b + 6), (b + 4, b + 5, b + 6), (b + 5, b, b + 6)]
    g = vazio(nome="sujeira_folhas"); malha("folhas", V, F, liso("folha_seca", (0.34, 0.26, 0.16), 0.9), False, g); N["folhas"] = g


# ── horta e espantalho ────────────────────────────────────────────
def _couve_malha(semente):
    rnd = random.Random(semente); V, F, U = [], [], []; nf = 12; nu, ns = 6, 9
    for k in range(nf):
        t = k / (nf - 1); a = 2.39996 * k + rnd.uniform(-0.15, 0.15); e0, cai = math.radians(82 - 46 * t + rnd.uniform(-5, 5)), math.radians(18 + 62 * t + rnd.uniform(-8, 8)); L = (0.17 + 0.17 * t ** 0.7) * rnd.uniform(0.9, 1.12); W = L * rnd.uniform(0.36, 0.43); fa = rnd.uniform(0, 6.28); r, z = 0.012 + 0.012 * t, 0.085 - 0.045 * t; b = len(V); ca, sa = math.cos(a), math.sin(a)
        for i in range(ns + 1):
            s = i / ns; e = e0 - cai * s; w = W * (0.10 + 0.90 * max(0.0, min(1, (s - 0.10) / 0.30)) ** 0.8) * math.sqrt(max(0.0, 1 - max(0.0, (s - 0.45) / 0.56) ** 2.2))
            for j in range(nu + 1):
                u = -1 + 2 * j / nu; on = (0.020 * math.sin(s * 15 + fa + 2 * u) * abs(u) ** 2 + 0.24 * W * abs(u) ** 1.6 * (1 - 0.5 * s)); x, zz = r - on * math.sin(e), z + on * math.cos(e); l = u * w; V.append((ca * x - sa * l, sa * x + ca * l, zz)); U.append((0.5 + 0.49 * u, 0.01 + 0.98 * s))
            r += math.cos(e) * L / ns; z += math.sin(e) * L / ns
        F += [(b + i * (nu + 1) + j, b + i * (nu + 1) + j + 1, b + (i + 1) * (nu + 1) + j + 1, b + (i + 1) * (nu + 1) + j) for i in range(ns) for j in range(nu)]
    return V, F, U


def horta(N):
    """Quatro canteiros de tábua, três couves em cada um."""
    rnd = random.Random(23); tr = textura("terra_horta", "excavated_soil_wall", 1.1, (0.92, 0.88, 0.84), rel=3.0, rugos=1.0); lh, ld = PLANTA["canteiro"]; N["canteiros"], N["couves"] = [], []; ms = []; mc = foto_mat("couve_j", r7("couve"), None, "UV", "FLAT", 1.0, 0.55, rel=0.5)
    for k in range(4): v, f, u = _couve_malha(60 + k); o = malha("folhas_couve", v, f, mc, True, None, u); ms.append(o.data); bpy.data.objects.remove(o, do_unlink=True)
    for i, (cx, cy) in enumerate(PLANTA["horta"]):
        g = vazio(cx, cy, altura(cx, cy), rnd.uniform(-1.2, 1.2), "canteiro"); L = []; H = 0.175
        for s in (-1, 1): L.append(T(-lh / 2 - 0.02, s * ld / 2, H / 2 - 0.02 + rnd.uniform(-0.008, 0.008), H + 0.04, 0.030, lh + 0.04, rnd.choice((0, 2, 5, 7)), (0, 90, 0), v0=0.24)); L.append(T(s * (lh / 2 - 0.012), -ld / 2 + 0.01, H / 2 - 0.02, H + 0.03, 0.030, ld - 0.02, rnd.choice((0, 2, 5, 7)), (-90, 90, 0), v0=0.3))
        for sx in (-1, 1): L += [T(sx * (lh / 2 - 0.05), sy * (ld / 2 + 0.030), -0.06, 0.055, 0.035, H + 0.10, rnd.choice((3, 6))) for sy in (-1, 1)]
        f0 = rnd.uniform(0, 6)
        tabuas("beira_canteiro", L, g)
        grade("terra_canteiro", 46, 22, lambda u, v: ((u - 0.5) * (lh - 0.03), (v - 0.5) * (ld - 0.03), 0.085 + 0.055 * math.sin(math.pi * v) ** 0.6 * math.sin(math.pi * u) ** 0.3 + 0.020 * math.sin(u * 31 + f0) * math.sin(v * 13 + f0) + 0.014 * noise.noise((u * 19, v * 11, f0))), tr, g, 0.0, False)
        for k in range(3):
            x, y = (k - 1) * 0.61 + rnd.uniform(-0.03, 0.03), rnd.uniform(-0.05, 0.05); c = vazio(x, y, 0.125, rnd.uniform(0, 360), "couve", g); o = bpy.data.objects.new("folhas_couve", ms[(i * 3 + k) % 4]); bpy.context.scene.collection.objects.link(o); o.parent = c; e = rnd.uniform(0.80, 0.92); c.scale = (e, e, e * rnd.uniform(0.98, 1.12)); N["couves"].append(c)
        N["canteiros"].append(g)


def _manga(pai, pts, mat, rasgo=1):
    """Manga de paletó recheada de palha, ao longo de pts = [(x, y, z, raio)]: dobras de lado a lado e a boca aberta."""
    P = [Vector(p[:3]) for p in pts]; R = [p[3] for p in pts]; n = len(P); f0 = rasgo * 1.7

    def f(u, v):
        s = v * (n - 1); i = min(n - 2, int(s)); t = s - i; c = P[i].lerp(P[i + 1], t); r = R[i] + (R[i + 1] - R[i]) * t; d = (P[min(n - 1, i + 1)] - P[max(0, i - (t < 0.5) * (i > 0))]).normalized(); a = d.cross(Vector((0, 1, 0.02))).normalized(); b = d.cross(a); an = 2 * math.pi * u; r *= 1 + 0.07 * math.sin(v * 26 + 3 * math.sin(an) + f0) + 0.05 * math.sin(an * 3 + v * 9 + f0); q = c + a * (r * math.cos(an)) + b * (r * math.sin(an) * 0.92); return (q.x, q.y, q.z - 0.012 * (1 - math.cos(an)))
    return grade("manga", 22, 26, f, mat, pai, 0.008)


def espantalho(N):
    """O espantalho: paletó velho do dono da casa por cima de uma camisa clara, cabeça de saco de estopa com dois botões e a boca costurada torta, chapéu de palha desfiado.
    O braço direito dele ficou inteiro na travessa; o esquerdo quebrou no cotovelo e pende. Não tem pernas: embaixo da roupa aparece a estaca."""
    x, y = ESPANTALHO; g = vazio(x, y, altura(x, y), -24, "espantalho"); mad = madeira("estaca_j", (0.27, 0.22, 0.16), (0.12, 0.095, 0.070), rugos=0.95); casaco = pano("casaco_j", (0.072, 0.070, 0.074), 0.9, 90, 0.45); camisa = pano("camisa_j", (0.50, 0.49, 0.45), 0.6, 120, 0.35); est = textura("estopa_j", "rough_linen", 0.16, (1.42, 1.18, 0.92), rel=2.2, sujeira=0.45, suj_esc=6.0, mundo=False, rugos=1.0); corda = pano("corda_j", (0.44, 0.38, 0.27), 0.8, 200, 0.3); fio = liso("linha_j", (0.012, 0.011, 0.010), 0.9); pal = foto_mat("palha_chapeu", r7("palha"), None, "UV", "FLAT", 1.15, 0.9, rel=0.8)
    e = vazio(0, 0, 0, 0, "estaca", g); tubo([(0.01, 0, -0.30), (0.0, 0.01, 0.35), (0.012, 0, 0.95), (0, 0.01, 1.62)], 0.036, mad, e, "estaca", res=4)
    # tronco
    t = vazio(0, 0, 1.50, 0, "tronco", g); perf = [(0.00, 0.075, 0.070), (-0.03, 0.150, 0.095), (-0.075, 0.225, 0.120), (-0.17, 0.232, 0.142), (-0.32, 0.205, 0.142), (-0.46, 0.172, 0.128), (-0.56, 0.190, 0.140), (-0.70, 0.222, 0.158), (-0.86, 0.250, 0.172)]; rnd = random.Random(5); fr = [rnd.uniform(0, 6.28) for _ in range(6)]

    def anel(v):
        s = v * (len(perf) - 1); i = min(len(perf) - 2, int(s)); k = s - i; k = k * k * (3 - 2 * k) * 0.5 + k * 0.5; return [a + (b - a) * k for a, b in zip(perf[i], perf[i + 1])]

    def casca_(an, v, folga=0.0, dobra=1.0):
        z, a, b = anel(v); d = dobra * (0.10 * max(0, v - 0.30)) * (math.sin(an * 7 + fr[0] + 2 * v) + 0.6 * math.sin(an * 11 + fr[1])) + dobra * 0.030 * math.sin(v * 24 + 2.5 * math.sin(an * 2 + fr[2])) * (v < 0.72); c, s = math.cos(an), math.sin(an); q = (abs(c) ** 2.5 + abs(s) ** 2.5) ** (-1 / 2.5); return ((a + folga) * q * c * (1 + d), (b + folga) * q * s * (1 + d), z)
    grade("camisa", 40, 26, lambda u, v: casca_(2 * math.pi * u, v * 0.86, -0.012, 0.6), camisa, t)
    ab = lambda v: math.radians(34 - 28 * min(1, v / 0.50) + 26 * max(0, v - 0.58) / 0.42)                                                                              # quanto o paletó abre na frente, para cada lado

    def pal_(u, v):
        a = ab(v); an = -math.pi / 2 + a + (2 * math.pi - 2 * a) * u; p = casca_(an, v, 0.012); barra = 0.055 * max(0, v - 0.9) / 0.1 * (math.sin(an * 5 + fr[3]) + 0.7 * math.sin(an * 13 + fr[4])); return (p[0], p[1], p[2] + barra)
    grade("paleto", 72, 40, pal_, casaco, t, 0.010)
    lap = pano("lapela_j", (0.105, 0.102, 0.106), 0.9, 90, 0.35)
    for s in (-1, 1):                                                                    # lapelas
        q = []
        for k in range(9): v = 0.10 + 0.42 * k / 8; a = ab(v); p = casca_(-math.pi / 2 + s * a, v, 0.026); w = 0.085 * math.sin(math.pi * min(1, 0.22 + 0.78 * (1 - k / 8))) * (1.25 if k == 2 else 1); p2 = casca_(-math.pi / 2 + s * (a + w / 0.17), v, 0.034); q += [p, (p2[0], p2[1], p2[2] + 0.01)]
        malha("lapela", q, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(8)], lap, False, t)
    tubo([casca_(2 * math.pi * k / 26, 0.625, 0.020, 0.3) for k in range(26)], 0.0125, corda, t, "cinto", True, 3); fx, fy, fz = casca_(-math.pi / 2 + 0.35, 0.625, 0.030, 0.3); bola(0.026, fx, fy, fz, corda, pai=t, seg=10); [tubo([(fx, fy, fz), (fx + dx, fy - 0.022, fz - 0.09), (fx + dx * 1.6, fy - 0.012, fz - c)], 0.0085, corda, t, "ponta", res=3) for dx, c in ((-0.02, 0.20), (0.035, 0.15))]
    for v in (0.30, 0.45): px, py, pz = casca_(-math.pi / 2 + ab(v) + 0.10, v, 0.022); cil(0.019, 0.010, px, py, pz, liso("botao_claro", (0.42, 0.40, 0.36), 0.4), "Y", 14, pai=t)
    rv = pano("remendo_j", (0.30, 0.285, 0.25), 0.7, 110, 0.3); rm = [casca_(math.radians(-128 + 34 * i), 0.76 + 0.115 * j, 0.027) for j in (0, 1) for i in (0, 1)]; malha("remendo", [rm[0], rm[1], rm[3], rm[2]], [(0, 1, 2, 3)], rv, False, t); [tubo([Vector(rm[a]).lerp(Vector(rm[b]), (k + 0.5) / 4) + Vector((0, -0.004, 0)) + (Vector(rm[c]) - Vector(rm[a])) * f for f in (-0.10, 0.12)], 0.0035, fio, t, "ponto", res=1) for a, b, c in ((0, 1, 2), (2, 3, 0)) for k in range(4)]
    palhas(t, 0, 0, -0.80, (0, -0.05, -1), 70, 0.24, 0.42, 3); palhas(t, 0, -0.03, 0.0, (0, -0.5, 0.5), 26, 0.11, 0.7, 4)
    # braços: a travessa vai dentro das mangas
    be = vazio(-0.205, 0, 1.415, 0, "braco_d", g); be.rotation_euler[1] = rad(4); tubo([(0.18, 0.02, 0.01), (-0.30, 0.01, 0.0), (-0.70, 0.0, 0.015)], 0.021, mad, be, "travessa", res=3); _manga(be, [(0.055, 0, 0.0, 0.098), (-0.10, -0.01, -0.012, 0.088), (-0.28, -0.012, -0.030, 0.075), (-0.44, -0.005, -0.028, 0.070), (-0.585, 0.0, -0.022, 0.080)], casaco, 1); palhas(be, -0.57, 0, -0.015, (-1, -0.05, -0.12), 46, 0.23, 0.24, 6)
    bd = vazio(0.205, 0, 1.415, 0, "braco_e", g); bd.rotation_euler[1] = rad(7); tubo([(-0.18, 0.02, 0.01), (0.12, 0.01, 0.0), (0.335, 0.0, -0.005)], 0.021, mad, bd, "travessa", res=3); _manga(bd, [(-0.055, 0, 0.0, 0.098), (0.10, -0.01, -0.012, 0.088), (0.24, -0.012, -0.022, 0.078), (0.345, -0.008, -0.050, 0.074)], casaco, 2)
    an = vazio(0.325, 0, -0.045, 0, "antebraco_e", bd); an.rotation_euler[1] = rad(-11); _manga(an, [(-0.005, 0, 0.035, 0.070), (0.022, -0.012, -0.05, 0.070), (0.012, -0.016, -0.20, 0.060), (0.0, -0.010, -0.34, 0.072)], casaco, 3); palhas(an, 0.0, -0.01, -0.32, (0, -0.06, -1), 44, 0.23, 0.22, 7)
    # cabeça
    c = vazio(0, -0.012, 1.525, 0, "cabeca", g); c.rotation_euler = (rad(-3), rad(-9), rad(8)); hz = 0.205

    def saco(u, v):
        a = 2 * math.pi * u; z = -0.045 + 0.44 * v; t_ = (z - 0.03) / 0.365; r = 0.062 + (0.060 if z < 0.0 else 0.0) * min(1, -z / 0.045)
        if t_ > 0: r = 0.062 + 0.112 * math.sin(math.pi * min(1, t_ * 0.93 + 0.0)) ** 0.62 * (1.0 if t_ < 0.55 else max(0.0, 1 - ((t_ - 0.55) / 0.47) ** 3)) + 0.0
        if t_ > 0.97: r *= max(0.02, 1 - (t_ - 0.97) / 0.03)
        fr_ = 0.13 * max(0, 1 - max(0, z) / 0.17) * math.sin(a * 11 + 1.0) + 0.035 * math.sin(a * 3 + z * 16) + 0.05 * noise.noise((math.cos(a) * 1.7, math.sin(a) * 1.7, z * 9)); r *= 1 + fr_; return (1.04 * r * math.cos(a) + 0.012 * math.sin(z * 9), 0.93 * r * math.sin(a), z)
    grade("saco_cabeca", 48, 34, saco, est, c); tubo([(0.066 * math.cos(k * 2 * math.pi / 16), 0.060 * math.sin(k * 2 * math.pi / 16), 0.010 + 0.006 * math.sin(k * 1.9)) for k in range(16)], 0.0075, corda, c, "amarra", True, 3)
    fr2 = lambda px, pz: -0.93 * math.sqrt(max(0.0, 0.172 ** 2 - (px / 1.04) ** 2 - 0.55 * (pz - hz) ** 2)) - 0.004                                                       # a frente do rosto naquele ponto
    ol = vazio(0, 0, 0, 0, "olhos", c); preto = liso("botao_preto", (0.0075, 0.0075, 0.008), 0.25, brilho=0.7)
    for px, pz, r in ((-0.064, 0.214, 0.036), (0.062, 0.200, 0.027)):
        b = vazio(px, fr2(px, pz) - 0.006, pz, 0, "botao", ol); b.rotation_euler = (rad(-6), 0, math.atan2(px, 0.17) * 0.9); torno([(r * 0.95, 0), (r, 0.004), (r, 0.009), (r * 0.80, 0.012), (r * 0.74, 0.008), (0.001, 0.008)], 0, 0, 0, preto, 22, b, rx=90)
        for s in (-1, 1): cx = caixa(r * 0.85, 0.004, 0.0042, 0, -0.011, -0.002, liso("linha_clara", (0.36, 0.33, 0.27), 0.8), 0, pai=b, ry=45 * s + 12)
    nz = [(-0.021, 0.155), (0.025, 0.152), (0.004, 0.188)]; malha("nariz", [(px, fr2(px, pz) - 0.007, pz) for px, pz in nz], [(0, 1, 2)], pano("nariz_j", (0.085, 0.060, 0.050), 0.6, 120, 0.2), False, c)
    bo = [(-0.090, 0.108), (-0.052, 0.098), (0.0, 0.101), (0.048, 0.116), (0.100, 0.158)]; tubo([(px, fr2(px, pz) - 0.004, pz) for px, pz in bo], 0.0068, fio, c, "boca", res=5)
    for k, (q, h, tb) in enumerate(((0.06, 0.017, -0.3), (0.21, 0.026, 0.15), (0.34, 0.019, 0.4), (0.52, 0.029, -0.1), (0.63, 0.016, -0.5), (0.80, 0.024, 0.25), (0.95, 0.018, -0.2))):                           # pontos desiguais, cada um para um lado
        w = q * (len(bo) - 1); i = min(len(bo) - 2, int(w)); f = w - i; px, pz = bo[i][0] + (bo[i + 1][0] - bo[i][0]) * f, bo[i][1] + (bo[i + 1][1] - bo[i][1]) * f; tubo([(px - tb * h, fr2(px, pz - h) - 0.005, pz - h), (px + tb * h, fr2(px, pz + h) - 0.005, pz + h)], 0.0050, fio, c, "ponto_boca", res=1)
    px, pz = bo[0]; tubo([(px, fr2(px, pz) - 0.005, pz), (px - 0.010, fr2(px, pz) - 0.014, pz - 0.035), (px - 0.004, fr2(px, pz) - 0.010, pz - 0.075)], 0.0034, fio, c, "linha_solta", res=3)
    palhas(c, 0.02, -0.03, -0.02, (0.3, -0.8, -0.2), 18, 0.10, 0.7, 9)
    # chapéu
    ch = vazio(0.0, 0.020, 0.318, 0, "chapeu", c); ch.rotation_euler = (rad(-13), rad(8), 0); rn = random.Random(14); den = [rn.uniform(0, 1) for _ in range(72)]

    def aba(u, v):
        a = 2 * math.pi * u; k = u * 72; i = int(k) % 72; d = den[i] * (1 - (k - int(k))) + den[(i + 1) % 72] * (k - int(k)); fim = 0.300 + 0.020 * math.sin(a * 3 + 1) - 0.030 * d ** 3 - 0.075 * math.exp(-((a - 4.05) / 0.16) ** 2); r = 0.128 + (fim - 0.128) * v; z = 0.022 * math.sin(a * 2 + 0.6) * v - 0.055 * v ** 1.7 - 0.030 * v * math.cos(a + 1.4); return (r * math.cos(a), r * math.sin(a) * 0.96, z)
    grade("aba", 144, 12, aba, pal, ch, 0.006)

    def copa(u, v):
        a = 2 * math.pi * u; t_ = v * 1.35; r = 0.134 - 0.016 * min(1, t_) if t_ < 1 else 0.118 * max(0.0, 1 - (t_ - 1) / 0.35) ** 0.8; z = 0.135 * min(1, t_) + (0.012 * math.sin(math.pi * (t_ - 1) / 0.7) if t_ > 1 else 0); z -= 0.038 * math.exp(-((r * math.cos(a) - 0.03) ** 2 + (r * math.sin(a)) ** 2 * 0.35) / 0.0028) * (t_ > 0.9); return (r * math.cos(a) * 1.02, r * math.sin(a) * 1.06, z - 0.004)
    grade("copa", 64, 22, copa, pal, ch, 0.005); grade("fita", 48, 3, lambda u, v: (0.1385 * math.cos(2 * math.pi * u) * 1.02, 0.1385 * math.sin(2 * math.pi * u) * 1.06, 0.004 + 0.036 * v), liso("fita_j", (0.030, 0.026, 0.026), 0.8), ch); palhas(ch, 0.24, -0.12, -0.05, (0.8, -0.5, -0.4), 9, 0.10, 0.35, 11, 0.004); palhas(ch, -0.15, -0.22, -0.055, (-0.4, -0.8, -0.35), 7, 0.08, 0.4, 12, 0.004)
    N["espantalho"] = g; N.update(esp_estaca=e, esp_tronco=t, esp_braco_d=be, esp_braco_e=bd, esp_antebraco_e=an, esp_cabeca=c, esp_olhos=ol, esp_chapeu=ch)


# ── lado esquerdo: tanque, regador, cruzes, árvore, banco ─────────
def tanque(N):
    """Tanque de lavar roupa, de cimento: o esfregador de frisos de um lado, a bacia funda do outro, a torneira num cano em pé atrás."""
    x, y = TANQUE; g = vazio(x, y, altura(x, y) - 0.01, 21, "tanque"); g.scale = (0.90, 0.90, 0.90); cm = textura("cimento_t", "plastered_wall_04", 1.3, (1.02, 1.00, 0.95), rel=1.8, sujeira=0.62, suj_esc=2.4, mundo=False); W, D, H, e = 1.34, 0.62, 0.90, 0.065; z0 = 0.46
    for s in (-1, 1): caixa(0.27, 0.50, z0 + 0.02, s * 0.47, 0.02, 0, cm, 0.012, pai=g)
    caixa(W, D, 0.06, 0, 0, z0, cm, 0.010, pai=g); caixa(W, e, H - z0, 0, -D / 2 + e / 2, z0, cm, 0.016, pai=g); caixa(W, e, H - z0 + 0.15, 0, D / 2 - e / 2, z0, cm, 0.016, pai=g); [caixa(e, D - 0.04, H - z0 - 0.004, s * (W / 2 - e / 2), 0, z0, cm, 0.014, pai=g) for s in (-1, 1)]; caixa(e, D - 0.06, H - z0 - 0.015, -0.03, 0, z0, cm, 0.012, pai=g)
    xa, xb = -W / 2 + e, -0.03 - e / 2; grade("esfregador", 6, 88, lambda u, v: (xa + (xb - xa) * u, -D / 2 + e + (D - 2 * e) * v, 0.862 - 0.085 * v + 0.0125 * abs(math.sin(v * math.pi * 9)) ** 0.7), cm, g)
    ag = plano(W / 2 - 0.05, D - 2 * e + 0.01, 0.305, 0, 0.700, agua(), 0, 0, g, "agua_tanque"); N["agua_tanque"] = ag
    ga = liso("cano_velho", (0.085, 0.082, 0.076), 0.5, 0.3, brilho=0.5); tubo([(0.12, D / 2 + 0.030, -0.05), (0.12, D / 2 + 0.032, 0.6), (0.12, D / 2 + 0.028, 1.32)], 0.021, ga, g, "cano", res=3); bola(0.031, 0.12, D / 2 + 0.028, 1.32, ga, pai=g, seg=14); caixa(0.10, 0.012, 0.030, 0.12, D / 2 + 0.006, 0.93, ga, 0.002, pai=g)
    t = vazio(0.12, D / 2 + 0.028, 1.32, 56, "torneira", g); t.scale = (1.35, 1.35, 1.35); la = liso("latao_t", (0.115, 0.095, 0.060), 0.35, 0.4, brilho=0.7); torno([(0.017, 0), (0.017, 0.055), (0.027, 0.060), (0.027, 0.105), (0.020, 0.112), (0.018, 0.150)], 0, 0, 0, la, 16, t, rx=90); tubo([(0, -0.140, 0), (0, -0.185, 0.0), (0, -0.200, -0.020), (0, -0.202, -0.075)], 0.0165, la, t, "bica", res=5); torno([(0.0205, -0.012), (0.0205, 0.004)], 0, -0.202, -0.072, la, 14, t); torno([(0.012, 0), (0.012, 0.050), (0.016, 0.052), (0.016, 0.060)], 0, -0.083, 0.02, la, 14, t)
    rg = vazio(0, -0.083, 0.078, 24, "registro", t); caixa(0.105, 0.020, 0.016, 0, 0, 0, la, 0.006, pai=rg); [bola(0.0145, s * 0.052, 0, 0.008, la, pai=rg, seg=10) for s in (-1, 1)]; N["torneira"], N["registro"] = t, rg
    pn = pano("pano_tanque", (0.62, 0.60, 0.55), 0.5, 140, 0.25); rnd = random.Random(4); fa = [rnd.uniform(0, 6.28) for _ in range(4)]

    def panos(u, v):
        s = v * 0.62; px = -0.12 + (u - 0.5) * 0.36 * (1 + 0.10 * math.sin(v * 5 + fa[0])); on = 0.016 * math.sin(u * 15 + fa[1] + 2 * v) * min(1, max(0, s - 0.12) / 0.15)
        if s < 0.16: return (px, -D / 2 + 0.115 - s * 0.75, 0.842 + s * 0.42)
        if s < 0.24: k = (s - 0.16) / 0.08 * math.pi * 0.5; return (px, -D / 2 - 0.004 - 0.018 * math.sin(k), 0.918 - 0.018 * (1 - math.cos(k)) - 0.004)
        return (px, -D / 2 - 0.022 - 0.004 * math.sin(u * 9) - max(0, on) - 0.004, 0.896 - (s - 0.24) + 0.030 * math.sin(u * 4 + fa[2]) * v)
    p = vazio(0, 0, 0, 0, "pano_tanque", g); grade("pano", 34, 40, panos, pn, p, 0.005); N["pano_tanque"] = p; sb = vazio(0.02, D / 2 - 0.033, H + 0.152, 12, "sabao", g); caixa(0.135, 0.058, 0.045, 0, 0, 0, liso("sabao_j", (0.60, 0.56, 0.42), 0.5), 0.010, pai=sb); N["sabao"] = sb
    N["tanque"] = g; r = vazio(*REGADOR, altura(*REGADOR), 128, "regador"); modelo("watering_can_metal_01", 0, 0, 0, 0, esc=1.5, pai=r, tom=1.5); N["regador"] = r


def cruz_j(x, y, h, rz, cai, col, semente):
    """Cruz de duas ripas amarradas, com a terra ainda um pouco alta e pedras em volta."""
    g = vazio(x, y, altura(x, y), rz, "cruz_bicho"); c = vazio(0, 0, 0, 0, "cruz", g); c.rotation_euler = (rad(cai[0]), rad(cai[1]), 0); w = 0.062; tabuas("ripas_cruz", [T(0, 0, -0.10, w, 0.024, h + 0.10, col, p=(0, 0, 0.012)), T(-h * 0.30, -0.024, h * 0.67, w, 0.022, h * 0.60, col + 1, (0, 90, 0), v0=0.4)], c, mad_tabua(0.42))
    co = pano("corda_j", (0.44, 0.38, 0.27), 0.8, 200, 0.3); [tubo([(s * 0.036, -0.040, h * 0.67 - 0.036), (0, -0.044, h * 0.67), (-s * 0.036, -0.040, h * 0.67 + 0.036)], 0.0065, co, c, "amarra", res=3) for s in (-1, 1)]
    rnd = random.Random(semente); f0 = rnd.uniform(0, 6); grade("monte", 26, 20, lambda u, v: ((u - 0.5) * 0.42, -0.28 + (v - 0.5) * 0.58, -0.045 + 0.135 * max(0.0, 1 - ((2 * u - 1) ** 2 + (2 * v - 1) ** 2) * (1 + 0.5 * noise.noise((u * 3, v * 3, f0 + 5)))) ** 0.8 + 0.026 * noise.noise((u * 8, v * 11, f0)) + 0.012 * noise.noise((u * 21, v * 27, f0))), textura("terra_horta", "excavated_soil_wall", 1.1, (0.92, 0.88, 0.84), rel=3.0, rugos=1.0), g, 0.0, False); pe = textura("pedra_j", "old_stone_wall", 0.8, (1.25, 1.22, 1.16), rel=0.8, mundo=False)
    for k in range(11): a = 2 * math.pi * k / 11 + rnd.uniform(-0.1, 0.1); r = rnd.uniform(0.036, 0.055); b = bola(r, 0.215 * math.cos(a), -0.28 + 0.300 * math.sin(a), r * 0.30, pe, sx=rnd.uniform(0.9, 1.25), sy=rnd.uniform(0.8, 1.1), sz=0.68, pai=g, seg=10); b.rotation_euler[2] = rnd.uniform(0, 3)
    g["cruz"] = 1; return g


def arvore_j(N):
    """A árvore pelada do quintal: tronco torto com um oco escuro virado para a casa, e a galhada aberta contra o céu."""
    ax, ay = ARVORE; cu = bpy.data.curves.new("arvore", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1.0; cu.bevel_resolution = 4; cu.resolution_u = 4; rnd = random.Random(27)

    def linha(pts):
        s = cu.splines.new("NURBS"); s.points.add(len(pts) - 1)
        for q, (c, ra) in zip(s.points, pts): q.co = (*c, 1); q.radius = ra
        s.use_endpoint_u = True; s.order_u = 3

    def ramo(p, d, r, comp, niv, seg=6, sobe=0.10):
        pts = [(p.copy(), r)]
        for i in range(seg):
            d = (d + Vector((rnd.gauss(0, 0.20), rnd.gauss(0, 0.20), rnd.gauss(sobe, 0.13)))).normalized(); p = p + d * comp / seg; r2 = r * (1 - 0.70 * (i + 1) / seg); pts.append((p.copy(), max(r2, 0.0055)))
            if niv < 3 and i >= 1 and rnd.random() < (0.90, 0.80, 0.55)[niv]: e = (d + Vector((rnd.gauss(0, 0.80), rnd.gauss(0, 0.80), rnd.gauss(0.10, 0.40)))).normalized(); ramo(p.copy(), e, max(0.007, r2 * rnd.uniform(0.48, 0.70)), comp * rnd.uniform(0.42, 0.68), niv + 1, 5)
        linha(pts)
    o = Vector((0, 0, 0)); tr = [(o + Vector((0.02, 0, -0.25)), 0.40), (o + Vector((0, 0, 0.02)), 0.335), (o + Vector((-0.02, 0.0, 0.35)), 0.255), (o + Vector((0.02, 0.0, 0.95)), 0.225), (o + Vector((0.12, 0.02, 1.55)), 0.215), (o + Vector((0.20, 0.02, 2.05)), 0.190), (o + Vector((0.24, 0.0, 2.45)), 0.150)]; linha(tr)
    for a, inc, comp, r, h in ((172, 0.62, 2.5, 0.120, 1.95), (20, 0.70, 2.9, 0.125, 2.15), (255, 0.95, 2.1, 0.100, 2.30), (330, 1.15, 2.5, 0.105, 2.38), (95, 1.0, 2.2, 0.095, 2.25)): b = o + Vector((0.05 + 0.085 * (h - 1.2), 0.01, h)); ramo(b, Vector((math.cos(rad(a)), math.sin(rad(a)), inc)).normalized(), r, comp, 0, 7)
    for a in (0.5, 1.9, 3.0, 4.1, 5.4): linha([(o + Vector((math.cos(a) * d, math.sin(a) * d, z)), r) for d, z, r in ((0.10, 0.34, 0.13), (0.30, 0.10, 0.125), (0.52, 0.0, 0.085), (0.80, -0.07, 0.04))])
    ob = bpy.data.objects.new("arvore", cu); bpy.context.scene.collection.objects.link(ob); ob.location = (ax, ay, 0); ob.scale = (0.90, 0.90, 0.84); cu.materials.append(textura("casca_j", "brown_planks_03", 0.42, (1.02, 0.98, 0.92), rel=3.0, mundo=False, rugos=1.0)); N["arvore"] = ob
    # o oco
    g = vazio(ax + 0.040, ay - 0.185, 1.00, 24, "oco"); g.rotation_euler[0] = rad(-4); torno([(0.150, 0.0), (0.150, 0.002), (0.001, 0.003)], 0, 0, 0, M("breu"), 26, g, rx=90).scale = (0.62, 1.0, 1.0); lab = [(0.62 * 0.158 * math.cos(2 * math.pi * k / 18) * (1 + 0.07 * math.sin(k * 2.3)), -0.004, 0.158 * math.sin(2 * math.pi * k / 18) * (1 + 0.06 * math.sin(k * 1.7))) for k in range(18)]; tubo(lab, 0.030, cu.materials[0], g, "labio", True, 4); N["oco"] = g
    b = vazio(*BANCO, altura(*BANCO), 9, "banco_j"); mad = madeira("vara_j", (0.24, 0.21, 0.17), (0.11, 0.095, 0.075), rugos=0.95); cer = madeira("cerne_j", (0.48, 0.39, 0.27), (0.32, 0.25, 0.17), rugos=0.9)
    for s in (-1, 1): torno([(0.165, -0.10), (0.158, 0.05), (0.150, 0.385)], s * 0.47, 0, 0, mad, 22, b); torno([(0.150, 0.385), (0.001, 0.387)], s * 0.47, 0, 0, cer, 22, b)
    tabuas("assento", [T(-0.76, -0.088, 0.415, 0.168, 0.050, 1.52, 13, (0, 90, 0), v0=0.26), T(-0.74, 0.090, 0.415, 0.168, 0.050, 1.50, 11, (0, 90, 0), v0=0.28)], b); N["banco"] = b


def poste_j(N):
    """Poste de pau com a lâmpada do quintal: braço de ferro, prato esmaltado e o fio que vem da casa."""
    x, y = POSTE; g = vazio(x, y, altura(x, y), 0, "poste_j"); mad = madeira("pau_poste", (0.085, 0.072, 0.058), (0.040, 0.034, 0.027), rugos=0.95); fe = M("ferro"); esm = liso("esmalte_j", (0.66, 0.66, 0.62), 0.35, brilho=0.6); esc = liso("esmalte_f", (0.040, 0.055, 0.045), 0.35, brilho=0.6)
    tubo([(0, 0, -0.35), (0.012, 0, 0.7), (-0.008, 0.006, 1.6), (0.004, 0, 2.62)], 0.056, mad, g, "pau", res=4); tubo([(0.02, 0, 2.28), (0.24, 0, 2.52), (0.58, 0, 2.57), (0.76, 0, 2.52), (0.76, 0, 2.44)], 0.013, fe, g, "braco", res=6); tubo([(0.02, 0, 2.00), (0.20, 0, 2.28), (0.40, 0, 2.54)], 0.009, fe, g, "mao_francesa", res=4)
    b = vazio(0.76, 0, 2.44, 0, "prato", g); b.scale = (1.25, 1.25, 1.25); torno([(0.030, 0.055), (0.034, 0.0), (0.070, -0.016), (0.180, -0.078), (0.186, -0.086)], 0, 0, 0, esc, 30, b); torno([(0.183, -0.087), (0.176, -0.080), (0.068, -0.024), (0.020, -0.010)], 0, 0, 0, esm, 30, b); torno([(0.020, -0.004), (0.022, -0.040), (0.017, -0.046)], 0, 0, 0, fe, 14, b)
    bu = bola(0.034, 0, 0, -0.080, luz_mat("bulbo_quintal", 26, (1.0, 0.82, 0.55)), sz=1.2, pai=b, seg=16); bu.lightgroup = "lamp"; bu.visible_shadow = False
    fio = M("breu"); [torno([(0.018, 0), (0.026, 0.014), (0.018, 0.028), (0.026, 0.042), (0.010, 0.058)], 0.0, s * 0.085, 2.50, liso("louca_j", (0.60, 0.59, 0.55), 0.3), 14, g) for s in (-1, 1)]; caixa(0.05, 0.26, 0.045, 0.0, 0.0, 2.455, mad, 0.004, pai=g)
    [tubo([(0.0, s * 0.085, 2.545), (1.0 + 0.05 * s, -2.8, 2.45), (2.2 + 0.10 * s, -6.9, 3.35)], 0.0055, fio, g, "fio", res=12) for s in (-1, 1)]; tubo([(0.0, 0.085, 2.545), (0.10, 0.06, 2.60), (0.34, 0.0, 2.565), (0.60, 0, 2.585), (0.76, 0, 2.53)], 0.0045, fio, g, "rabicho", res=6)
    N["poste"], N["prato_poste"], N["bulbo_poste"] = g, b, bu


# ── fundo: a casinha ──────────────────────────────────────────────
def casinha(N):
    """A privada velha do quintal: caixa alta de tábua, telhado de duas águas e um coração furado na porta."""
    x, y = CASINHA; g = vazio(x, y, altura(x, y), -9, "casinha"); W, D, H, P = 1.22, 1.16, 1.92, 2.46; rnd = random.Random(44); L = []; pl = 0.72; n = 8
    for s in (-1, 1):
        for k in range(n): w = D / n; L.append(T(s * W / 2, -D / 2 + w * (k + 0.5), -0.05, w - 0.006, 0.022, H + 0.04, rnd.choice((1, 3, 6, 8)), (0, rnd.gauss(0, 0.3), 90)))
    for k in range(n): w = W / n; cx = -W / 2 + w * (k + 0.5); ht = lambda a: P - (P - H) * abs(a) / (W / 2); L.append(T(cx, D / 2, -0.05, w - 0.006, 0.022, ht(cx) + 0.02, rnd.choice((1, 3, 6, 8)), p=(ht(cx - w / 2) - ht(cx), ht(cx + w / 2) - ht(cx), 0)))
    for s in (-1, 1): w = (W - pl) / 4 - 0.002; [L.append(T(s * (pl / 2 + w * (j + 0.5) + 0.004), -D / 2, -0.05, w - 0.005, 0.024, H - 0.02, (2, 5, 7, 2)[j + (s > 0) * 2])) for j in range(2)]
    for k in range(n): w = W / n; cx = -W / 2 + w * (k + 0.5); ht = lambda a: P - 0.02 - (P - H) * abs(a) / (W / 2); L.append(T(cx, -D / 2 - 0.004, 1.84, w - 0.006, 0.024, ht(cx) - 1.84, (5, 2, 7, 5, 2, 7, 5, 2)[k], p=(ht(cx - w / 2) - ht(cx), ht(cx + w / 2) - ht(cx), 0), v0=0.5))
    L.append(T(-W / 2 - 0.03, -D / 2 - 0.024, 1.835, 0.085, 0.024, W + 0.06, 11, (0, 90, 0), v0=0.3)); L += [T(s * (pl / 2 + 0.034), -D / 2 - 0.022, -0.02, 0.060, 0.022, 1.83, 4) for s in (-1, 1)]; tabuas("paredes", L, g); L = []; inc = math.degrees(math.atan2(P - H, W / 2)); ag = math.hypot(W / 2, P - H) + 0.17
    for s in (-1, 1):
        for k in range(6): d = ag * (k + 0.5) / 6; a = rad(inc); L.append(T(s * (d - 0.02) * math.cos(a), D / 2 + 0.13, P + 0.035 - d * math.sin(a) + 0.014, ag / 6 + 0.030, 0.020, D + 0.30, rnd.choice((0, 4, 9, 6)), (90, s * (inc - 3), 0), v0=0.25))
    # as tábuas do telhado correm da frente para o fundo
    tabuas("telhado", L, g); caixa(0.13, D + 0.34, 0.03, 0, -0.01, P + 0.048, madeira("vara_j", (0.24, 0.21, 0.17), (0.11, 0.095, 0.075), rugos=0.95), 0.006, pai=g); caixa(W - 0.06, 0.44, 0.44, 0, D / 2 - 0.25, 0, mad_tabua(), 0.006, pai=g); torno([(0.14, 0), (0.14, 0.003)], 0, D / 2 - 0.27, 0.441, M("breu"), 26, g); caixa(W - 0.04, D - 0.04, 0.02, 0, 0, 0.0, mad_tabua(0.6), 0, pai=g)
    p = vazio(-pl / 2, -D / 2 - 0.016, 0.045, 0, "porta_casinha", g); f = vazio(pl / 2, 0, 0, 0, "folha_casinha", p); furada("porta_coracao", pl - 0.012, 1.775, 0.030, 0, 1.36, _coracao(0.140), f, 10); fe = M("ferro")
    for z in (0.30, 1.02): caixa(0.36, 0.010, 0.040, -pl / 2 + 0.185, -0.020, z - 0.02, fe, 0.002, pai=f)
    tm = vazio(pl / 2 - 0.10, -0.022, 0.98, 0, "taramela", f); caixa(0.19, 0.022, 0.044, 0.035, -0.008, -0.022, mad_tabua(1.5), 0.006, pai=tm); cil(0.012, 0.03, 0, -0.018, 0, fe, "Y", 10, pai=tm); N["casinha"], N["porta_casinha"], N["taramela"] = g, p, tm


# ── lado direito: galinheiro, cachorro, carrinho, vasos ───────────
def tela(pai, o, u, v, L, H, passo=0.115, r=0.0028, nome="tela"):
    """Tela de arame em losango no retângulo que sai de o: L ao longo de u, H ao longo de v."""
    cu = bpy.data.curves.new(nome, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 0; o, u, v = Vector(o), Vector(u), Vector(v)
    for s in (1, -1):
        c = -H if s > 0 else 0.0
        while c < L + (0 if s > 0 else H):
            a, b = max(0.0, c if s > 0 else c - L), min(H, (L - c) if s > 0 else c); a = max(0.0, -c) if s > 0 else max(0.0, c - L)
            if b - a > 0.01:
                q = cu.splines.new("POLY"); q.points.add(1)
                for pt, h in zip(q.points, (a, b)): pt.co = (*(o + u * (c + h if s > 0 else c - h) + v * h), 1)
            c += passo
    ob = bpy.data.objects.new(nome, cu); bpy.context.scene.collection.objects.link(ob); cu.materials.append(liso("arame_j", (0.30, 0.30, 0.29), 0.5, 0.3)); ob.parent = pai; return ob


def galinha(x, y, z, rz, pose=0, cor=0, pai=None):
    """Galinha empoleirada, com os pés em (x, y, z) e a frente em −Y. pose 0 = atenta, 1 = encolhida dormindo, 2 = pescoço esticado."""
    g = vazio(x, y, z, rz, "galinha", pai); c = vazio(0, 0, 0, 90, "corpo_gal", g); pe = pano("pena_%d" % cor, ((0.66, 0.64, 0.59), (0.50, 0.46, 0.40), (0.60, 0.59, 0.56))[cor], 0.8, 45, 0.30); am = liso("crista", (0.115, 0.018, 0.014), 0.6); bi = liso("bico", (0.40, 0.30, 0.13), 0.5); pt = liso("pata", (0.34, 0.25, 0.11), 0.7)
    corpo = [(0.185, 0.262, 0.020, 0.018), (0.150, 0.240, 0.058, 0.052), (0.080, 0.190, 0.098, 0.086), (0.000, 0.158, 0.114, 0.100), (-0.075, 0.172, 0.104, 0.090)]
    if pose == 1: corpo += [(-0.115, 0.220, 0.080, 0.074), (-0.118, 0.262, 0.056, 0.054), (-0.112, 0.292, 0.043, 0.042), (-0.120, 0.318, 0.032, 0.031), (-0.140, 0.328, 0.012, 0.012)]; hx, hz = -0.122, 0.300
    else: k = 0.05 if pose == 2 else 0.0; corpo += [(-0.120, 0.228, 0.070, 0.063), (-0.132 - k * 0.3, 0.282 + k * 0.3, 0.046, 0.043), (-0.136 - k * 0.8, 0.330 + k * 0.8, 0.035, 0.034), (-0.146 - k, 0.362 + k, 0.034, 0.032), (-0.162 - k, 0.378 + k, 0.020, 0.020), (-0.170 - k, 0.380 + k, 0.006, 0.006)]; hx, hz = -0.150 - k, 0.360 + k
    _corpo(c, corpo, pe, 18, "corpo_g"); [bola(0.105, 0.035, s * 0.083, 0.185, pe, sx=1.18, sy=0.30, sz=0.66, pai=c, seg=16) for s in (-1, 1)]; V, F = [], []
    for k in range(7):                                                                   # rabo em leque
        a = rad(62 - 12 * abs(k - 3)); l = (k - 3) * 0.020; b = len(V); R = 0.17 - 0.012 * abs(k - 3); V += [(0.125, l * 0.5, 0.225), (0.150, l * 0.5 + 0.010, 0.262), (0.125 + R * math.cos(a) * 0.75, l * 1.3 + 0.018, 0.235 + R * math.sin(a) * 0.9), (0.125 + R * math.cos(a), l * 1.6, 0.235 + R * math.sin(a)), (0.125 + R * math.cos(a) * 0.85, l * 1.3 - 0.018, 0.225 + R * math.sin(a) * 0.70)]; F.append((b, b + 1, b + 2, b + 3, b + 4))
    malha("rabo", V, F, pe, False, c); cz = hz + 0.020; malha("crista", [(hx - 0.030, 0.0, cz), (hx - 0.028, 0, cz + 0.030), (hx - 0.012, 0, cz + 0.016), (hx - 0.004, 0, cz + 0.042), (hx + 0.010, 0, cz + 0.018), (hx + 0.022, 0, cz + 0.034), (hx + 0.034, 0, cz + 0.004), (hx + 0.020, 0, cz - 0.012)], [tuple(range(8))], am, False, c).modifiers.new("e", "SOLIDIFY").thickness = 0.010
    torno([(0.013, 0), (0.008, 0.014), (0.001, 0.032)], hx - 0.030, 0, hz + 0.006, bi, 10, c, ry=-100); bola(0.012, hx - 0.026, 0, hz - 0.024, am, sz=1.6, sx=0.6, pai=c, seg=8); [bola(0.0065, hx - 0.012, s * 0.030, hz + 0.012, M("breu"), pai=c, seg=8) for s in (-1, 1)]
    for s in (-1, 1): tubo([(0.0, s * 0.045, 0.085), (0.002, s * 0.045, 0.040), (-0.004, s * 0.045, 0.012)], 0.0095, pt, c, "perna", res=2); [tubo([(-0.004, s * 0.045, 0.012), (-0.030, s * 0.045 + d, 0.012), (-0.042, s * 0.045 + d * 1.4, -0.010)], 0.0060, pt, c, "dedo", res=2) for d in (-0.016, 0, 0.016)]
    return g


def galinheiro(N):
    """Galinheiro de tábua e tela, telhado de zinco, com três galinhas no poleiro."""
    x, y = GALINHEIRO; g = vazio(x, y, altura(x, y), -5, "galinheiro"); W, D, HF, HB = 2.34, 1.36, 1.72, 1.46; rnd = random.Random(52); L = []; px = -W / 2 + 0.86
    for a, b, h in ((-W / 2, -D / 2, HF), (px, -D / 2, HF), (W / 2, -D / 2, HF), (-W / 2, D / 2, HB), (W / 2, D / 2, HB)): L.append(T(a, b, -0.12, 0.078, 0.078, h + 0.12, 11))
    n = 15
    for k in range(n): w = W / n; L.append(T(-W / 2 + w * (k + 0.5), D / 2 + 0.05, -0.05, w - 0.008, 0.020, HB + 0.03, rnd.choice((0, 1, 4, 9))))
    n = 9
    for k in range(n): w = D / n; b = -D / 2 + w * (k + 0.5); h = HF + (HB - HF) * (b + D / 2) / D; L.append(T(W / 2 + 0.05, b, -0.05, w - 0.008, 0.020, h + 0.05, rnd.choice((2, 3, 6, 8)), (0, 0, 90)))
    for k in range(2): z = 0.10 + 0.185 * k; L += [T(px - 0.03, -D / 2 - 0.05, z, 0.175, 0.020, W / 2 - px + 0.07, (5, 7)[k], (0, 90, 0), v0=0.28), T(-W / 2 - 0.05, -D / 2 - 0.04, z, 0.175, 0.020, D + 0.08, (2, 6)[k], (-90, 90, 0), v0=0.28)]
    L += [T(-W / 2 - 0.06, -D / 2 - 0.048, HF - 0.04, 0.085, 0.026, W + 0.12, 12, (0, 90, 0), v0=0.28), T(px, -D / 2 - 0.045, 1.27, 0.060, 0.022, W / 2 - px, 11, (0, 90, 0), v0=0.3)]; tabuas("tabuas_gal", L, g)
    tela(g, (px + 0.04, -D / 2 - 0.036, 0.36), (1, 0, 0), (0, 0, 1), W / 2 - px - 0.08, HF - 0.42); tela(g, (-W / 2 - 0.036, -D / 2 + 0.04, 0.36), (0, 1, 0), (0, 0, 1), D - 0.08, HB - 0.40)
    zi = textura("zinco_j", "worn_plaster_wall", 1.5, (1.30, 1.30, 1.28), rel=0.5, sujeira=0.70, suj_esc=1.6, mundo=False, rugos=0.5)
    for k in range(3):                                                                   # três folhas de zinco, uma por cima da outra
        a = -W / 2 - 0.16 + k * (W + 0.10) / 3; b = a + (W + 0.10) / 3 + 0.14; h = 0.055 + 0.010 * k; o = grade("zinco", 128, 8, lambda u, v: (a + (b - a) * u, -D / 2 - 0.24 + (D + 0.42) * v, HF + h + 0.09 + (HB - HF) / D * ((D + 0.42) * v - 0.24) + 0.019 * math.sin((a + (b - a) * u) * 2 * math.pi / 0.098) + 0.008 * math.sin(v * 5 + k)), zi, g, 0.004); o.name = "zinco"
    for a, b, r in ((-0.55, -0.12, 12), (0.62, 0.20, -20)): caixa(0.24, 0.115, 0.075, a, b, HF + 0.175 + (HB - HF) / D * (b + D / 2), liso("tijolo_j", (0.33, 0.17, 0.11), 0.95), 0.008, rz=r, pai=g)
    mp = madeira("vara_j", (0.24, 0.21, 0.17), (0.11, 0.095, 0.075), rugos=0.95); zp, yp = 0.60, -0.25; tubo([(-W / 2 + 0.02, yp, zp), (0, yp + 0.01, zp - 0.012), (W / 2 + 0.03, yp, zp)], 0.030, mp, g, "poleiro", res=3)
    N["galinhas"] = [galinha(-0.02, yp + 0.005, zp + 0.016, 52, 0, 0, g), galinha(0.46, yp + 0.006, zp + 0.016, -12, 1, 2, g), galinha(0.89, yp + 0.004, zp + 0.018, -70, 2, 0, g)]
    grade("palha_chao", 40, 24, lambda u, v: ((u - 0.5) * (W - 0.10), (v - 0.5) * (D - 0.02), 0.035 + 0.030 * noise.noise((u * 8, v * 6, 3))), textura("palha_gal", "withered_grass", 0.7, (0.85, 0.76, 0.50), rel=2.0, mundo=False), g, 0, False); palhas(g, 0.4, -0.35, 0.03, (0, 0, 0.2), 60, 0.30, 1.0, 8, 0.006)
    p = vazio(-W / 2 + 0.045, -D / 2 - 0.052, 0.05, 0, "porta_galinheiro", g); w, h = px + W / 2 - 0.085, 1.56; L = [T(0.035, 0, 0, 0.070, 0.024, h, 12), T(w - 0.035, 0, 0, 0.070, 0.024, h, 14)] + [T(0.07, 0, z, 0.070, 0.024, w - 0.14, 13, (0, 90, 0), v0=0.35) for z in (0.035, 0.72, h - 0.035)] + [T(0.07, 0.004, z, 0.130, 0.018, w - 0.14, (5, 7)[k], (0, 90, 0), v0=0.35) for k, z in enumerate((0.135, 0.270))]; tabuas("porta_gal", L, p)
    tela(p, (0.07, 0.012, 0.33), (1, 0, 0), (0, 0, 1), w - 0.14, h - 0.40); t = vazio(w - 0.03, -0.018, 0.80, 0, "tramela_gal", p); caixa(0.17, 0.020, 0.040, 0.030, -0.008, -0.02, mad_tabua(1.6), 0.005, pai=t); N["galinheiro"], N["porta_galinheiro"] = g, p


def _elos(pontos, passo=0.054, e=1.0):
    """Corrente de ferro ao longo de um caminho: elos de verdade, um deitado para cada lado."""
    P = [Vector(p) for p in pontos]; V, F = [], []; T_ = [0.0]
    for a, b in zip(P, P[1:]): T_.append(T_[-1] + (b - a).length)

    def em_(s):
        i = max(0, min(len(P) - 2, sum(t <= s for t in T_) - 1)); return P[i].lerp(P[i + 1], (s - T_[i]) / max(1e-6, T_[i + 1] - T_[i]))
    n = int(T_[-1] / passo); L, W, r, na, nb = 0.036 * e, 0.0205 * e, 0.0062 * e, 14, 6
    for k in range(n):
        c = em_((k + 0.5) * passo); d = (em_(min(T_[-1], (k + 1) * passo)) - em_(k * passo)).normalized(); s = d.cross(Vector((0, 0, 1))); s = s.normalized() if s.length > 0.1 else Vector((1, 0, 0)); up = s.cross(d); a = rad(48 if k % 2 else -42); l = s * math.cos(a) + up * math.sin(a); m = d.cross(l); b = len(V)
        for i in range(na):
            t = 2 * math.pi * i / na; ct, st = math.cos(t), math.sin(t); q = c + d * ((L - W) * (1 if ct > 0.01 else (-1 if ct < -0.01 else 0)) + W * ct) + l * W * st; fora = d * ct + l * st
            for j in range(nb): u = 2 * math.pi * j / nb; V.append(tuple(q + fora * r * math.cos(u) + m * r * math.sin(u)))
        F += [(b + i * nb + j, b + i * nb + (j + 1) % nb, b + ((i + 1) % na) * nb + (j + 1) % nb, b + ((i + 1) % na) * nb + j) for i in range(na) for j in range(nb)]
    return V, F


def cachorro(N):
    """A casinha do cachorro: a porta em arco escura, a corrente largada no chão até a coleira vazia, a tigela."""
    x, y = CAO; g = vazio(x, y, altura(x, y), -34, "casinha_cao"); W, D, H, P = 0.84, 0.98, 0.56, 0.97; z0 = 0.07; rnd = random.Random(61); L = [T(s * 0.30, -D / 2 - 0.02, 0.035, 0.07, 0.07, D + 0.04, 3, (-90, 0, 0), v0=0.3) for s in (-1, 1)]
    furada("frente_cao", W, H, 0.024, 0, 0.245, _arco(0.40, 0.47), g, 11).location = (0, -D / 2, z0); tubo([(0.215 * math.cos(a), -D / 2 - 0.016, z0 + 0.275 + 0.215 * math.sin(a)) for a in [math.pi * k / 12 for k in range(13)]], 0.014, madeira("vara_j", (0.24, 0.21, 0.17), (0.11, 0.095, 0.075), rugos=0.95), g, "aro_cao", res=3); [caixa(0.030, 0.020, 0.27, s * 0.215, -D / 2 - 0.018, z0 + 0.01, madeira("vara_j"), 0.004, pai=g) for s in (-1, 1)]
    for s in (-1, 1): L += [T(s * W / 2, -D / 2 + 0.012, z0 + H / 6 + H / 3 * k, H / 3 - 0.006, 0.022, D - 0.024, rnd.choice((11, 12, 14)), (-90, 90, 0), v0=0.28) for k in range(3)]
    n = 6; ht = lambda a: P - z0 - H - (P - z0 - H) * abs(a) / (W / 2)
    for yy in (-D / 2, D / 2):
        for k in range(n): w = W / n; cx = -W / 2 + w * (k + 0.5); L.append(T(cx, yy, z0 + H, w - 0.005, 0.022, max(0.004, ht(cx)), (12, 10, 13, 14, 11, 12)[k], p=(ht(cx - w / 2) - ht(cx), ht(cx + w / 2) - ht(cx), 0.0), v0=0.5))
    for k in range(n): w = W / n; L.append(T(-W / 2 + w * (k + 0.5), D / 2, z0, w - 0.005, 0.022, H, rnd.choice((1, 3, 6))))
    L += [T(-W / 2 + 0.02 + (W - 0.04) / 5 * (k + 0.5), -D / 2 + 0.02, z0, (W - 0.04) / 5 - 0.004, 0.020, D - 0.04, 3, (-90, 0, 0), v0=0.3) for k in range(5)]; tabuas("tabuas_cao", L, g); L = []; inc = math.degrees(math.atan2(P - z0 - H, W / 2)); ag = math.hypot(W / 2, P - z0 - H) + 0.11
    for s in (-1, 1):
        for k in range(4): d = ag * (k + 0.5) / 4; a = rad(inc); L.append(T(s * d * math.cos(a), D / 2 + 0.09, P + 0.030 - d * math.sin(a), ag / 4 + 0.024, 0.018, D + 0.20, (0, 4, 9, 1)[k], (90, s * (inc - 4), 0), v0=0.25))
    tabuas("telhado_cao", L, g); caixa(0.10, D + 0.22, 0.022, 0, -0.01, P + 0.036, mad_tabua(0.8), 0.005, pai=g); grade("trapo", 24, 24, lambda u, v: ((u - 0.5) * 0.66, (v - 0.5) * 0.74 + 0.02, z0 + 0.030 + 0.035 * abs(noise.noise((u * 5, v * 5, 1.0)))), pano("trapo_cao", (0.16, 0.13, 0.11), 0.8, 90, 0.4), g)
    fe = liso("ferro_claro", (0.30, 0.30, 0.29), 0.42, 0.35, brilho=0.6); c, s = math.cos(rad(-34)), math.sin(rad(-34)); w_ = lambda a, b: (x + a * c - b * s, y + a * s + b * c); rx, ry = w_(0.345, -D / 2 - 0.030); zr = 0.26; torno([(0.030, 0), (0.030, 0.008), (0.012, 0.010)], 0.345, -D / 2 - 0.012, zr, fe, 14, g, rx=90)
    ko = vazio(rx, ry, zr, 0, "corrente_cao"); cam = [w_(0.345, -0.525), w_(0.335, -0.62), w_(0.18, -0.80), (3.20, 4.50), (3.03, 4.72), (3.15, 4.93), (2.92, 5.04), (2.78, 4.84), (2.90, 4.62)]; pt = [(a - rx, b - ry, (altura(a, b) + 0.016 - zr) if i > 1 else (0.0, -0.17)[i]) for i, (a, b) in enumerate(cam)]; q = []
    for i in range(len(pt) - 1):                                                          # curva macia pelos pontos
        p0, p1, p2, p3 = [Vector(pt[max(0, min(len(pt) - 1, i + k))]) for k in (-1, 0, 1, 2)]
        for j in range(8): t = j / 8; q.append((p1 * 2 + (p2 - p0) * t + (p0 * 2 - p1 * 5 + p2 * 4 - p3) * t * t + (p1 * 3 - p0 - p2 * 3 + p3) * t ** 3) * 0.5)
    v, f = _elos(q + [Vector(pt[-1])], 0.074, 1.50); malha("elos", v, f, fe, True, ko); N["corrente"] = ko
    ex, ey = cam[-1]; cl = vazio(ex - 0.03, ey - 0.11, altura(ex, ey), 20, "coleira"); co = liso("couro_j", (0.060, 0.036, 0.024), 0.6); R = 0.095; grade("couro", 40, 3, lambda u, v: (R * 1.12 * math.cos(2 * math.pi * u), R * math.sin(2 * math.pi * u), 0.004 + 0.034 * v), co, cl, 0.005); caixa(0.034, 0.012, 0.042, 0, -R - 0.004, 0.0, fe, 0.003, pai=cl); N["coleira"] = cl
    ti = vazio(*TIGELA, altura(*TIGELA), 0, "tigela"); ti.scale = (1.12, 1.12, 1.12); torno([(0.095, 0), (0.135, 0.006), (0.128, 0.055), (0.150, 0.062), (0.150, 0.070), (0.120, 0.066), (0.098, 0.018), (0.001, 0.016)], 0, 0, 0, aluminio(), 30, ti); torno([(0.108, 0.036), (0.001, 0.037)], 0, 0, 0, liso("resto_tigela", (0.030, 0.026, 0.022), 0.3, brilho=0.5), 24, ti); N["tigela"] = ti; N["casinha_cao"] = g


def carrinho(N):
    """Carrinho de mão de lata com terra dentro, e a enxada encostada nele, de lâmina para cima."""
    cx, cy, rz = CARRINHO; g = vazio(cx, cy, altura(cx, cy), rz, "carrinho"); g.scale = (0.86, 0.86, 0.86); la = textura("lata_carr", "worn_plaster_wall", 0.9, (1.15, 1.15, 1.13), rel=0.4, sujeira=0.65, suj_esc=4.0, mundo=False, rugos=0.5); fe = liso("tubo_carr", (0.115, 0.115, 0.112), 0.5, 0.2); bo = liso("borracha_j", (0.022, 0.022, 0.022), 0.85); T0 = [(-0.33, -0.50), (0.33, -0.50), (0.33, 0.36), (-0.33, 0.36)]; B0 = [(-0.20, -0.26), (0.20, -0.26), (0.20, 0.22), (-0.20, 0.22)]; zt, zb = 0.60, 0.335
    v = [(*p, zt) for p in T0] + [(*p, zb) for p in B0]; o = malha("cacamba", v, [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (4, 7, 6, 5)], la, False, g); so = o.modifiers.new("e", "SOLIDIFY"); so.thickness = 0.010; so.offset = 0; tubo([(*p, zt) for a, b in zip(T0, T0[1:] + T0[:1]) for p in (a, tuple((p_ + q_) / 2 for p_, q_ in zip(a, b)))], 0.015, la, g, "beira", True, 5)
    for s in (-1, 1): tubo([(s * 0.055, -0.70, 0.185), (s * 0.13, -0.42, 0.265), (s * 0.215, 0.0, 0.318), (s * 0.265, 0.42, 0.40), (s * 0.275, 0.88, 0.545)], 0.0185, fe, g, "varal", res=4); cil(0.026, 0.17, s * 0.2755, 0.82, 0.527, liso("punho_j", (0.030, 0.030, 0.030), 0.7), "Y", 14, pai=g).rotation_euler[0] = rad(90 + 17); tubo([(s * 0.205, 0.06, 0.32), (s * 0.235, 0.20, 0.16), (s * 0.235, 0.23, 0.014), (s * 0.235, 0.05, 0.014)], 0.0165, fe, g, "pe", res=4)
    r = vazio(0, -0.70, 0.185, 0, "roda", g); torno([(0.110, -0.040), (0.160, -0.043), (0.186, -0.022), (0.186, 0.022), (0.160, 0.043), (0.110, 0.040)], 0, 0, 0, bo, 34, r, ry=90); torno([(0.100, -0.0445), (0.112, -0.0415), (0.112, 0.0415), (0.100, 0.0445)], 0, 0, 0, liso("aro_carr", (0.42, 0.42, 0.40), 0.5), 30, r, ry=90); [cil(0.0165, 0.092, 0, 0.068 * math.cos(a), 0.068 * math.sin(a), bo, "X", 12, pai=r) for a in [2 * math.pi * k / 6 for k in range(6)]]; cil(0.030, 0.104, 0, 0, 0, fe, "X", 14, pai=r); cil(0.022, 0.15, 0, 0, 0, fe, "X", 12, pai=r); N["roda"] = r
    te = grade("terra_carr", 26, 26, lambda u, v: ((u - 0.5) * (0.60 - 0.0), -0.49 + 0.84 * v, 0.545 + 0.125 * (math.sin(math.pi * u) * math.sin(math.pi * v)) ** 0.8 + 0.018 * noise.noise((u * 7, v * 7, 5))), textura("terra_horta", "excavated_soil_wall", 1.1, (0.92, 0.88, 0.84), rel=3.0, rugos=1.0), g, 0, False); N["terra_carrinho"] = te; N["carrinho"] = g
    # a enxada: deitada na terra do carrinho, a lâmina do lado da roda e o cabo saindo por trás
    c, q = math.cos(rad(rz)), math.sin(rad(rz)); w_ = lambda a, b: (cx + a * c - b * q, cy + a * q + b * c); ex = vazio(*w_(0.086, 0.877), altura(cx, cy) + 0.578, rz + 4, "enxada"); ex.scale = (0.86, 0.86, 0.86); ex.rotation_euler[0] = rad(87.0); tubo([(0, 0, 0), (0.004, 0.002, 0.5), (0, 0, 0.95), (0, 0, 1.36)], 0.0175, madeira("cabo_j", (0.46, 0.37, 0.24), (0.29, 0.22, 0.14), rugos=0.6), ex, "cabo", res=3); lm = vazio(0, 0, 1.330, 0, "lamina", ex); fl = liso("ferro_enx", (0.34, 0.34, 0.33), 0.45, 0.2, brilho=0.5); torno([(0.030, -0.03), (0.032, 0.03)], 0, 0, 0, fl, 14, lm); w = 0.115
    malha("folha_enx", [(-0.045, 0.0, 0.012), (0.045, 0.0, 0.012), (w, -0.050, -0.040), (w * 1.05, -0.075, -0.185), (-w * 1.05, -0.075, -0.185), (-w, -0.050, -0.040)], [(0, 1, 2, 3, 4, 5)], fl, False, lm).modifiers.new("e", "SOLIDIFY").thickness = 0.008; N["enxada"], N["lamina"] = ex, lm


def vasos(N):
    """Cinco vasos de barro na mureta, cada um com uma planta diferente."""
    y, x0, x1 = 3.00, 1.28, 2.92; g = vazio(nome="mureta_j"); mu = textura("mureta_j", "damaged_plaster", 1.6, (0.92, 0.90, 0.86), rel=1.2, sujeira=0.5, suj_esc=1.6); caixa(x1 - x0, 0.20, 0.235, (x0 + x1) / 2, y, CALC - 0.01, mu, 0.012, pai=g); caixa(x1 - x0 + 0.05, 0.27, 0.045, (x0 + x1) / 2, y, CALC + 0.225, textura("cimento_j", "plastered_wall_04", 1.7), 0.010, pai=g); N["mureta"] = g; z = CALC + 0.27; N["vasos"] = []; rnd = random.Random(71)
    verde, claro, seco = liso("folha_vaso", (0.105, 0.150, 0.075), 0.6), liso("folha_clara", (0.27, 0.33, 0.20), 0.6), liso("galho_vaso", (0.17, 0.135, 0.10), 0.9)
    for k, vx in enumerate((1.44, 1.76, 2.08, 2.40, 2.72)):
        v = vazio(vx, y, z, rnd.uniform(0, 360), "vaso", None); alt = (0.215, 0.195, 0.205, 0.215, 0.195)[k]; modelo("planter_pot_clay", 0, 0, 0, 0, alt=alt, pai=v, tom=1.3); torno([(alt * 0.52, alt * 0.86), (0.001, alt * 0.88)], 0, 0, 0, textura("terra_horta", "excavated_soil_wall", 1.1), 20, v); b = alt * 0.86; p = vazio(0, 0, b, 0, "planta_vaso", v)
        if k == 0:                                                                       # espada-de-são-jorge
            f, bd = liso("espada_f", (0.055, 0.085, 0.045), 0.45, brilho=0.4), liso("espada_b", (0.62, 0.60, 0.36), 0.5)
            for j in range(8):
                a = 2.4 * j; r = 0.012 + 0.045 * j / 7; h = rnd.uniform(0.27, 0.40) * (1.08 - 0.25 * j / 7); inc = 0.05 + 0.26 * j / 7; w0 = rnd.uniform(0.021, 0.027); gi = a + rnd.uniform(-0.5, 0.5); V, F1, F2 = [], [], []
                for i in range(9): s = i / 8; cx, cy = math.cos(a) * (r + inc * h * s ** 1.6), math.sin(a) * (r + inc * h * s ** 1.6); w = w0 * (0.8 + 0.45 * math.sin(math.pi * min(1, s * 0.8 + 0.1))) * (1 - max(0, (s - 0.62) / 0.38) ** 1.7); dx, dy = -math.sin(gi + 0.5 * s), math.cos(gi + 0.5 * s); V += [(cx + dx * w * q, cy + dy * w * q, h * s) for q in (-1, -0.60, 0.60, 1)]
                for i in range(8): u, q = i * 4, i * 4 + 4; F1.append((u + 1, u + 2, q + 2, q + 1)); F2 += [(u, u + 1, q + 1, q), (u + 2, u + 3, q + 3, q + 2)]
                malha("folha", V, F1, f, False, p); malha("beira", V, F2, bd, False, p)
        elif k in (1, 3):                                                                # 1: arruda, moita redonda; 3: galho seco com três folhas
            if k == 1:
                V, F = [], []
                for j in range(330):
                    t, u = rnd.uniform(0, 6.28), rnd.uniform(-0.25, 1); r = 0.145 * rnd.uniform(0.55, 1.0); q = Vector((math.cos(t) * math.sqrt(max(0, 1 - u * u)) * r, math.sin(t) * math.sqrt(max(0, 1 - u * u)) * r, 0.125 + u * r)); n = (q - Vector((0, 0, 0.10))).normalized(); a = n.cross(Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))).normalized(); c = n.cross(a) + n * 0.5; s = rnd.uniform(0.012, 0.020); o = len(V); V += [tuple(q - a * s * 0.6), tuple(q + c * s), tuple(q + a * s * 0.6), tuple(q - c * s)]; F.append((o, o + 1, o + 2, o + 3))
                malha("moita", V, F, claro, False, p); [tubo([(0, 0, 0), (0.02 * math.cos(j), 0.02 * math.sin(j), 0.07), (0.06 * math.cos(j * 2.1), 0.06 * math.sin(j * 2.1), 0.15)], 0.005, seco, p, res=2) for j in range(5)]
            else:
                def gal(a, d, r, c, nv):
                    pts = [a]
                    for _ in range(4): d = (d + Vector((rnd.gauss(0, 0.28), rnd.gauss(0, 0.28), rnd.gauss(0.05, 0.15)))).normalized(); a = a + d * c / 4; pts.append(a)
                    tubo([tuple(q) for q in pts], r, seco, p, "galho", res=3)
                    if nv < 2: [gal(pts[i], (d + Vector((rnd.gauss(0, 0.8), rnd.gauss(0, 0.8), 0.3))).normalized(), r * 0.68, c * 0.62, nv + 1) for i in (2, 3)]
                for a in (0.4, 2.6, 4.5): gal(Vector((0.012 * math.cos(a), 0.012 * math.sin(a), 0)), Vector((math.cos(a) * 0.45, math.sin(a) * 0.45, 1)).normalized(), 0.0075, 0.25, 0)
        elif k == 2:                                                                     # cacto de dois braços
            cc = liso("cacto_j", (0.16, 0.22, 0.13), 0.6); ln = liso("espinho_j", (0.50, 0.50, 0.42), 0.8)

            def col(pts, r):
                P_ = [Vector(q) for q in pts]; n = 14

                def f(u, v): s = v * (len(P_) - 1); i = min(len(P_) - 2, int(s)); c = P_[i].lerp(P_[i + 1], s - i); d = (P_[i + 1] - P_[i]).normalized(); a = d.cross(Vector((0, 1, 0.01))).normalized(); b_ = d.cross(a); an = 2 * math.pi * u; R = r * (1 + 0.13 * math.cos(an * 8)) * min(1.0, (1.04 - v) / 0.16) ** 0.5; q = c + a * R * math.cos(an) + b_ * R * math.sin(an); return tuple(q)
                grade("cacto", 64, n * 2, f, cc, p)
                for j in range(8): tubo([f((j + 0.0) / 8, t) for t in (0.02, 0.3, 0.6, 0.93)], 0.0024, ln, p, "aresta", res=3)
            col([(0, 0, 0), (0, 0, 0.12), (0.004, 0, 0.24), (0, 0, 0.35)], 0.044); col([(0.03, 0, 0.12), (0.088, 0, 0.135), (0.105, 0, 0.18), (0.104, 0, 0.27)], 0.026); col([(-0.03, 0, 0.16), (-0.080, 0, 0.170), (-0.095, 0, 0.21), (-0.094, 0, 0.28)], 0.024)
        else:                                                                            # margaridas
            br, mi = liso("petala_j", (0.72, 0.71, 0.66), 0.7), liso("miolo_j", (0.30, 0.20, 0.05), 0.8)
            for j in range(7):
                a = 2.4 * j; r = 0.035 + 0.075 * (j / 6); h = rnd.uniform(0.17, 0.27); q = Vector((math.cos(a) * r, math.sin(a) * r, h)); tubo([(0.01 * math.cos(a), 0.01 * math.sin(a), 0), (q.x * 0.5, q.y * 0.5, h * 0.6), tuple(q)], 0.0034, verde, p, "talo", res=3); fl = vazio(*q, 0, "flor", p); fl.rotation_euler = (rnd.uniform(-0.45, 0.45) - 0.35 * math.sin(a), 0.35 * math.cos(a), 0); V, F = [], []
                for i in range(10): t = 2 * math.pi * i / 10; o = len(V); V += [(0.008 * math.cos(t), 0.008 * math.sin(t), 0.002), (0.024 * math.cos(t - 0.24), 0.024 * math.sin(t - 0.24), 0.006), (0.037 * math.cos(t), 0.037 * math.sin(t), 0.003), (0.024 * math.cos(t + 0.24), 0.024 * math.sin(t + 0.24), 0.006)]; F.append((o, o + 1, o + 2, o + 3))
                malha("petalas", V, F, br, False, fl); bola(0.0105, 0, 0, 0.005, mi, sz=0.55, pai=fl, seg=10)
            V, F = [], []
            for j in range(70): a, r = rnd.uniform(0, 6.28), rnd.uniform(0.03, 0.115); q = Vector((math.cos(a) * r, math.sin(a) * r, rnd.uniform(0.02, 0.12))); s = rnd.uniform(0.016, 0.028); t = a + rnd.gauss(0, 0.5); o = len(V); V += [tuple(q), tuple(q + Vector((math.cos(t + 0.6) * s * 0.6, math.sin(t + 0.6) * s * 0.6, 0.008))), tuple(q + Vector((math.cos(t) * s * 1.5, math.sin(t) * s * 1.5, 0.004))), tuple(q + Vector((math.cos(t - 0.6) * s * 0.6, math.sin(t - 0.6) * s * 0.6, 0.008)))]; F.append((o, o + 1, o + 2, o + 3))
            malha("folhagem", V, F, verde, False, p)
        N["vasos"].append(v)


# ── o mato e o céu ────────────────────────────────────────────────
def bananeira(x, y, h, semente, pai):
    """Bananeira: o tronco de bainhas e folhas compridas, rasgadas pelo vento, caindo para os lados."""
    rnd = random.Random(semente); g = vazio(x, y, -0.1, rnd.uniform(0, 360), "bananeira", pai); fo = liso("banana_f", (0.085, 0.110, 0.055), 0.5, brilho=0.4); f2 = liso("banana_s", (0.150, 0.125, 0.080), 0.8); ne = liso("banana_n", (0.21, 0.24, 0.13), 0.6); torno([(0.150, 0), (0.125, 0.5), (0.105, h * 0.75), (0.070, h), (0.03, h + 0.15)], 0, 0, 0, textura("banana_t", "excavated_soil_wall", 0.9, (1.9, 1.95, 1.7), rel=1.0, mundo=False), 16, g)
    for k in range(9):
        a = 2.39996 * k + rnd.uniform(-0.3, 0.3); seca = k > 6; L = rnd.uniform(1.5, 2.1) * (0.75 if k < 2 else 1); e = math.radians(rnd.uniform(66, 80) - 6 * k); cai = math.radians(rnd.uniform(85, 125) + (45 if seca else 0)); W = rnd.uniform(0.20, 0.27); r, z = 0.03, h * 0.98 - 0.04 * k; n = 26; P = []
        for i in range(n + 1): s = i / n; P.append(Vector((r, 0, z))); q = e - cai * s ** 1.4; r += math.cos(q) * L / n; z += math.sin(q) * L / n
        ca, sa = math.cos(a), math.sin(a); gi = lambda p: (ca * p.x - sa * p.y, sa * p.x + ca * p.y, p.z); V, F = [], []
        for lado in (-1, 1):
            i = 3
            while i < n:                                                                 # cada tira rasgada cai um tanto diferente
                j = min(n, i + rnd.choice((1, 2, 2, 3, 4))); q = rnd.uniform(0.05, 0.75) + (0.7 if seca else 0); b = len(V)
                for m in range(i, j + 1): s = m / n; w = W * math.sin(math.pi * min(1, 0.06 + 0.94 * s) ** 0.72) ** 0.7 * (1.0 if m < j else 0.93); p = P[m]; V += [gi(p), gi(p + Vector((0.02, lado * w * 0.55 * math.cos(q * 0.5), 0.05 * w - w * 0.55 * math.sin(q * 0.5)))), gi(p + Vector((0.05, lado * w * (0.5 * math.cos(q * 0.5) + 0.5 * math.cos(q)), -w * (0.45 * math.sin(q * 0.5) + 0.55 * math.sin(q)))))]
                for m in range(j - i): F += [(b + 3 * m + t, b + 3 * m + t + 1, b + 3 * m + t + 4, b + 3 * m + t + 3) for t in (0, 1)]
                i = j
        malha("folha_ban", V, F, f2 if seca else fo, False, g); tubo([gi(p) for p in P[::4]], 0.013, ne, g, "nervura", res=3)
    return g


def fundo(N):
    """Depois da cerca: a linha escura do mato, em volta de tudo, e os ciprestes da rua que deu nome ao lugar."""
    g = vazio(nome="papel_mata"); mt = foto_mat("mata_j", r7("mata"), None, "UV", "FLAT", 0.55, 1.0, alfa="canal"); ci = [foto_mat("cipreste_%d" % k, r7("cipreste_%d" % k), None, "UV", "FLAT", 0.60, 1.0, alfa="canal") for k in range(3)]; cx, cy, _ = CAM["pos"]

    def cartao(m, az, R, larg, alt, u0=0.0, u1=1.0, z=-0.2):
        """Folha de árvores pintadas, de pé, virada para a câmera."""
        a = rad(az); x, y = cx + R * math.sin(a), cy + R * math.cos(a); dx, dy = math.cos(a) * larg / 2, -math.sin(a) * larg / 2; o = malha("mata", [(x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + alt), (x - dx, y - dy, z + alt)], [(0, 1, 2, 3)], m, False, g, [(u0, 0), (u1, 0), (u1, 1), (u0, 1)]); o.visible_shadow = False; return o
    for k in range(7): u = (0.00, 0.26, 0.50, 0.74, 0.12, 0.40, 0.62)[k]; cartao(mt, -54 + 18 * k, 26.0, 8.6, 4.7 + 0.35 * (k % 2), u, u + 0.25)
    mo = [foto_mat("moita_%d" % k, r7("moita_%d" % k), None, "UV", "FLAT", 0.55, 1.0, alfa="canal") for k in range(2)]
    for az, R, w, h, k, v in ((-58, 9.4, 7.0, 2.9, 1, 0), (-46, 11.8, 7.5, 3.1, 0, 1), (-33, 16.0, 8.5, 3.0, 1, 1), (24, 17.5, 10.0, 3.2, 0, 0), (39, 14.5, 8.0, 3.2, 1, 1), (52, 12.2, 7.5, 3.3, 0, 1)): cartao(mo[k], az, R, w, h, v, 1 - v)
    for x, y, h, k in ((-9.6, 18.5, 4.9, 1), (-6.6, 17.2, 4.4, 0), (-1.55, 17.5, 4.7, 2), (0.95, 16.6, 4.1, 1), (3.15, 17.8, 5.0, 0), (5.45, 17.0, 4.2, 2), (12.6, 17.5, 4.9, 1)): cartao(ci[k], math.degrees(math.atan2(x - cx, y - cy)), math.hypot(x - cx, y - cy), h * 0.25, h)
    N["mata"] = g; b = vazio(nome="bananeiras"); [bananeira(*q, b) for q in ((7.6, 11.3, 2.10, 5), (8.5, 12.5, 2.45, 6), (7.2, 13.4, 1.75, 8))]; N["bananeiras"] = b
    c = plano(190, 71.25, 0, 70, 24, luz_img("ceu_jardim", "r7_jardim_ceu.png", 0.085, (0.92, 0.97, 1.05)), 90, 0, None, "ceu"); so_camera(c); c.lightgroup = "amb"; N["ceu"] = c


def luzes(N):
    """A lua sai por um buraco nas nuvens, atrás da casa e pela esquerda: clareia forte o meio do quintal e deixa as beiradas no escuro (l_lua); o resto do céu ilumina pouco (l_fria).
    A casa faz sombra nos primeiros metros; ali quem clareia é a lâmpada fraca em cima da porta."""
    def sol(nome, d, forca, ang, cor): l = bpy.data.lights.new(nome, "SUN"); l.energy = forca; l.color = cor; l.angle = rad(ang); o = bpy.data.objects.new(nome, l); bpy.context.scene.collection.objects.link(o); o.rotation_euler = Vector(d).to_track_quat("-Z", "Y").to_euler(); o.lightgroup = "out"; return o
    az, el = rad(LUA[0]), rad(LUA[1]); d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), -math.sin(el))); N["l_fria"] = sol("lua_fria", d, 0.46, 5.0, (0.86, 0.93, 1.0)); a = Vector((0.4, 7.2, 0.8)); p = a - d * 60; N["l_lua"] = foco(*p, 36000, tuple(a), 20.5, "out", 1.3, (0.86, 0.93, 1.0), 1.0, "lua"); casa = caixa(40, 6, 4.1, 0, -3.0 - 0.05, 0, liso("casa_j", (0.30, 0.29, 0.27), 1.0), 0, nome="casa_sombra"); casa.visible_camera = False; ch = caixa(0.9, 0.7, 1.3, -3.4, -0.7, 4.0, liso("casa_j", (0.30, 0.29, 0.27), 1.0), 0, nome="casa_chamine"); ch.visible_camera = False
    N["l_lamp"] = ponto(2.05, 0.16, 2.62, 135, "lamp", 0.12, (1.0, 0.80, 0.55), "lampada_porta"); N["l_lamp2"] = ponto(-1.90, 0.16, 2.62, 100, "lamp", 0.12, (1.0, 0.80, 0.55), "lampada_porta2"); N["l_lamp"].visible_camera = N["l_lamp2"].visible_camera = False      # a varanda da cozinha tem uma lâmpada de cada lado da porta
    N["l_foco"] = foco(2.05, 0.16, 2.62, 130, (ESPANTALHO[0], ESPANTALHO[1], 1.62), 22, "lamp", 0.07, (1.0, 0.80, 0.55), 0.8, "lampada_foco")
    N["l_poste"] = ponto(POSTE[0] + 0.76, POSTE[1], altura(*POSTE) + 2.325, 250, "lamp", 0.035, (1.0, 0.82, 0.56), "lampada_quintal"); N["l_poste"].visible_camera = False
    N["l_contra"] = area(3.5, 19.0, 8.5, 260, (-0.25, -1, -0.62), 9.0, "out", (0.80, 0.90, 1.0), 4.0, "contraluz")


LUA = (42, 45)                                                                             # para onde a luz da lua corre (graus no chão, 90 = da casa para o mato) e a altura dela
CARRINHO = (0.95, 3.76, -80)                                                              # x, y e giro: a roda aponta para a esquerda
REGADOR, TIGELA = (-1.86, 3.92), (2.42, 4.58)
LIVRE = [(*TANQUE, 0.90), (*REGADOR, 0.35), *[(c[0], c[1] - 0.2, 0.42) for c in CRUZES], (*ARVORE, 0.55), (*BANCO, 0.62), (*CASINHA, 0.95), (GALINHEIRO[0] - 0.55, GALINHEIRO[1], 1.05), (GALINHEIRO[0] + 0.55, GALINHEIRO[1], 1.05), (*CAO, 0.72), (2.85, 4.70, 0.62), (*CARRINHO[:2], 0.80), (*ESPANTALHO, 0.30), (*POSTE, 0.12)]


def monta():
    N = {}; terreno_j(N); cerca(N); portaozinho(N); horta(N); espantalho(N); tanque(N); N["cruzes"] = [cruz_j(*c, k + 1) for k, c in enumerate(CRUZES)]; arvore_j(N); poste_j(N); casinha(N); galinheiro(N); cachorro(N); carrinho(N); vasos(N); capim(N); folhas(N); fundo(N); luzes(N); mundo(0.05, (0.60, 0.62, 0.66)); camera(**CAM); return N


def estado3(N):
    """Dia 24: passaram a equipe e a Rezadeira. Sal grosso na beira da calçada, marcas de bota indo da porta ao portãozinho e tocos de vela ao pé das cruzes e na ponta do sal."""
    s = linha_sal(-1.75, CALCY - 0.16, 0.85, CALCY - 0.16, 0.080, 0.45, 5); s.location.z = CALC + 0.004; N["sal"] = s; g = vazio(nome="sujeira_botas"); mt = foto_mat("bota_j", r7("bota"), None, "UV", "FLAT", 1.0, 0.8, alfa="canal"); rnd = random.Random(19); C_ = [(-0.70, 3.35), (-1.40, 3.85), (-2.36, 4.62), (-2.50, 6.0), (-2.48, 7.6), (-2.60, 9.6), (-2.62, 11.5)]; L_ = [math.dist(a, b) for a, b in zip(C_, C_[1:])]; d, pe = 0.1, 1
    while d < sum(L_):
        k, r = 0, d
        while r > L_[k]: r -= L_[k]; k += 1
        (ax, ay), (bx, by) = C_[k], C_[k + 1]; dx, dy = (bx - ax) / L_[k], (by - ay) / L_[k]; x, y = ax + dx * r - dy * 0.095 * pe + rnd.gauss(0, 0.015), ay + dy * r + dx * 0.095 * pe + rnd.gauss(0, 0.02); q = math.atan2(dy, dx) - math.pi / 2 - rad(6 * pe + rnd.gauss(0, 4)); c, n = math.cos(q), math.sin(q)
        o = grade("mancha_bota", 3, 8, lambda u, v: (lambda X, Y: (X, Y, altura(X, Y) + 0.006))(x + (u - 0.5) * 0.118 * c - (v - 0.5) * 0.300 * n, y + (u - 0.5) * 0.118 * n + (v - 0.5) * 0.300 * c), mt, g); o.visible_shadow = False; pe = -pe; d += 0.37
    N["botas_chao"] = g; N["tocos"] = [toco(x, y, h, 0.024, z, k) for k, (x, y, h, z) in enumerate([(CRUZES[0][0] + 0.02, CRUZES[0][1] - 0.78, 0.075, altura(CRUZES[0][0], CRUZES[0][1] - 0.78)), (CRUZES[1][0] + 0.05, CRUZES[1][1] - 0.80, 0.10, altura(CRUZES[1][0], CRUZES[1][1] - 0.80)), (CRUZES[2][0] + 0.03, CRUZES[2][1] - 0.78, 0.060, altura(CRUZES[2][0], CRUZES[2][1] - 0.78)), (-1.95, CALCY - 0.17, 0.085, CALC), (1.03, CALCY - 0.16, 0.065, CALC)])]


ESTADOS = {3: estado3}
ANOM = {}
NOITES = {}
QUADROS = {}
PODE = []
historia(globals())
