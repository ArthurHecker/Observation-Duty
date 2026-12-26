"""CAM 4 · Corredor: as aparições da rodada 7, e as três peças novas da casa parada que elas usam (cabideiro de chapéus, quadro de chaves e relógio cuco, montadas por comodo_corredor.monta).
Cada função muda o cômodo parado e desfaz sozinha no fim. q de 0 a 1 nas que acontecem uma vez; número do quadro nas que se repetem.
Na parede da esquerda da imagem (x = L) o grupo leva rz −90 e o x dele corre para o fundo; na da direita (x = 0), rz 90 e o x dele corre para a câmera. Nos dois, a frente é −Y."""
from comodo_corredor import *
import comodo_corredor as C

suave = lambda t: (lambda k: k * k * (3 - 2 * k))(max(0.0, min(1.0, t)))
trecho = lambda q, a, b: suave((q - a) / (b - a))                                      # quanto já andou o que acontece entre a e b
PI2 = 2 * math.pi
def em_volta(n, a0=0.0): return [a0 + PI2 * k / n for k in range(n)]


# ── chapéus: z = 0 na aba, copa para cima, frente em −Y ─────────────
def _copa(nome, pai, mat, a, b, aba, alto, onda_aba, topo_, conta=30, anel=0.0, fita=None, fita_h=0.030, beira=0.004):
    """Chapéu de aba: a, b = meia-largura e meio-comprimento da cabeça; aba(f) = largura da aba no ângulo f (0 = lado, −90° = frente); onda_aba(f, t) = altura dela (t de 0 na copa a 1 na beira);
    topo_(x, y, t) = o que se tira do tampo (vinco), t = 0 no centro e 1 na quina. anel = relevo da trança da palha."""
    NV = 46 + conta * 3

    def f(u, v):
        w = PI2 * u; c, s = math.cos(w), math.sin(w); q = v * 3.0
        if q < 1: t = 1 - q; r = t * aba(w); return ((a + r) * c, (b + r) * s, onda_aba(w, t) + anel * math.sin(t * conta * PI2 / 2.2))                                       # da beira até a copa
        if q < 2: t = q - 1; k = 1 - 0.13 * t ** 1.6; z = alto * 0.90 * t; k -= 0.075 * max(0, (t - 0.80) / 0.20) ** 2; return (a * k * c, b * k * s, z - topo_(a * k * c, b * k * s, 1.0) * t ** 3 + anel * 0.6 * math.sin(t * conta * PI2 / 3))
        t = 3 - q; k = 0.795 * t; z = alto * (0.90 + 0.10 * (1 - t ** 2.6)); return (a * k * c, b * k * s, z - topo_(a * k * c, b * k * s, t) + anel * math.sin(t * conta * PI2 / 3))
    o = grade(nome, 60, NV, f, mat, pai, beira)
    if fita: grade("fita_c", 60, 4, lambda u, v: ((a * 1.022 - 0.004 * v) * math.cos(PI2 * u), (b * 1.018 - 0.004 * v) * math.sin(PI2 * u), 0.002 + fita_h * v), fita, pai, 0.003)
    return o


def chapeu_palha(pai, x, y, z, giro=(0, 0, 0)):
    g = vazio(x, y, z, 0, "ch_palha", pai); g.rotation_euler = tuple(rad(k) for k in giro)
    _copa("palha_c", g, pano("palha_ch7", (0.62, 0.54, 0.38), 0.9, 90, 0.18), 0.074, 0.092, lambda w: 0.069, 0.098, lambda w, t: 0.014 * t * t * math.cos(2 * w) - 0.004 * t, lambda px, py, t: 0.0, 9, 0.0011, liso("fita_p7", (0.018, 0.016, 0.015), 0.6), 0.032); return g


def chapeu_feltro(pai, x, y, z, giro=(0, 0, 0)):
    g = vazio(x, y, z, 0, "ch_feltro", pai); g.rotation_euler = tuple(rad(k) for k in giro)
    def vinco(px, py, t): fr = max(0.0, min(1.0, (0.060 - py) / 0.12)); return 0.026 * math.exp(-(px / 0.019) ** 2) * min(1, (1.15 - t) * 3) * (0.55 + 0.45 * fr) + 0.016 * math.exp(-((abs(px) - 0.052) / 0.018) ** 2) * math.exp(-((py + 0.052) / 0.030) ** 2)
    _copa("feltro_c", g, pano("feltro7", (0.135, 0.115, 0.095), 0.5, 140, 0.15), 0.071, 0.092, lambda w: 0.053, 0.118, lambda w, t: t * t * (0.017 * math.cos(w) ** 2 - 0.018 * max(0.0, -math.sin(w)) + 0.010 * max(0.0, math.sin(w))), vinco, 8, 0.0, liso("fita_f7", (0.012, 0.011, 0.011), 0.5), 0.036, 0.0045); return g


def bone(pai, x, y, z, giro=(0, 0, 0)):
    """Boné de aba dura: a frente clara, o resto escuro."""
    g = vazio(x, y, z, 0, "ch_bone", pai); g.rotation_euler = tuple(rad(k) for k in giro); es, cl = pano("bone_e", (0.030, 0.036, 0.055), 0.4, 200, 0.1), pano("bone_c", (0.66, 0.64, 0.58), 0.4, 200, 0.12); a, b, h = 0.074, 0.090, 0.112

    def casca_(u, v, w0, w1, e=1.0): w = w0 + (w1 - w0) * u; el = v * math.pi / 2; r = math.cos(el) ** 0.72; gomo = 1 - 0.018 * abs(math.sin(3 * (w - math.pi / 2))) ** 0.25; return (a * e * r * gomo * math.cos(w), b * e * r * gomo * math.sin(w), h * e * math.sin(el) ** 0.9)
    grade("bone_tras", 46, 18, lambda u, v: casca_(u, v, rad(-28), rad(208)), es, g, 0.003); grade("bone_frente", 26, 18, lambda u, v: casca_(u, v, rad(208), rad(332)), cl, g, 0.003); bola(0.008, 0, 0, h + 0.002, es, sz=0.6, pai=g, seg=12)
    grade("bone_aba", 26, 8, lambda u, v: (lambda w, r: ((a - 0.004 + 0.012 * v) * math.cos(w) * 1.02, (b - 0.004) * math.sin(w) - r * v, 0.004 - 0.020 * v ** 1.2 - 0.030 * v * abs(2 * u - 1) ** 2.2))(rad(205 + 130 * u), 0.076 * (1 - 0.55 * abs(2 * u - 1) ** 2.4)), es, g, 0.0045)
    grade("bone_escudo", 10, 6, lambda u, v: casca_(0.32 + 0.36 * u, 0.20 + 0.34 * v, rad(208), rad(332), 1.02), es, g, 0.002); return g


# ── guarda-chuva pendurado pelo cabo ────────────────────────────────
AP, COMP, NR = -0.800, 0.545, 8                                                         # ponta do pano na haste, comprimento e número das varetas


def _vareta(e, t):
    """Distância da haste e altura num ponto da vareta: e = quanto está aberto, t de 0 na ponta a 1 na beira."""
    n = 24; r = h = 0.0
    for k in range(round(t * n)): s = (k + 0.5) / n; a = rad((3.0 + 3.5 * s) * (1 - e) + (88 - 40 * s ** 1.25) * e); r += math.sin(a) * COMP / n; h += math.cos(a) * COMP / n
    return r + 0.010, AP + 0.006 + h


