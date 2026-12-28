"""CAM 7 · Quarto do Davi: as vinte aparições da rodada 7 e as peças novas da casa parada (a prateleira com quatro carrinhos de lata e a régua de altura).
As cenas entram por base.historia(), na última linha de comodo_davi.py; pecas_novas(N) é chamada no fim de monta(). As pessoas são de gente7_davi.py; as imagens, de tools/arte/r7_davi.py."""
from comodo_davi import *
import numpy as np
from mathutils.bvhtree import BVHTree

suave = lambda t: (lambda k: k * k * (3 - 2 * k))(max(0.0, min(1.0, t)))
trecho = lambda q, a, b: suave((q - a) / (b - a))
IMG = lambda n: "r7_davi_%s.png" % n
RY = 2.72                                                                              # a régua fica na parede da porta, entre a cortina e o canto da cabeceira


def _so_para(l, *gs):
    """A luz l só clareia estes grupos."""
    c = bpy.data.collections.new("so_para"); [c.objects.link(o) for g in gs for o in [g] + filhos(g) if o.type in CORPO]; l.light_linking.receiver_collection = c


def _invisivel(m, *objs):
    """Some só para a câmera: a luz continua passando e parando como antes, e o resto da imagem não muda."""
    for o in objs: a = o.visible_camera; m._g(lambda o=o, a=a: setattr(o, "visible_camera", a)); o.visible_camera = False


def _quieta(*gs, sombra_=False):
    """Peça que não devolve luz para o quarto (nem faz sombra, se sombra_ for falso): só ela muda na imagem."""
    for g in gs:
        for o in [g] + filhos(g): o.visible_diffuse = o.visible_glossy = False; o.visible_shadow = sombra_ and o.visible_shadow
    return gs[0]


def _fora_da_luz(m, l, *gs):
    """Esta luz do quarto não bate nestes grupos: quem fica colado na lâmpada estourava em branco."""
    c = bpy.data.collections.new("fora_da_luz"); [c.objects.link(o) for g in gs for o in [g] + filhos(g) if o.type in CORPO]
    for k in c.collection_objects: k.light_linking.link_state = "EXCLUDE"
    a = l.light_linking.receiver_collection; m._g(lambda: setattr(l.light_linking, "receiver_collection", a)); l.light_linking.receiver_collection = c


def _gomo(a, b, ra, rb, mat, pai, lados=14, nome="gomo"):
    """Peça roliça de a até b, com as pontas arredondadas."""
    a, b = Vector(a), Vector(b); d = b - a; h = d.length; o = torno([(ra * 0.5, 0), (ra * 0.92, min(ra * 0.35, h * 0.12)), (ra, min(ra, h * 0.25)), (rb, h - min(rb, h * 0.25)), (rb * 0.92, h - min(rb * 0.35, h * 0.12)), (rb * 0.5, h)], 0, 0, 0, mat, lados, pai, nome)
    o.location = a; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); return o


def _curva(P, n=80):
    """Linha macia que passa por todos os pontos (Catmull-Rom)."""
    P = [Vector(p) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; k_ = len(P) - 1; out = []
    for i in range(n + 1): t = i / n * k_; k = min(int(t), k_ - 1); t -= k; a, b, c, d = Q[k:k + 4]; out.append(((b * 2) + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) * 0.5)
    return out


def _torcido(P, raio, mat, pai, nome, n=120, nu=28, torce=9.0, sem=1, ruga=0.15):
    """Pano enrolado em corda (ou manga, ou perna de calça): as pregas correm em espiral. raio(t), com t de 0 a 1."""
    K = _curva(P, n); r = random.Random(sem); f = [r.uniform(0, 6.28) for _ in range(5)]; v = []; nm = None
    for i, c in enumerate(K):
        d = (K[min(i + 1, n)] - K[max(i - 1, 0)]).normalized(); nm = (Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))) if nm is None else nm; nm = (nm - d * nm.dot(d)).normalized(); b = d.cross(nm); t = i / n; R = raio(t)
        for k in range(nu): a = 2 * math.pi * k / nu; s = R * (1 + ruga * math.sin(3 * a + torce * 3.1 * t + f[0]) + ruga * 0.6 * math.sin(5 * a + torce * 4.1 * t + f[1]) + ruga * 0.5 * math.sin(t * 47 + f[2] + a)); v.append(tuple(c + nm * (math.cos(a) * s) + b * (math.sin(a) * s)))
    return malha(nome, v, [(i * nu + k, i * nu + (k + 1) % nu, (i + 1) * nu + (k + 1) % nu, (i + 1) * nu + k) for i in range(n) for k in range(nu)] + [tuple(range(nu))[::-1], tuple(n * nu + k for k in range(nu))], mat, True, pai)


def _copia(m, objs, dx, dy, nome):
    """Outra igual, ao lado: as mesmas malhas, deslocadas."""
    g = vazio(dx, dy, 0, 0, nome); bpy.context.view_layer.update()
    for o in objs:
        for p in [o] + filhos(o):
            if p.type == "EMPTY": continue
            w = p.matrix_world.copy(); c = p.copy(); bpy.context.scene.collection.objects.link(c); c.parent = g; c.matrix_parent_inverse = Matrix.Identity(4); c.rotation_mode = "XYZ"; c.matrix_basis = w
    return m.novo(g)


# ── a casa parada ──────────────────────────────────────────────────
CORES = ((0.40, 0.040, 0.030), (0.62, 0.47, 0.15), (0.050, 0.15, 0.32), (0.075, 0.24, 0.10))


def _carrinho(x, y, z, rz, k):
    """Carrinho de lata de 15 cm, de lado para a câmera: carroceria de uma cor só, vidros escuros, rodas pretas de calota clara."""
    g = vazio(x, y, z, rz, "carrinho"); c = liso("carro_%d" % k, CORES[k], 0.32, 0.1, brilho=0.6); pr, cl = liso("pneu_l", (0.012, 0.012, 0.013), 0.6), liso("calota_l", (0.62, 0.60, 0.54), 0.35, 0.3)
    caixa(0.148, 0.060, 0.024, 0, 0, 0.013, c, 0.008, pai=g); caixa(0.050, 0.054, 0.013, -0.046, 0, 0.034, c, 0.006, pai=g); caixa(0.024, 0.054, 0.011, 0.060, 0, 0.034, c, 0.005, pai=g)
    def tronco(x0, x1, u0, u1, y0, y1, z0, z1, mat): malha("cabine", [(x0, -y0, z0), (x1, -y0, z0), (x1, y0, z0), (x0, y0, z0), (u0, -y1, z1), (u1, -y1, z1), (u1, y1, z1), (u0, y1, z1)], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, False, g)
    tronco(-0.026, 0.054, -0.010, 0.046, 0.027, 0.024, 0.036, 0.060, pr); caixa(0.062, 0.052, 0.009, 0.018, 0, 0.059, c, 0.004, pai=g); caixa(0.007, 0.055, 0.026, 0.018, 0, 0.035, c, 0.001, pai=g)
    for sx in (-0.047, 0.047):
        for sy in (-1, 1): cil(0.0175, 0.013, sx, sy * 0.030, 0.0175, pr, "Y", 16, pai=g); cil(0.0085, 0.0150, sx, sy * 0.030, 0.0175, cl, "Y", 12, pai=g)
    [bola(0.0065, -0.074, sy * 0.020, 0.028, cl, sx=0.6, pai=g, seg=10) for sy in (-1, 1)]; return g


