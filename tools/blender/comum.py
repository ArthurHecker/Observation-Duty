"""Peças que se repetem na casa: sal, arruda, velas, papéis colados, e as mudanças comuns das anomalias."""
import base
from base import *
from mathutils import noise
from elenco import figura, variante, reparte, ergue

TEX = os.path.join(RAIZ, "build", "tex")


def sal_mat():
    """Sal grosso: branco sujo e granulado (branco liso estoura na câmera e vira um rasgo de luz no chão)."""
    if "sal_g" in base._mats: return base._mats["sal_g"]
    m, nt, N, L, b = novo_mat("sal_g"); v = coord(nt, "Object"); f = ruido(nt, v, 170, 3, 0.7); g = ruido(nt, v, 26, 4)
    c = mistura(nt, rampa(nt, f, 0.36, 0.62, (0.25, 0.245, 0.23), (0.74, 0.73, 0.70)), rampa(nt, g, 0.32, 0.6, (0.70, 0.68, 0.64), (1, 1, 1)), 1.0)
    L.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.8; b.inputs["Specular IOR Level"].default_value = 0.3
    w = N.new("ShaderNodeBump"); w.inputs["Strength"].default_value = 0.6; w.inputs["Distance"].default_value = 0.003; L.new(f, w.inputs["Height"]); L.new(w.outputs["Normal"], b.inputs["Normal"]); base._mats["sal_g"] = m; return m


def _sal_liso():
    m = pano("sal_l", (0.86, 0.85, 0.82), 0.8, 260, 0.1); return m


def linha_sal_lisa(x0, y0, x1, y1, larg=0.07, pisado=0.0, semente=1, pai=None):
    """A linha de sal como saiu nas placas da frente e da guarita: só elas usam, para um recorte novo casar com a placa que já existe."""
    rnd = random.Random(semente); d = Vector((x1 - x0, y1 - y0, 0)); L = d.length; d.normalize(); n = Vector((-d.y, d.x, 0)); g = vazio(nome="sal", pai=pai); N = int(L / 0.03); v, f = [], []
    fas = [rnd.uniform(0, 6) for _ in range(4)]; corte = [(rnd.uniform(0.1, 0.9), rnd.uniform(0.04, 0.14)) for _ in range(int(5 * pisado))]
    for i in range(N + 1):
        t = i / N; w = larg * (0.7 + 0.3 * math.sin(t * 21 + fas[0]) * math.sin(t * 9 + fas[1])) * (0.6 + 0.4 * rnd.random()); w *= min(1, t * 12, (1 - t) * 12) + 0.05
        for c, l in corte:
            if abs(t - c) < l: w *= 0.06
        c = Vector((x0, y0, 0)) + d * L * t + n * 0.012 * math.sin(t * 13 + fas[2])
        for s, z in ((-1, 0.002), (-0.35, 0.013), (0.35, 0.012), (1, 0.002)): p = c + n * w * s; v.append((p.x, p.y, z * (0.8 + 0.4 * rnd.random())))
    for i in range(N):
        for k in range(3): a = i * 4 + k; f.append((a, a + 4, a + 5, a + 1))
    malha("sal_m", v, f, _sal_liso(), False, g); _graos([Vector((x0, y0, 0)) + d * L * rnd.random() + n * rnd.gauss(0, larg * (0.9 + 2.5 * pisado)) for _ in range(int(90 * L * (1 + 2 * pisado)))], rnd, g, _sal_liso())
    return g


def _graos(pts, rnd, pai, mat=None):
    v, f = [], []
    for p in pts:
        r = rnd.uniform(0.003, 0.010); a = rnd.uniform(0, 6.28); b = len(v)
        for k in range(3): v.append((p.x + math.cos(a + k * 2.09) * r, p.y + math.sin(a + k * 2.09) * r, 0.003))
        v.append((p.x, p.y, 0.003 + r * 0.8)); f += [(b, b + 1, b + 3), (b + 1, b + 2, b + 3), (b + 2, b, b + 3)]
    if v: malha("graos", v, f, mat or sal_mat(), False, pai)