def guarda_chuva(pai, x, y, z, giro=(0, 0, 0), q=0.0, semente=2):
    """O topo do cabo fica na origem (é o que se apoia no gancho); a haste desce e a ponta fica embaixo. q de 0 (fechado) a 1 (aberto): as varetas giram em volta da ponta, o pano estica e a argola sobe pela haste."""
    g = vazio(x, y, z, 0, "guarda_chuva", pai); g.rotation_euler = tuple(rad(k) for k in giro); ac, pr = liso("aco_g", (0.42, 0.42, 0.42), 0.3, 0.6), pano("pano_g7", (0.024, 0.024, 0.027), 0.35, 260, 0.1); pr.use_backface_culling = False; mb = madeira("cabo_g", (0.46, 0.30, 0.16), (0.30, 0.18, 0.09), rugos=0.35)
    tubo([(-0.078, 0, -0.085), (-0.080, 0, -0.045), (-0.070, 0, -0.012), (-0.040, 0, 0.008), (-0.008, 0, -0.012), (0.0, 0, -0.050), (0.0, 0, -0.105), (0.0, 0, -0.175)], 0.0115, mb, g, "cabo_guarda"); cil(0.0045, 0.62, 0, 0, -0.48, ac, lados=10, pai=g); torno([(0.0125, -0.180), (0.0130, -0.160), (0.0125, -0.150)], 0, 0, 0, ac, 14, g); torno([(0.0015, AP - 0.075), (0.0045, AP - 0.060), (0.0060, AP - 0.010), (0.013, AP - 0.002), (0.013, AP + 0.012)], 0, 0, 0, ac, 14, g)
    e = suave(q); torce = 0.55 * (1 - e); T_ = [_vareta(e, k / 24) for k in range(25)]; em_ = lambda t: tuple(float(np.interp(t, [k / 24 for k in range(25)], [p[i] for p in T_])) for i in (0, 1))

    def pano_(u, v):
        w = PI2 * u; r, h = em_(v); k = (u * NR) % 1.0; meio = math.sin(math.pi * k); aberto = 1 - 0.105 * meio * (0.35 + 0.65 * v) * e; fechado = 1 + (0.95 * meio ** 1.5 * min(1, v * 3.2) * (1 - 0.45 * v)) ; f = aberto * e + (fechado * (1 - e)); w += torce * v * (1 if e < 1 else 0) + 0.45 * meio * v * (1 - e) ** 2
        return (r * f * math.cos(w), r * f * math.sin(w), h + 0.012 * meio * v * (1 - e) - 0.020 * meio * v ** 2 * e)
    grade("pano_guarda", 96, 26, pano_, pr, g, 0.0018); zc = AP + 0.03 + (0.075 + 0.27 * (1 - e)); zc = min(zc, -0.40); torno([(0.0105, zc - 0.02), (0.0115, zc), (0.0095, zc + 0.022)], 0, 0, 0, ac, 14, g)
    if q > 0.02:
        for w in em_volta(NR):
            wt = lambda t: w + torce * t; tubo([(lambda r, h: ((r - 0.004) * math.cos(wt(t)), (r - 0.004) * math.sin(wt(t)), h + 0.005))(*em_(t)) for t in (0.02, 0.2, 0.4, 0.6, 0.8, 1.0)], 0.0022, ac, g, "vareta", res=3); r, h = em_(0.48); tubo([(0.010 * math.cos(w), 0.010 * math.sin(w), zc), ((r - 0.006) * math.cos(wt(0.48)), (r - 0.006) * math.sin(wt(0.48)), h + 0.005)], 0.0020, ac, g, "vareta", res=2); r, h = em_(1.0); bola(0.0048, r * math.cos(wt(1)), r * math.sin(wt(1)), h, ac, pai=g, seg=8)
    else: r, h = em_(0.62); grade("tira_g", 30, 2, lambda u, v: ((r * 1.62) * math.cos(PI2 * u), (r * 1.62) * math.sin(PI2 * u), h - 0.012 + 0.020 * v), liso("tira_g7", (0.045, 0.045, 0.048), 0.5), g, 0.002)
    return g


# ── cabideiro ───────────────────────────────────────────────────────
YC, YG = 5.92, 5.545                                                                   # o meio do cabideiro, na parede da esquerda da imagem, e onde pende o guarda-chuva
ZP, ZB = 2.786, 2.545                                                                  # altura dos pinos de cima e dos de baixo: tudo fica acima do que já se escreveu e riscou nesta parede
TOMBO, EG = 50, 0.80                                                                   # quanto o chapéu se debruça do pino (a copa aponta para o corredor e para cima); tamanho do guarda-chuva


def cabideiro():
    """Cabideiro de parede de duas travessas. Em cima: guarda-chuva, chapéu de feltro, chapéu de palha e boné; a de baixo está vazia."""
    g = vazio(L, YC, 0, -90, "cabideiro"); mt, mx, mv = madeira("cab_m", (0.215, 0.130, 0.075), (0.120, 0.070, 0.040), 0, 0.4), madeira("cab_v", (0.215, 0.130, 0.075), (0.120, 0.070, 0.040), 2, 0.4), madeira("cab_p", (0.34, 0.22, 0.13), (0.20, 0.12, 0.07), 1, 0.4); lat = lambda yy: YC - yy
    caixa(0.86, 0.020, 0.068, lat(5.90), -0.010, ZP - 0.034, mt, 0.005, pai=g); caixa(0.86, 0.025, 0.008, lat(5.90), -0.0125, ZP + 0.034, mt, 0.002, pai=g); caixa(0.70, 0.020, 0.048, lat(5.98), -0.010, ZB - 0.024, mt, 0.005, pai=g); [caixa(0.046, 0.014, ZP - ZB - 0.050, lat(yy), -0.007, ZB + 0.020, mx, 0.003, pai=g) for yy in (5.67, 6.27)]
    def pino(yy, z, c=0.090): p = vazio(lat(yy), -0.018, z, 0, "pino", g); p.rotation_euler[0] = rad(62); torno([(0.017, 0), (0.017, 0.006), (0.009, 0.014), (0.0085, c * 0.70), (0.014, c * 0.86), (0.0165, c * 0.95), (0.012, c)], 0, 0, 0, mv, 16, p); return p
    caixa(0.052, 0.022, 0.165, lat(YG - 0.032), -0.011, ZP - 0.040, mx, 0.004, pai=g); pino(YG - 0.032, ZP + 0.086, 0.080); [pino(yy, ZP, 0.10) for yy in (5.795, 6.025, 6.245)]; [pino(yy, ZB, 0.085) for yy in (5.70, 5.92, 6.14)]
    ch = [chapeu_feltro(g, lat(5.795), -0.100, 2.722, (TOMBO, 4, 0)), chapeu_palha(g, lat(6.025), -0.112, 2.720, (TOMBO, -5, 0)), bone(g, lat(6.245), -0.088, 2.728, (TOMBO + 4, 3, 0))]
    gc = guarda_chuva(g, lat(YG), -0.055, ZP + 0.138, (0, 0, 180)); gc.scale = (EG,) * 3; return dict(g=g, chapeus=ch, guarda=gc, lat=lat)


# ── quadro de chaves ────────────────────────────────────────────────
YK = 6.100; NOMES_K = ("SALA", "VÓ", "DAVI", "SÓTÃO", "PORÃO")


def chave(pai, x, y, z, tipo=0, comp=0.112):
    """Chave antiga, pendurada pela argola: z é o alto da argola, por dentro."""
    g = vazio(x, y, z, 0, "chave", pai); f = liso("ferro_ch", (0.030, 0.028, 0.026), 0.42, 0.55, brilho=0.6); R_ = 0.0185
    if tipo == 1: [tubo([(cx + 0.0115 * math.cos(w), 0, cz + 0.0115 * math.sin(w)) for w in em_volta(12)], 0.0036, f, g, "argola", True) for cx, cz in ((-0.0115, -0.018), (0.0115, -0.018), (0, -0.002))]
    elif tipo == 2: tubo([(0.0230 * math.sin(w) ** 3, 0, -0.017 + 0.0205 * (0.8125 * math.cos(w) - 0.3125 * math.cos(2 * w) - 0.125 * math.cos(3 * w) - 0.0625 * math.cos(4 * w))) for w in em_volta(20)], 0.0036, f, g, "argola", True)
    else: tubo([(R_ * (1.12 if tipo == 3 else 1) * math.cos(w), 0, -0.0155 + R_ * (0.88 if tipo == 3 else 1) * math.sin(w)) for w in em_volta(16)], 0.0040, f, g, "argola", True)
    z0 = -0.034; torno([(0.0048, z0 - comp), (0.0052, z0 - comp + 0.004), (0.0052, z0 - 0.012), (0.0088, z0 - 0.010), (0.0088, z0 - 0.005), (0.0055, z0 - 0.003), (0.0075, z0), (0.0050, z0 + 0.004)], 0, 0, 0, f, 14, g)
    for dz, h, w in ((0.006, 0.010, 0.026), (0.016, 0.006, 0.014), (0.022, 0.012, 0.026)): caixa(w, 0.0055, h, w / 2, 0, z0 - comp + dz, f, 0.0008, pai=g)
    return g