def pecas_novas(N):
    """A prateleira na parede da direita, ao lado do guarda-roupa, com quatro carrinhos de lata em fila; e a régua de altura de papel, com três marcas, na parede da porta."""
    g = N["prateleira"] = vazio(nome="prateleira"); mt = madeira("prat_d", (0.42, 0.31, 0.20), (0.30, 0.21, 0.13), 1, 0.55); fe = M("ferro"); caixa(0.172, 0.94, 0.022, 3.511, 2.26, 1.25, mt, 0.004, pai=g); caixa(0.014, 0.94, 0.030, 3.590, 2.26, 1.272, mt, 0.003, pai=g)
    for y in (1.96, 2.56): caixa(0.010, 0.020, 0.17, 3.594, y, 1.08, fe, 0.002, pai=g); caixa(0.150, 0.020, 0.008, 3.516, y, 1.242, fe, 0.002, pai=g); tubo([(3.590, y, 1.10), (3.52, y, 1.17), (3.455, y, 1.243)], 0.006, fe, g, res=3)
    N["carrinhos"] = [_carrinho(3.503, 1.90 + 0.235 * k, 1.2725, (2, -4, 3, -2)[k], k) for k in range(4)]
    N["regua"] = papel_plano(IMG("regua"), 0.0135, RY, 1.05, 0.22, 0.90, 90, 90, alfa=False, nome="r7_regua")


# ── leves ──────────────────────────────────────────────────────────
def _bola(N, m, q=0):
    """A bola quica no mesmo lugar, meio metro de altura; achata um pouco quando bate."""
    t = q / 8.0; h = 4 * 0.50 * t * (1 - t); a = 0.12 * max(0.0, 1 - h / 0.10); m.mover(N["bola"], (0, 0, h - 0.105 * a), (0, 0, 0)); m.escala(N["bola"], (1 + a * 0.5, 1 + a * 0.5, 1 - a))


def _carrinhos(N, m, q=0): m.esconder(*N["carrinhos"][1:])


def _duas_camas(N, m, q=0):
    """Outra cama igual, com a mesma colcha e o mesmo coelho, no lugar do tapete. A lousa, o banquinho e o trem deram lugar a ela."""
    _copia(m, [N["cab"], N["pes"], N["trav"], N["coberta"], N["coelho"], *N["cama_px"]], 1.02, -0.44, "cama_2"); m.esconder(N["tapete_d"], *N["cubos"])
    m.mover(N["lousa"]["g"], (1.74, 2.93, 0), (0, 0, -20), abs_=True); m.mover(N["banquinho"], (2.62, 2.32, 0), abs_=True); m.mover(N["trem"]["g"], (-0.06, -0.17, 0))


def _cortina(N, m, q=0):
    """As duas cortinas se enchem de vento e voam para dentro; a janela continua fechada atrás delas."""
    _invisivel(m, *[o for o in bpy.data.objects if o.name.startswith("cort_d")]); ct = pano("cortina_d", (0.52, 0.50, 0.46), 0.3, 120, 0.5); n = 40
    for yc, s, k in ((1.24, 0, 0.93), (2.17, 2, 1.0)):
        A = k * (0.20 + 0.80 * suave(q / 7)); X, Z = [0.0], [0.0]; T = []
        for j in range(n): v = (j + 0.5) / n; th = rad(76) * A * (0.10 + 0.90 * v ** 0.85) + rad(14) * A * math.sin(v * 8.5 - q * 0.85 + s); T.append(th); X.append(X[-1] + math.sin(th) * 1.55 / n); Z.append(Z[-1] - math.cos(th) * 1.55 / n)

        def f(u, v):
            j = min(int(v * n), n - 1); t = v * n - j; th = T[j]; pr = 0.022 * (1 - 0.5 * A * v) * math.sin(u * 26 + s) + 0.034 * A * v * math.sin(u * 5.2 + v * 3 + s + q * 0.55); return (0.155 + X[j] + (X[j + 1] - X[j]) * t + pr * math.cos(th), yc + (u - 0.5) * (0.20 + 0.40 * A * v ** 1.2) + 0.01 * math.sin(v * 7), 2.36 + Z[j] + (Z[j + 1] - Z[j]) * t + pr * math.sin(th))
        m.novo(_quieta(grade("cort_v", 44, 60, f, ct, None, 0.006)))


def _soldado(x, y, rz, pai, e=1.32):
    """Soldadinho de chumbo de 25 cm, em marcha: barretina preta de penacho branco, casaca vermelha, correias cruzadas, calça clara e fuzil no ombro."""
    g = vazio(x, y, 0.0, rz, "soldado", pai); g.scale = (e,) * 3; ve, cl, pr, pe, vd = liso("sd_casaca", (0.66, 0.20, 0.16), 0.45, brilho=0.4), liso("sd_claro", (0.86, 0.84, 0.78), 0.45, brilho=0.4), liso("sd_preto", (0.014, 0.014, 0.018), 0.35, brilho=0.6), liso("sd_pele", (0.80, 0.60, 0.47), 0.5), liso("sd_base", (0.34, 0.42, 0.28), 0.6)
    torno([(0.036, 0), (0.036, 0.006), (0.032, 0.008), (0.001, 0.008)], 0, 0, 0, vd, 20, g)
    for s in (-1, 1): y0 = -0.010 * s; _gomo((s * 0.0125, y0 - 0.004, 0.008), (s * 0.0125, y0, 0.034), 0.0120, 0.0100, pr, g, 10); _gomo((s * 0.0125, y0, 0.030), (s * 0.0110, 0, 0.082), 0.0105, 0.0135, cl, g, 10)
    t = torno([(0.021, 0), (0.019, 0.012), (0.0255, 0.038), (0.0245, 0.050), (0.009, 0.058)], 0, 0, 0.074, ve, 18, g); t.scale.y = 0.74
    for sy in (-1, 1): [tubo([(-s * 0.019, sy * 0.0150, 0.124), (0, sy * 0.0200, 0.104), (s * 0.017, sy * 0.0155, 0.084)], 0.0030, cl, g, res=4) for s in (-1, 1)]
    _gomo((-0.027, 0, 0.122), (-0.033, 0.006, 0.098), 0.0085, 0.0075, ve, g, 10); _gomo((-0.033, 0.006, 0.100), (-0.030, -0.006, 0.078), 0.0075, 0.0065, ve, g, 10); bola(0.0070, -0.030, -0.007, 0.075, pe, pai=g, seg=10); _gomo((0.027, 0, 0.122), (0.035, 0.002, 0.098), 0.0085, 0.0075, ve, g, 10); _gomo((0.035, 0.002, 0.099), (0.029, -0.018, 0.094), 0.0075, 0.0065, ve, g, 10); bola(0.0070, 0.029, -0.020, 0.094, pe, pai=g, seg=10)
    _gomo((0.029, -0.020, 0.086), (0.031, 0.006, 0.182), 0.0042, 0.0026, liso("sd_fuzil", (0.10, 0.055, 0.030), 0.5), g, 8); bola(0.0158, 0, -0.001, 0.142, pe, sz=1.1, pai=g, seg=14); torno([(0.0165, 0), (0.0168, 0.003), (0.0190, 0.034), (0.0160, 0.036), (0.001, 0.036)], 0, 0, 0.149, pr, 18, g); bola(0.0052, 0, -0.0185, 0.168, M("latao"), pai=g, seg=10); bola(0.0078, 0, -0.010, 0.197, cl, sz=2.0, pai=g, seg=10); torno([(0.0178, 0), (0.0182, 0.006)], 0, 0, 0.151, cl, 18, g); return g