def _sal_monte(centro, lado, L, larg, forca, semente, pai, fecha=False):
    """Sal derramado do saco: uma crista baixa e granulada, de beirada quebrada. centro(s) e lado(s): o meio e o lado da faixa a s metros do começo;
    forca(s): 1 = inteira, 0 = varrida dali. O que fica abaixo do chão não aparece: é o que recorta a beirada."""
    N = max(8, int(L / 0.006)); K = 12; v, f = [], []; e = semente * 7.31
    for i in range(N if fecha else N + 1):
        s = L * i / N; k = forca(s); c, n = centro(s), lado(s); meio = 0.30 * larg * noise.noise((s * 5.5, e, 0)); W = larg * (0.95 + 0.55 * noise.noise((s * 8, e, 3.1)))
        for j in range(K + 1):
            u = -1 + 2 * j / K; y = meio + u * W; h = (0.40 * larg * (1 - abs(u) ** 1.25) * (0.85 + 0.9 * noise.noise((s * 34, y * 34, e))) + 0.0045 * noise.noise((s * 105, y * 105, e + 9))) * k - 0.0035 - 0.004 * (1 - k); q = c + n * y; v.append((q.x, q.y, h))
    for i in range(N):
        a, b = i * (K + 1), ((i + 1) % N if fecha else i + 1) * (K + 1); f += [(a + j, a + j + 1, b + j + 1, b + j) for j in range(K)]
    return malha("sal_m", v, f, sal_mat(), False, pai)


def linha_sal(x0, y0, x1, y1, larg=0.07, pisado=0.0, semente=1, pai=None):
    """Linha de sal grosso na soleira. pisado (0 a 1): falhas e grãos espalhados."""
    rnd = random.Random(semente); a = Vector((x0, y0, 0)); d = Vector((x1 - x0, y1 - y0, 0)); L = d.length; d.normalize(); n = Vector((-d.y, d.x, 0)); g = vazio(nome="sal", pai=pai)
    corte = [(rnd.uniform(0.08, 0.92), rnd.uniform(0.05, 0.13)) for _ in range(int(5 * pisado))]
    def forca(s):
        t = s / L; k = min(1, t * 14 + 0.2, (1 - t) * 14 + 0.2) * (1 - 0.35 * pisado)
        for c, l in corte: k *= min(1, max(0.0, (abs(t - c) - l * 0.7) / (l * 0.5)))
        return k
    _sal_monte(lambda s: a + d * s, lambda s: n, L, larg * 0.62, forca, semente, g)
    _graos([a + d * L * rnd.random() + n * rnd.gauss(0, larg * (0.55 + 2.4 * pisado)) for _ in range(int(190 * L * (1 + 2.2 * pisado)))], rnd, g); return g


def circulo_sal(x, y, r=0.78, rompido=None, semente=2, pai=None):
    """Anel de sal em volta da cadeira. rompido = ângulo (graus) onde ele abriu."""
    rnd = random.Random(semente); g = vazio(x, y, 0, 0, "circulo_sal", pai); ang = lambda s: s / r
    def forca(s):
        if rompido is None: return 1.0
        dd = abs((math.degrees(ang(s)) - rompido + 180) % 360 - 180); return min(1, max(0.0, (dd - 18) / 9))
    raio = lambda s: Vector((math.cos(ang(s)), math.sin(ang(s)), 0)); _sal_monte(lambda s: raio(s) * (r + 0.018 * math.sin(ang(s) * 3 + semente)), raio, 2 * math.pi * r, 0.036, forca, semente, g, True)
    pts = [Vector((math.cos(a) * (r + rnd.gauss(0, 0.045)), math.sin(a) * (r + rnd.gauss(0, 0.045)), 0)) for a in [rnd.uniform(0, 6.28) for _ in range(620)]]
    if rompido is not None:
        ro = rad(rompido); pts += [Vector((math.cos(ro) * (r + d) - math.sin(ro) * rnd.gauss(0, 0.09), math.sin(ro) * (r + d) + math.cos(ro) * rnd.gauss(0, 0.09), 0)) for d in [rnd.uniform(-0.25, 0.5) for _ in range(420)]]
    _graos(pts, rnd, g); return g


