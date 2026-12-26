"""CAM 10 · Sótão. 5,5 × 5 m, 2,6 m debaixo da cumeeira e 1 m nas beiradas. Só na Noite 3.
Onde a casa guarda o que é dos outros: as doze malas dos vigias de antes, o vestido de noiva da Albertina, o berço e a cadeira alta da Célia, o baú do Olavo, o Natal de 1979 na caixa."""
from medo import *

L, P, H = 5.5, 5.0, 2.6
CAM = dict(pos=(3.02, 0.2, 2.22), alvo=(2.66, 3.6), lente=15, inclina=30, ir=26)
PIVO = 0.22
NOITE_MIN = 3
ACHA = 16                                                                              # o lampião e o luar deixam a imagem granulada: ver assa.rapida
LOCAL = dict(amb=1.0, k=0.16, suave=1.2, kir=0.9, irmin=0.05, irg=1.45); DIA = dict(out=14, media=88)
BEIRA, SOBE = 1.0, (2.6 - 1.0) / 2.75                                                  # pé-direito nas beiradas e quanto o telhado sobe por metro
GT = math.degrees(math.atan(SOBE)); CT = math.cos(math.atan(SOBE))
OCULO = (2.75, 1.72, 0.45)                                                             # janela redonda: x, z, raio
TAB = L / 28                                                                           # largura das tábuas do assoalho
ALC = (17 * TAB, 22 * TAB, 2.26, 3.02)                                                 # boca do alçapão: x0, x1, y0, y1 (na linha das tábuas)
CAIBROS = [0.275 + 0.55 * k for k in range(9)]
IMG = lambda n: os.path.join(TEX, "r7_sotao_%s.png" % n)


def forro(x): return BEIRA + SOBE * min(x, L - x)                                      # altura livre, por baixo dos caibros


def aro(nome, perfil, mat, pai=None, lados=56):
    """Anel de seção fechada em volta do eixo Y: perfil = [(raio, y), ...]. O torno fecha as pontas; aqui o meio fica aberto."""
    n = len(perfil); v = [(r * math.cos(2 * math.pi * k / lados), y, r * math.sin(2 * math.pi * k / lados)) for r, y in perfil for k in range(lados)]; f = [(i * lados + k, i * lados + (k + 1) % lados, (i + 1) % n * lados + (k + 1) % lados, (i + 1) % n * lados + k) for i in range(n) for k in range(lados)]
    o = malha(nome, v, f, mat, True, pai); e = o.modifiers.new("q", "EDGE_SPLIT"); e.split_angle = rad(40); return o


def fita(nome, A, B, esp, mat, pai=None, suave=False):
    """Peça cortada em tábua: o que há entre as linhas A e B, dadas em (x, z), com esp de grossura em Y."""
    n = len(A); v = [(x, y, z) for y in (-esp / 2, esp / 2) for l in (A, B) for x, z in l]; f = []
    for k in range(n - 1): f += [(k, k + 1, n + k + 1, n + k), (2 * n + k, 3 * n + k, 3 * n + k + 1, 2 * n + k + 1), (k, 2 * n + k, 2 * n + k + 1, k + 1), (n + k, n + k + 1, 3 * n + k + 1, 3 * n + k)]
    f += [(0, n, 3 * n, 2 * n), (n - 1, 3 * n - 1, 4 * n - 1, 2 * n - 1)]; return malha(nome, v, f, mat, suave, pai)