def quadro_chaves():
    """Quadro de fundo claro com cinco ganchos, cada um com a plaquinha do cômodo e uma chave grande de ferro."""
    g = vazio(0.0, YK, 0, 90, "quadro_chaves"); W, H_, z0 = 0.304, 0.322, 2.418; mt, mv = madeira("cab_m", (0.215, 0.130, 0.075), (0.120, 0.070, 0.040), 0, 0.4), madeira("cab_v", (0.215, 0.130, 0.075), (0.120, 0.070, 0.040), 2, 0.4)
    caixa(W - 0.02, 0.014, H_ - 0.02, 0, -0.007, z0 + 0.01, pano("fundo_k", (0.56, 0.52, 0.42), 0.15, 120, 0.25), 0, pai=g); [caixa(0.024, 0.030, H_, s * (W / 2 - 0.012), -0.015, z0, mv, 0.005, pai=g) for s in (-1, 1)]; [caixa(W - 0.044, 0.030, 0.024, 0, -0.015, z, mt, 0.005, pai=g) for z in (z0, z0 + H_ - 0.024)]
    t = papel_plano("r7_corredor_chaves.png", 0, -0.0150, z0 + H_ - 0.049, 0.200, 0.040, 90, 0, g, True, 0.7); t.visible_shadow = False; lt = M("latao"); ks, gs, ps = [], [], []
    for k, n in enumerate(NOMES_K):
        x = (k - 2) * 0.048 - 0.008; p = papel_plano("r7_corredor_placa_%d.png" % k, x, -0.0165, z0 + H_ - 0.086, 0.044, 0.0196, 90, 0, g, False, 0.5); caixa(0.0455, 0.0022, 0.0215, x, -0.0151, z0 + H_ - 0.0973, lt, 0.0005, pai=g)
        zg = z0 + H_ - 0.112; gs.append(tubo([(x, -0.013, zg + 0.006), (x, -0.026, zg + 0.005), (x, -0.036, zg - 0.002), (x, -0.041, zg + 0.008), (x, -0.041, zg + 0.013)], 0.0026, lt, g, "gancho_k")); c = chave(g, x, -0.030, zg + 0.001, (0, 1, 3, 2, 0)[k], (0.112, 0.105, 0.108, 0.104, 0.118)[k]); c.rotation_euler = (rad(4), rad((-2, 1.5, -1, 2, -1.5)[k]), rad((8, -10, 6, -6, 10)[k])); ks.append(c); ps.append((x, zg + 0.001, (0, 1, 3, 2, 0)[k], (0.112, 0.105, 0.108, 0.104, 0.118)[k]))
    return dict(g=g, chaves=ks, ganchos=gs, pos=ps)


# ── relógio cuco ────────────────────────────────────────────────────
YR = 5.745


def pinha(pai, x, y, z, r=0.026, h=0.082):
    """Peso de cuco em forma de pinha: z é o alto dela."""
    g = vazio(x, y, z, 0, "pinha", pai); f = liso("pinha_f", (0.115, 0.080, 0.052), 0.5, 0.35, brilho=0.5); torno([(0.002, -h), (r * 0.55, -h * 0.86), (r * 0.86, -h * 0.60), (r * 0.86, -h * 0.36), (r * 0.50, -h * 0.10), (0.006, 0.0)], 0, 0, 0, f, 16, g)
    for i in range(7):
        t = (i + 0.6) / 7; rr = r * math.sin(math.pi * (0.10 + 0.82 * t)) ** 0.7
        for w in em_volta(8, (i % 2) * PI2 / 16): b = bola(0.0098, rr * 0.92 * math.cos(w), rr * 0.92 * math.sin(w), -h * t, f, 0.62, 1.0, 0.95, g, "escama", 8); b.rotation_euler = (0, rad(28), w)
    return g


def cuco():
    """Relógio cuco: a casinha de telhado de duas águas com folhas entalhadas, o mostrador claro, a portinha no alto e os dois pesos de pinha pendurados."""
    g = vazio(0.0, YR, 0, 90, "cuco"); mb, me, cl = madeira("cuco_m", (0.150, 0.088, 0.050), (0.080, 0.046, 0.027), 2, 0.4), madeira("cuco_e", (0.085, 0.050, 0.030), (0.045, 0.027, 0.017), 0, 0.4), madeira("cuco_c", (0.36, 0.24, 0.14), (0.24, 0.15, 0.085), 2, 0.45); B, F, D_ = 2.505, -0.095, 0.095; w2 = 0.124; ze, za = 2.812, 2.944
    caixa(2 * w2, D_, ze - B, 0, -D_ / 2, B, mb, 0.004, pai=g); malha("oitao", [(-w2, F, ze), (w2, F, ze), (0, F, za), (-w2, 0, ze), (w2, 0, ze), (0, 0, za)], [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)], mb, False, g); inc = math.degrees(math.atan2(za - ze, w2))
    for s in (-1, 1):
        p = vazio(0, F * 0.5 - 0.010, za + 0.012, 0, "agua_telhado", g); p.rotation_euler[1] = rad(s * inc); caixa(0.232, 0.145, 0.015, s * 0.110, 0, 0, me, 0.003, pai=p)
        for k in range(6): b = bola(0.026, s * (0.024 + 0.038 * k), -0.076, -0.007, cl, 0.80, 0.30, 0.95, p, "folha_e", 12); b.rotation_euler[1] = rad(s * -28)
        for k in range(4): b = bola(0.027, s * (w2 + 0.006), F + 0.006, B + 0.045 + 0.066 * k, cl, 0.62, 0.32, 1.25, g, "folha_e", 12); b.rotation_euler[1] = rad(s * (34 if k % 2 else -22))
    for a, r, h in ((-34, 0.022, 1.7), (34, 0.022, 1.7), (0, 0.027, 2.0)): b = bola(r, 0.020 * math.sin(rad(a)) * 1.7, F - 0.004, za + 0.044 * math.cos(rad(a)), cl, 0.72, 0.36, h, g, "folha_e", 12); b.rotation_euler[1] = rad(a)
    [bola(0.022, x, F - 0.002, B - 0.004 - 0.012 * (1 - abs(x) / 0.12), cl, 1.0, 0.40, 0.95, g, "folha_e", 12) for x in (-0.105, -0.070, -0.035, 0, 0.035, 0.070, 0.105)]
    [caixa(0.006, dy, dz, w2 + 0.002, F / 2 + py, z, cl, 0.002, pai=g) for dy, dz, py, z in ((0.066, 0.010, 0, B + 0.030), (0.066, 0.010, 0, B + 0.262), (0.009, 0.232, -0.0285, B + 0.035), (0.009, 0.232, 0.0285, B + 0.035))]; b = bola(0.030, w2 + 0.002, F / 2, B + 0.150, cl, 0.20, 0.62, 2.0, g, "folha_e", 12)          # o lado que a câmera vê também é entalhado
    zd = 2.608; torno([(0.079, 0), (0.082, 0.004), (0.075, 0.009), (0.071, 0.005), (0.001, 0.005)], 0, F, zd, cl, 40, g, rx=90); torno([(0.0705, 0.0052), (0.001, 0.0056)], 0, F, zd, liso("mostr_c", (0.66, 0.62, 0.52), 0.4), 40, g, rx=90); pt = liso("num_c", (0.010, 0.009, 0.008), 0.5)
    for k in range(12): p = vazio(0, F - 0.0062, zd, 0, "hora", g); p.rotation_euler[1] = rad(30 * k); caixa(0.0070 if k % 3 else 0.0120, 0.0010, 0.017, 0, 0, 0.047, pt, 0, pai=p)
    for a, c, w in ((-52, 0.035, 0.0072), (62, 0.054, 0.0052)): p = vazio(0, F - 0.0085, zd, 0, "ponteiro", g); p.rotation_euler[1] = rad(a); caixa(w, 0.0012, c + 0.008, 0, 0, -0.008, pt, 0, pai=p); bola(w * 1.15, 0, 0, c * 0.72, pt, sy=0.3, pai=p, seg=10)
    zp, lp, hp = 2.706, 0.104, 0.114; caixa(lp + 0.022, 0.008, hp + 0.020, 0, F - 0.002, zp - 0.010, cl, 0.003, pai=g); plano(lp, hp, 0, F - 0.0066, zp + hp / 2, M("breu"), 90, 0, g); piv = vazio(-lp / 2, F - 0.0095, zp, 0, "portinha", g); pp = madeira("cuco_p", (0.62, 0.54, 0.40), (0.50, 0.42, 0.30), 2, 0.5); caixa(lp - 0.003, 0.0055, hp - 0.003, lp / 2, 0, 0.0015, pp, 0.0015, pai=piv)
    [bola(0.0105, lp / 2 + s * 0.0076, -0.0030, hp * 0.62, liso("cor_c", (0.13, 0.030, 0.024), 0.5), sy=0.25, pai=piv, seg=10) for s in (-1, 1)]; malha("ponta_c", [(lp / 2 - 0.0165, -0.0046, hp * 0.60), (lp / 2 + 0.0165, -0.0046, hp * 0.60), (lp / 2, -0.0046, hp * 0.35)], [(0, 1, 2)], liso("cor_c", (0.13, 0.030, 0.024), 0.5), False, piv); bola(0.0050, lp - 0.012, -0.006, hp * 0.45, M("latao"), pai=piv, seg=8)
    fe = liso("corr_c", (0.085, 0.075, 0.060), 0.5, 0.5); [tubo([(x, -0.060, B), (x, -0.060, z)], 0.0024, fe, g, "corrente", res=1) for x, z in ((-0.056, 2.418), (0.050, 2.372))]; ps = [pinha(g, -0.056, -0.060, 2.418), pinha(g, 0.050, -0.060, 2.372)]
    pe = vazio(0, -0.036, B, 0, "pendulo", g); tubo([(0, 0, 0), (0, 0, -0.075)], 0.0024, cl, pe, res=1); torno([(0.019, 0), (0.019, 0.004), (0.010, 0.007), (0.001, 0.007)], 0, 0.003, -0.085, cl, 20, pe, rx=90); _discreta(piv, pe); return dict(g=g, porta=piv, pendulo=pe, pesos=ps, vao=(zp, lp, hp, F))