def saco_sal(x, y, rz=0, z=0.0, pai=None, esc=1.0, cheio=0.72):
    """O saco de onde saiu o sal das portas: algodão cru, a boca enrolada para fora, SAL GROSSO na frente (a frente é −y)."""
    g = vazio(x, y, z, rz, "saco_sal", pai); H, W, D = 0.27 * esc, 0.115 * esc, 0.075 * esc; NA, NZ = 44, 16; v, f, uv = [], [], []
    def anel(t):
        z_ = H * t; b = 1.0 - 0.42 * max(0.0, 1 - t / 0.10) ** 2; s = b * (1.06 - 0.16 * t + 0.10 * math.sin(t * 3.0)); return z_, s
    for i in range(NZ + 1):
        z_, s = anel(i / NZ)
        for k in range(NA):
            a = 2 * math.pi * k / NA; ca, sa = math.cos(a), math.sin(a); q = (abs(ca) ** 3.2 + abs(sa) ** 3.2) ** (-1 / 3.2); w = 1 + 0.045 * noise.noise((ca * 2.1, sa * 2.1, i * 0.35)) + 0.02 * math.sin(a * 9 + i * 0.5) * (i / NZ)
            px, py = ca * q * W * s * w, sa * q * D * s * w; v.append((px, py, z_)); uv.append((0.5 + px / (2.3 * W), z_ / H))
    f = [(i * NA + k, i * NA + (k + 1) % NA, (i + 1) * NA + (k + 1) % NA, (i + 1) * NA + k) for i in range(NZ) for k in range(NA)]; corpo = malha("saco", v, f, foto_mat("tx_saco_sal", os.path.join(TEX, "saco_sal.png"), None, "UV", "FLAT", 1.0, 0.95), True, g, uv)
    _, s = anel(1.0); cr = pano("saco_cru", (0.50, 0.45, 0.36), 0.3, 220, 0.3); boca = []
    for k in range(NA): a = 2 * math.pi * k / NA; ca, sa = math.cos(a), math.sin(a); q = (abs(ca) ** 3.2 + abs(sa) ** 3.2) ** (-1 / 3.2); boca.append((ca * q * W * s * 1.03, sa * q * D * s * 1.03, H * (1 + 0.012 * math.sin(a * 5 + 1))))
    tubo(boca, 0.0125 * esc, cr, g, "boca", True, 5); hz = H * (0.62 + 0.33 * cheio)
    def monte(a, b):
        p, q = -1 + 2 * a, -1 + 2 * b; r2 = min(1.0, math.hypot(p, q)); return (p * W * s * 0.93, q * D * s * 0.93, hz + 0.030 * esc * (1 - r2 ** 1.6) + 0.005 * noise.noise((p * 6, q * 6, 2.0)))
    grade("sal_dentro", 16, 12, monte, sal_mat(), g, 0.0, False); return g


def arruda(x, y, z, rz, seca=False, pai=None, esc=1.0):
    """Ramo de arruda pendurado de cabeça para baixo na porta."""
    g = vazio(x, y, z, rz, "arruda", pai); rnd = random.Random(5); fo = liso("arruda_s" if seca else "arruda_v", (0.13, 0.1, 0.06) if seca else (0.22, 0.33, 0.17), 0.8); ta = liso("arruda_t", (0.14, 0.13, 0.07), 0.9)
    cil(0.012 * esc, 0.05 * esc, 0, -0.03, 0, M("lencol"), pai=g, lados=10)
    for k in range(11):
        a = rnd.uniform(-1, 1); L = rnd.uniform(0.17, 0.3) * esc; p = [(0, -0.03, 0.02), (a * 0.035 * esc, -0.035 - rnd.random() * 0.03, -L * 0.5), (a * 0.10 * esc, -0.03 - rnd.random() * 0.045, -L)]; tubo(p, 0.0022, ta, g, res=2)
        for j in range(12):
            t = 0.25 + 0.75 * j / 11; q = Vector(p[0]).lerp(Vector(p[2]), t); s = rnd.uniform(0.011, 0.02) * esc * (0.55 if seca else 1); bola(s, q.x + rnd.gauss(0, 0.013), q.y + rnd.gauss(0, 0.012), q.z + rnd.gauss(0, 0.008), fo, sz=0.45, sy=0.7, pai=g, seg=7)
    return g