def _soldadinhos(N, m, q=0):
    """A fila sai do pé da cama e vira para a porta: cinco, nove, treze."""
    P = [Vector(p) for p in ((1.20, 1.24, 0), (0.66, 0.87, 0), (0.20, 0.50, 0))]; g = m.novo(vazio(nome="soldadinhos"))
    for k in range(5 + 4 * int(q)):
        s = 0.1035 * k; a, b = (P[0], P[1]) if s < (P[1] - P[0]).length else (P[1], P[2]); s -= 0 if a is P[0] else (P[1] - P[0]).length; d = (b - a).normalized(); p = a + d * s; _soldado(p.x, p.y, math.degrees(math.atan2(d.x, -d.y)), g)


def _no(p, d, R, ma, mb, pai, sem=1):
    """Nó simples de pano com pano: duas voltas apertadas e as duas pontas que sobram, caídas."""
    p, r = Vector(p), random.Random(sem); g = vazio(*p, 0, "no", pai); g.rotation_mode = "QUATERNION"; g.rotation_quaternion = Vector(d).to_track_quat("Z", "Y")
    for k, mt in enumerate((ma, mb)): o = _torcido([(R * 0.95 * math.cos(a), R * 0.95 * math.sin(a), 0) for a in [2 * math.pi * j / 12 for j in range(13)]], lambda t: R * 0.62, mt, g, "volta", 48, 16, 4, sem + k, 0.12); o.location.z = (k - 0.5) * 0.9 * R; o.rotation_euler = (rad(24 - 48 * k), rad(10 - 20 * k), 0)
    for k, mt in enumerate((ma, mb)):
        a = r.uniform(0, 1.2) + (0.2 if k else 3.4); e = Vector((math.cos(a), math.sin(a), 0)); l = Vector((-e.y, e.x, 0)); L_ = r.uniform(0.15, 0.19)
        grade("ponta", 10, 16, lambda u, v, e=e, l=l, L_=L_, k=k: tuple(p + e * (0.02 + L_ * v * (1 - 0.25 * v)) + l * ((u - 0.5) * (0.035 + 0.10 * v)) + Vector((0, 0, 0.030 + 0.045 * math.sin(math.pi * min(1, v * 1.3)) - 0.085 * v * v + 0.012 * v * math.sin(u * 9 + k)))), mt, pai, 0.004)


def _fuga(N, m, q=0):
    """Três lençóis torcidos e emendados, amarrados no pé da cama; vão esticados por cima da colcha até o peitoril e somem do lado de fora. A metade de baixo da janela está erguida."""
    J = N["janela"]; _invisivel(m, *[o for o in filhos(J) if abs(o.location.x) < 0.01 and abs(o.location.y - 0.07) < 0.004 and o.location.z < 0.01]); mj = madeira("esquadria", (0.17, 0.1, 0.06), (0.09, 0.05, 0.03), rugos=0.6)
    m.novo(*[_quieta(o) for o in (caixa(0.028, 0.035, 0.60, 0, 0.07, 0.60, mj, 0.003, pai=J), caixa(0.80, 0.030, 0.055, 0, 0.034, 0.645, mj, 0.004, pai=J), caixa(0.80, 0.030, 0.040, 0, 0.034, 1.16, mj, 0.004, pai=J), *[caixa(0.040, 0.030, 0.55, s * 0.38, 0.034, 0.645, mj, 0.003, pai=J) for s in (-1, 1)], caixa(0.026, 0.028, 0.50, 0.0, 0.034, 0.68, mj, 0.003, pai=J))])
    g = m.novo(vazio(nome="lencois")); br, az = pano("lencol_f", (0.46, 0.45, 0.41), 0.4, 90, 0.25), pano("lencol_g", (0.13, 0.17, 0.22), 0.4, 90, 0.25)
    K = _curva([(1.246, 1.354, 0.800), (1.05, 1.43, 0.795), (0.75, 1.55, 0.810), (0.45, 1.67, 0.860), (0.20, 1.77, 0.945), (0.05, 1.825, 1.040), (-0.04, 1.848, 1.054), (-0.13, 1.86, 1.020), (-0.21, 1.86, 0.850), (-0.24, 1.86, 0.600)], 240); c = [0.0]
    for a, b in zip(K, K[1:]): c.append(c[-1] + (b - a).length)
    em = lambda s: K[min(range(len(c)), key=lambda i: abs(c[i] - s * c[-1]))]
    for k, (a, b, mt) in enumerate(((0.0, 0.315, br), (0.300, 0.625, az), (0.610, 1.0, br))): _torcido([em(a + (b - a) * j / 9) for j in range(10)], lambda t: 0.024 + 0.021 * math.sin(math.pi * min(1, max(0, t))) ** 0.6, mt, g, "lencol_t%d" % k, 110, 30, 11, 3 + k, 0.17)
    for s, ma, mb, sem in ((0.307, br, az, 2), (0.617, az, br, 5)): _no(em(s), em(s + 0.02) - em(s - 0.02), 0.032, ma, mb, g, sem)
    _no((1.258, 1.341, 0.800), (0, 0, 1), 0.034, br, br, g, 7)
    for o in filhos(g): o.visible_diffuse = o.visible_glossy = False; o.visible_shadow = o.name.split(".")[0] != "lencol_t2"