def pecas_novas(N):
    N["cabideiro"] = cabideiro(); N["chaves"] = quadro_chaves(); N["cuco"] = cuco()
    N["breu_fundo"] = [o for o in bpy.context.scene.objects if o.parent is None and o.type == "MESH" and o.location.y < -0.5]      # o fundo do arco: quem quer ver o que há depois dele precisa tirar


# ── ajuda das cenas ─────────────────────────────────────────────────
IMG = lambda n: "r7_corredor_%s.png" % n
def _tx(n, ganho=1.0, rugos=0.9): return foto_mat("tx_" + IMG(n), os.path.join(TEX, IMG(n)), None, "UV", "FLAT", ganho, rugos, alfa="canal")
def _sem_sombra(*gs):
    for g in gs:
        for o in [g] + filhos(g): o.visible_shadow = False
    return gs[0]


def _discreta(*gs, sombra_=False):
    """Só a câmera vê: não aparece no espelho, não rebate luz nem (se sombra_ não pedir) faz sombra longe dali. É o que mantém pequena a parte da imagem que muda a cada quadro."""
    for g in gs:
        for o in [g] + filhos(g): o.visible_diffuse = o.visible_glossy = False; o.visible_shadow = sombra_ and o.visible_shadow
    return gs[0]


def _so_reflexo(m, *gs):
    """Some da vista, mas o espelho continua mostrando no lugar de sempre: o reflexo não muda a cada quadro."""
    for g in gs:
        for o in [g] + filhos(g): a = [(k, getattr(o, k, True)) for k in ("visible_camera", "visible_diffuse", "visible_shadow")]; m._g(lambda o=o, a=a: [setattr(o, k, v) for k, v in a]); [setattr(o, k, False) for k, _ in a]


def _so_para(l, *gs):
    """Esta luz só chega nestas peças."""
    c = bpy.data.collections.new("so_para"); [c.objects.link(o) for g in gs for o in [g] + filhos(g) if o.type in CORPO]; l.light_linking.receiver_collection = c


def _parede(mat, x, y0, y1, furos, pai):
    """Um lado do corredor (x = 0 ou L), de y0 a y1, com rodapé e os vãos [(começo, fim, altura)]."""
    s = 1 if x else -1; a = y0
    for b, c, h in sorted(furos) + [(y1, y1, H)]:
        if b > a: caixa(0.12, b - a, H, x + s * 0.06, (a + b) / 2, 0, mat, 0, pai=pai)
        if c > b: caixa(0.12, c - b, H - h, x + s * 0.06, (b + c) / 2, h, mat, 0, pai=pai)
        t0, t1 = a + (0.09 if a > y0 else 0), b - (0.09 if b < y1 else 0); a = c
        if t1 > t0: caixa(0.02, t1 - t0, 0.17, x - s * 0.01, (t0 + t1) / 2, 0, M("escura_x"), 0.004, pai=pai)


def _copia(g, dy):
    """O mesmo móvel dy metros adiante, com as mesmas malhas."""
    pares = {}
    for o in [g] + filhos(g):
        if o.hide_render: continue
        n = o.copy(); bpy.context.scene.collection.objects.link(n); pares[o] = n
    for o, n in pares.items():
        if o.parent in pares: n.parent = pares[o.parent]
    pares[g].location.y += dy; return pares[g]


# ── força 1 ─────────────────────────────────────────────────────────
def _chave(N, m, q=0):
    """A chave do porão saiu do gancho. No fundo claro ficou a marca dela, de tantos anos parada no mesmo lugar."""
    K = N["chaves"]; m.esconder(K["chaves"][4]); x, z, tipo, comp = K["pos"][4]; c = chave(K["g"], x, -0.0142, z, tipo, comp); c.scale = (1.12, 0.03, 1.02); c.rotation_euler = (0, rad(-1.5), 0); mt = liso("marca_ch", (0.78, 0.74, 0.63), 0.9, brilho=0.1)
    for o in filhos(c): o.data.materials.clear(); o.data.materials.append(mt); o.visible_shadow = False
    m.novo(c)


def _chapeu(N, m, q=0):
    """Um quarto chapéu, num dos pinos que estavam vazios: preto, de mulher, com véu de luto."""
    C_ = N["cabideiro"]; g = vazio(C_["lat"](5.92), -0.100, ZB - 0.062, 0, "ch_veu", C_["g"]); m.novo(g); h = vazio(0, 0, 0, 0, "ch_luto", g); h.rotation_euler = (rad(TOMBO), rad(3), 0); pr, fi = pano("luto_ch", (0.015, 0.0145, 0.016), 0.5, 160, 0.1), liso("cetim_p", (0.034, 0.033, 0.036), 0.32, brilho=0.6)
    _copa("luto_c", h, pr, 0.072, 0.088, lambda w: 0.050, 0.086, lambda w, t: -0.010 * t * t, lambda px, py, t: 0.0, 8, 0.0, fi, 0.030, 0.004)
    for a, sx, sz in ((-34, 1.0, 0.50), (30, 1.0, 0.50), (180, 0.55, 0.42)): b = bola(0.026, 0.073 + 0.006, -0.012 + 0.030 * math.sin(rad(a)), 0.020 + 0.018 * math.cos(rad(a)), fi, 0.32, sx, sz, h, "laco", 14); b.rotation_euler[0] = rad(a)      # o laço de cetim, do lado que a câmera vê

    def veu(u, v):
        w = rad(164 + 212 * u); X, Y = 0.119 * math.cos(w), 0.135 * math.sin(w); zt, yt = Y * math.sin(rad(TOMBO)) - 0.004, Y * math.cos(rad(TOMBO)); baixo = -0.340 - 0.050 * max(0.0, -math.sin(w)); k = 1 - 0.10 * v + 0.075 * v * math.sin(12 * w) + 0.030 * v * math.sin(5 * w + 1)
        return (X * k, min(0.090, yt * k - 0.010 * v), zt + (baixo - zt) * v)
    grade("veu_luto", 90, 26, lambda u, v: veu(u, v), _tx("veu_luto"), g)
    o = g.children[-1]; uv = o.data.uv_layers[0].data
    for l in uv: l.uv = (l.uv[0] * 1.6, 1 - l.uv[1])                                    # a barra de renda fica embaixo