def vela(x, y, h=0.12, r=0.02, z=0.0, acesa=False, pai=None, grupo="out", energia=2.2, semente=1):
    rnd = random.Random(semente * 7 + 1); g = vazio(x, y, z, 0, "vela", pai); c = M("lencol")
    torno([(r * 2.3, 0), (r * 2.0, 0.006), (r * 1.15, 0.014), (r, 0.03), (r * 0.97, h - 0.006), (r * 0.8, h), (0.002, h - 0.006)], 0, 0, 0, c, 16, g)
    for k in range(4): a = rnd.uniform(0, 6.28); l = rnd.uniform(0.25, 0.8) * h; tubo([(math.cos(a) * r, math.sin(a) * r, h - 0.004), (math.cos(a) * r * 1.06, math.sin(a) * r * 1.06, h - l)], 0.0035, c, g, res=3)
    cil(0.0016, 0.014, 0, 0, h + 0.005, M("breu"), pai=g, lados=6)
    if acesa:
        b = bola(0.0085, 0, 0, h + 0.027, luz_mat("chama", 60, (1.0, 0.75, 0.42)), sz=2.3, pai=g, seg=12); b.lightgroup = grupo; b.visible_shadow = False
        if energia: p = ponto(0, 0, h + 0.05, energia, grupo, 0.012, (1.0, 0.68, 0.36)); p.parent = g
    return g


def toco(x, y, h=0.1, r=0.02, z=0.0, semente=1, pai=None):
    """Vela de promessa já queimada: o toco no pires escuro, a cera escorrida e o pavio preto (sem o pires ela era só um risco branco no chão)."""
    rnd = random.Random(semente * 11 + 3); g = vazio(x, y, z, 0, "toco", pai); H = max(0.10, h * 1.6); ce = pano("cera", (0.60, 0.555, 0.45), 0.10, 60, 0.35); lo = liso("pires", (0.060, 0.034, 0.026), 0.35, brilho=0.5)
    torno([(0.030, 0), (0.034, 0.004), (0.050, 0.010), (0.056, 0.017), (0.053, 0.019), (0.044, 0.012), (0.002, 0.009)], 0, 0, 0, lo, 28, g); k0 = rnd.uniform(0, 6)
    def poca(a, b):
        an = a * 2 * math.pi; R = 0.036 + 0.006 * math.sin(an * 3 + k0) + 0.004 * math.sin(an * 5 + 1.7 * k0); q = 1 - b; return (math.cos(an) * R * q, math.sin(an) * R * q, 0.0125 + 0.007 * math.sin(min(1, b * 1.6) * math.pi / 2))
    grade("poca", 30, 5, poca, ce, g); incl = rnd.uniform(-3, 3); c = vazio(0, 0, 0.012, 0, "cera", g); c.rotation_euler[0] = rad(incl); c.rotation_euler[1] = rad(rnd.uniform(-3, 3))
    torno([(r * 1.25, 0), (r * 1.04, 0.012), (r, H * 0.5), (r * 0.96, H - 0.008), (r * 1.02, H), (r * 0.62, H - 0.004), (0.002, H - 0.010)], 0, 0, 0, ce, 18, c)
    for _ in range(6):
        a = rnd.uniform(0, 6.28); l = rnd.uniform(0.3, 0.95) * H; q = [(math.cos(a + 0.1 * math.sin(j)) * r * (1.0 + 0.10 * j / 4), math.sin(a + 0.1 * math.sin(j)) * r * (1.0 + 0.10 * j / 4), H - 0.003 - l * j / 4) for j in range(5)]; tubo(q, 0.0042, ce, c, res=3); bola(0.0056, *q[-1], ce, sz=1.4, pai=c, seg=8)
    tubo([(0, 0, H - 0.010), (0.001, 0, H + 0.008), (0.005, 0.002, H + 0.019)], 0.0024, M("breu"), c, res=3); return g


def papel_plano(img, x, y, z, larg, alt, rx=0, rz=0, pai=None, alfa=True, rugos=0.9, ganho=1.0, nome=None):
    """Imagem de build/tex num plano (papel na parede: rx=90; papel no chão ou na mesa: rx=0)."""
    m = foto_mat("tx_" + (nome or img), img if os.path.isabs(img) else os.path.join(TEX, img), None, "UV", "FLAT", ganho, rugos, alfa="canal" if alfa else False)
    return plano(larg, alt, x, y, z, m, rx, rz, pai, "papel")