def _sem_brinquedos(N, m, q=0): m.esconder(N["trem"]["g"], *N["cubos"], N["tapete_d"], N["cav"]["base"], N["bola"])


# ── estranhas ──────────────────────────────────────────────────────
def _regua(N, m, q=0): m.novo(papel_plano(IMG("regua_vo"), 0.0137, RY, 2.05, 0.22, 1.10, 90, 90, alfa=False, nome="r7_regua_vo"))


CA, CB = Vector((1.51, 1.54, 0.66)), Vector((2.33, 2.42, 0.66))                          # onde ficam os dois cabos da corda


def _corda(N, m, q=0):
    """A corda de pular, esticada entre dois cabos parados no ar, dá a volta inteira em oito quadros."""
    g = m.novo(vazio(nome="corda_pular")); a = rad(45 * q); d = CB - CA; n = Vector((-d.y, d.x, 0)).normalized(); e = d.normalized(); w = n * math.sin(a) - Vector((0, 0, 1)) * math.cos(a); co = pano("corda_p", (0.70, 0.62, 0.46), 0.6, 60, 0.2); ca = liso("cabo_p", (0.36, 0.050, 0.035), 0.4, brilho=0.5)
    tubo([tuple(CA + d * (k / 30) + w * (0.57 * math.sin(math.pi * k / 30) ** 0.75)) for k in range(31)], 0.0115, co, g, "corda_c", res=4)
    for p, s in ((CA, -1), (CB, 1)): u = (e * s - w * 0.45).normalized(); _gomo(p - u * 0.015, p + u * 0.135, 0.0165, 0.0200, ca, g); _gomo(p - u * 0.020, p + u * 0.012, 0.0175, 0.0175, co, g)


def _latinha(N, m, q=0):
    """A lata deitada na beira da cama; o barbante sai do fundo dela, esticado, passa entre as barras do pé da cama e some por baixo da folha da porta."""
    g = m.novo(vazio(nome="latinha")); B, D = Vector((0.858, 1.365, 0.524)), Vector((0.680, 0.734, 0)); r = 0.062; F = Vector((B.x, B.y, 0)) + D * 0.16 + Vector((0, 0, CZ + 0.044 + 1.5 * r)); fl = liso("lata_tel", (0.60, 0.59, 0.55), 0.28, 0.45, brilho=0.7); t = vazio(*F, 0, "lata_t", g); t.scale = (1.5, 1.5, 1.5); t.rotation_mode = "QUATERNION"; t.rotation_quaternion = (D + Vector((0, 0, 0.02))).to_track_quat("Z", "Y")
    torno([(0.001, 0), (r - 0.003, 0), (r, 0.003), (r - 0.002, 0.007), (r - 0.002, 0.148), (r, 0.152), (r - 0.003, 0.155), (r - 0.006, 0.152), (r - 0.006, 0.008), (0.001, 0.008)], 0, 0, 0, fl, 34, t); grade("rotulo", 40, 1, lambda u, v: ((r - 0.0012) * math.cos(6.2832 * u), (r - 0.0012) * math.sin(6.2832 * u), 0.030 + 0.090 * v), liso("rotulo_t", (0.40, 0.045, 0.035), 0.6), t); grade("rotulo_c", 40, 1, lambda u, v: ((r - 0.0008) * math.cos(6.2832 * u), (r - 0.0008) * math.sin(6.2832 * u), 0.060 + 0.030 * v), liso("rotulo_u", (0.66, 0.61, 0.47), 0.6), t)
    fi = liso("barbante_t", (0.74, 0.70, 0.58), 0.8); P = [F, B, Vector((0.0, 0.440, 0.014)), Vector((-0.20, 0.224, 0.009))]; [_gomo(a, b, 0.0115, 0.0115, fi, g, 8) for a, b in zip(P, P[1:])]; bola(0.0130, *B, fi, pai=g, seg=10); bola(0.018, *(F + D * 0.012), fi, pai=t.parent, seg=10)


def _coelhos(N, m, q=0):
    """Cinco coelhos iguais, sentados em fila na cama, todos virados para a câmera."""
    m.esconder(N["coelho"])
    for k in range(5): x, y = 0.96 - 0.03 * (k % 2), 1.55 + 0.29 * k; m.novo(coelho(x, y, CZ + 0.043, olha_camera(CAM, x, y) + (3, -5, 2, -3, 5)[k], None, 0.98, "reto"))


def _palhaco(N, m, q=0):
    """A tampa da caixinha vira para trás e o palhaço sobe na mola, sem pressa, olhando para a câmera."""
    m.mover(N["cx"]["tampa"], giro=(-104 * trecho(q, 0, 0.36), 0, 0)); x, y, z0 = 2.66, P - 0.335, 2.114; zc = z0 - 0.33 + 0.51 * trecho(q, 0.20, 1.0); g = m.novo(vazio(x, y, 0, olha_camera(CAM, x, y), "palhaco")); br, vm, pr = liso("pl_cara", (0.74, 0.72, 0.68), 0.45, brilho=0.4), liso("pl_verm", (0.45, 0.030, 0.025), 0.4, brilho=0.5), liso("pl_preto", (0.010, 0.010, 0.012), 0.3, brilho=0.6)
    if zc > z0: h = zc - z0 + 0.03; tubo([(0.046 * math.cos(6.2832 * 5 * t), 0.046 * math.sin(6.2832 * 5 * t), z0 - 0.03 + h * t) for t in [k / 90 for k in range(91)]], 0.0055, liso("pl_mola", (0.55, 0.54, 0.50), 0.3, 0.6, brilho=0.7), g, "mola", res=3)
    c = vazio(0, 0, zc, 0, "pl_corpo", g); c.rotation_euler = (rad(-7), rad(5 * math.sin(q * 6.0)), 0)
    for k, (R, z, mt) in enumerate(((0.112, 0.0, vm), (0.096, 0.013, pano("pl_gola", (0.70, 0.66, 0.54), 0.4, 90, 0.1)))): grade("gola", 72, 6, lambda u, v, R=R, z=z, k=k: ((0.026 + (R - 0.026) * v) * math.cos(6.2832 * u), (0.026 + (R - 0.026) * v) * math.sin(6.2832 * u), z + 0.018 * v * math.sin(6.2832 * u * 9 + k * 1.5) - 0.012 * v), mt, c, 0.002)
    h = vazio(0, 0, 0.092, 0, "pl_cabeca", c); bola(0.076, 0, 0, 0, br, sz=1.06, pai=h, seg=32); bola(0.021, 0, -0.082, -0.006, vm, pai=h, seg=16); sup = lambda x, z: -math.sqrt(max(0.0, 0.0775 ** 2 - x * x - (z / 1.06) ** 2))
    for s in (-1, 1): bola(0.0135, s * 0.029, sup(0.029, 0.022) + 0.004, 0.022, pr, sx=0.75, sy=0.45, sz=1.55, pai=h, seg=14); tubo([(s * 0.016, sup(0.016, 0.050) - 0.001, 0.050), (s * 0.030, sup(0.030, 0.057) - 0.001, 0.057), (s * 0.044, sup(0.044, 0.046) - 0.001, 0.046)], 0.0034, pr, h, res=4); bola(0.0135, s * 0.047, sup(0.047, -0.014) + 0.004, -0.014, vm, sy=0.4, pai=h, seg=14); [bola(R, s * dx, dy, dz, pano("pl_cabelo", (0.42, 0.120, 0.025), 0.8, 60, 0.2), pai=h, seg=12) for R, dx, dy, dz in ((0.030, 0.082, 0.004, 0.010), (0.026, 0.092, -0.010, -0.014), (0.026, 0.080, 0.014, 0.036), (0.022, 0.100, 0.010, 0.012))]
    bo = lambda a: (0.043 * math.sin(a), sup(0.043 * math.sin(a), -0.012 - 0.030 * math.cos(a)) - 0.001, -0.012 - 0.030 * math.cos(a)); tubo([bo(rad(a)) for a in range(-78, 79, 12)], 0.0062, vm, h, res=4); tubo([bo(rad(a)) for a in range(-66, 67, 12)], 0.0024, pr, h, res=4).location.y = -0.005
    k = vazio(0.010, 0.006, 0.062, 0, "pl_chapeu", h); k.rotation_euler = (rad(8), rad(9), 0); torno([(0.050, 0), (0.048, 0.010), (0.003, 0.118), (0.001, 0.118)], 0, 0, 0, liso("pl_chapeu_m", (0.055, 0.10, 0.26), 0.5, brilho=0.4), 28, k); bola(0.014, 0, 0, 0.122, br, pai=k, seg=14)