def _liso_por(pts, n):
    """Curva macia que passa pelos pontos (Catmull-Rom), em n + 1 amostras; cada ponto pode levar o raio junto."""
    p = np.array(pts, float); p = np.r_[[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]; m = len(pts) - 1; r = []
    for k in range(n + 1): t = k / n * m; i = min(m - 1, int(t)); t -= i; a, b, c, d = p[i:i + 4]; r.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(r)


def tromba(nome, pts, mat, pai=None, n=24, lados=20, forma=None, esp=0.0):
    """Tubo de raio que varia: pts = [(x, y, z, raio), ...]. forma(a, t) multiplica o raio no ângulo a, à altura t (pétala, prega, achatado)."""
    q = _liso_por(pts, n); c, r = q[:, :3], np.maximum(q[:, 3], 1e-4); tg = np.gradient(c, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; u = np.cross(tg[0], (1.0, 0, 0)); u = u if np.linalg.norm(u) > 0.1 else np.cross(tg[0], (0, 1.0, 0)); v = []
    for i in range(n + 1):
        u = u - tg[i] * (u @ tg[i]); u /= np.linalg.norm(u); w = np.cross(tg[i], u)
        for k in range(lados): a = 2 * math.pi * k / lados; e = r[i] * (forma(a, i / n) if forma else 1); v.append(tuple(c[i] + e * (math.cos(a) * u + math.sin(a) * w)))
    o = malha(nome, v, [(i * lados + k, i * lados + (k + 1) % lados, (i + 1) * lados + (k + 1) % lados, (i + 1) * lados + k) for i in range(n) for k in range(lados)], mat, True, pai)
    if esp: e = o.modifiers.new("esp", "SOLIDIFY"); e.thickness = esp; e.offset = 0
    return o


def saia(nome, aneis, mat, pai=None, lados=72, prega=None, n=40, fecha=False):
    """Roupa vestida: aneis = [(z, rx, ry, cx, cy), ...] de cima para baixo. prega(a, t) soma metros ao raio."""
    q = _liso_por(aneis, n); v, uv = [], []
    for i, (z, rx, ry, cx, cy) in enumerate(q):
        for k in range(lados): a = 2 * math.pi * k / lados; e = prega(a, i / n) if prega else 0.0; v.append((cx + (rx + e) * math.cos(a), cy + (ry + e) * math.sin(a), z)); uv.append((k / lados, i / n))
    f = [(i * lados + k, (i + 1) * lados + k, (i + 1) * lados + (k + 1) % lados, i * lados + (k + 1) % lados) for i in range(n) for k in range(lados)] + ([tuple(range(lados))] if fecha else []); return malha(nome, v, f, mat, True, pai, uv)


def lencol(larg, comp, x, y, z, corpos, giro=0, passos=190, malha_=0.030, semente=1, chao=0.004, atrito=0.42, voltas=7, sobra=1.0):
    """Lençol que cai de verdade em cima das coisas: pontos ligados por fios que não esticam, soltos do alto sobre `corpos` e o chão.
    corpos = [(cx, cy, z0, dx, dy, dz, rz, canto)], caixas de canto redondo. sobra < 1 solta o pano já amassado, com folga para afundar no assento. Devolve os pontos (linhas × colunas × 3); a mesma conta dá sempre o mesmo pano."""
    nx, ny = round(larg / malha_), round(comp / malha_); dx, dy = larg / nx, comp / ny; rng = np.random.default_rng(semente); c, s = math.cos(rad(giro)), math.sin(rad(giro)); X, Y = np.meshgrid((np.arange(nx + 1) / nx - 0.5) * larg, (np.arange(ny + 1) / ny - 0.5) * comp)
    X, Y, O = X * sobra, Y * (1 + sobra) / 2, (1 - sobra) * 0.10 * np.sin(X * 23 + 3 * np.sin(Y * 5 + semente)) + rng.normal(0, 0.004, X.shape); P = np.stack([x + X * c - Y * s, y + X * s + Y * c, z + O], -1).astype(np.float32); Q = P.copy(); dg = math.hypot(dx, dy); T = slice(None); pares = [((T, slice(k, -1, 2)), (T, slice(k + 1, None, 2)), dx, 0.5, 0) for k in (0, 1)] + [((slice(k, -1, 2), T), (slice(k + 1, None, 2), T), dy, 0.5, 0) for k in (0, 1)]      # os vizinhos, de dois em dois, para nenhum ponto se mexer duas vezes na mesma conta
    for k in (0, 1): pares += [((slice(k, -1, 2), slice(0, -1)), (slice(k + 1, None, 2), slice(1, None)), dg, 0.16, 0), ((slice(k, -1, 2), slice(1, None)), (slice(k + 1, None, 2), slice(0, -1)), dg, 0.16, 0)]
    for k in range(4): pares += [((T, slice(k, -2, 4)), (T, slice(k + 2, None, 4)), 2 * dx, 0.05, 1), ((slice(k, -2, 4), T), (slice(k + 2, None, 4), T), 2 * dy, 0.05, 1)]
    caixas = [(np.array([a, b, z0 + h / 2], np.float32), np.array([l / 2, w / 2, h / 2], np.float32) - r, math.cos(rad(rz)), math.sin(rad(rz)), r + 0.010) for a, b, z0, l, w, h, rz, r in corpos]
    for it in range(passos):
        V = (P - Q) * (0.985 if it < passos * 0.7 else 0.93); Q = P.copy(); P += V; P[..., 2] -= 9.8 * 0.0165 ** 2
        for _ in range(voltas):
            for a, b, d, k, so in pares:
                A, B = P[a], P[b]; A = A[:B.shape[0], :B.shape[1]]; D = B - A; l = np.sqrt(np.einsum("ijk,ijk->ij", D, D)) + 1e-9; e = (1 - d / l) * k; e = np.minimum(e, 0) if so else e; D *= e[..., None]; A += D; B -= D
            for o, h, co, si, r in caixas:
                R = P - o; q = np.stack([R[..., 0] * co + R[..., 1] * si, R[..., 1] * co - R[..., 0] * si, R[..., 2]], -1); g = np.abs(q) - h; m = (g < r).all(-1)
                if not m.any(): continue
                q, g = q[m], g[m]; f = np.maximum(g, 0); lf = np.sqrt((f * f).sum(1)); d = lf + np.minimum(g.max(1), 0) - r; n = np.where((lf > 1e-6)[:, None], f / np.maximum(lf, 1e-6)[:, None], np.eye(3)[g.argmax(1)]) * np.sign(q); n = np.stack([n[:, 0] * co - n[:, 1] * si, n[:, 0] * si + n[:, 1] * co, n[:, 2]], 1); d = np.minimum(d, 0)[:, None]; W = P[m] - n * d; F = W - Q[m]; F -= n * (F * n).sum(1)[:, None]; P[m] = W - F * atrito * (d < 0)
            m = P[..., 2] < chao; P[m, 2] = chao; P[m, :2] -= (P[m, :2] - Q[m, :2]) * 0.6
    return P


def pano_de(P, mat, nome="lencol", pai=None):
    h, w = P.shape[:2]; o = malha(nome, [tuple(float(c) for c in q) for q in P.reshape(-1, 3)], [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(h - 1) for i in range(w - 1)], mat, True, pai, [(i / (w - 1), j / (h - 1)) for j in range(h) for i in range(w)]); s = o.modifiers.new("macio", "SUBSURF"); s.levels = s.render_levels = 1; return o


# ── a casca ────────────────────────────────────────────────────────
def assoalho():
    """Tábuas de verdade, uma a uma: fresta, emenda e um tom para cada, abertas em volta do alçapão."""
    rnd = random.Random(13); larg = TAB; v, f, uv = [], [], []; x0, x1, y0, y1 = ALC; REGUA = (0, .123, .238, .346, .477, .592, .704, .823, .935)

    def tab(a, b, ya, yb):
        i = len(v); p = rnd.randrange(8); u0, u1 = REGUA[p] + 0.012, REGUA[p + 1] - 0.012; t = rnd.random(); e = (yb - ya) / 1.25; z = [rnd.uniform(-0.0025, 0.0) for _ in range(4)]; g = 0.0035
        q = [(a + g, ya + 0.002, z[0]), (b - g, ya + 0.002, z[1]), (b - g, yb - 0.002, z[2]), (a + g, yb - 0.002, z[3])]; v.extend(q + [(x, y, -0.03) for x, y, _ in q]); uv.extend([(u0, t), (u1, t), (u1, t + e), (u0, t + e)] * 2); f.append((i, i + 1, i + 2, i + 3)); f.extend((i + k, i + 4 + k, i + 4 + (k + 1) % 4, i + (k + 1) % 4) for k in range(4))
    for k in range(28):
        a, b = k * larg, (k + 1) * larg; dentro = a > x0 - 0.01 and b < x1 + 0.01
        for ya, yb in (((0, y0), (y1, P)) if dentro else ((0, P),)):
            c = ya
            while c < yb - 0.01: d = min(yb, c + rnd.uniform(1.3, 3.1)); d = yb if yb - d < 0.45 else d; tab(a, b, c, d); c = d
    malha("assoalho", v, f, foto_mat("tabua_sot", os.path.join(TEXTURAS, "brown_planks_03", "cor.jpg"), None, "UV", "FLAT", 0.92, 0.72, rel=0.5), False, None, uv); caixa(L + 0.3, P + 0.3, 0.02, L / 2, P / 2, -0.062, liso("vao_piso", (0.010, 0.009, 0.008), 1.0, brilho=0.0), 0, nome="piso")


def empena(y, furo, mat, nome):
    """Parede de empena, com a janela redonda aberta (furo) ou inteira."""
    cx, cz, r = OCULO; canto = [(L, 0), (L, BEIRA + 0.2), (L / 2, H + 0.2), (0, BEIRA + 0.2), (0, 0)]
    if not furo: return malha(nome, [(a, y, b) for a, b in canto], [tuple(range(5))], mat, False)

    def sai(a):
        dx, dz = math.cos(a), math.sin(a); m = 9.0
        for (ax, az), (bx, bz) in zip(canto, canto[1:] + canto[:1]):
            ex, ez = bx - ax, bz - az; d = dx * ez - dz * ex
            if abs(d) < 1e-9: continue
            t = ((ax - cx) * ez - (az - cz) * ex) / d; s = ((ax - cx) * dz - (az - cz) * dx) / d
            if t > 0 and -1e-6 <= s <= 1 + 1e-6: m = min(m, t)
        return cx + dx * m, cz + dz * m
    an = sorted([2 * math.pi * k / 72 for k in range(72)] + [math.atan2(b - cz, a - cx) % (2 * math.pi) for a, b in canto]); n = len(an); v = [(cx + r * math.cos(a), y, cz + r * math.sin(a)) for a in an] + [(sai(a)[0], y, sai(a)[1]) for a in an] + [(cx + r * math.cos(a), y + 0.24, cz + r * math.sin(a)) for a in an]
    return malha(nome, v, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [(k, 2 * n + k, 2 * n + (k + 1) % n, (k + 1) % n) for k in range(n)], mat, False)


def telhado(N):
    """Telha de capa e canal vista por dentro, ripas, caibros, terças e a cumeeira. As telhas só aparecem: não seguram a luz ambiente."""
    viga = textura("viga_sot", "worn_planks", 1.3, (0.66, 0.55, 0.45), rel=1.4, sujeira=0.35, mundo=False); ripa = textura("ripa_sot", "worn_planks", 0.9, (0.92, 0.80, 0.68), rel=1.0, sujeira=0.3, mundo=False, giro=90); telha = textura("telha_sot", "worn_plaster_wall", 1.1, (0.62, 0.47, 0.38), rel=1.2, sujeira=0.6, suj_esc=2.4)
    N["viga"] = viga; g = vazio(nome="casca_telhado"); comp = L / 2 / CT; rnd = random.Random(3); N["caibros"] = []
    for s in (-1, 1):
        lado = vazio(L / 2, 0, H, 0, "agua", g); lado.rotation_euler[1] = rad(GT * s) if s > 0 else rad(180 - GT); lado.rotation_euler[1] = 0
        px = lambda d, h: (L / 2 + s * (d * CT + h * CT * SOBE), H - d * CT * SOBE + h * CT)                                             # d = descendo a água, h = para fora dela
        for y in CAIBROS: a, z = px(comp / 2 + 0.03, 0); o = caixa(comp + 0.30, 0.07, 0.11, a, y + rnd.uniform(-0.012, 0.012), z, viga, 0.008, ry=s * GT, pai=g, nome="caibro"); N["caibros"].append(o)
        for k in range(10): a, z = px(0.10 + k * 0.335, 0.110); caixa(0.05, P, 0.022, a, P / 2, z, ripa, 0.002, ry=s * GT, pai=g, nome="ripa")
        for k in range(10):
            def onda(u, v, k=k): y = u * P; c = (u * 25) % 1.0; h = 0.136 + 0.052 * abs(math.sin(math.pi * u * 25)) ** 0.8 * (1 if int(u * 25) % 2 else 0.35) + 0.030 * v + 0.004 * math.sin(k * 7 + int(u * 25) * 3.1); a, z = px((k + v * 1.12) * 0.355 - 0.02, h); return a, y, z
            so_camera(grade("telha", 200, 2, onda, telha, g))
    caixa(0.09, P, 0.17, L / 2, P / 2, H - 0.085, viga, 0.01, pai=g, nome="cumeeira"); [caixa(0.12, P, 0.13, x, P / 2, forro(x) - 0.125, viga, 0.012, pai=g, nome="terca") for x in (1.82, L - 1.82)]
    for y in (CAIBROS[3], CAIBROS[5], CAIBROS[7]): w = 2 * (H - 2.27) / SOBE; caixa(w, 0.055, 0.12, L / 2, y + 0.063, 2.27, viga, 0.008, pai=g, nome="linha")
    return g


def mat_noite():
    """A noite atrás do vidro: brilha, mas não ilumina (quem ilumina é a lua)."""
    if "noite_sot" in base._mats: return base._mats["noite_sot"]
    m = bpy.data.materials.new("noite_sot"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission"); t = nt.nodes.new("ShaderNodeTexImage"); t.image = imagem(IMG("noite")); nt.links.new(coord(nt, "UV"), t.inputs["Vector"]); nt.links.new(t.outputs["Color"], e.inputs["Color"]); e.inputs["Strength"].default_value = 0.50; nt.links.new(e.outputs[0], o.inputs["Surface"]); base._mats["noite_sot"] = m; return m


def oculo(N):
    """Janela redonda: aro, folha em cruz com dobradiça à esquerda (abre para dentro) e a noite lá fora."""
    cx, cz, r = OCULO; ma = madeira("aro_sot", (0.24, 0.17, 0.115), (0.13, 0.09, 0.06), 2, 0.6); g = vazio(cx, P, cz, 0, "janela")
    aro("aro", [(r - 0.010, 0.22), (r - 0.010, -0.040), (r + 0.075, -0.040), (r + 0.090, -0.020), (r + 0.090, 0.02), (r + 0.02, 0.22)], ma, g)
    f = vazio(-(r - 0.02), 0.045, 0, 0, "folha_oculo", g); q = vazio(r - 0.02, 0, 0, 0, "folha_centro", f); R = r - 0.022; aro("aro_folha", [(R, -0.02), (R, 0.02), (R - 0.045, 0.02), (R - 0.045, -0.02)], ma, q); caixa(0.044, 0.034, 2 * R - 0.05, 0, 0, -R + 0.025, ma, 0.003, pai=q); caixa(2 * R - 0.05, 0.034, 0.044, 0, 0, -0.022, ma, 0.003, pai=q)
    n = 40; vd = malha("vidraca", [(math.cos(2 * math.pi * k / n) * (R - 0.03), 0.004, math.sin(2 * math.pi * k / n) * (R - 0.03)) for k in range(n)], [tuple(range(n))], vidro(), False, q); vd.visible_shadow = False
    c = plano(1.5, 1.5, 0, 0.34, 0.0, mat_noite(), 90, 0, g, "vidraca_noite"); c.lightgroup = "out"; c.visible_shadow = False; N["janela"], N["folha"], N["noite"] = g, f, c; return g


def alcapao(N):
    """O alçapão fechado: batente, tampa de tábuas atravessadas (dobradiça do lado de lá, argola do lado de cá) e, embaixo dela, a escada que vem do Corredor."""
    x0, x1, y0, y1 = ALC; cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0; m = textura("tampa_sot", "worn_planks", 1.0, (1.70, 1.46, 1.16), rel=1.3, sujeira=0.2, mundo=False); mb = textura("batente_sot", "worn_planks", 1.0, (0.80, 0.66, 0.51), rel=1.2, sujeira=0.2, mundo=False); esc = liso("poco_alc", (0.014, 0.012, 0.010), 1.0, brilho=0.0); fe = M("ferro"); g = vazio(cx, cy, 0, 0, "alcapao")
    for a, b, x, y in ((w + 0.15, 0.075, 0, -d / 2 - 0.0375), (w + 0.15, 0.075, 0, d / 2 + 0.0375), (0.075, d, -w / 2 - 0.0375, 0), (0.075, d, w / 2 + 0.0375, 0)): caixa(a, b, 0.024, x, y, 0.001, mb, 0.005, pai=g, nome="batente")
    for a, b, x, y in ((w, 0.02, 0, -d / 2), (w, 0.02, 0, d / 2), (0.02, d, -w / 2, 0), (0.02, d, w / 2, 0)): caixa(a, b, 0.22, x, y, -0.225, mb, 0, pai=g, nome="boca"); caixa(a, b, 1.6, x * 1.02, y * 1.02, -1.83, esc, 0, pai=g, nome="boca")
    caixa(w + 0.1, d + 0.1, 0.02, 0, 0, -1.84, esc, 0, pai=g, nome="boca")
    t = vazio(0, d / 2 - 0.004, 0.026, 0, "tampa_alc", g); n = 5; [caixa(w - 0.014, (d - 0.012) / n - 0.007, 0.026, 0, -0.004 - (k + 0.5) * (d - 0.012) / n, -0.020, m, 0.003, pai=t) for k in range(n)]; [caixa(0.085, d - 0.10, 0.024, s * (w / 2 - 0.16), -d / 2, -0.044, m, 0.004, pai=t) for s in (-1, 1)]; caixa(0.075, math.hypot(w - 0.40, d - 0.14), 0.022, 0, -d / 2, -0.043, m, 0.004, pai=t, rz=math.degrees(math.atan2(w - 0.40, d - 0.14)))
    for s in (-1, 1): caixa(0.058, 0.30, 0.007, s * (w / 2 - 0.16), -0.150, 0.006, fe, 0.002, pai=t); cil(0.013, 0.085, s * (w / 2 - 0.16), 0.004, 0.012, fe, "X", 12, pai=t); [bola(0.009, s * (w / 2 - 0.16), -0.05 - 0.10 * k, 0.013, fe, sz=0.6, pai=t, seg=10) for k in range(3)]
    caixa(0.10, 0.075, 0.006, 0, -d + 0.135, 0.006, fe, 0.002, pai=t); ar = vazio(0, -d + 0.135, 0.018, 0, "argola", t); tubo([(0.068 * math.cos(a), -0.050 + 0.068 * math.sin(a), 0.004) for a in [2 * math.pi * k / 14 for k in range(14)]], 0.0095, fe, ar, ciclico=True, res=3)
    e = vazio(-0.06, -d / 2 + 0.085, 0, 0, "escada", g); me = textura("esc_sot", "worn_planks", 0.9, (1.25, 1.08, 0.88), rel=1.2, sujeira=0.2, mundo=False, giro=90); e.rotation_euler[0] = rad(7); [caixa(0.045, 0.070, 1.62, s * 0.21, 0, -1.72, me, 0.006, pai=e) for s in (-1, 1)]; [caixa(0.42, 0.055, 0.030, 0, -0.008, -0.16 - k * 0.27, me, 0.005, pai=e) for k in range(5)]
    N["alcapao"], N["tampa"], N["escada"], N["argola"] = g, t, e, ar; N["l_alc"] = ponto(cx, cy + 0.05, -1.0, 0.0, "out", 0.08, (1.0, 0.82, 0.6)); return g


def lampiao(N, x, y, z):
    """O lampião da equipe, pendurado no caibro: o eixo fica no gancho, e a luz balança junto."""
    zt = z; g = vazio(x, y, forro(x), 0, "lampiao"); h = zt - forro(x); tubo([(0, 0, 0.0), (0, 0, h + 0.30)], 0.004, M("ferro"), g); lp = modelo("Lantern_01", 0, 0, h, 25, alt=0.32, pai=g, tom=0.7); b = bola(0.026, 0, 0, h + 0.13, luz_mat("lampiao", 30, (1.0, 0.76, 0.45)), sz=1.9, pai=g, seg=12); b.lightgroup = "lamp"
    for o in filhos(g): o.visible_shadow = False
    l = ponto(0, 0, h + 0.14, 34, "lamp", 0.03, (1.0, 0.74, 0.46)); l.parent = g; N["lampiao"], N["luz"], N["bulbo"] = g, l, b; return g


# ── o que está guardado ────────────────────────────────────────────
def mala(n, x, y, z, rz, tom=1.0, qual="02", torta=3):
    """Mala de couro deitada: alça para a frente (−Y), etiqueta de despacho amarrada nela com o número do vigia. A tampa abre na dobradiça de trás."""
    s = 0.84; g = vazio(x, y, z, rz, "mala"); tx, ty, tz = {"02": -0.4565, "01": 0.458}[qual] * s, 0.28 * s, 0.129 * s; t = vazio(0, ty - 0.012, tz + 0.004, 0, "tampa_mala", g)
    for pai, so, d in ((g, ("bottom", "handle"), (0, 0, 0)), (t, ("top", "clasp"), (0, 0.012 - ty, -0.004 - tz))): c = modelo("vintage_suitcase", tx + d[0], ty + d[1], tz + d[2], 0, esc=s, pai=pai, centro=False, tom=tom, so=["suitcase_%s_%s" % (qual, q) for q in so]); c.rotation_euler = (rad(-90), 0, rad(180))
    e = vazio(0.158, -0.262, 0.182, 0, "etiqueta", g); e.rotation_euler = (rad(-3), rad(torta), 0); w, h = 0.146, 0.176; i, j = (n - 1) % 4, 2 - (n - 1) // 4
    malha("cartao", [(-w / 2, 0, -h + 0.022), (w / 2, 0, -h + 0.022), (w / 2, 0, 0.022), (-w / 2, 0, 0.022)], [(0, 1, 2, 3)], foto_mat("etiq_sot", IMG("etiquetas"), None, "UV", "FLAT", 0.95, 0.85, alfa="canal"), False, e, [((i + a) / 4, (j + b) / 3) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
    tubo([(0.070, -0.240, 0.090), (0.092, -0.262, 0.135), (0.150, -0.266, 0.186), (0.158, -0.258, 0.184)], 0.0028, liso("barbante", (0.40, 0.33, 0.21), 0.95), g, "barbante", res=3); return dict(g=g, tampa=t, etiqueta=e)


def bau(x, y, rz):
    """O baú do Olavo: cantoneiras de latão, o nome na frente. A tampa abre na dobradiça de trás."""
    s = 0.78; g = vazio(x, y, 0, rz, "bau"); c = modelo("wooden_crate_02", 0, 0, 0.0, -90, esc=s, pai=g, so="crate_02_crate", centro=False, tom=1.15); c.location.z = 0.010 * s; t = vazio(0, 0.235 * s, 0.440 * s, 0, "tampa_bau", g); l = modelo("wooden_crate_02", 0, -0.235 * s, -0.430 * s, -90, esc=s, pai=t, so="lid", centro=False, tom=1.15)
    d = plano(0.56, 0.25, 0.0, -0.268 * s, 0.216, foto_mat("olavo_sot", IMG("olavo"), None, "UV", "FLAT", 1.0, 0.9, alfa="canal"), 90, 0, g, "nome_bau"); d.visible_shadow = False; return dict(g=g, tampa=t, nome=d)


def gramofone(x, y, z, rz):
    """Gramofone de corneta: caixa torneada, prato com o disco (gira), braço, manivela e a corneta de latão com pétalas."""
    g = vazio(x, y, z, rz, "gramofone"); ma = madeira("gram_m", (0.20, 0.12, 0.07), (0.10, 0.058, 0.034), 0, 0.35); la = liso("latao_gram", (0.46, 0.35, 0.17), 0.36, 0.35, brilho=0.6); fe = M("ferro")
    for a, h, z0 in ((0.40, 0.026, 0), (0.355, 0.110, 0.026), (0.385, 0.022, 0.136)): caixa(a, a, h, 0, 0, z0, ma, 0.006, pai=g)
    torno([(0.140, 0.0), (0.142, 0.010), (0.001, 0.012)], 0, -0.030, 0.160, fe, 40, g); d = vazio(0, -0.030, 0.173, 0, "disco", g); torno([(0.128, 0.0), (0.128, 0.003), (0.052, 0.0045), (0.001, 0.0045)], 0, 0, 0, liso("vinil", (0.016, 0.015, 0.016), 0.28, brilho=0.6), 48, d); torno([(0.046, 0.0045), (0.046, 0.0055), (0.001, 0.0055)], 0, 0, 0, liso("selo_disco", (0.50, 0.42, 0.30), 0.7), 28, d); caixa(0.040, 0.010, 0.001, 0.020, 0, 0.0055, M("breu"), 0, pai=d); torno([(0.005, 0), (0.005, 0.016), (0.001, 0.018)], 0, 0, 0.004, la, 10, d)
    tubo([(0.0, 0.215, 0.09), (0.0, 0.225, 0.15), (0.0, 0.215, 0.215)], 0.013, fe, g); br = vazio(0.0, 0.200, 0.225, 0, "braco", g); tromba("braco_t", [(0, 0, 0, 0.016), (0.055, -0.045, 0.012, 0.014), (0.085, -0.130, 0.004, 0.011), (0.070, -0.190, -0.012, 0.009)], la, br, 14, 12); cil(0.026, 0.016, 0.070, -0.200, -0.020, la, "Y", 20, pai=br)
    c = vazio(0, 0.200, 0.225, 0, "corneta", g); boca = lambda a, t: 1 + (0.085 * abs(math.cos(a * 4.5)) - 0.03) * max(0.0, (t - 0.62) / 0.38) ** 1.5
    tromba("corneta_t", [(0, 0, 0, 0.018), (0, 0.030, 0.085, 0.024), (0, 0.010, 0.180, 0.036), (0, -0.070, 0.262, 0.060), (0, -0.160, 0.315, 0.108), (0, -0.215, 0.345, 0.178), (0, -0.236, 0.356, 0.236)], la, c, 44, 54, boca, 0.003)
    m = vazio(0.185, 0.03, 0.085, 0, "manivela", g); cil(0.007, 0.05, 0.022, 0, 0, fe, "X", 10, pai=m); caixa(0.010, 0.014, 0.085, 0.048, 0, -0.080, fe, 0.002, pai=m); cil(0.011, 0.05, 0.076, 0, -0.072, ma, "X", 12, pai=m); return dict(g=g, disco=d, corneta=c, braco=br, manivela=m)


def maquina(x, y, z, rz):
    """Máquina de escrever preta, com a folha que ficou no rolo."""
    g = vazio(x, y, z, rz, "maquina"); p = liso("esmalte_maq", (0.020, 0.019, 0.020), 0.30, brilho=0.6); cr = aluminio(); te = liso("tecla", (0.60, 0.57, 0.48), 0.4, brilho=0.4); bo = M("ferro")
    caixa(0.31, 0.33, 0.030, 0, 0, 0.012, p, 0.010, pai=g); [cil(0.014, 0.014, sx * 0.125, sy * 0.135, 0.007, M("breu"), pai=g, lados=12) for sx in (-1, 1) for sy in (-1, 1)]; caixa(0.285, 0.155, 0.100, 0, 0.080, 0.040, p, 0.020, pai=g)
    fita("lado_maq", [(-0.165, 0.040), (-0.05, 0.040), (0.02, 0.040)], [(-0.165, 0.052), (-0.05, 0.095), (0.02, 0.140)], 0.012, p, g).rotation_euler[2] = rad(90); g.children[-1].location.x = 0.139; fita("lado_maq", [(-0.165, 0.040), (-0.05, 0.040), (0.02, 0.040)], [(-0.165, 0.052), (-0.05, 0.095), (0.02, 0.140)], 0.012, p, g).rotation_euler[2] = rad(90); g.children[-1].location.x = -0.139
    for k in range(4):
        for i in range(10): xx, yy, zz = (i - 4.5) * 0.0245 + (k % 2) * 0.008 - 0.004, -0.148 + k * 0.029, 0.066 + k * 0.0135; torno([(0.0100, 0), (0.0108, 0.003), (0.0095, 0.006), (0.001, 0.006)], xx, yy, zz, te, 10, g, "tecla_m"); cil(0.0022, 0.030, xx, yy + 0.004, zz - 0.014, cr, pai=g, lados=5)
    caixa(0.140, 0.013, 0.007, 0, -0.171, 0.054, te, 0.003, pai=g); arco = [2 * math.pi * k / 20 for k in range(1, 10)]; tubo([(0.082 * math.cos(a), 0.012 - 0.012 * math.sin(a), 0.128 + 0.042 * math.sin(a)) for a in arco], 0.007, cr, g, "cesta"); [torno([(0.030, 0), (0.031, 0.010), (0.010, 0.013), (0.001, 0.013)], sx * 0.092, 0.062, 0.140, cr, 22, g) for sx in (-1, 1)]
    c = vazio(0, 0.112, 0.170, 0, "carro", g); cil(0.021, 0.325, 0, 0, 0, M("breu"), "X", 20, pai=c); [cil(0.024, 0.022, s * 0.176, 0, 0, p, "X", 18, pai=c) for s in (-1, 1)]; caixa(0.34, 0.040, 0.012, 0, 0.012, -0.030, cr, 0.003, pai=c); tubo([(-0.17, -0.01, -0.01), (-0.205, -0.045, 0.012), (-0.215, -0.085, 0.022)], 0.005, cr, c)
    f = grade("folha_maq", 6, 16, lambda u, v: ((u - 0.5) * 0.205, 0.010 - 0.030 * math.cos(v * 2.6) + 0.085 * v ** 2, 0.004 + 0.235 * v - 0.040 * v ** 3), foto_mat("folha_sot", IMG("folha"), None, "UV", "FLAT", 0.95, 0.9), c, 0.0008); return dict(g=g, carro=c, folha=f)


def tinta(): return madeira("tinta_velha", (0.46, 0.435, 0.375), (0.27, 0.245, 0.20), 2, 0.7)                                      # madeira pintada de claro, gasta


def berco(x, y, rz):
    """O berço de balanço da Célia: cabeceiras recortadas, grades torneadas, colchão e travesseiro. Balança no eixo do arco dos pés."""
    R = 0.70; g = vazio(x, y, 0, rz, "berco"); b = vazio(0, 0, R, 0, "balanca", g); m = tinta(); q = vazio(0, 0, -R, 0, "corpo_berco", b)
    for s, alto in ((-1, 0.58), (1, 0.76)):
        n = 14; base_ = [(-0.200 - 0.035 * abs(2 * k / n - 1) * 0 + 0.400 * k / n, 0.115) for k in range(n + 1)]; topo_ = [(-0.245 + 0.490 * k / n, alto - 0.17 + 0.17 * math.sin(math.pi * k / n) ** 0.7 + 0.0 * k) for k in range(n + 1)]; h = vazio(s * 0.43, 0, 0, 90, "cabeceira", q); fita("tabua_berco", base_, topo_, 0.024, m, h); a = [math.radians(-26 + 52 * k / 12) for k in range(13)]; fita("pe_berco", [(R * math.sin(t), R - R * math.cos(t)) for t in a], [(0.95 * R * math.sin(t), R - 0.925 * R * math.cos(t) + 0.012) for t in a], 0.034, m, h); [torno([(0.017, 0), (0.021, 0.02), (0.012, 0.035), (0.024, 0.055), (0.018, 0.078), (0.001, 0.084)], sy * 0.243, 0, alto - 0.185, m, 14, h) for sy in (-1, 1)]
    for sy in (-1, 1):
        for zz, hh, yy in ((0.150, 0.045, 0.205), (0.440, 0.035, 0.232)): caixa(0.84, 0.026, hh, 0, sy * yy, zz, m, 0.006, pai=q)
        for k in range(9): vara((-0.36 + 0.09 * k, sy * 0.205, 0.185), (-0.36 + 0.09 * k, sy * 0.232, 0.450), 0.0085, m, q, 10)
    co = pano("colchao_b", (0.40, 0.385, 0.34), 0.4, 90, 0.45); caixa(0.82, 0.385, 0.075, 0, 0, 0.165, co, 0.022, pai=q); t = bola(0.13, 0.285, 0, 0.255, pano("fronha_b", (0.54, 0.52, 0.47), 0.4, 120, 0.3), sx=0.78, sy=1.30, sz=0.26, pai=q, seg=24); return dict(g=g, balanca=b, travesseiro=t, corpo=q)


def cadeirao(x, y, rz):
    """A cadeira alta da Célia: pernas abertas, apoio de pé, encosto de varetas e a bandeja (levanta)."""
    g = vazio(x, y, 0, rz, "cadeirao"); m = tinta(); A = {(sx, sy): (Vector((sx * 0.122, sy * 0.118, 0.555)), Vector((sx * 0.215, sy * 0.215, 0.0))) for sx in (-1, 1) for sy in (-1, 1)}; em_ = lambda k, z: A[k][1].lerp(A[k][0], z / 0.555)
    for a, b in A.values(): vara(b, a, 0.0165, m, g, 14)
    for z, ks in ((0.14, ((-1, -1), (-1, 1))), (0.14, ((1, -1), (1, 1))), (0.20, ((-1, 1), (1, 1)))): vara(em_(ks[0], z), em_(ks[1], z), 0.011, m, g, 10)
    p, q = em_((-1, -1), 0.27), em_((1, -1), 0.27); caixa(q.x - p.x + 0.03, 0.085, 0.018, 0, p.y - 0.018, 0.262, m, 0.004, pai=g); torno([(0.165, 0), (0.190, 0.010), (0.192, 0.026), (0.170, 0.032), (0.001, 0.027)], 0, 0, 0.548, m, 32, g)
    for sx in (-1, 1): vara((sx * 0.145, 0.135, 0.570), (sx * 0.168, 0.205, 0.985), 0.0145, m, g, 12); vara((sx * 0.150, -0.110, 0.570), (sx * 0.172, -0.125, 0.745), 0.012, m, g, 12); vara((sx * 0.172, -0.150, 0.752), (sx * 0.158, 0.172, 0.770), 0.0135, m, g, 12); bola(0.021, sx * 0.169, 0.208, 0.998, m, pai=g, seg=14)
    [vara((k * 0.060, 0.143, 0.572), (k * 0.066, 0.196, 0.900), 0.0085, m, g, 8) for k in (-1, 0, 1)]; n = 12; en = vazio(0, 0.200, 0, 0, "encosto", g); fita("encosto_t", [(-0.165 + 0.33 * k / n, 0.880) for k in range(n + 1)], [(-0.165 + 0.33 * k / n, 0.955 + 0.045 * math.sin(math.pi * k / n)) for k in range(n + 1)], 0.018, m, en)
    b = vazio(0, 0.150, 0.775, 0, "bandeja", g); caixa(0.40, 0.235, 0.014, 0, -0.300, 0, m, 0.006, pai=b); [caixa(*d, m, 0.004, pai=b) for d in ((0.40, 0.012, 0.024, 0, -0.4115, 0.008), (0.012, 0.235, 0.024, -0.194, -0.300, 0.008), (0.012, 0.235, 0.024, 0.194, -0.300, 0.008), (0.014, 0.20, 0.012, -0.176, -0.090, 0), (0.014, 0.20, 0.012, 0.176, -0.090, 0))]; return dict(g=g, bandeja=b)


def cabeca_cera(pai, z=0.0, pele=(0.60, 0.545, 0.47), cabelo=(0.040, 0.028, 0.022)):
    """Cabeça de manequim de loja, de cera pintada: rosto de moça de 1920, olhos abertos, cabelo em ondas coladas e coque. Frente −Y, origem na base do pescoço."""
    c = vazio(0, 0, z, 0, "cabeca_m", pai); po = liso("cera_m", pele, 0.38, brilho=0.45); ca = madeira("cabelo_m", cabelo, tuple(v * 1.7 for v in cabelo), 2, 0.42); g_ = lambda a, b, s: math.exp(-(a / s) ** 2) if b is None else math.exp(-(a / s) ** 2 - (b[0] / b[1]) ** 2)

    def p(az, el, fora=0.0):                                                          # az, el em graus; 0, 0 = a ponta do nariz
        a, e = rad(az), rad(el); x, y, zz = 0.0755 * math.cos(e) * math.sin(a), -0.092 * math.cos(e) * math.cos(a), 0.118 * math.sin(e); r = 1.0; fr = max(0.0, math.cos(a)) ** 0.5
        q = 0.0275 * g_(az, (el + 4, 10), 7.5 - 0.10 * (el + 4)) * (1 if el < 4 else 1) + 0.0100 * g_(az, (el - 11, 11), 5.5) + 0.0035 * g_(abs(az) - 20, (el - 21, 6), 14) - 0.0095 * g_(abs(az) - 21, (el - 9, 7), 10) + 0.0040 * g_(abs(az) - 34, (el + 9, 13), 14) + 0.0075 * g_(az, (el + 27, 4.0), 13) + 0.0070 * g_(az, (el + 34, 3.6), 11) - 0.0035 * g_(az, (el + 30.5, 1.3), 12) - 0.0040 * g_(az, (el + 40, 4), 14) + 0.0115 * g_(az, (el + 53, 9), 20)
        j = max(0.0, min(1.0, (-el - 12) / 55)); x *= 1 - 0.20 * j; y = y * (1 - 0.05 * j) if y < 0 else y * (1 - 0.35 * j); k = q + fora; return x + k * math.cos(e) * math.sin(a), y - k * math.cos(e) * math.cos(a), 0.166 + zz + k * math.sin(e) * 0.6
    grade("rosto_m", 96, 72, lambda u, v: p(-180 + 360 * u, -88 + 176 * v), po, c); torno([(0.052, -0.030), (0.047, 0.010), (0.045, 0.050), (0.050, 0.085), (0.001, 0.090)], 0, 0.012, 0, po, 30, c)
    onda = lambda az, el: 0.012 + 0.0055 * math.sin(el * 0.42 + 1.8 * math.sin(rad(az * 1.6))) + 0.012 * max(0.0, math.cos(rad(az) / 2)) ** 6 * max(0.0, math.sin(rad(el)))

    def cab(u, v): az = 180 + (u - 0.5) * 2 * 180; t = abs(((az + 180) % 360) - 180); li = 44 - 40 * max(0.0, min(1.0, (t - 38) / 34)) ** 0.9 - 38 * max(0.0, min(1.0, (t - 74) / 40)); el = li + (88 - li) * v; return p(az, el, onda(az, el) * min(1.0, 0.30 + v * 7))
    grade("cabelo_mq", 110, 46, cab, ca, c); bola(0.040, 0, 0.098, 0.128, ca, 1.15, 0.72, 0.92, c, "coque_m", 24)
    for s in (-1, 1):
        o = p(s * 21, 8.5); bola(0.0150, o[0] * 0.965, o[1] + 0.0075, o[2], liso("branco_m", (0.70, 0.67, 0.61), 0.12, brilho=0.8), 1.18, 0.62, 0.86, c, "olho_m", 20); q = p(s * 20.5, 8.0); bola(0.0072, q[0] * 0.975, q[1] - 0.0008, q[2], liso("iris_m", (0.012, 0.010, 0.009), 0.10, brilho=0.9), 1, 0.45, 1, c, "olho_m", 16)
        tubo([p(s * (11.5 + 19 * k / 6), 9.8 + 4.6 * math.sin(math.pi * k / 6) ** 0.8, 0.0035) for k in range(7)], 0.0021, liso("risco_m", (0.030, 0.022, 0.018), 0.6), c, "cilio_m", res=2); tubo([p(s * (10 + 25 * k / 6), 20.5 + 4.5 * math.sin(math.pi * (0.15 + 0.75 * k / 6)), 0.0012) for k in range(7)], 0.0019, liso("risco_m", (0.030, 0.022, 0.018), 0.6), c, "sobr_m", res=2)
        torno([(0.001, 0), (0.011, 0.001), (0.0155, 0.006), (0.012, 0.010), (0.001, 0.009)], s * 0.0735, 0.004, 0.170, po, 16, c, "orelha_m", ry=s * 78).scale = (1.55, 0.85, 1.0)
    bo = liso("boca_m", (0.135, 0.030, 0.030), 0.35, brilho=0.5); grade("boca_mq", 24, 10, lambda u, v: p((u - 0.5) * 27 * (1 - 0.0 * v), -30.5 + (v - 0.5) * 9.5 * math.sin(math.pi * min(1.0, max(0.0, u))) ** 0.75 + (1.4 * math.cos((u - 0.5) * 4 * math.pi) - 1.4) * max(0.0, v - 0.5) * 0.5, 0.0010), bo, c); return c


def manequim(x, y, rz):
    """Manequim de loja com o vestido de noiva da Albertina: cabeça de cera (gira no pescoço), gola alta, mangas compridas vazias, saia de pregas até o chão. O vestido sai inteiro; por baixo fica o busto de linho no tripé."""
    g = vazio(x, y, 0, rz, "manequim"); ma = madeira("tripe_sot", (0.36, 0.25, 0.155), (0.21, 0.14, 0.085), 2, 0.4); li = pano("linho_m", (0.36, 0.32, 0.25), 0.5, 200, 0.3)
    b = vazio(0, 0, 0, 0, "busto", g); saia("busto_m", [(1.485, .050, .050, 0, 0), (1.440, .058, .056, 0, 0), (1.405, .130, .072, 0, .004), (1.360, .168, .088, 0, .002), (1.240, .150, .112, 0, -.014), (1.130, .124, .098, 0, -.006), (1.040, .112, .090, 0, 0), (0.930, .152, .118, 0, .006), (0.850, .168, .130, 0, .010)], li, b, 48, None, 40, True); cb = cabeca_cera(g, 1.488)
    torno([(0.022, 0), (0.022, 0.50), (0.030, 0.53), (0.020, 0.56), (0.020, 0.66)], 0, 0, 0.20, ma, 16, g); [tubo([(0.015 * math.cos(a), 0.015 * math.sin(a), 0.30), (0.12 * math.cos(a), 0.12 * math.sin(a), 0.24), (0.21 * math.cos(a), 0.21 * math.sin(a), 0.10), (0.25 * math.cos(a), 0.25 * math.sin(a), 0.016)], 0.014, ma, g) for a in (rad(90), rad(210), rad(330))]
    v = vazio(0, 0, 0, 0, "vestido", g); ce = pano("cetim_noiva", (0.60, 0.585, 0.53), 0.25, 60, 0.38); rnd = random.Random(4); F = [(rnd.uniform(0.7, 1.25), rnd.uniform(-0.12, 0.12)) for _ in range(17)]

    def prega(a, t):                                                                   # o pano junta na cintura e abre até a barra: gomos desiguais
        k = max(0.0, (t - 0.40) / 0.60); s_ = (a / (2 * math.pi) * 17) % 17; i = int(s_); u = s_ - i; am, d = F[i]; return (0.052 * k ** 0.8 * am * (math.sin(math.pi * min(1, max(0, u + d * math.sin(math.pi * u)))) ** 0.75 - 0.55)) + 0.0035 * math.sin(a * 41) * max(0.0, 1 - abs(t - 0.44) / 0.10)
    corpo_ = [(1.492, .059, .058, 0, 0), (1.452, .068, .065, 0, 0), (1.424, .112, .081, 0, .004), (1.380, .172, .098, 0, .002), (1.240, .160, .122, 0, -.016), (1.130, .132, .106, 0, -.006), (1.045, .118, .097, 0, 0), (0.955, .172, .142, 0, .004), (0.700, .238, .215, 0, .015), (0.400, .300, .290, 0, .040), (0.150, .350, .350, 0, .075), (0.012, .385, .395, .010, .105)]
    saia("vestido_m", corpo_, ce, v, 170, prega, 64); torno([(0.123, 0), (0.126, 0.020), (0.121, 0.040)], 0, 0, 1.030, pano("faixa_noiva", (0.42, 0.405, 0.36), 0.4, 60, 0.3), 40, v).scale = (1.0, 0.83, 1)
    for s_ in (-1, 1): tromba("manga", [(s_ * .150, .004, 1.372, .052), (s_ * .200, -.006, 1.345, .068), (s_ * .232, -.020, 1.240, .058), (s_ * .246, -.040, 1.080, .043), (s_ * .252, -.062, 0.930, .036), (s_ * .250, -.074, 0.845, .043)], ce, v, 26, 18, lambda a, t: 1 + 0.07 * math.sin(a * 5 + t * 9), 0.003)
    pe = liso("perola", (0.70, 0.68, 0.62), 0.25, brilho=0.6); [bola(0.0085, 0, -0.063 - 0.071 * math.sin(math.pi * min(1, k / 9.5)) ** 0.9 + 0.0 * k, 1.425 - 0.042 * k, pe, pai=v, seg=10) for k in range(9)]; [bola(0.017, 0.035 * math.cos(k * 1.05), -0.108 + 0.005 * (k % 2), 1.052 + 0.024 * math.sin(k * 1.05), pe, sz=0.8, pai=v, seg=10) for k in range(6)]; return dict(g=g, vestido=v, busto=b, cabeca=cb)


def espelho(x, y, rz):
    """Espelho de pé que bascula, meio coberto por um lençol."""
    g = vazio(x, y, 0, rz, "espelho"); m = madeira("esp_sot", (0.21, 0.125, 0.072), (0.11, 0.062, 0.036), 2, 0.4)
    for s in (-1, 1): torno([(0.022, 0.06), (0.026, 0.12), (0.016, 0.16), (0.020, 0.50), (0.027, 0.56), (0.016, 0.62), (0.018, 0.98), (0.028, 1.02), (0.022, 1.06), (0.001, 1.09)], s * 0.345, 0, 0, m, 16, g); h = vazio(s * 0.345, 0, 0, 90, "pe_e", g); n = 10; fita("pe_esp", [(-0.20 + 0.40 * k / n, 0.045 * math.sin(math.pi * k / n) ** 0.6) for k in range(n + 1)], [(-0.20 + 0.40 * k / n, 0.030 + 0.090 * math.sin(math.pi * k / n) ** 1.4) for k in range(n + 1)], 0.036, m, h)
    caixa(0.66, 0.024, 0.035, 0, 0, 0.115, m, 0.006, pai=g); b = vazio(0, 0, 0.80, 0, "bascula", g); W, Z0, Z1 = 0.285, -0.60, 0.52; cont = [(-W, Z0), (W, Z0), (W, Z1)] + [(W * math.cos(math.pi * k / 12), Z1 + 0.13 * math.sin(math.pi * k / 12)) for k in range(1, 12)] + [(-W, Z1)]; n = len(cont); malha("vidro_esp", [(a, -0.006, c) for a, c in cont], [tuple(range(n))], liso("espelho_mat", (0.62, 0.64, 0.65), 0.05, 1.0, brilho=0.6), False, b); malha("costas_esp", [(a, 0.014, c) for a, c in cont], [tuple(range(n))[::-1]], m, False, b)
    for k in range(n): a, c = cont[k], cont[(k + 1) % n]; vara((a[0], 0, a[1]), (c[0], 0, c[1]), 0.026, m, b, 12); bola(0.026, a[0], 0, a[1], m, pai=b, seg=12)
    [cil(0.012, 0.05, s * 0.322, 0, 0, M("latao"), "X", 12, pai=b) for s in (-1, 1)]; b.rotation_euler[0] = rad(-3)                                                             # inclinado para refletir a lua do assoalho
    l = pano_de(lencol(0.62, 1.34, -0.21, 0.05, 1.53, [(0, 0.01, 0.15, 0.64, 0.12, 1.34, 0, 0.045)] + [(q, 0, 0, 0.07, 0.07, 1.10, 0, 0.03) for q in (-0.345, 0.345)], 13, semente=6, atrito=0.7), pano_velho(), "lencol", g); return dict(g=g, bascula=b, lencol=l)


BONECAS = (dict(cab=(0.030, 0.022, 0.018), ves=(0.44, 0.42, 0.37), av=(0.10, 0.045, 0.045), penteado="chanel", esc=1.0), dict(cab=(0.42, 0.31, 0.15), ves=(0.075, 0.085, 0.125), av=(0.46, 0.44, 0.39), penteado="cachos", esc=1.08),
           dict(cab=(0.13, 0.065, 0.032), ves=(0.27, 0.125, 0.115), av=(0.50, 0.48, 0.42), penteado="touca", esc=0.95), dict(cab=(0.055, 0.032, 0.020), ves=(0.19, 0.205, 0.15), av=(0.42, 0.40, 0.33), penteado="trancas", esc=1.04),
           dict(cab=(0.060, 0.034, 0.022), ves=(0.145, 0.130, 0.135), av=(0.56, 0.54, 0.48), penteado="cachos", esc=3.45))                                                  # a quinta não é da prateleira: é a do tamanho de gente (sot_boneca_grande)


def boneca(k, x, y, z, rz, chao=False):
    """Boneca de porcelana sentada, com as pernas para fora da beirada (chao = esticadas no assoalho): cabeça grande e solta (gira no pescoço), olhos de vidro escuro. As quatro são diferentes."""
    b = BONECAS[k]; g = vazio(x, y, z, rz, "boneca"); g.scale = (b["esc"],) * 3; po = liso("porcelana", (0.58, 0.535, 0.475), 0.28, brilho=0.55); ve, av = pano("ves_b%d" % k, b["ves"], 0.4, 120, 0.25), pano("av_b%d" % k, b["av"], 0.4, 120, 0.25); ol, bo = liso("olho_b", (0.010, 0.009, 0.010), 0.10, brilho=0.9), liso("boca_b", (0.20, 0.035, 0.035), 0.4); me, sa = pano("meia_b", (0.50, 0.485, 0.44), 0.3, 200, 0.2), liso("sapato_b", (0.022, 0.018, 0.018), 0.3, brilho=0.5); rnd = random.Random(k)
    saia("corpo_b", [(0.182, .016, .016, 0, 0), (0.172, .030, .024, 0, 0), (0.150, .044, .032, 0, 0), (0.100, .040, .034, 0, 0), (0.078, .046, .042, 0, -.004), (0.052, .078, .078, 0, -.026), (0.022, .092, .104, 0, -.044), (0.004, .094, .110, 0, -.048)], ve, g, 60, lambda a, t: 0.007 * max(0, t - 0.45) * math.sin(a * 13 + k), 24, True)
    fita("avental_b", [(-0.034, 0.070), (0.034, 0.070)], [(-0.030, 0.145), (0.030, 0.145)], 0.003, av, g).location = (0, -0.037, 0); torno([(0.034, 0), (0.038, 0.005), (0.018, 0.012)], 0, 0, 0.168, av, 20, g)
    for s in (-1, 1):
        if chao: tubo([(s * 0.032, -0.080, 0.022), (s * 0.038, -0.150, 0.018), (s * 0.044, -0.215, 0.017), (s * 0.046, -0.262, 0.019)], 0.0145, me, g); bola(0.021, s * 0.047, -0.272, 0.028, sa, sx=0.85, sy=0.78, sz=1.42, pai=g, seg=14)
        else: tubo([(s * 0.032, -0.080, 0.022), (s * 0.034, -0.140, 0.026), (s * 0.036, -0.172, 0.010), (s * 0.037, -0.180, -0.050), (s * 0.037, -0.180, -0.082)], 0.0145, me, g); bola(0.021, s * 0.037, -0.192, -0.092, sa, sx=0.85, sy=1.45, sz=0.80, pai=g, seg=14)
        tubo([(s * 0.040, 0, 0.156), (s * 0.064, -0.012, 0.125), (s * 0.066, -0.048, 0.092), (s * 0.048, -0.082, 0.074)], 0.0135, ve, g); bola(0.0135, s * 0.043, -0.092, 0.071, po, pai=g, seg=12)
    c = vazio(0, 0, 0.180, 0, "cabeca_b", g); cil(0.013, 0.03, 0, 0, 0.0, po, pai=c, lados=12); bola(0.050, 0, 0, 0.056, po, sx=0.94, sy=0.95, sz=1.10, pai=c, seg=30); bola(0.030, 0, -0.018, 0.030, po, sx=1.05, sy=0.95, sz=0.80, pai=c, seg=20); [bola(0.0085, s * 0.0185, -0.0425, 0.059, ol, sy=0.55, sz=1.12, pai=c, seg=14) for s in (-1, 1)]; [caixa(0.018, 0.004, 0.003, s * 0.0185, -0.0465, 0.0735, liso("sobr_b", (0.09, 0.06, 0.045), 0.9), 0, pai=c, ry=s * 8) for s in (-1, 1)]; bola(0.0065, 0, -0.0475, 0.029, bo, sx=1.35, sy=0.5, sz=0.8, pai=c, seg=12); bola(0.0048, 0, -0.0500, 0.044, po, pai=c, seg=10)
    ca = pano("cabelo_b%d" % k, b["cab"], 0.9, 90, 0.2); bola(0.0545, 0, 0.012, 0.067, ca, sx=1.0, sy=0.98, sz=1.02, pai=c, seg=28)
    if b["penteado"] == "chanel": [bola(0.026, s * 0.043, 0.006, 0.036, ca, sx=0.55, sy=1.35, sz=1.45, pai=c, seg=16) for s in (-1, 1)]; caixa(0.066, 0.016, 0.014, 0, -0.041, 0.086, ca, 0.005, pai=c); la = [bola(0.015, 0.020 + s * 0.015, -0.010, 0.124, av, sx=1.2, sy=0.45, sz=0.8, pai=c, seg=12) for s in (-1, 1)]
    if b["penteado"] == "cachos": [bola(0.0165, s * (0.047 + 0.004 * (j % 2)), 0.002 + 0.010 * (j % 2), 0.066 - 0.021 * j, ca, pai=c, seg=12) for s in (-1, 1) for j in range(5)]; [bola(0.016, (j - 2) * 0.017, -0.035, 0.100 - 0.003 * abs(j - 2), ca, pai=c, seg=12) for j in range(5)]; torno([(0.056, 0), (0.0575, 0.006), (0.056, 0.012)], 0, 0.010, 0.088, av, 28, c, rx=-14)
    if b["penteado"] == "touca": t = saia("touca_b", [(0.004, .036, .036, 0, 0), (-0.010, .060, .060, 0, 0), (-0.040, .067, .067, 0, 0), (-0.056, .061, .061, 0, 0), (-0.066, .076, .076, 0, 0)], av, c, 50, lambda a, t: 0.004 * max(0, t - 0.75) * 4 * math.sin(a * 15), 20, True); t.location = (0, 0.030, 0.112); t.rotation_euler[0] = rad(-52)
    if b["penteado"] == "trancas":
        for s in (-1, 1): [bola(0.0125 - 0.0008 * j, s * (0.050 + 0.0035 * j), -0.004 - 0.003 * j, 0.040 - 0.017 * j, ca, sz=0.95, pai=c, seg=10) for j in range(6)]; [bola(0.011, s * 0.066 + d * 0.010, -0.018, -0.058, av, sx=1.1, sy=0.5, sz=0.7, pai=c, seg=10) for d in (-1, 1)]
        caixa(0.060, 0.014, 0.012, 0, -0.040, 0.089, ca, 0.004, pai=c, ry=6)
    return dict(g=g, cabeca=c)


def gaiola(x, y, z, teto, rz=0):
    """Gaiola de arame vazia, pendurada no caibro (o eixo fica no gancho); a portinha abre."""
    g = vazio(x, y, teto, rz, "gaiola"); c = vazio(0, 0, z - teto, 0, "corpo_gaiola", g); ar = liso("arame", (0.30, 0.285, 0.25), 0.45, 0.2, brilho=0.5); R = 0.150; H1, H2 = 0.250, 0.400; tubo([(0, 0, 0), (0.0, 0, (z + H2 + 0.05 - teto))], 0.0045, pano("corda_g", (0.36, 0.29, 0.19), 0.6, 200, 0.3), g)
    torno([(R * 1.02, 0), (R * 1.06, 0.006), (R * 1.06, 0.034), (R * 1.01, 0.038), (R * 0.98, 0.012), (0.001, 0.010)], 0, 0, 0, madeira("base_g", (0.26, 0.18, 0.11), (0.14, 0.095, 0.06), 0, 0.6), 36, c)
    for k in range(20):
        a = rad(18 * k - 90)
        if k in (0, 1, 19): tubo([(R * math.cos(a), R * math.sin(a), 0.205), (R * math.cos(a), R * math.sin(a), H1), (0.80 * R * math.cos(a), 0.80 * R * math.sin(a), H1 + 0.095), (0.35 * R * math.cos(a), 0.35 * R * math.sin(a), H2 - 0.012), (0.004 * math.cos(a), 0.004 * math.sin(a), H2)], 0.0030, ar, c, res=4); continue
        tubo([(R * math.cos(a), R * math.sin(a), 0.03), (R * math.cos(a), R * math.sin(a), 0.16), (R * math.cos(a), R * math.sin(a), H1), (0.80 * R * math.cos(a), 0.80 * R * math.sin(a), H1 + 0.095), (0.35 * R * math.cos(a), 0.35 * R * math.sin(a), H2 - 0.012), (0.004 * math.cos(a), 0.004 * math.sin(a), H2)], 0.0030, ar, c, res=4)
    volta = lambda r, h, e: tubo([(r * math.cos(2 * math.pi * k / 24), r * math.sin(2 * math.pi * k / 24), h) for k in range(24)], e, ar, c, ciclico=True, res=2); volta(R, 0.205, 0.0038); volta(R, H1, 0.0038); volta(0.022, H2 + 0.022, 0.0035).rotation_euler[0] = 0; c.children[-1].location = (0, 0, 0); torno([(0.012, 0), (0.016, 0.010), (0.004, 0.022), (0.012, 0.034), (0.001, 0.046)], 0, 0, H2 - 0.006, ar, 14, c)
    p = vazio(R * math.cos(rad(-117)), R * math.sin(rad(-117)), 0.045, 0, "porta_g", c); w = 2 * R * math.sin(rad(27)); [tubo([(0, 0, 0.155 * a), (w, 0, 0.155 * a)], 0.0036, ar, p) for a in (0, 1)]; [tubo([(w * a, 0, 0), (w * a, 0, 0.155)], 0.0036 if a in (0, 1) else 0.0028, ar, p) for a in (0, 0.25, 0.5, 0.75, 1)]
    vara((-0.118, 0.02, 0.150), (0.118, 0.02, 0.150), 0.0065, M("media"), c); torno([(0.020, 0), (0.024, 0.026), (0.021, 0.026), (0.017, 0.004), (0.001, 0.004)], 0.085, 0.050, 0.040, M("louca"), 16, c); return dict(g=g, porta=p, corpo=c)


def marimbondo(x, y, z, esc=1.0):
    """Casa de marimbondo colada no caibro: gota de papel cinza em camadas, com a boca embaixo. z = onde ela gruda."""
    g = vazio(x, y, z, 0, "marimbondo"); g.scale = (esc,) * 3; pa = madeira("papel_marim", (0.44, 0.40, 0.33), (0.20, 0.18, 0.145), 0, 0.95)

    def f(u, v):
        a = 2 * math.pi * u; t = v; r = 0.128 * math.sin(math.pi * min(1, t * 0.93 + 0.055)) ** 0.62 * (0.72 + 0.42 * t); c = (t * 9 + 0.35 * math.sin(3 * a) + 0.2 * math.sin(5 * a + 1)) % 1.0; r += 0.013 * c ** 1.5 + 0.005 * math.sin(a * 2 + t * 5); return r * math.cos(a), r * math.sin(a), -0.30 * t
    grade("casa_m", 60, 54, f, pa, g); torno([(0.030, 0), (0.024, 0.030), (0.034, 0.060)], 0, 0, -0.030, pa, 16, g); b = vazio(0.020, -0.094, -0.232, 0, "boca_m", g); b.rotation_euler = (rad(128), 0, rad(12)); torno([(0.044, -0.012), (0.040, 0.010), (0.031, 0.016), (0.029, 0.010)], 0, 0, 0, pa, 24, b); torno([(0.030, 0.0), (0.030, 0.0125), (0.001, 0.0125)], 0, 0, 0, liso("boca_mar", (0.010, 0.009, 0.008), 1.0, brilho=0.0), 20, b); return g


def amarra(dx, dy, h, pai, r=0.0042, z=0.0, desvio=0.0):
    """Barbante em cruz em volta de um fardo, com o nó em cima."""
    m = liso("barbante", (0.40, 0.33, 0.21), 0.95); e = 0.003
    for eixo in (0, 1):
        a = (dx if eixo == 0 else dy) / 2 + e; k = desvio * (1 if eixo else -1); q = [(-a, 0.0), (-a, h + e), (a, h + e), (a, 0.0)]
        for (u0, w0), (u1, w1) in zip(q, q[1:]): vara(*(((u0, k, z + w0), (u1, k, z + w1)) if eixo == 0 else ((k, u0, z + w0), (k, u1, z + w1))), r, m, pai, 7)
    bola(0.011, desvio, -desvio, z + h + 0.008, m, sz=0.7, pai=pai, seg=10); [tubo([(desvio, -desvio, z + h + 0.008), (desvio + s * 0.030, -desvio - 0.012, z + h + 0.024), (desvio + s * 0.050, -desvio - 0.030, z + h + 0.005)], r * 0.8, m, pai, res=3) for s in (-1, 1)]


def jornais(x, y, rz, n=10, z=0.0):
    """Pilha de jornal velho amarrada com barbante."""
    g = vazio(x, y, z, rz, "jornais"); rnd = random.Random(n); la = madeira("jornal_lado", (0.42, 0.39, 0.31), (0.25, 0.225, 0.175), 0, 0.95); h = 0.0
    for k in range(n): e = rnd.uniform(0.022, 0.032); caixa(0.285 * rnd.uniform(0.97, 1.02), 0.375 * rnd.uniform(0.97, 1.02), e - 0.002, rnd.uniform(-0.005, 0.005), rnd.uniform(-0.006, 0.006), h, la, 0.004, pai=g, rz=rnd.uniform(-1.6, 1.6)); h += e
    plano(0.275, 0.365, 0, 0, h + 0.0005, foto_mat("jornal_sot", IMG("jornal"), None, "UV", "FLAT", 0.95, 0.9), 0, 1.0, g, "capa_j"); amarra(0.290, 0.381, h, g); return g


def papelao(x, y, rz, larg=0.44, z=0.0, tom=0.9, cordao=True):
    """Caixa de papelão fechada, amarrada."""
    g = vazio(x, y, z, rz, "caixa_papelao"); modelo("cardboard_box_01", 0, 0, 0, 0, larg=larg, pai=g, tom=tom); s = larg / 0.39; cordao and amarra(0.384 * s, 0.508 * s, 0.338 * s, g, 0.0045); return g


def pinheiro(x, y, rz):
    """A árvore de Natal de 1979 desmontada na caixa: o mastro com os galhos de cima de pé, um galho solto de fora e a estrela na ponta."""
    g = vazio(x, y, 0, rz, "natal"); W, D, HC = 0.50, 0.40, 0.31; pp = pano("papelao_c", (0.33, 0.26, 0.175), 0.3, 40, 0.35); [caixa(*d, pp, 0.002, pai=g) for d in ((W, 0.008, HC, 0, -D / 2, 0), (W, 0.008, HC, 0, D / 2, 0), (0.008, D, HC, -W / 2, 0, 0), (0.008, D, HC, W / 2, 0, 0), (W, D, 0.008, 0, 0, 0))]
    caixa(W - 0.01, 0.16, 0.005, 0, D / 2 + 0.072, HC - 0.040, pp, 0.001, pai=g, rx=-32); [caixa(0.15, D - 0.01, 0.005, s * (W / 2 + 0.068), 0, HC - 0.038, pp, 0.001, pai=g, ry=s * 32) for s in (-1, 1)]; t = plano(0.42, 0.262, 0.0, -D / 2 - 0.0062, 0.150, foto_mat("natal_sot", IMG("natal"), None, "UV", "FLAT", 1.0, 0.9, alfa="canal"), 90, 0, g, "letreiro_n"); t.visible_shadow = False
    a = vazio(0.0, 0.01, 0.0, 0, "arvore", g); fo, fo2 = liso("agulha_n", (0.040, 0.078, 0.036), 0.75, brilho=0.25), liso("agulha_n2", (0.070, 0.115, 0.055), 0.75, brilho=0.25); vara((0, 0, 0.02), (0, 0, 0.985), 0.011, M("ferro"), a); rnd = random.Random(79); V, F = ([], []), ([], [])

    def galho(p, q, larg, n):                                                          # um galho: arame com agulhas curtas dos dois lados
        d = q - p; lado = d.cross(Vector((0, 0, 1))).normalized(); cima = lado.cross(d).normalized()
        for i in range(n):
            t = (i + rnd.random()) / n; o = p + d * t; an = rnd.uniform(0, 6.283); c = larg * (1.05 - 0.55 * t) * rnd.uniform(0.75, 1.15); w = (lado * math.cos(an) + cima * math.sin(an) * 0.75 + d.normalized() * 0.62).normalized() * c; e = d.normalized().cross(w).normalized() * 0.0036; j = rnd.randrange(2); b = len(V[j]); V[j].extend(tuple(v) for v in (o - e, o + e, o + w)); F[j].append((b, b + 1, b + 2))
    for k in range(8):
        z = 0.345 + 0.078 * k; r = 0.285 * (1 - k / 9.4); m = max(6, 13 - k)
        for i in range(m): an = 2 * math.pi * (i + 0.5 * (k % 2)) / m + rnd.uniform(-0.12, 0.12); galho(Vector((0, 0, z + 0.045)), Vector((r * math.cos(an), r * math.sin(an), z - 0.035 + rnd.uniform(-0.012, 0.012))), 0.060, 84)
    galho(Vector((0, 0, 0.90)), Vector((0, 0, 1.0)), 0.040, 50); [malha("agulhas", V[j], F[j], (fo, fo2)[j], False, a) for j in (0, 1)]; V, F = ([], []), ([], [])
    es = vazio(0, 0, 1.035, 0, "estrela", a); pt = [((0.068 if k % 2 == 0 else 0.028) * math.sin(math.pi * k / 5), (0.068 if k % 2 == 0 else 0.028) * math.cos(math.pi * k / 5)) for k in range(10)]; malha("estrela_m", [(0, -0.013, 0), (0, 0.013, 0)] + [(px, 0, pz) for px, pz in pt], [(0, 2 + k, 2 + (k + 1) % 10) for k in range(10)] + [(1, 2 + (k + 1) % 10, 2 + k) for k in range(10)], liso("estrela_lat", (0.66, 0.56, 0.30), 0.35, 0.2, brilho=0.7), False, es); return dict(g=g, arvore=a, estrela=es)


def bolas_natal(x, y, rz):
    """A caixa de bolas de vidro: três fileiras de quatro, com divisória."""
    g = vazio(x, y, 0, rz, "caixa_bolas"); pp = pano("papelao_b", (0.40, 0.33, 0.235), 0.4, 60, 0.35); W, D, HC = 0.440, 0.335, 0.070; [caixa(*d, pp, 0.002, pai=g) for d in ((W, D, 0.006, 0, 0, 0), (W, 0.007, HC, 0, -D / 2, 0), (W, 0.007, HC, 0, D / 2, 0), (0.007, D, HC, -W / 2, 0, 0), (0.007, D, HC, W / 2, 0, 0))]; [caixa(W, 0.004, 0.045, 0, (k - 0.5) * D / 3, 0.006, pp, 0, pai=g) for k in (0, 1)]; [caixa(0.004, D, 0.045, (k - 1) * W / 4, 0, 0.006, pp, 0, pai=g) for k in range(3)]
    cor = [liso("bola_clara", (0.60, 0.60, 0.58), 0.16, 0.25, brilho=0.8), liso("bola_escura", (0.075, 0.018, 0.020), 0.14, 0.1, brilho=0.9), liso("bola_media", (0.27, 0.20, 0.075), 0.16, 0.2, brilho=0.8)]; bs = []
    for j in range(3):
        for i in range(4): b = vazio((i - 1.5) * W / 4, (j - 1) * D / 3, 0.052, 0, "bola_n", g); bola(0.0465, 0, 0, 0, cor[(i + 2 * j) % 3], pai=b, seg=26); torno([(0.013, 0), (0.013, 0.013), (0.001, 0.014)], 0, 0, 0.0440, M("latao"), 14, b); b.rotation_euler = (rad((i * 37 + j * 53) % 40 - 20), rad((i * 61 + j * 29) % 40 - 20), 0); bs.append(b)
    return dict(g=g, bolas=bs)


CASACOS = (((0.120, 0.114, 0.118), 1.00, 0.0), ((0.480, 0.425, 0.335), 0.84, 0.6), ((0.230, 0.224, 0.230), 0.95, 1.7))


def casaco(k, x, y, z, rz=0):
    """Casaco no gancho: ombros caídos, mangas soltas, gola e botões. O eixo fica no gancho."""
    cor, comp, fase = CASACOS[k]; g = vazio(x, y, z, rz, "casaco"); c = pano("casaco_s%d" % k, cor, 0.5, 60, 0.3); go = pano("gola_s%d" % k, tuple(v * (1.9 if k != 1 else 0.55) for v in cor), 0.5, 60, 0.2)

    def corpo(u, v):
        a = 2 * math.pi * u - math.pi / 2; o = min(1.0, v / 0.13); w = 0.030 + 0.080 * o ** 0.55 + 0.028 * v; dp = 0.034 + 0.030 * o ** 0.7 + 0.018 * v; pr = 0.011 * math.sin(a * 6 + v * 2.2 + fase) * v ** 0.8; return (w + pr) * math.cos(a), -0.066 + (dp + pr) * math.sin(a), -0.012 - comp * v - 0.055 * abs(math.cos(a)) ** 1.4 * o
    grade("casaco_c", 64, 28, corpo, c, g, 0.006)
    for s in (-1, 1): tromba("manga_c", [(s * 0.062, -0.066, -0.046, 0.014), (s * 0.086, -0.069, -0.078, 0.034), (s * 0.106, -0.075, -0.150, 0.042), (s * 0.114, -0.088, -0.330, 0.036), (s * 0.110, -0.098, -0.540, 0.034), (s * 0.107, -0.100, -0.620, 0.038)], c, g, 20, 14, lambda a, t: 1 + 0.06 * math.sin(3 * a + 11 * t), 0.003); malha("lapela", [(s * 0.004, -0.150, -0.33), (s * 0.058, -0.143, -0.20), (s * 0.052, -0.118, -0.062), (s * 0.006, -0.098, -0.040)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], go, False, g)
    [bola(0.0105, 0.012, -0.132 - 0.0175 * j, -0.40 - 0.115 * j, aluminio(), sy=0.5, pai=g, seg=10) for j in range(3)]; tubo([(-0.012, -0.045, -0.018), (0, -0.030, 0.016), (0.012, -0.045, -0.018)], 0.003, go, g); return g


def cabide(N, x, y, z):
    """Régua de ganchos na empena, com três casacos."""
    g = vazio(x, y, z, 0, "cabide"); m = M("escura_x"); caixa(0.96, 0.024, 0.085, 0, -0.012, -0.040, m, 0.006, pai=g); N["casacos"] = []
    for k in range(3): xx = (k - 1) * 0.312; tubo([(xx, -0.020, -0.012), (xx, -0.055, -0.024), (xx, -0.072, -0.004), (xx, -0.070, 0.026)], 0.0065, M("latao"), g); bola(0.0105, xx, -0.070, 0.030, M("latao"), pai=g, seg=10); N["casacos"].append(casaco(k, x + xx, y, z - 0.004, (4, -3, 2)[k]))
    N["cabide"] = g; return g


def chapeu(x, y, z, palha=False, nome="chapeu"):
    """Chapéu com a aba para baixo; o de palha é claro e tem fita escura."""
    g = vazio(x, y, z, 0, nome); f = madeira("palha_c", (0.52, 0.43, 0.26), (0.35, 0.28, 0.16), 2, 0.9) if palha else pano("feltro_s", (0.060, 0.052, 0.047), 0.6, 80, 0.3); a = 0.185 if palha else 0.155
    ab = grade("aba", 56, 6, lambda u, v: ((0.088 + (a - 0.088) * v) * math.cos(2 * math.pi * u), (0.098 + (a * 1.08 - 0.098) * v) * math.sin(2 * math.pi * u), (0.016 * math.cos(4 * math.pi * u) - 0.004 if not palha else 0.006 * math.sin(6 * math.pi * u)) * v ** 1.6), f, g, 0.004); torno([(0.090, -0.002), (0.0885, 0.050), (0.080, 0.092), (0.066, 0.106), (0.034, 0.100 if palha else 0.092), (0.001, 0.098 if palha else 0.088)], 0, 0, 0, f, 40, g).scale = (1, 1.10, 1); torno([(0.0915, 0.002), (0.0905, 0.034)], 0, 0, 0, M("breu") if palha else pano("fita_c", (0.20, 0.185, 0.165), 0.3, 80, 0.2), 40, g).scale = (1, 1.10, 1); return g


def caixote(x, y, rz, w=0.46, d=0.42, h=0.24, tom=1.0, z=0.0):
    """Caixote de ripas, de boca para baixo: serve de mesinha."""
    g = vazio(x, y, z, rz, "caixote"); m = textura("caixote_sot%d" % round(tom * 10), "worn_planks", 0.8, (1.25 * tom, 1.05 * tom, 0.84 * tom), rel=1.2, sujeira=0.25, mundo=False); n = 4; [caixa(w, d / n - 0.010, 0.016, 0, (k - (n - 1) / 2) * d / n, h - 0.016, m, 0.003, pai=g) for k in range(n)]; [caixa(0.036, 0.036, h - 0.017, sx * (w / 2 - 0.034), sy * (d / 2 - 0.034), 0, m, 0.003, pai=g) for sx in (-1, 1) for sy in (-1, 1)]; k = max(2, round(h / 0.095)); a = (h - 0.020) / k
    for i in range(k): zz = 0.004 + i * a; [caixa(w, 0.014, a - 0.014, 0, s * (d / 2 - 0.007), zz, m, 0.003, pai=g) for s in (-1, 1)]; [caixa(0.014, d - 0.030, a - 0.014, s * (w / 2 - 0.007), 0, zz, m, 0.003, pai=g) for s in (-1, 1)]
    return g


def prateleira(N, x, y, z, rz):
    """Tábua pendurada nos caibros por cordas, com as quatro bonecas sentadas na beirada."""
    g = vazio(x, y, z, rz, "prateleira"); m = textura("prat_sot", "worn_planks", 1.0, (0.85, 0.71, 0.57), rel=1.2, sujeira=0.25, mundo=False); caixa(1.36, 0.25, 0.028, 0, 0, -0.028, m, 0.004, pai=g); co = pano("corda_g", (0.36, 0.29, 0.19), 0.6, 200, 0.3); c, s = math.cos(rad(rz)), math.sin(rad(rz))
    for u in (-0.62, 0.62):
        for w in (-0.095, 0.095): h = forro(x + u * c - w * s) + 0.03 - z; tubo([(u, w, -0.034), (u, w, h * 0.5), (u, w, h)], 0.0055, co, g, res=2); bola(0.013, u, w, -0.036, co, pai=g, seg=10)
    N["bonecas"] = []
    for k in range(4): u, w = -0.465 + 0.31 * k, 0.030; N["bonecas"].append(boneca(k, x + u * c - w * s, y + u * s + w * c, z + 0.001, rz + (-4, -9, 3, -6)[k]))
    N["prateleira"] = g; return g


def pano_velho(): return pano("lencol_s", (0.46, 0.45, 0.42), 0.3, 160, 0.35)


def poltrona(x, y, rz):
    """Poltrona debaixo de um lençol: encosto, braços e assento se leem pelo pano, e os pés aparecem na barra."""
    g = vazio(x, y, 0, rz, "poltrona"); mv = modelo("ArmChair_01", 0, 0, 0, 0, larg=0.78, pai=g); c = [(0, -0.04, 0, 0.64, 0.62, 0.45, 0, 0.06), (0, 0.27, 0, 0.70, 0.20, 1.01, 0, 0.08), (-0.345, -0.03, 0, 0.13, 0.62, 0.665, 0, 0.05), (0.345, -0.03, 0, 0.13, 0.62, 0.665, 0, 0.05)]
    return dict(g=g, movel=mv, lencol=pano_de(lencol(1.40, 1.70, 0, 0.12, 1.08, c, 4, sobra=0.95), pano_velho(), "lencol", g))


def comoda(x, y, rz):
    """Cômoda baixa meio coberta: embaixo do lençol ainda se veem as gavetas."""
    g = vazio(x, y, 0, rz, "comoda"); mv = modelo("vintage_wooden_drawer_01", 0, 0, 0, 0, larg=0.80, pai=g); return dict(g=g, movel=mv, lencol=pano_de(lencol(1.30, 1.10, 0, 0, 0.75, [(0, 0, 0, 0.82, 0.46, 0.66, 0, 0.02)], 6, semente=4), pano_velho(), "lencol", g))


def monta():
    N = {}; reb = textura("reboco_sot", "damaged_plaster", 2.3, (0.80, 0.77, 0.72), rel=1.6, sujeira=0.45, suj_esc=0.9, contraste=0.8); assoalho(); N["empena"] = empena(P, True, reb, "casca_fundo"); empena(0, False, reb, "casca_frente"); [caixa(0.1, P, BEIRA + 0.2, x, P / 2, 0, reb, 0, nome="casca_lado") for x in (-0.05, L + 0.05)]; telhado(N); oculo(N); alcapao(N)
    # as doze malas, em três pilhas de quatro, numeradas de baixo para cima
    N["malas"] = []
    for i, (x, y, r) in enumerate(((0.95, 2.05, 50), (0.78, 2.75, 58), (0.70, 3.45, 66))):
        for k in range(4): n = i * 4 + k; N["malas"].append(mala(n + 1, x, y, 0.203 * k, r + (-4, 3, -2, 5)[k], (1.3, 2.6, 0.9, 1.9, 2.3, 1.0, 1.7, 1.2, 1.0, 2.0, 1.4, 2.5)[n], "02" if n in (3, 8) else "01", (3, -4, 2, -3, 4, -2)[n % 6]))
    prateleira(N, 0.74, 3.18, 1.04, 80); cabide(N, 1.165, P - 0.018, 1.34); N["comoda"] = comoda(1.00, 4.32, 12); N["manequim"] = manequim(2.02, 4.40, 20); N["bau"] = bau(1.74, 3.48, 24); N["jornais"] = jornais(1.60, 2.72, 30)
    N["caixote_m"] = caixote(1.14, 1.34, 42, 0.46, 0.40, 0.30, 0.8); N["maquina"] = maquina(1.14, 1.34, 0.301, 42); N["papelao"] = papelao(1.80, 1.18, 14)
    # do lado direito: o canto da Célia, o espelho, a poltrona, o Natal e o gramofone
    N["berco"] = berco(3.42, 4.26, -8); N["espelho"] = espelho(4.09, 4.64, -26); N["cadeirao"] = cadeirao(4.77, 4.51, -26); N["poltrona"] = poltrona(4.84, 3.46, -34); N["natal"] = pinheiro(5.02, 2.55, -58)
    N["caixote_g"] = caixote(4.70, 1.61, -46, 0.46, 0.46, 0.15); N["gramofone"] = gramofone(4.70, 1.61, 0.151, -46); N["bolas"] = bolas_natal(3.88, 1.66, -18); N["gaiola"] = gaiola(0.84, CAIBROS[3], 0.98, forro(0.84), 60); N["marimbondo"] = marimbondo(1.98, CAIBROS[6], forro(1.98) + 0.01, 1.2)
    N["chapeus"] = [chapeu(1.18, 4.29, 0.688), chapeu(1.80, 1.18, 0.402, True)]; N["chapeus"][0].rotation_euler[2] = rad(35); N["chapeus"][1].rotation_euler[2] = rad(-20); lampiao(N, 3.20, CAIBROS[4] - 0.02, 1.62)
    # a lua: um foco lá de fora que passa só pelo óculo e desenha a cruz da janela no assoalho
    cx, cz, r = OCULO; N["lua"] = foco(cx + 0.37, P + 5.5, cz + 4.24, 5500, (cx, P, cz), 9.0, "out", 0.02, (0.80, 0.88, 1.0), 0.05); N["ceu"] = area(cx, P - 0.06, cz, 9, (0, -1, -0.55), 0.62, "out", (0.78, 0.86, 1.0))
    mundo(0.095, (0.62, 0.62, 0.62)); camera(**CAM); return N


ESTADOS = {}; ANOM = {}; NOITES = {}; QUADROS = {}; PODE = []
historia(globals())