def livro_aberto(img, x, y, z, larg=0.36, rz=0, pai=None, rx=0):
    """Livro aberto visto de cima, com o miolo levemente curvo."""
    g = vazio(x, y, z, rz, "livro", pai); g.rotation_euler[0] = rad(rx); alt = larg * 0.68; m = foto_mat("tx_" + img, os.path.join(TEX, img), None, "UV", "FLAT", 1.0, 0.9)
    caixa(larg + 0.02, alt + 0.016, 0.006, 0, 0, 0, M("escura"), 0.002, pai=g)
    grade("paginas", 40, 6, lambda u, v: ((u - 0.5) * larg, (v - 0.5) * alt, 0.010 + 0.016 * math.sin(math.pi * abs(2 * u - 1)) ** 0.8 * (1 - 0.25 * abs(2 * u - 1))), m, g, 0.0)
    return g



def coelho(x, y, z, rz, pai=None, esc=1.0):
    """Coelho de pano encardido, sentado, a cabeça caída para um lado e o rosto erguido. Boca costurada de orelha a orelha, um botão grande e
    outro pequeno pendurado pela linha; os dois devolvem a luz do infravermelho. Frente = −Y, 50 cm com as orelhas."""
    g = vazio(x, y, z, rz, "coelho", pai); g.scale = (esc,) * 3; b = M("breu"); m = pano("pelucia", (0.55, 0.52, 0.45), 0.9, 60, 0.75); e = pano("pelucia_o", (0.27, 0.20, 0.18), 0.8, 60, 0.4); s_ = pano("pelucia_s", (0.115, 0.080, 0.065), 0.8, 60, 0.3)

    def saco(u, v):                                                                  # o corpo: um saco de pano que já perdeu o enchimento
        a = 2 * math.pi * u; r = (0.088 + 0.016 * math.sin(math.pi * min(1, v * 1.5)) - 0.052 * v ** 2.2) * (1 - 0.9 * max(0, 0.06 - v) / 0.06); r += (0.0045 * math.sin(a * 6 + v * 8) + 0.0030 * math.sin(a * 11 - v * 15)) * (0.4 + v)
        return r * math.cos(a), r * math.sin(a) * 0.86 + 0.012 * v, 0.004 + 0.215 * v
    grade("saco", 48, 22, saco, m, g); bola(0.058, 0.012, -0.052, 0.092, s_, sx=0.95, sy=0.55, sz=1.15, pai=g, seg=16)
    c = vazio(0, -0.004, 0.196, 0, "cabeca", g); c.rotation_euler = (rad(-20), rad(17), rad(5)); R = 0.080; bola(R, 0, -0.012, 0.050, m, sx=1.0, sy=0.93, sz=0.94, pai=c)
    na = lambda ang, z, k=1.0: (R * k * math.sin(ang) * math.sqrt(max(0.05, 1 - (z / R / 0.94) ** 2)), -0.012 - R * 0.93 * k * math.cos(ang) * math.sqrt(max(0.05, 1 - (z / R / 0.94) ** 2)), 0.050 + z)        # um ponto na pele do rosto
    boca = [(t_ * 1.12, -0.034 + 0.036 * t_ * t_) for t_ in [k / 8 - 1 for k in range(17)]]; tubo([na(a, z, 1.015) for a, z in boca], 0.0046, b, c)
    for k, (a, z) in enumerate(boca[1:-1]): tubo([na(a - 0.03, z + 0.013, 1.01), na(a, z, 1.05), na(a + 0.03, z - 0.013, 1.01)], 0.0027, b, c, res=2)
    tubo([na(0, -0.004, 1.02), na(0, -0.020, 1.03), na(0, -0.033, 1.02)], 0.0030, b, c, res=2); bola(0.010, *na(0, 0.002, 1.0), b, sx=1.4, sy=0.7, sz=0.9, pai=c, seg=12)
    for s, r, dz, q_ in ((-1, 0.0225, 0.020, 0.0105), (1, 0.0150, 0.004, 0.0078)):
        px, py, pz = na(s * 0.47, dz, 0.985); bola(0.031 if s < 0 else 0.024, px, py + 0.010, pz, s_, sy=0.55, pai=c, seg=14)
        k = torno([(r, 0), (r, 0.004), (r * 0.82, 0.006), (r * 0.72, 0.004), (0.001, 0.004)], px, py - 0.006, pz, b, 18, c, rx=90, rz=s * 24); q = bola(q_, px + s * 0.002, py - 0.013, pz, luz_mat("olho_ir", 9.0, (1, 1, 1)), pai=c, seg=10); q.lightgroup = "ir"; q.visible_shadow = False; q.visible_glossy = False
    px, py, pz = na(0.47, 0.024, 1.01); tubo([(px, py, pz), (px + 0.002, py - 0.008, pz - 0.010), (px + 0.001, py - 0.004, pz - 0.018)], 0.0016, b, c, res=2)
    for s, pts in ((-1, [(-0.034, 0, 0.108), (-0.050, 0.004, 0.175), (-0.058, 0.0, 0.245), (-0.040, -0.030, 0.292)]), (1, [(0.036, 0, 0.106), (0.066, 0.0, 0.160), (0.108, -0.012, 0.150), (0.128, -0.022, 0.085), (0.126, -0.026, 0.040)])):
        tubo(pts, 0.024, m, c); tubo([(q[0], q[1] - 0.016, q[2]) for q in pts[1:]], 0.013, e, c)
    for s in (-1, 1):
        tubo([(s * 0.052, -0.03, 0.045), (s * 0.084, -0.12, 0.036), (s * (0.100 if s > 0 else 0.076), -0.20, 0.040)], 0.032, m, g); px = s * (0.103 if s > 0 else 0.078); bola(0.038, px, -0.214, 0.050, m, sz=1.25, sy=0.8, pai=g, seg=14); bola(0.027, px, -0.232, 0.052, s_, sz=1.2, sy=0.55, pai=g, seg=12)
        tubo([(s * 0.066, -0.004, 0.176), (s * 0.118, -0.030, 0.120), (s * 0.128, -0.066, 0.050), (s * 0.112, -0.098, 0.020)], 0.021, m, g); bola(0.026, s * 0.110, -0.104, 0.024, m, sz=0.8, pai=g, seg=12)
    [tubo([(-0.004 + 0.005 * (k % 2), -0.090, 0.165 - 0.012 * k), (0.012 - 0.005 * (k % 2), -0.094, 0.158 - 0.012 * k)], 0.0022, b, g, res=2) for k in range(8)]
    return g