def _balao(N, m, q=0):
    """Um balão vermelho atravessa o quarto na altura de uma cabeça, com o barbante solto atrás."""
    t = q / 7.0; x, y, z = 1.50 + 0.92 * t, 2.34 - 0.22 * t, 1.64 + 0.03 * math.sin(6.28 * t); g = m.novo(vazio(x, y, z, 0, "balao_g")); vm = liso("balao_v", (0.44, 0.040, 0.034), 0.20, brilho=0.7); R = 0.158; pf = []
    for k in range(25): a = math.pi * k / 24; c = -math.cos(a); pf.append((max(0.0005, R * math.sin(a) * (1 + 0.07 * c)), R * c * (1.06 if c > 0 else 1.06 + 0.26 * c * c)))
    b = vazio(0, 0, 0, 0, "balao_b", g); torno(pf, 0, 0, 0, vm, 44, b); torno([(0.004, 0), (0.017, -0.022), (0.013, -0.024), (0.001, -0.010)], 0, 0, pf[0][1] + 0.004, vm, 16, b); b.rotation_euler = (0, rad(5 * math.cos(3.14 * t)), 0); z1 = pf[0][1] - 0.012
    tubo([(-0.015 * k * (1 - 0.03 * k) + 0.018 * math.sin(k * 1.3 + q * 0.7), 0.014 * math.sin(k * 1.1 + q * 0.5), z1 - 0.085 * k) for k in range(11)], 0.0042, liso("balao_f", (0.72, 0.69, 0.60), 0.8), g, "balao_fio", res=5); _quieta(g)


def _bichos_sombra(N, m, q=0): sombra(m, IMG("bichos_%d" % int(q)), 1.06, P - 0.030, 1.58, 2.0, 0.80, 90, 0)