def _guarda(N, m, q=1.0):
    """O guarda-chuva se abre sozinho, pendurado pelo cabo: o pano empurra a parede, e ele se afasta dela."""
    C_ = N["cabideiro"]; m.esconder(C_["guarda"]); r, h = _vareta(suave(q), 1.0); t = next(k / 10 for k in range(0, 600, 5) if r * math.cos(rad(k / 10)) + h * math.sin(rad(k / 10)) <= 0.050); p = vazio(C_["lat"](YG), -0.055, ZP + 0.138, 0, "pivo_g", C_["g"]); p.rotation_euler = (rad(-t), rad(-24 * suave(q)), 0); u = guarda_chuva(p, 0, 0, 0, (0, 0, 180), q); u.scale = (EG,) * 3; m.novo(_discreta(p))


def _cuco(N, m, q=1.0):
    """A portinha bate sem parar. A tábua do passarinho sai e volta, só com a mola."""
    K = N["cuco"]; zp, lp, hp, F = K["vao"]; m.mover(K["porta"], giro=(0, 0, -108 * q)); m.mover(K["pendulo"], giro=(0, 15 * math.sin(q * 9), 0)); a = vazio(0, F + 0.008 - 0.080 * suave(q * 1.1), zp + 0.008, 0, "poleiro", K["g"]); m.novo(a); mc = madeira("cuco_c", (0.36, 0.24, 0.14), (0.24, 0.15, 0.085), 2, 0.45)
    caixa(0.052, 0.085, 0.008, 0, 0.0425, 0, mc, 0.001, pai=a); tubo([(0.0095 * math.cos(0.9 * k), 0.016 + 0.0095 * math.sin(0.9 * k), 0.009 + 0.0017 * k) for k in range(24)], 0.0018, aluminio(), a, "mola", res=3); _discreta(a)


def _folha(x, y, z, rz, comp, semente, pai):
    """Uma folha de espada-de-são-jorge solta, deitada: miolo escuro, beirada clara."""
    rnd = random.Random(semente); g = vazio(x, y, z, rz, "folha_solta", pai); f, b = liso("espada_s", (0.017, 0.028, 0.014), 0.5, brilho=0.35), liso("espada_b", (0.62, 0.60, 0.36), 0.5); n = 12; w0 = rnd.uniform(0.040, 0.048); cu = rnd.uniform(-0.22, 0.22); v, fc, fb = [], [], []
    for i in range(n + 1): s = i / n; w = w0 * (0.75 + 0.5 * math.sin(math.pi * min(1, s * 0.8 + 0.1))) * (1 - max(0, (s - 0.62) / 0.38) ** 1.7); v += [(cu * comp * s * s + w * k, comp * (s - 0.5), 0.003 + 0.012 * math.sin(math.pi * s) + 0.005 * abs(k)) for k in (-1, -0.74, 0.74, 1)]
    for i in range(n): p, r = i * 4, i * 4 + 4; fc.append((p + 1, p + 2, r + 2, r + 1)); fb += [(p, p + 1, r + 1, r), (p + 2, p + 3, r + 3, r + 2)]
    malha("folha_c", v, fc, f, False, g); malha("beira_c", v, fb, b, False, g); return g


def _plantas(N, m, q=0):
    """As duas espadas-de-são-jorge do fundo cortadas rente ao vaso, e as folhas espalhadas pela passadeira até perto da câmera."""
    g = vazio(nome="folhas_cortadas"); m.novo(g); f, b = liso("espada_f", (0.055, 0.085, 0.045), 0.45, brilho=0.4), liso("espada_c", (0.70, 0.72, 0.48), 0.6)
    for k, p in enumerate(N["planta"]):
        m.esconder(*[o for o in filhos(p) if o.name.startswith(("folha", "beira"))]); rnd = random.Random(k)
        for i in range(9): a = 2.4 * i; r = 0.016 + 0.040 * i / 8; h = rnd.uniform(0.030, 0.055); t = vazio(p.location.x + math.cos(a) * r, p.location.y + math.sin(a) * r, 0.795, rnd.uniform(0, 180), "toco_f", g); caixa(0.052, 0.009, h, 0, 0, 0, f, 0.001, pai=t); caixa(0.050, 0.007, 0.004, 0, 0, h, b, 0, pai=t)
    for i, (x, y, rz, c) in enumerate(((0.53, 0.80, -62, 0.50), (0.99, 0.90, 40, 0.46), (0.70, 1.12, 15, 0.54), (0.50, 1.40, -25, 0.46), (0.95, 1.52, -70, 0.50), (0.64, 1.80, 70, 0.50), (0.98, 2.00, 12, 0.44), (0.50, 2.25, -12, 0.52), (0.84, 2.52, 48, 0.50), (0.62, 2.88, -48, 0.54), (0.97, 3.12, 18, 0.46), (0.56, 3.50, 76, 0.50), (0.86, 3.88, -32, 0.54), (0.60, 4.30, 28, 0.50))): _folha(x, y, 0.022, rz, c * 1.18, i, g)


def _lampadas(N, m, q=0):
    """Cinco lâmpadas penduradas em fila, onde só havia uma."""
    for y in (1.75, 2.75, 4.75, 5.75): g, l = lampada(0.75 + 0.10 * (y - 3.75), y, H, 0.50, 16); _discreta(*[o for o in filhos(g) if o is not l]); _so_para(l, N["casca"]["teto"]); m.novo(g)      # o clarão de cada uma fica no forro


def _cadeira(N, m, q=0):
    """Uma cadeira de cozinha encostada na porta da Vó pelo lado de fora, com o encosto preso embaixo da maçaneta."""
    if "saco" in N: m.mover(N["saco"], (0, -0.44, 0))
    p = vazio(0.356, 4.64, 0.002, 90, "cadeira_porta"); i = vazio(0, 0, 0, 0, "inclina", p); i.rotation_euler[0] = rad(-12.5); modelo("painted_wooden_chair_01", 0, -0.197, 0, 0, alt=1.05, pai=i, tom=0.42); m.novo(p)


# ── força 2 ─────────────────────────────────────────────────────────
def _portas(N, m, q=0):
    """Na parede da esquerda da imagem, onde havia quadros, crucifixo e cabideiro, há quatro portas iguais: só uma delas é a do Davi."""
    E = N["casca"]["E"]; mt = E.children[0].data.materials[0]; m.esconder(E, N["cruz"]["g"], N["q_esq"], N["q_5"], N["cabideiro"]["g"]); m.mover(N["banco"], (0, -0.32, 0)); g = vazio(nome="parede_portas"); m.novo(g); _parede(mt, L, 0, P, [(y - 0.41, y + 0.41, 2.62) for y in (2.30, 3.40, 4.84, 5.95)], g); [m.novo(porta("E", y, L, P, 0.82, 2.2, dobra=1, luz=0.03)["g"]) for y in (2.30, 4.84, 5.95)]