def coelho_em(m, cam, x, y, z, esc=1.25):
    """O coelho do Davi fora do quarto dele, sempre de frente para a câmera."""
    c = coelho(x, y, z, math.degrees(math.atan2(cam["pos"][0] - x, y - cam["pos"][1])), None, esc); m.novo(c); return c


def agua(): return liso("agua_vo", (0.010, 0.010, 0.010), 0.05, brilho=1.0)


def agua_rasa():
    """Um palmo de água limpa no escuro: deixa ver, escurecido, o que ficou embaixo, e devolve a lâmpada em ondas."""
    if "agua_rasa" in base._mats: return base._mats["agua_rasa"]
    m = bpy.data.materials.new("agua_rasa"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; N.clear(); o = N.new("ShaderNodeOutputMaterial"); mx = N.new("ShaderNodeMixShader"); tr = N.new("ShaderNodeBsdfTransparent"); gl = N.new("ShaderNodeBsdfGlossy"); fr = N.new("ShaderNodeFresnel")
    tr.inputs["Color"].default_value = (0.42, 0.44, 0.43, 1); gl.inputs["Roughness"].default_value = 0.04; fr.inputs["IOR"].default_value = 2.1
    for a, b in ((fr.outputs[0], mx.inputs[0]), (tr.outputs[0], mx.inputs[1]), (gl.outputs[0], mx.inputs[2]), (mx.outputs[0], o.inputs["Surface"])): nt.links.new(a, b)
    base._mats["agua_rasa"] = m; return m


def barquinho(x, y, z, rz, esc=1.0, pai=None):
    """Barquinho de papel dobrado (24 cm de ponta a ponta com esc = 1)."""
    v = [(0, -0.12, 0.072), (0, 0.12, 0.072), (-0.048, 0, 0.046), (0.048, 0, 0.046), (0, -0.058, 0), (0, 0.058, 0), (0, 0, 0.128), (-0.010, -0.062, 0.030), (-0.010, 0.062, 0.030), (0.010, -0.062, 0.030), (0.010, 0.062, 0.030)]
    f = [(0, 2, 4), (2, 5, 4), (2, 1, 5), (0, 4, 3), (4, 5, 3), (5, 1, 3), (7, 8, 6), (9, 6, 10), (7, 6, 9), (8, 10, 6)]
    g = vazio(x, y, z, rz, "barquinho", pai); malha("barco", v, f, liso("papel_barco", (0.70, 0.68, 0.62), 0.9, brilho=0.1), False, g); g.scale = (esc,) * 3; g.rotation_euler[0] = rad(3 * math.sin(x * 9)); g.rotation_euler[1] = rad(5 * math.sin(y * 7)); return g


def poca(x, y, rx, ry, z=0.0045, semente=9, rz=0, mat=None):
    """Poça de borda irregular no chão."""
    rnd = random.Random(semente); fa = [rnd.uniform(0, 6) for _ in range(3)]; n = 44; v = [(0, 0, 0.0005)]
    for k in range(n): a = 2 * math.pi * k / n; r = 1 + 0.16 * math.sin(a * 3 + fa[0]) + 0.10 * math.sin(a * 5 + fa[1]) + 0.05 * math.sin(a * 8 + fa[2]) + rnd.uniform(-0.02, 0.02); v.append((rx * r * math.cos(a), ry * r * math.sin(a), 0))
    p = malha("poca", v, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], mat or agua()); p.location = (x, y, z); p.rotation_euler[2] = rad(rz); return p