# ── medonhas ───────────────────────────────────────────────────────
def _marionete(N, m, q=0):
    """Um boneco de madeira do tamanho de uma criança, articulado, de blusa listrada e calção escuro, dança pendurado pelos pulsos, pelos joelhos e pelos ombros; a cruz dos fios está na mão de um braço que desce do teto."""
    x, y, K = 2.66, 2.06, 1.42; g = m.novo(vazio(x, y, 0, olha_camera(CAM, x, y), "marionete")); b = vazio(0, 0, 0, 0, "boneco", g); b.scale = (K,) * 3; a = 2 * math.pi * q / 8; S = math.sin(a); md, esc_, cl, az, pr = madeira("mar_m", (0.88, 0.72, 0.52), (0.75, 0.58, 0.40), 2, 0.5), liso("mar_junta", (0.085, 0.045, 0.026), 0.45, brilho=0.4), liso("mar_c", (0.76, 0.73, 0.65), 0.5, brilho=0.3), liso("mar_a", (0.040, 0.060, 0.14), 0.5, brilho=0.4), liso("mar_p", (0.010, 0.009, 0.009), 0.35, brilho=0.6)
    il = rad(9) * S; U, R = Vector((math.sin(il), 0, math.cos(il))), Vector((math.cos(il), 0, -math.sin(il))); hc = Vector((0.022 * S, 0, 0.318 + 0.026 * abs(S))); pt = hc + U * 0.205; un = lambda *p: Vector(p).normalized(); fios = {}; pf = lambda h: float(np.interp(h, [0, 0.014, 0.085, 0.118, 0.142, 0.150], [0.036, 0.048, 0.067, 0.071, 0.053, 0.020]))
    bola(0.056, *hc, az, sy=0.78, sz=0.82, pai=b, seg=20); bola(0.030, *(hc + U * 0.052), esc_, pai=b, seg=14)
    for k in range(5): h0, h1 = 0.030 * k, 0.030 * (k + 1); t = torno([(pf(h0 + 0.030 * j / 4), h0 + 0.030 * j / 4) for j in range(5)], *(hc + U * 0.064), cl if k % 2 == 0 else az, 24, b, "peito", ry=math.degrees(il)); t.scale.y = 0.78
    for s in (-1, 1):
        f = math.sin(a + (0 if s > 0 else math.pi)); be = rad(66 + 44 * f); b2 = be + rad(38 + 14 * f); o = pt + R * (s * 0.088) - U * 0.006; e = o + un(s * math.sin(be), -0.20, -math.cos(be)) * 0.112; w = e + un(s * math.sin(b2), -0.34, -math.cos(b2)) * 0.106; bola(0.023, *o, esc_, pai=b, seg=14); _gomo(o, e, 0.022, 0.019, cl, b); _gomo(o + (e - o) * 0.42, o + (e - o) * 0.68, 0.0225, 0.0215, az, b); bola(0.0185, *e, esc_, pai=b, seg=12); _gomo(e, w, 0.0170, 0.0140, md, b); bola(0.0145, *w, esc_, pai=b, seg=12); v = (w - e).normalized(); bola(0.025, *(w + v * 0.024), md, sx=0.85, sy=0.7, sz=1.15, pai=b, seg=14); _gomo(w + v * 0.012, w + v * 0.032 + Vector((-s * 0.024, -0.012, 0.010)), 0.0080, 0.0060, md, b, 8); fios["m%d" % s] = w
        ga = rad(60) * max(0.0, f); qd = hc + R * (s * 0.036) - U * 0.026; j = qd + un(s * 0.12, -math.sin(ga), -math.cos(ga)) * 0.128; p = j + un(s * 0.05, 0.34 * math.sin(ga), -1) * 0.128; _gomo(qd, qd + (j - qd) * 0.55, 0.035, 0.032, az, b); _gomo(qd, j, 0.024, 0.020, md, b); bola(0.0220, *j, esc_, pai=b, seg=12); _gomo(j, p, 0.020, 0.0155, md, b); bola(0.029, *(p + Vector((0, -0.022, -0.008))), liso("mar_sap", (0.22, 0.12, 0.07), 0.4, brilho=0.6), sx=0.80, sy=1.65, sz=0.72, pai=b, seg=16); fios["j%d" % s] = j; fios["o%d" % s] = o + U * 0.020
    h = vazio(*(pt + U * 0.098), 0, "mar_cabeca", b); h.rotation_euler = (rad(-20), il * 1.6, rad(12 * math.cos(a))); _gomo(pt - U * 0.01, pt + U * 0.045, 0.020, 0.018, md, b); bola(0.076, 0, 0, 0, md, sx=0.94, sz=1.10, pai=h, seg=32); sup = lambda x, z: -math.sqrt(max(0.0, 0.0765 ** 2 - (x / 0.94) ** 2 - (z / 1.10) ** 2)); br = liso("mar_o", (0.80, 0.78, 0.72), 0.3, brilho=0.6)
    torno([(0.012, 0), (0.0105, 0.036), (0.0085, 0.046), (0.001, 0.048)], 0, -0.070, -0.004, liso("mar_nariz", (0.46, 0.10, 0.07), 0.4, brilho=0.5), 14, h, "nariz", rx=90); torno([(0.0785 * math.cos(rad(t)), 0.0855 * math.sin(rad(t))) for t in (16, 28, 40, 52, 64, 76, 88)], 0, 0.006, 0.004, liso("mar_cabelo", (0.030, 0.018, 0.012), 0.4, brilho=0.5), 30, h).rotation_euler[0] = rad(-14)
    for s in (-1, 1): bola(0.0195, s * 0.028, sup(0.028, 0.018) + 0.007, 0.018, br, sy=0.55, pai=h, seg=16); bola(0.0110, s * 0.027, sup(0.028, 0.018) - 0.0020, 0.017, pr, sy=0.5, pai=h, seg=12); tubo([(s * 0.014, sup(0.014, 0.043) - 0.001, 0.043), (s * 0.030, sup(0.030, 0.050) - 0.001, 0.050), (s * 0.045, sup(0.045, 0.041) - 0.001, 0.041)], 0.0040, pr, h, res=4); tubo([(s * 0.027, sup(0.027, -0.028) - 0.0005, -0.028), (s * 0.027, sup(0.027, -0.050) - 0.0005, -0.050), (s * 0.025, sup(0.025, -0.070) - 0.0005, -0.070)], 0.0030, pr, h, res=3)
    tubo([(-0.029, sup(0.029, -0.028) - 0.001, -0.028), (0, sup(0, -0.035) - 0.001, -0.035), (0.029, sup(0.029, -0.028) - 0.001, -0.028)], 0.0056, pr, h, res=4)
    ro = rad(12) * S; yw = rad(25); C = Vector((0.016 * S, 0, 1.66)); cz_ = vazio(*C, 0, "cruz_fios", g); cz_.rotation_euler = (0, ro, yw); E = Euler((0, ro, yw)).to_matrix(); mc = madeira("mar_cruz", (0.42, 0.31, 0.20), (0.32, 0.23, 0.14), 0, 0.5); caixa(0.56, 0.034, 0.020, 0, 0, -0.010, mc, 0.003, pai=cz_); caixa(0.030, 0.40, 0.018, 0.0, 0, -0.028, mc, 0.003, pai=cz_); em = lambda u, w: C + E @ Vector((u, w, -0.012)); fi = liso("mar_fio", (0.70, 0.67, 0.58), 0.7)
    for s in (-1, 1): [_gomo(em(u, w), fios[k + str(s)] * K, 0.0044, 0.0044, fi, g, 6, "fio") for k, u, w in (("m", s * 0.270, 0), ("o", s * 0.120, 0.0), ("j", s * 0.012, -0.190))]
    f = figura("davi_mao_fio", *C, -65, 0, g); f.rotation_euler = (0, ro * 0.35, rad(-65)); f.scale = (1.3,) * 3; escurece(f, 0.17); _quieta(f, cz_); [_quieta(o, sombra_=True) for o in filhos(b)]


def _reza(N, m, q=0):
    """De joelhos ao lado da cama, de perfil, o tronco reto e comprido até o alto do quadro. A lâmpada fica quase encostada nela: quem a ilumina é uma luz só dela, mais longe. O banquinho e a pipa deram lugar."""
    m.mover(N["banquinho"], (2.62, 2.30, 0), abs_=True); m.esconder(N["pipa"]["g"]); g = m.novo(figura("davi_reza", 1.80, 2.44, 0, -65, 0)); _fora_da_luz(m, N["luz"], g); l = m.novo(ponto(1.35, 0.45, 2.55, 30, "lamp", 0.10)); l.visible_camera = False; _so_para(l, g)