def _puxada(N, m, q=1.0):
    """A passadeira vai sendo puxada para dentro do escuro do fundo, devagar, e o assoalho aparece."""
    D = 4.35 * q; _so_reflexo(m, N["passadeira"], *N["franja"]); fr = N["franja"][0].data.materials[0]; [m.novo(_discreta(tubo([(0.37 + 0.026 * k, 6.3 - D, 0.016), (0.37 + 0.026 * k + 0.004 * math.sin(k * 7), 6.37 - D, 0.004)], 0.004, fr, res=2))) for k in range(30)]

    def f(u, v): w = 1 - v; y = 0.6 + 5.7 * v - D; return (0.75 + (u - 0.5) * 0.82 + 0.022 * math.sin(5.7 * w * 1.5) * min(1, w * 5), max(-1.60, y), 0.013 + 0.0045 * (1 + math.sin(y * 2.7) * math.sin(u * 4)) + 0.014 * math.exp(-((y - 0.04) / 0.12) ** 2))
    o = grade("passadeira_p", 60, 240, f, N["pass_mat"], None, 0.010); m.novo(_discreta(o, sombra_=True))


def _bengala_peca(x, y, z, rz):
    """Bengala de volta, em pé: haste escura, castão claro de osso, anel de prata e ponta de borracha."""
    g = vazio(x, y, z, rz, "bengala"); torno([(0.0190, 0.0), (0.0205, 0.004), (0.0195, 0.050), (0.0165, 0.056)], 0, 0, 0, liso("borracha_b", (0.018, 0.017, 0.016), 0.8), 16, g); torno([(0.0155, 0.050), (0.0165, 0.30), (0.0185, 0.70), (0.0190, 0.780)], 0, 0, 0, madeira("haste_b", (0.075, 0.042, 0.024), (0.036, 0.020, 0.012), 2, 0.3), 16, g); torno([(0.0215, 0.762), (0.0230, 0.770), (0.0230, 0.804), (0.0215, 0.812)], 0, 0, 0, aluminio(), 18, g)
    tubo([(0, 0, 0.800), (0, 0, 0.855), (0, 0, 0.915), (0.010, 0, 0.972), (0.062, 0, 1.008), (0.124, 0, 0.985), (0.146, 0, 0.925), (0.148, 0, 0.872)], 0.0215, liso("osso_b", (0.66, 0.58, 0.45), 0.4, brilho=0.5), g, "castao"); bola(0.0225, 0.148, 0, 0.872, liso("osso_b", (0.66, 0.58, 0.45), 0.4, brilho=0.5), sz=0.6, pai=g, seg=14); return g


def _bengala(N, m, q=0): x, y, rz = ((0.88, 2.35, 8), (0.62, 3.45, -12), (0.80, 4.66, 14))[int(q)]; m.novo(_bengala_peca(x, y, 0.017, 180 + rz))


GX, GY = 0.78, 4.35                                                                    # onde o gato se senta, de frente para a câmera


OLHO_G = ((-0.045, -0.240, 0.470), (0.022, -0.260, 0.466))                               # os olhos na estátua, com 0,60 m de altura


def _gato(N, m, q=0):
    """Um gato preto sentado na passadeira, olhando. A sombra que a luz da câmera faz dele, estendida pelo corredor, é a de um homem em pé."""
    o = mancha_deitada(m, N["passadeira"], IMG("sombra_gato"), GX - 0.61, GX + 0.61, GY - 2.56, GY + 0.04, 0.0045, 1.0, 1.0, True, "sombra_g")
    for no in o.data.materials[0].node_tree.nodes:                                      # sombra não reflete
        if no.type == "BSDF_PRINCIPLED": no.inputs["Specular IOR Level"].default_value = 0.0
    p = vazio(GX, GY + 0.20, 0.017, 197, "gato"); g = vazio(0, 0, 0, 0, "gato_i", p); g.rotation_euler[0] = rad(-22); modelo("concrete_cat_statue", 0, 0.245, 0, 0, alt=0.60, pai=g, tom=0.13); m.novo(p); _sem_sombra(p)
    for x, y, z in OLHO_G: o = bola(0.0150, x, y + 0.245, z, luz_mat("olho_gato", 5.0, (0.95, 1.0, 0.80)), 1.15, 0.7, 0.9, g, "olho_g", 14); o.lightgroup = "amb"; o.visible_shadow = o.visible_diffuse = False


def _costurada(N, m, q=0):
    """A porta da Vó costurada no batente com linha grossa, ponto por ponto. Do lado da câmera o serviço está pela metade, e a agulha enorme ficou espetada na madeira, com a linha enfiada."""
    g = vazio(nome="costura"); m.novo(g); li = pano("linha_c", (0.62, 0.58, 0.48), 0.6, 300, 0.2); fu = liso("furo_c", (0.008, 0.007, 0.006), 1.0, brilho=0.0); rnd = random.Random(5)

    def ponto_(s, z):
        a, b, sobe = 0.345 + rnd.uniform(-0.012, 0.012), 0.590 + rnd.uniform(-0.015, 0.015), 0.085 + rnd.uniform(-0.015, 0.015); Y = lambda d: 5.0 + s * d; tubo([(-0.004, Y(a), z), (0.020, Y(a + 0.012), z + 0.05 * sobe), (0.062, Y(0.400), z + 0.24 * sobe), (0.058, Y(0.470), z + 0.52 * sobe), (0.062, Y(0.535), z + 0.76 * sobe), (0.020, Y(b - 0.012), z + 0.95 * sobe), (-0.004, Y(b), z + sobe)], 0.0095, li, g, "linha")
        for d, zz in ((a, z), (b, z + sobe)): bola(0.020, 0.004, Y(d), zz, fu, 0.25, 1, 1, g, "furo", 14)
    [ponto_(-1, 0.36 + 0.128 * k) for k in range(14)]; [ponto_(1, 2.06 - 0.128 * k) for k in range(6)]
    A, B = Vector((-0.010, 5.285, 1.335)), Vector((0.400, 5.185, 1.480)); d = (B - A).normalized(); C = (B - A).length; a = vazio(*A, 0, "agulha", g); a.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); torno([(0.0020, 0.0), (0.0065, 0.10), (0.0115, 0.25), (0.0150, C - 0.055), (0.0140, C - 0.010), (0.0050, C)], 0, 0, 0, liso("aco_a", (0.80, 0.80, 0.79), 0.35, 0.15, brilho=0.9), 18, a)      # a agulha, espetada na madeira, espera o próximo ponto
    ol = B - d * 0.034; bola(0.0090, *ol, fu, 0.9, 1.75, 0.9, g, "olho_agulha", 12); bola(0.020, 0.004, 5.335, 1.330, fu, 0.25, 1, 1, g, "furo", 14); pts = [(-0.004, 5.335, 1.330), (0.028, 5.332, 1.325)] + [tuple(Vector((0.045, 5.325, 1.300)).lerp(ol, t) - Vector((0, 0, 0.72 * t * (1 - t)))) for t in (0.10, 0.25, 0.42, 0.60, 0.78, 0.92)] + [tuple(ol - Vector((0, 0, 0.012))), tuple(ol + Vector((0, 0, 0.022))), tuple(ol + Vector((-0.012, 0.024, -0.010))), tuple(ol + Vector((-0.016, 0.030, -0.110)))]; tubo(pts, 0.0080, li, g, "linha")


def _escada(N, m, q=1.0):
    """Um alçapão que não existia se abriu no teto, e a escada vem descendo por ele até a passadeira."""
    g = vazio(nome="alcapao_teto"); m.novo(g); md, mt = madeira("escada_s", (0.50, 0.34, 0.20), (0.32, 0.21, 0.12), 2, 0.5), madeira("cab_m", (0.215, 0.130, 0.075), (0.120, 0.070, 0.040), 0, 0.4); x0, x1, y0, y1 = 0.45, 1.05, 4.22, 5.04; plano(x1 - x0, y1 - y0, 0.75, (y0 + y1) / 2, H - 0.0015, M("breu"), 180, 0, g); [caixa(x1 - x0 + 0.14, 0.07, 0.035, 0.75, y, H - 0.035, mt, 0.004, pai=g) for y in (y0 - 0.035, y1 + 0.035)]; [caixa(0.07, y1 - y0, 0.035, x, (y0 + y1) / 2, H - 0.035, mt, 0.004, pai=g) for x in (x0 - 0.035, x1 + 0.035)]
    t = suave(q); a, b = (4.415, 3.030), (5.060, 0.017); e = vazio(0.75, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0, "escada_desce", g); e.rotation_euler[0] = math.atan2(b[0] - a[0], a[1] - b[1]); C = 3.36; [caixa(0.036, 0.070, C, s * 0.215, 0, 0, md, 0.005, pai=e) for s in (-1, 1)]; [caixa(0.40, 0.062, 0.026, 0, 0, z, md, 0.004, pai=e) for z in [0.20 + 0.262 * k for k in range(13)]]; _discreta(g)