def escurece(g, f=0.4):
    """Escurece a figura inteira (só nesta cena): para quem está colado numa lâmpada não estourar em branco."""
    feitos = {}
    for o in filhos(g):
        if o.type not in CORPO: continue
        for sl in o.material_slots:
            a = sl.material
            if not a or not a.use_nodes or a.name.startswith("olho_ir"): continue
            if a.name not in feitos:
                b = a.copy(); feitos[a.name] = b; nt = b.node_tree
                for no in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
                    e = no.inputs["Base Color"]; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0; mx.inputs[7].default_value = (f, f, f, 1)
                    if e.is_linked: nt.links.new(e.links[0].from_socket, mx.inputs[6])
                    else: mx.inputs[6].default_value = e.default_value[:]
                    nt.links.new(mx.outputs[2], e); no.inputs["Specular IOR Level"].default_value *= f
            sl.material = feitos[a.name]
    return g


def clareia(m, g, cam, forca=0.5, expo=1.0, cab=1.15, alvo=None, dz=-0.45):
    """Claridade só da figura, vinda do lado da câmera: quem tem a luz do cômodo pelas costas não vira um borrão preto. Também clareia o cabelo grisalho (cab)."""
    col = bpy.data.collections.new("so_dela"); vistos = set()
    for o in filhos(g):
        if o.type not in CORPO: continue
        col.objects.link(o)
        for sl in o.material_slots:
            mt = sl.material
            if mt and mt.name.startswith("grisalho") and mt.name not in vistos:
                vistos.add(mt.name)
                for no in mt.node_tree.nodes:
                    if no.type in ("MIX", "MIX_RGB"):
                        for e in no.inputs:
                            if e.type == "RGBA" and not e.is_linked: e.default_value = [min(1, c * cab) for c in e.default_value[:3]] + [1]
    p = Vector(cam["pos"]) + Vector((0, 0, dz)); a = Vector(alvo or (g.location.x, g.location.y, g.location.z + 1.1)); d = a - p; p += d.normalized() * 0.35
    l = area(p.x, p.y, p.z, forca / expo * (a - p).length ** 2, a - p, 0.5, "amb", (1, 1, 1)); l.light_linking.receiver_collection = col; m.novo(l)