def _vestido(x, y, zt, comp, mat, g, sem, larg=0.122, manga=0.50, roda=0.0):
    """Roupa no cabide, de frente: o ombro do cabide, as mangas caídas e a barra em pregas."""
    r = random.Random(sem); f0, f1 = r.uniform(0, 6.28), r.uniform(0, 6.28); V = [0, 0.04, 0.085, 0.22, 0.50, 1.0]; W = [0.045, 0.085, larg, larg * 0.94, larg * 0.90, larg * (1 + roda)]; D = [0.030, 0.045, 0.055, 0.062, 0.066, 0.088]; Z = [0, 0.018, 0.065, 0.22 * comp, 0.50 * comp, comp]

    def f(u, v): a = 6.28319 * u; pl = 1 + (0.03 + 0.13 * v) * math.sin(7 * a + f0 + 2 * v) + 0.05 * v * math.sin(11 * a + f1); return (x + float(np.interp(v, V, W)) * math.cos(a) * pl, y + float(np.interp(v, V, D)) * math.sin(a) * pl, zt - float(np.interp(v, V, Z)) + 0.008 * v * math.sin(3 * a + f1))
    grade("roupa_p", 72, 44, f, mat, g, 0.004); [_torcido([(x + s * larg * 0.86, y, zt - 0.080), (x + s * (larg + 0.022), y - 0.006, zt - 0.23), (x + s * (larg + 0.026), y - 0.018, zt - 0.08 - manga)], lambda t: 0.041 - 0.007 * t, mat, g, "manga", 44, 20, 0.8, sem + s, 0.09) for s in (-1, 1)]
    ca = madeira("cabide_m", (0.34, 0.22, 0.13), (0.24, 0.15, 0.09), 0, 0.5); tubo([(x - 0.10, y, zt - 0.045), (x - 0.03, y, zt + 0.004), (x + 0.03, y, zt + 0.004), (x + 0.10, y, zt - 0.045)], 0.007, ca, g, res=4); tubo([(x, y, zt + 0.004), (x, y, zt + 0.030), (x + 0.018, y, zt + 0.050), (x + 0.004, y, zt + 0.066)], 0.0030, M("ferro"), g, res=4)


def _roupas_pes(N, m, q=0):
    """As duas portas se abrem devagar: uma camisola, um vestido e um paletó comprido no cabide, de frente, cada um com um par de pés descalços no fundo do armário."""
    k = trecho(q, 0.0, 1.0); m.mover(N["gr"]["portas"][0], giro=(0, 0, -100 * k)); m.mover(N["gr"]["portas"][1], giro=(0, 0, 96 * k)); m.esconder(*[o for o in filhos(N["gr"]["g"]) if o.name.startswith("roupa")]); g = m.novo(vazio(nome="roupas_pes")); y = P - 0.31
    for i, (dx, comp, cor, sem, roda) in enumerate(((-0.335, 1.21, (0.50, 0.48, 0.42), 3, 0.12), (0.0, 1.25, (0.12, 0.16, 0.20), 8, 0.10), (0.335, 1.19, (0.22, 0.155, 0.11), 5, 0.0))): _vestido(2.72 + dx, y - (0, 0.05, 0)[i], 1.63, comp, pano("roupa_r%d" % i, cor, 0.4, 80, 0.35), g, sem, roda=roda); f = figura("pes", 2.72 + dx, y - (0.015, 0.060, 0.015)[i], 0.121, (7, -4, 5)[i], 0, g); f.scale = (0.95,) * 3
    bt = liso("botao_r", (0.72, 0.69, 0.60), 0.4, brilho=0.5); [bola(0.0105, 2.72 + 0.335, y - 0.076 - 0.012 * k, 1.38 - 0.15 * k, bt, sy=0.5, pai=g, seg=12) for k in range(4)]; tubo([(2.72 + 0.062 * math.cos(6.2832 * k / 16), y - 0.05 + 0.050 * math.sin(6.2832 * k / 16), 1.612 - 0.016 * abs(math.cos(6.2832 * k / 16))) for k in range(16)], 0.011, bt, g, "gola_r", True); _quieta(g, sombra_=True)


def _mascaras(N, m, q=0):
    """As três em roda aberta no tapete, viradas para a câmera; os cubos empilhados na frente delas."""
    for c, (x, y, z, r) in zip(N["cubos"], ((1.84, 1.10, 0.010, 12), (1.99, 1.15, 0.010, -24), (1.90, 0.97, 0.010, 33), (2.05, 1.01, 0.010, 4), (1.93, 1.07, 0.128, -8), (1.74, 1.00, 0.010, -40))): m.mover(c, (x, y, z), abs_=True); c.rotation_euler[2] = rad(r)
    mt = foto_mat("tx_mascara_d", os.path.join(TEX, IMG("mascara")), None, "UV", "FLAT", 1.0, 0.85, alfa="canal")
    for k, (x, y, r) in enumerate(((1.44, 1.30, 6), (1.80, 1.78, 0), (2.24, 1.62, -6))): g = m.novo(figura("davi_mascara", x, y, 0.012, olha_camera(CAM, x, y) + r, k)); [o.data.materials.__setitem__(0, mt) for o in filhos(g) if o.name.startswith("mascara")]


def _montado(N, m, q=0):
    """Olavo, grande demais, balança no cavalinho; o corpo vai junto com o pivô."""
    m.mover(N["cav"]["piv"], (0, 0, 0.021 * abs(q) / 11), (0, q, 0)); g = m.novo(figura("davi_montado", 0, 0, 0, 90, 0, N["cav"]["piv"])); escurece(g, 2.0, ("traje_baixo",))