def _fio(N, m, q=0):
    """O fone não está no gancho nem no chão: o fio sai do telefone esticado, passa rente à parede e some por baixo da porta da Vó. O telefone foi arrastado até a ponta da mesa."""
    T_ = N["telefone"]; g = T_["g"]; m.esconder(T_["fone"], T_["fio"]); m.mover(g, (0.0, 0.26, 0), (0, 0, -24)); m.mover(N["agenda"], (0.50, 3.98, 0.020), (0, 0, 40), abs_=True); m.novo(caixa(0.012, 0.82, 0.016, 0.004, 5.0, 0.0, M("breu"), 0, nome="fresta_porta"))
    A, B = Vector((0.185, 3.80, 0.785)), Vector((0.050, 4.80, 0.030)); d = (B - A).normalized(); a = d.cross(Vector((1, 0, 0))).normalized(); b = d.cross(a); n, voltas = 560, 56; pts = [(0.225, 3.655, 0.790), (0.205, 3.730, 0.800)]
    for k in range(n + 1): u = k / n; w = PI2 * voltas * u; r = 0.0165 * min(1, 14 * u, 14 * (1 - u)); p = A.lerp(B, u) - Vector((0, 0, 0.018 * math.sin(math.pi * u))) + (a * math.cos(w) + b * math.sin(w)) * r; pts.append(tuple(p))
    pts += [(0.036, 4.850, 0.013), (0.010, 4.900, 0.009), (-0.040, 4.960, 0.008)]; m.novo(tubo(pts, 0.0056, liso("fio_f7", (0.200, 0.175, 0.140), 0.45, brilho=0.5), nome="fio_esticado", res=2))


def _sem_fim(N, m, q=0):
    """Depois do arco não há mais o escuro: há outro corredor igual, com a mesma passadeira e outra lâmpada acesa, e outro depois dele."""
    m.esconder(*N["breu_fundo"]); K = N["casca"]; pa, pi = K["W"].children[0].data.materials[0], K["piso"].data.materials[0]; g = vazio(nome="sem_fim"); m.novo(g); ar = madeira("arco", (0.13, 0.075, 0.042), (0.065, 0.036, 0.02), rugos=0.5); PP = P + 0.12; Y1 = -0.12 - 2 * PP; caixa(L + 0.24, -Y1, 0.05, L / 2, Y1 / 2 - 0.06, -0.05, pi, 0, pai=g); caixa(L, -Y1, 0.05, L / 2, Y1 / 2 - 0.12, H, M("teto"), 0, pai=g); caixa(2.6, 0.02, 2.9, 0.75, Y1 - 1.2, 0, M("breu"), 0, pai=g); [caixa(0.02, 1.2, 2.9, x, Y1 - 0.6, 0, M("breu"), 0, pai=g) for x in (-0.1, 1.6)]
    la, novos = [], [g]
    for k, zl in ((1, 2.10), (2, 1.74)):
        d = -PP * k; _parede(pa, 0.0, d, d + P, [(d + 1.6, d + 2.4, 2.67), (d + 4.575, d + 5.425, 2.67)], g); _parede(pa, L, d, d + P, [(d + 2.99, d + 3.81, 2.62)], g)
        [caixa(0.20, 0.12, H, x, d - 0.06, 0, pa, 0, pai=g) for x in (0.10, 1.40)]; caixa(1.10, 0.12, H - 2.5, 0.75, d - 0.06, 2.5, pa, 0, pai=g); [caixa(0.09, 0.17, 2.6, x, d - 0.04, 0, ar, 0.008, pai=g) for x in (0.16, 1.34)]; caixa(1.3, 0.19, 0.11, 0.75, d - 0.04, 2.5, ar, 0.01, pai=g); q_, l = lampada(0.75, d + 3.75, H, H - 0.09 - zl, 120); m.novo(q_); la.append(l); novos.append(q_)
        for o in (N["porta_vo"]["g"], N["despensa"]["g"], N["porta_davi"]["g"], N["passadeira"], N["mesinha"], N["telefone"]["g"], N["banco"], *N["planta"], N["q_esq"], N["q_dir"], N["q_3"], N["q_4"], N["q_5"]): c = _copia(o, d); m.novo(c); novos.append(c)
    for l in la: _so_para(l, *novos)                                                     # as lâmpadas de lá só clareiam o lado de lá


# ── força 3 ─────────────────────────────────────────────────────────
def _retrato(N, m, q=1.0):
    """O retrato do lado esquerdo está vazio: a mulher se debruça para fora da moldura, do peito para cima, e vira o rosto para a câmera."""
    esvazia(m, N["q_esq"], "ret_rosa"); f = suave(q); g = figura("rosa_moldura", L - 0.050 + 0.15 * (1 - f), N["q_esq"].location.y, 1.618, -90, min(3, int(q * 3.99))); g.scale = (0.92,) * 3; g.rotation_euler[0] = rad(6 + 46 * f); m.novo(g); clareia(m, g, CAM, 0.26, 1.0, alvo=(1.10, 4.44, 1.95))


PATA = ((-1.72, 0), (-1.05, 1), (-0.40, 2), (0.25, 1), (0.80, 2), (1.12, 0), (1.22, 3))


def _mao_fundo(N, m, q=0):
    """Uma mão maior do que a porta sai do escuro do fundo e vem pela passadeira, tateando o assoalho com os dedos."""
    y, v = PATA[int(q)]; g = figura("mao_porta", 0.74, y, 0.012, 180, v); g.scale = (-8.4, 8.4, 8.4); m.novo(g); clareia(m, g, CAM, 0.10, 1.0, alvo=(0.75, y + 1.2, 0.5))


def _corta(P_, n, d):
    """O pedaço do polígono que fica do lado n·p <= d."""
    out = []
    for i in range(len(P_)):
        a, b = P_[i], P_[(i + 1) % len(P_)]; da, db = n[0] * a[0] + n[1] * a[1] - d, n[0] * b[0] + n[1] * b[1] - d
        if da <= 0: out.append(a)
        if da * db < 0: t = da / (da - db); out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def _centro(P_):
    A = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(P_, P_[1:] + P_[:1]): k = x0 * y1 - x1 * y0; A += k / 2; cx += (x0 + x1) * k / 6; cy += (y0 + y1) * k / 6
    return cx / A, cy / A


def _na_imagem(x, y, z): f = (6.85 - y) * 0.891 + (2.95 - z) * 0.454; return 640 - 533.3 * (x - 0.75) / f, 360 - 533.3 * ((z - 2.95) * 0.891 + (6.85 - y) * 0.454) / f
def _no_vidro(px, py, x): a, b = (px - 640) / 533.3, (360 - py) / 533.3; t = (0.75 - x) / a; return (x, 6.85 + t * (-0.891 - 0.454 * b), 2.95 + t * (-0.454 + 0.891 * b))