def _boca_cama(N, m, q=0):
    """Na cama, só os olhos de fora: a colcha é outra, assentada por cima do corpo até o nariz. No chão, do outro lado do quarto, duas pernas compridas de pijama entram pela porta entreaberta, com os pés descalços para cima."""
    m.esconder(N["coberta"], N["coelho"]); e = 1.35; f = m.novo(figura("lavada", CX - 0.02, 3.13 - 0.80 * e, CZ + 0.045, 0, 0)); f.scale = (e,) * 3; some_peca(f, "lencol_l"); escurece(f, 0.12, ("cabelo",)); escurece(f, 0.75, ("corpo",)); bpy.context.view_layer.update(); pecas = [o for o in filhos(f) if o.type == "MESH" and not o.hide_render]; y1 = min(o.matrix_world.translation.y for o in pecas if o.name.startswith("olhos")) - 0.024 * e
    import bmesh
    for o in pecas:                                                                      # do quadril para baixo não há corpo nenhum embaixo da colcha: as pernas estão na porta
        if o.name.startswith(("olhos", "dente")): continue
        W = o.matrix_world.copy(); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[v for v in b.verts if (W @ v.co).y < 1.95], context="VERTS"); b.to_mesh(o.data); b.free()
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); T = [(BVHTree.FromObject(o, dg), o.matrix_world.copy(), o.matrix_world.inverted()) for o in pecas if len(o.data.vertices)]

    def alto(x, y):
        z = -1.0
        for t, W, I in T:
            p = t.ray_cast(I @ Vector((x, y, 1.6)), (I.to_3x3() @ Vector((0, 0, -1))).normalized())[0]
            if p is not None: z = max(z, (W @ p).z)
        return z
    lar, y0, nx, ny = CW + 0.34, CY - CL / 2 + 0.02, 60, 110; X, Y = np.linspace(-lar / 2, lar / 2, nx + 1), np.linspace(y0, y1, ny + 1); h = np.array([[CZ + 0.034 + 0.006 * math.sin(a * 17 + b * 9) + 0.006 * math.sin(b * 23) for a in X] for b in Y])
    for j, b in enumerate(Y):
        for i, a in enumerate(X):
            if abs(a) < CW / 2: h[j, i] = max(h[j, i], alto(CX + a, b) + 0.017)
    Z = h.copy()
    for _ in range(110): A = np.pad(Z, 1, mode="edge"); Z = np.maximum(h, (A[:-2, 1:-1] + A[2:, 1:-1] + A[1:-1, :-2] + A[1:-1, 2:]) / 4)
    def pt(j, i, sobe=0.0): a = X[i]; q_ = min(max(0.0, abs(a) - CW / 2), 0.17); return (CX + math.copysign(min(abs(a), CW / 2 + 0.02), a) + 0.014 * math.sin(Y[j] * 19) * (q_ > 0), Y[j], Z[j, i] + sobe - q_ * 1.25)
    def pano_(nome, js, mat, sobe): n = len(js); o = malha(nome, [pt(j, i, sobe) for j in js for i in range(nx + 1)], [(a * (nx + 1) + i, a * (nx + 1) + i + 1, (a + 1) * (nx + 1) + i + 1, (a + 1) * (nx + 1) + i) for a in range(n - 1) for i in range(nx)], mat, True, None, [(i / nx, (Y[j] - y0) / (CL * 0.70)) for j in js for i in range(nx + 1)]); s = o.modifiers.new("esp", "SOLIDIFY"); s.thickness = 0.014; s.offset = 0; o.modifiers.new("sub", "SUBSURF").render_levels = 1; return m.novo(o)
    pano_("coberta_bc", list(range(ny + 1)), N["coberta"].data.materials[0], 0.0); pano_("dobra_bc", list(range(ny - 9, ny + 1)), pano("lencol_bc", (0.70, 0.68, 0.62), 0.4, 90, 0.2), 0.012); zs = lambda x, y: float(Z[max(0, min(ny, round((y - y0) / (y1 - y0) * ny))), max(0, min(nx, round((x - CX + lar / 2) / lar * nx)))]); de = liso("dedo_bc", (0.50, 0.45, 0.40), 0.55); g = m.novo(vazio(nome="dedos_bc"))
    for s in (-1, 1):                                                                    # os dedos das duas mãos seguram a beira do lençol
        for k in range(4): x = CX - 0.02 + s * 0.215 + (k - 1.5) * 0.031; z = zs(x, y1 - 0.01); _gomo((x, y1 + 0.022, z + 0.002), (x, y1 - 0.022, z + 0.032), 0.0125, 0.0130, de, g, 10); _gomo((x, y1 - 0.018, z + 0.032), (x - s * 0.004, y1 - 0.074 - 0.010 * (k in (1, 2)), zs(x, y1 - 0.075) + 0.026), 0.0130, 0.0105, de, g, 10)
    pe = m.novo(pes_descalcos(0.44, 0.61, 0.084, 73)); pj = pano("pijama_bc", (0.21, 0.24, 0.29), 0.4, 110, 0.35); [_torcido([(s * 0.066, 0.125, -0.020), (s * 0.064, 0.40, -0.018), (s * 0.058, 0.80, -0.018), (s * 0.056, 1.20, -0.018), (s * 0.056, 1.65, -0.018)], lambda t: 0.060 + 0.006 * max(0, 1 - t * 40), pj, pe, "perna_bc", 150, 26, 0.7, 5 + s, 0.07) for s in (-1, 1)]


ANOM = {"davi_bola": _bola, "davi_carrinhos": _carrinhos, "davi_duas_camas": _duas_camas, "davi_cortina": _cortina, "davi_soldadinhos": _soldadinhos, "davi_fuga": _fuga, "davi_sem_brinquedos": _sem_brinquedos, "davi_regua": _regua, "davi_corda": _corda, "davi_latinha": _latinha,
        "davi_coelhos": _coelhos, "davi_palhaco": _palhaco, "davi_balao": _balao, "davi_bichos_sombra": _bichos_sombra, "davi_marionete": _marionete, "davi_reza": _reza, "davi_roupas_pes": _roupas_pes, "davi_mascaras": _mascaras, "davi_montado": _montado, "davi_boca_cama": _boca_cama}
QUADROS = {"davi_bola": [0, 1, 2, 3, 4, 5, 6, 7], "davi_cortina": [0, 1, 2, 3, 4, 5, 6, 7], "davi_soldadinhos": [0, 1, 2], "davi_corda": [0, 1, 2, 3, 4, 5, 6, 7], "davi_palhaco": [0.12, 0.25, 0.38, 0.5, 0.62, 0.75, 0.88, 1.0], "davi_balao": [0, 1, 2, 3, 4, 5, 6, 7], "davi_bichos_sombra": [0, 1, 2, 3, 4, 5, 6, 7],
           "davi_marionete": [0, 1, 2, 3, 4, 5, 6, 7], "davi_roupas_pes": [0.12, 0.25, 0.38, 0.5, 0.62, 0.75, 0.88, 1.0], "davi_montado": [-7, -4.7, -2.3, 0, 2.3, 4.7, 7]}
NOITES = {k: [2, 3] for k in ANOM}
NOITES.update({"davi_reza": [3], "davi_mascaras": [3], "davi_boca_cama": [3]})
PODE = [("caixinha", "palhaco"), ("guarda_roupa", "palhaco"), ("guarda_roupa", "roupas_pes"), ("grade", "lencois"), ("janela", "lencois"), ("coberta", "lencois"), ("caixa", "lencois"), ("sal", "lencois"), ("parede_W", "lencois"), ("coberta", "coelho"), ("coberta", "latinha"), ("sal", "latinha"), ("porta", "latinha"), ("parede_W", "latinha"), ("cavalinho", "davi_montado"),
        ("travesseiro", "lavada"), ("caixa", "lavada"), ("coberta_bc", "lavada"), ("dobra_bc", "lavada"), ("dedos_bc", "lavada"), ("dedos_bc", "dobra_bc"), ("dedos_bc", "coberta_bc"), ("coberta_bc", "dobra_bc"), ("caixa", "coberta_bc"), ("caixa", "dobra_bc"), ("grade", "coberta_bc"), ("travesseiro", "coberta_bc"), ("travesseiro", "dobra_bc"), ("sal", "pes_g"), ("porta", "pes_g"), ("parede_W", "pes_g"), ("marionete", "davi_mao_fio"), ("cort_v", "janela"), ("cort_v", "parede_W")]

if os.environ.get("DAVI_PROVA"):                                                         # só nas minhas prévias: um erro numa cena não derruba a folha
    import traceback

    def _segue(k, f):
        def g(N, m, q=0):
            try: f(N, m, q)
            except BaseException: print("Error", k, traceback.format_exc()[-700:].replace("\n", " | "), flush=True)
        return g
    ANOM = {k: _segue(k, f) for k, f in ANOM.items()}