def _cacos(N, m, q=0):
    """O espelho rachou em doze pedaços, e em cada um há um olho aberto. Os cacos são desenhados como a câmera os vê, para nenhum olho sair torto."""
    g = vazio(nome="cacos"); m.novo(g); fora = [_na_imagem(0.016, 6.12 + y, z) for y, z in ((-0.272, 1.41), (0.272, 1.41), (0.272, 2.06), (0.254, 2.17), (0.200, 2.245), (0.138, 2.283), (0.0, 2.300), (-0.138, 2.283), (-0.200, 2.245), (-0.254, 2.17), (-0.272, 2.06))]
    malha("fundo_v", [_no_vidro(x, y, 0.0150) for x, y in fora], [tuple(range(len(fora)))], M("breu"), False, g); vis = _corta(fora, (0, 1), 742.0); xs, ys = [p[0] for p in vis], [p[1] for p in vis]; rnd = random.Random(21); S = []
    dentro = lambda x, y: all((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) <= 0 for a, b in zip(vis, vis[1:] + vis[:1])) or all((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) >= 0 for a, b in zip(vis, vis[1:] + vis[:1]))
    while len(S) < 12:
        x, y = rnd.uniform(min(xs), max(xs)), rnd.uniform(min(ys), max(ys))
        if dentro(x, y) and all(math.hypot(x - a, y - b) > 48 for a, b in S): S.append((x, y))

    def celula(i, folga):
        C_ = vis; x, y = S[i]
        for j, (a, b) in enumerate(S):
            if j == i: continue
            dx, dy = a - x, b - y; k = math.hypot(dx, dy); n = (dx / k, dy / k); C_ = _corta(C_, n, n[0] * (x + a) / 2 + n[1] * (y + b) / 2 - folga)
        return C_
    for _ in range(5): S[:] = [tuple(0.62 * c + 0.38 * s for c, s in zip(_centro(celula(i, 0)), S[i])) for i in range(12)]
    for i in range(12):
        C_ = celula(i, 1.7); cx, cy = _centro(C_); xv = 0.0170 + 0.0006 * (i * 5 % 12); T_ = 1.10 * max(48, 2 * sorted(math.hypot(x - cx, y - cy) for x, y in C_)[len(C_) // 2]); pts = []; n = 6
        for (x0, y0), (x1, y1) in zip(C_, C_[1:] + C_[:1]): pts += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n)]
        A = len(pts); AN = (0.0, 0.3, 0.6, 0.85, 0.965); v, uv = [], []
        for r in AN:
            for x, y in pts: X, Y = cx + (x - cx) * r, cy + (y - cy) * r; v.append(_no_vidro(X, Y, xv)); uv.append((0.5 + (X - cx) / T_, 0.5 - (Y - cy) / T_))
        malha("caco", v, [(r * A + k, r * A + (k + 1) % A, (r + 1) * A + (k + 1) % A, (r + 1) * A + k) for r in range(len(AN) - 1) for k in range(A)], foto_mat("tx_" + IMG("olho_%d" % i), os.path.join(TEX, IMG("olho_%d" % i)), None, "UV", "FLAT", 0.95, 0.30), False, g, uv)
        v = [_no_vidro(cx + (x - cx) * r, cy + (y - cy) * r, xv) for r in (0.965, 1.0) for x, y in pts]; malha("beira_v", v, [(k, (k + 1) % A, A + (k + 1) % A, A + k) for k in range(A)], liso("beira_v7", (0.60, 0.62, 0.64), 0.25, brilho=0.8), False, g)
    _sem_sombra(g)


def _noiva(N, m, q=0):
    """Uma noiva em pé no fundo, de costas. O véu desce da cabeça dela e vem por cima da passadeira até embaixo da câmera."""
    y0 = 1.10; g = m.novo(figura("noiva_fundo", 0.75, y0, 0.014, 0)); bpy.context.view_layer.update(); Q = [o.matrix_world @ Vector(c) for o in filhos(g) if o.type in CORPO and not o.hide_render for c in o.bound_box]; t = max(p.z for p in Q) + 0.010; dt = t - 1.70
    C_ = ((-0.075, 1.690, 0.085, 0.085, 0.00), (0.000, 1.712, 0.105, 0.115, 0.00), (0.085, 1.690, 0.118, 0.130, 0.02), (0.165, 1.600, 0.128, 0.110, 0.06), (0.215, 1.440, 0.160, 0.050, 0.12), (0.235, 1.180, 0.215, 0.0, 0.16), (0.270, 0.850, 0.265, 0.0, 0.16), (0.350, 0.450, 0.305, 0.0, 0.13), (0.500, 0.120, 0.335, 0.0, 0.07), (0.760, 0.036, 0.350, 0.0, 0.0), (1.300, 0.030, 0.355, 0.0, 0.0), (2.700, 0.030, 0.360, 0.0, 0.0), (3.000, 0.030, 0.400, 0.0, 0.0), (4.000, 0.030, 0.460, 0.0, 0.0), (5.300, 0.030, 0.500, 0.0, 0.0)); s_ = [0.0]
    for a, b in zip(C_, C_[1:]): s_.append(s_[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))

    def f(u, v):
        s = v * s_[-1]; y, z, w, cai, abraca = (float(np.interp(s, s_, [c[k] for c in C_])) for k in range(5)); c = 2 * u - 1; k = min(1, max(0, (s - 2.0) / 0.6)); z = z + dt * max(0, min(1, (z - 0.2) / 1.2)) - cai * c * c
        x = c * w + (0.020 * math.sin(s * 3.1) + 0.012 * math.sin(s * 7.3 + 1)) * k * (0.6 + 0.4 * abs(c)); z += (0.016 * max(0, math.sin(c * 6.5 + 0.7 * math.sin(s * 1.7))) ** 2 + 0.007 * max(0, math.sin(s * 5.2 + 3 * c))) * k; z -= 0.014 * k * max(0, (abs(x) - 0.38) / 0.10) if abs(x) > 0.38 else 0; ab = 0.018 * math.cos(c * 14) * (1 - k) * min(1, s / 0.5)
        return (0.75 + x, y0 + y - abraca * c * c + ab, max(z, 0.010))
    m.novo(grade("veu_noiva", 72, 420, f, _tx("veu_noiva", 0.95, 0.95))); clareia(m, g, CAM, 0.10, 1.0, alvo=(0.75, y0, 1.0))


def _teto_casa(N, m, q=0):
    """A passadeira, a mesinha com o telefone, o banco e as plantas estão no teto, de cabeça para baixo, cada um em cima do lugar de sempre. O assoalho ficou nu."""
    for o in (N["passadeira"], N["mesinha"], N["pano_mesa"], N["telefone"]["g"], N["agenda"], N["banco"], *N["planta"], *N["franja"]): z = o.location.z; sx, sy, sz = o.scale; m.mover(o, (0, 0, H - 0.001 - 2 * z)); m.escala(o, (sx, sy, -sz))


OITO = [0.10, 0.24, 0.38, 0.52, 0.66, 0.79, 0.90, 1.0]
ANOM = {"cor_chave": _chave, "cor_chapeu": _chapeu, "cor_guarda_chuva": _guarda, "cor_cuco": _cuco, "cor_plantas": _plantas, "cor_lampadas": _lampadas, "cor_cadeira_macaneta": _cadeira, "cor_portas_a_mais": _portas, "cor_passadeira_puxada": _puxada, "cor_bengala": _bengala, "cor_gato": _gato, "cor_porta_costurada": _costurada, "cor_escada_sotao": _escada, "cor_fio": _fio, "cor_sem_fim": _sem_fim,
        "cor_retrato_sai": _retrato, "cor_mao_fundo": _mao_fundo, "cor_cacos": _cacos, "cor_noiva": _noiva, "cor_teto_casa": _teto_casa}
NOITES = {k: [1, 2, 3] for k in ANOM}
NOITES.update({k: [2, 3] for k in ("cor_escada_sotao", "cor_retrato_sai", "cor_mao_fundo", "cor_cacos", "cor_noiva", "cor_teto_casa")}); NOITES["cor_cadeira_macaneta"] = [1, 2]
QUADROS = {"cor_guarda_chuva": OITO, "cor_cuco": [0.25, 0.60, 1.0, 0.85, 0.45], "cor_passadeira_puxada": [0.06, 0.18, 0.33, 0.50, 0.68, 0.85, 1.0], "cor_bengala": [0, 1, 2], "cor_escada_sotao": [0.0, 0.18, 0.32, 0.46, 0.60, 0.74, 0.88, 1.0], "cor_retrato_sai": [0.04, 0.18, 0.34, 0.50, 0.66, 0.80, 0.92, 1.0], "cor_mao_fundo": list(range(7))}
PODE = []
