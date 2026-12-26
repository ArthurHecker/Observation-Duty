"""CAM 8 · Banheiro: as aparições da rodada 7. Cada função muda o cômodo parado (`comodo_banheiro.monta`) e desfaz sozinha no fim.
q de 0 a 1 nas que acontecem uma vez; número do quadro nas que se repetem."""
from comodo_banheiro import *
from roupas import largada
from gente5b import estampa
from mathutils import Matrix

suave = lambda t: (lambda k: k * k * (3 - 2 * k))(max(0.0, min(1.0, t)))
trecho = lambda q, a, b: suave((q - a) / (b - a))                                      # quanto já andou o que acontece entre a e b


# ── água ────────────────────────────────────────────────────────────
def agua_turva(): return liso("ban_agua", (0.012, 0.013, 0.013), 0.045, brilho=1.0)
def agua_fio(): return liso("ban_fio", (0.46, 0.48, 0.49), 0.07, brilho=1.0)
def agua_escorre(): return liso("ban_escorre", (0.055, 0.058, 0.058), 0.05, brilho=1.0)


def _recuo(z): return float(np.interp(z, (0.180, 0.186, 0.212, 0.262, 0.34, 0.43, 0.51, 0.560, 0.578), (0.34, 0.25, 0.175, 0.122, 0.086, 0.066, 0.056, 0.046, 0.034)))      # a parede de dentro da banheira, em cada altura


def agua_banheira(z=0.47, onda=0.003, fase=0.0, centro=(0.0, 0.0), mat=None, func=None):
    """A superfície do que enche a banheira até a altura z. onda = altura das marolas, que saem de centro; func(x, y) = relevo por cima (sal, terra…)."""
    d = _recuo(z) + 0.0008; b = oval(0.745 - d, 0.365 - d, 0, 0.085 * max(0.0, (0.55 - z) / 0.42), 0, lambda c, s: 3.3 if c > 0 else 2.2, 72)

    def f(u, v):
        k = u * 72; i = int(k) % 72; t = k - int(k); p, q = b[i], b[(i + 1) % 72]; x, y = (p[0] * (1 - t) + q[0] * t) * v, (p[1] * (1 - t) + q[1] * t) * v
        if func: return (x, y, z + func(x, y) * (1 - v ** 10))
        r = math.hypot(x - centro[0], y - centro[1]); return (x, y, z + onda * (math.sin(r * 40 - fase) * math.exp(-1.7 * r) + 0.45 * math.sin(11 * x + 5 * y + fase) + 0.25 * math.sin(17 * y - 6 * x)) * (1 - v ** 8))
    o = grade("agua_b", 72, 34, f, mat or agua_turva()); o.location = (BAN[0], BAN[1], 0); return o


def fita_cai(pontos_, largs, mat, lado, pai=None, nome="escorre", gordo=0.004, n=26):
    """Fio largo de água: pontos por onde passa, a largura em cada um, lado = a direção em que ele é largo."""
    P_ = np.array(pontos_, float); s = np.linspace(0, 1, len(P_)); W = np.array(largs, float); la = Vector(lado).normalized(); frente = la.cross(Vector((0, 0, 1)))

    def f(u, v): p = Vector([float(np.interp(v, s, P_[:, k])) for k in range(3)]); w = float(np.interp(v, s, W)); a = 2 * u - 1; p += la * (a * w / 2 + 0.10 * w * math.sin(9 * v + 5 * p.z)) + frente * gordo * (1 - a * a); return tuple(p)
    return grade(nome, 6, n, f, mat, pai)


def gotas(m, centro, n, raio, sobe, tam=(0.004, 0.010), semente=1, mat=None):
    """Pingos no ar em volta de centro."""
    rnd = random.Random(semente); g = vazio(nome="gotas"); m.novo(g); mt = mat or agua_fio()
    for _ in range(n): a, r = rnd.uniform(0, 6.283), raio * rnd.random() ** 0.6; bola(rnd.uniform(*tam), centro[0] + r * math.cos(a), centro[1] + r * 0.6 * math.sin(a), centro[2] + sobe * rnd.random() ** 1.6 * (1.15 - r / raio), mt, sz=rnd.uniform(1.0, 2.2), pai=g, seg=8)
    return g


# ── pia ─────────────────────────────────────────────────────────────
CUBA = ((0.699, 0.030, 0.030, 0.012), (0.702, 0.085, 0.055, 0.002), (0.718, 0.145, 0.088, -0.018), (0.755, 0.186, 0.114, -0.034), (0.80, 0.206, 0.128, -0.042), (0.825, 0.214, 0.135, -0.045), (0.833, 0.222, 0.143, -0.045))      # z, meia-largura, meio-fundo, centro


def agua_pia(e, z, mat=None):
    a, b, cy = (float(np.interp(z, [c[0] for c in CUBA], [c[k] for c in CUBA])) for k in (1, 2, 3)); return aneis([oval(a * k, b * k, z + h, 0, cy, 2.2) for k, h in ((0.02, 0.0012), (0.35, 0), (0.62, 0.0012), (0.85, 0), (1.0, 0.0005))], mat or agua_turva(), e, "agua_p", (True, False))


def _torneira(N, m, q=0):
    """As duas torneiras da pia estão abertas: a cuba enche até a boca, passa da borda e a água corre pelo chão."""
    g = N["pia"]["g"]; e = vazio(nome="agua_pia", pai=g); m.novo(e); z = 0.7005 + 0.1325 * min(1.0, q / 0.45) ** 0.8; agua_pia(e, z)
    for t, s in zip(N["pia"]["torneiras"], (-1, 1)): m.mover(t["volante"], giro=(0, 0, 130)); cil(0.0085, 0.848 - z, s * 0.092, 0.052, (0.848 + z) / 2, agua_fio(), pai=e, lados=10)
    if q <= 0.45: return
    k = (q - 0.45) / 0.55; ag = agua_escorre(); rnd = random.Random(4)
    for a, w in ((207, 0.030), (226, 0.050), (243, 0.026), (259, 0.060), (276, 0.034), (293, 0.052), (311, 0.026), (332, 0.044)):
        c, s = math.cos(rad(a)), math.sin(rad(a)); po = lambda A, B, cy, n: (math.copysign(abs(c) ** (2 / n), c) * A, cy + math.copysign(abs(s) ** (2 / n), s) * B); i, o = po(0.216, 0.138, -0.045, 2.2), po(0.299, 0.234, 0, 2.7); w = w * (0.45 + 0.55 * min(1, k * 1.6)); d = Vector((c, s, 0)); fim = 0.004 if k > 0.12 else 0.36
        fita_cai([(*i, 0.8335), (*o, 0.8325), (o[0] + d.x * 0.007, o[1] + d.y * 0.007, 0.80), (o[0] + d.x * 0.012, o[1] + d.y * 0.012, 0.55), (o[0] + d.x * 0.014 + rnd.uniform(-1, 1) * 0.012, o[1] + d.y * 0.014, fim)], (w * 1.3, w, w * 0.9, w * 0.62, w * 0.5), ag, (-s, c, 0), e)
    m.novo(poca(0.70, 0.74, 0.17 + 0.45 * k, 0.14 + 0.40 * k, 0.0045, 9, 0, agua_turva()))
    if k > 0.55: m.novo(poca(1.12, 1.00, 0.42 * k, 0.20 * k, 0.0042, 5, 28, agua_turva()))


# ── janela, porta, parede do fundo ──────────────────────────────────
def _janela(N, m, q=1):
    """As duas folhas da janela se abrem para dentro, devagar, uma depois da outra."""
    a, b = N["janela"]["folhas"]; m.mover(a, giro=(0, 0, -78 * trecho(q, 0, 0.78))); m.mover(b, giro=(0, 0, 80 * trecho(q, 0.20, 1.0)))


def corredor_fundo(N, m, energia=30):
    """O Corredor visto pela porta aberta, no comprido: assoalho, passadeira, papel de parede e as portas dos quartos dos dois lados."""
    m.esconder(*N["porta"]["fundo"]); cx = PORTA[0]; y0 = P + 0.12; g = vazio(nome="corredor_atras"); m.novo(g); pi = textura("piso_cor", "old_wooden_floor_02", 2.0, (0.78, 0.62, 0.48), giro=90, rel=1.2, sujeira=0.45); pa = textura("papel_cor", "decrepit_wallpaper", 2.3, (0.98, 0.93, 0.83), rel=0.6, sujeira=0.4); br = M("breu")
    caixa(1.5, 7.0, 0.02, cx, y0 + 3.5, -0.0205, pi, 0, pai=g); [caixa(0.02, 7.0, 3.1, cx + s * 0.76, y0 + 3.5, 0, pa, 0, pai=g) for s in (-1, 1)]; caixa(1.5, 0.02, 3.1, cx, y0 + 7.0, 0, br, 0, pai=g); caixa(1.7, 7.0, 0.02, cx, y0 + 3.5, 3.1, br, 0, pai=g); [caixa(0.02, 7.0, 0.17, cx + s * 0.74, y0 + 3.5, 0, M("escura_y"), 0.004, pai=g) for s in (-1, 1)]
    caixa(0.70, 6.2, 0.008, cx, y0 + 3.6, 0.0, pano("passadeira_ban", (0.085, 0.030, 0.026), 0.4, 60, 0.3), 0, pai=g); [caixa(0.035, 6.2, 0.0085, cx + s * 0.30, y0 + 3.6, 0.0003, pano("passadeira_banb", (0.42, 0.36, 0.26), 0.4, 60, 0.3), 0, pai=g) for s in (-1, 1)]; md = madeira("porta", (0.13, 0.075, 0.042), (0.065, 0.036, 0.02), rugos=0.5)
    for s, yy in ((1, 2.0), (1, 5.0), (-1, 3.6)): caixa(0.05, 0.98, 2.30, cx + s * 0.735, y0 + yy, 0, md, 0.006, pai=g); caixa(0.02, 0.80, 2.16, cx + s * 0.705, y0 + yy, 0.02, M("escura_y"), 0.004, pai=g)
    l = ponto(cx, y0 + 3.25, 2.5, energia, "out", 0.06, (1.0, 0.82, 0.6)); l.parent = g; return g


def _porta(N, m, q=1):
    """A porta se abre sozinha, devagar. No Corredor, contra a luz, alguém espera de pé."""
    corredor_fundo(N, m, 105); m.mover(N["porta"]["folha"], giro=(0, 0, -74 * trecho(q, -0.12, 1.0))); f = figura("vulto", PORTA[0] + 0.05, P + 1.22, 0, 5); f.scale = (0.90,) * 3; m.novo(f)


def _porta_some(N, m, q=0):
    """Não há mais porta: a parede do fundo é inteira, azulejada até o canto."""
    m.esconder(N["porta"]["g"]); g = vazio(nome="parede_nova"); m.novo(g); px, pl = PORTA; pa = N["casca"]["N"].children[0].data.materials[0]; caixa(pl, 0.12, 2.62, px, P + 0.06, 0, pa, 0, pai=g); a, b = px - pl / 2 - 0.09, px + pl / 2 + 0.09
    for z, h, e, mt in ((0, 0.15, 0.017, base._mats["ban_rodape"]), (0.15, AZ - 0.15, 0.012, base._mats["ban_azulejo"]), (AZ, FX - AZ, 0.013, base._mats["ban_faixa"]), (FX, 0.020, 0.020, base._mats["ban_friso"])): caixa(min(b, L) - a, e, h, (a + min(b, L)) / 2, P - e / 2, z, mt, 0, pai=g)
    if "sal" in N: m.esconder(*N["sal"])


# ── banheira ────────────────────────────────────────────────────────
def _cortina(N, m, q=0):
    """A cortina estava fechada. Corre sozinha até o canto e mostra quem está de pé na banheira; por último, a cabeça se levanta."""
    corre(N["cortina"], 1.0 - (1.0 - ABRE) * trecho(q, 0.06, 0.80), m); x, y = 0.98, 2.98; f = figura("molhada", x, y, 0.186, olha_camera(CAM, x, y) - 6, 1 if q > 0.86 else 0); m.novo(f); clareia(m, f, CAM, 0.16, 1.0, alvo=(x, y, 1.55))


def _corpo(N, m, q=0):
    """A banheira está cheia e alguém boia de olhos fechados. De repente senta, com a boca aberta."""
    s = trecho(q, 0.10, 0.86); ag = 4 * s * (1 - s); m.novo(agua_banheira(0.47, 0.0025 + 0.013 * ag + 0.004 * (q > 0.86), 9 * q, (0.18, 0.0))); f = figura("afogada", 0.985, BAN[1], 0.272, 90, 1 if s > 0.30 else 0); f.rotation_euler[0] = rad(-77 * (1 - s)); m.novo(f); clareia(m, f, CAM, 0.10, 1.0, alvo=(0.95, 3.0, 0.8))
    if 0.05 < s < 0.999: gotas(m, (0.62 + 0.30 * s, 3.0, 0.50), int(30 + 70 * ag), 0.42, 0.20 + 0.50 * ag, semente=int(q * 100))


# ── espelho ─────────────────────────────────────────────────────────
VIDRO = 0.1405                                                                         # x do espelho do armarinho
CAMV = dict(CAM, pos=(2 * VIDRO - CAM["pos"][0], CAM["pos"][1], CAM["pos"][2]))          # a câmera, do lado de dentro do espelho


def so_no_espelho(g):
    """Só o espelho enxerga: no banheiro não há ninguém."""
    for o in filhos(g): o.visible_camera = o.visible_shadow = o.visible_diffuse = o.visible_transmission = False


def luz_espelho(m, f, x, y, z, energia):
    """Luz que só pega em quem só o espelho mostra."""
    l = ponto(x, y, z, energia, "amb", 0.10, (1, 1, 1)); col = bpy.data.collections.new("so_espelho"); [col.objects.link(o) for o in filhos(f) if o.type in CORPO]; l.light_linking.receiver_collection = col; l.visible_glossy = False; m.novo(l)


def _espelho(N, m, q=0):
    """No espelho, uma mulher de boca aberta se aproxima da pia a cada olhada. Na frente da pia não há ninguém."""
    x, y, z, e = ((1.45, 1.02, -0.24, 0.86), (0.98, 0.90, -0.27, 0.95), (0.62, 0.815, -0.25, 1.0))[int(q)]; f = figura("grita", x, y, z, olha_camera(CAMV, x, y)); f.scale = (e,) * 3; so_no_espelho(f); m.novo(f); luz_espelho(m, f, x - 0.42, y - 0.12, 1.75, 3.2)      # um pouco abaixo do chão: o espelho mostra do peito para cima, e o rosto fica no meio dele


# ── ela ─────────────────────────────────────────────────────────────
ELA = [(1.12, 2.36, 0.012), (1.72, 1.34, 0.0)]                                          # de pé no tapete, na beira da banheira; depois no meio do banheiro


def _ela(N, m, q=0): x, y, z = ELA[int(q)]; f = figura("ela_olha", x, y, z, olha_camera(CAM, x, y)); m.novo(f); clareia(m, f, CAM, 0.11, 1.0, alvo=(x, y, 1.45))
def _relance(N, m, q=0): m.novo(figura("ela_pe", 2.42, 2.98, 0, olha_camera(CAM, 2.42, 2.98), 0))


# ── miudezas que saíram do lugar ────────────────────────────────────
def _tampa(N, m, q=1):
    """A tampa do vaso se levanta sozinha, devagar. Dentro dele a água é preta."""
    m.mover(N["vaso"]["tampa"], giro=(-94 * trecho(q, 0, 1), 0, 0)); m.novo(torno([(0.150, 0), (0.001, 0.0004)], 0.425, VASO_Y - 0.005, 0.300, agua_turva(), 32)).scale = (1.15, 0.84, 1); m.mover(N["corrente"], giro=(0, 9 * math.sin(6 * q), 0))


def caminho_de(pontos_, n=200):
    """Curva lisa (Catmull-Rom) pelos pontos → n pontos a passos iguais."""
    P_ = np.array([pontos_[0], *pontos_, pontos_[-1]], float); C_ = []
    for i in range(1, len(P_) - 2):
        for t in np.linspace(0, 1, 24, endpoint=False): a, b, c, d = P_[i - 1:i + 3]; C_.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    C_ = np.array(C_ + [P_[-1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C_, axis=0), axis=1))]); return np.stack([np.interp(np.linspace(0, s[-1], n), s, C_[:, k]) for k in range(C_.shape[1])], 1), float(s[-1])


def _papel(N, m, q=0):
    """O rolo de papel desceu inteiro da parede, atravessou o banheiro e saiu por baixo da porta."""
    C_, comp = caminho_de([(0.112, 1.91, 0.70), (0.118, 1.90, 0.42), (0.125, 1.89, 0.14), (0.165, 1.875, 0.030), (0.34, 1.84, 0.012), (0.72, 1.74, 0.010), (1.18, 1.80, 0.010), (1.52, 1.56, 0.010), (1.98, 1.42, 0.010), (2.26, 1.76, 0.010), (2.16, 2.30, 0.010), (2.36, 2.80, 0.010), (2.44, 3.20, 0.008), (2.45, 3.50, 0.006)], 420); n = len(C_); T = np.gradient(C_, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); rnd = random.Random(3); fa = [rnd.uniform(0, 6) for _ in range(6)]

    def f(u, v):
        i = min(n - 1, int(v * (n - 1))); p, t = C_[i], T[i]; s = v * comp; la = np.array([-t[1], t[0], 0.0]); k = np.linalg.norm(la); parede = max(0.0, min(1.0, (p[2] - 0.03) / 0.10)); la = (la / k if k > 1e-3 else np.array([0, 1.0, 0])) * (1 - parede) + np.array([0, 1.0, 0]) * parede; la /= np.linalg.norm(la); a = (u - 0.5) * 0.104
        h = (1 - parede) * max(0.0, 0.011 * math.sin(7.3 * s + fa[0]) + 0.009 * math.sin(12.1 * s + fa[1]) + 0.010 * math.sin(3.1 * s + fa[2]) * (2 * u - 1) + 0.006 * math.sin(19 * s + 5 * u + fa[3])); return (p[0] + la[0] * a, p[1] + la[1] * a, p[2] + la[2] * a + h * (1 if p[1] < 3.25 else 0.2))
    o = grade("papel_rolo", 4, n - 1, f, liso("ban_papel", (0.72, 0.71, 0.68), 0.95, brilho=0.05)); m.novo(o)


def _cesto(N, m, q=0):
    """O cesto virou e a roupa suja se espalhou pelo chão."""
    m.mover(N["cesto"], (1.97, 3.02, 0.152), (86.2, 0, 22), abs_=True); m.mover(N["tampa_cesto"], (0, 0, 0)); t = N["tampa_cesto"]; m.esconder(t); g = vazio(1.52, 1.62, 0.0, 30, "tampa_solta"); m.novo(g)
    for o in t.children: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.hide_render = False; c.parent = g; c.matrix_parent_inverse.identity(); c.location = (0, 0.175, 0.010)
    m.esconder(*N["chinelos"]); al = pano("ban_algodao", (0.60, 0.575, 0.52), 0.5, 90, 0.3); es = pano("ban_escura", (0.050, 0.046, 0.055), 0.5, 70, 0.2); ci = pano("ban_listra", (0.24, 0.225, 0.21), 0.5, 80, 0.2)
    a = largada(m, "camisola", 2.18, 2.10, 152, al, (), 0.005); b = largada(m, "blusa", 1.93, 1.62, 60, es, (a,), 0.005); largada(m, "saia", 2.40, 1.52, -35, ci, (a, b), 0.005)


def _toalha(N, m, q=0): m.esconder(N["toalhas"][1])                                       # eram três: a escura do meio sumiu


def caco(x, y, z, r, mat, pai, rnd):
    n = rnd.choice((3, 4, 4, 5)); a0 = rnd.uniform(0, 6.283); v = [(r * rnd.uniform(0.55, 1.0) * math.cos(a0 + 2 * math.pi * k / n), r * rnd.uniform(0.55, 1.0) * math.sin(a0 + 2 * math.pi * k / n), 0) for k in range(n)]; e = 0.0026; o = malha("caco", [*v, *[(a, b, e) for a, b, _ in v]], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], mat, False, pai); o.location = (x, y, z + 0.004); o.rotation_euler = (rad(rnd.uniform(-22, 22)), rad(rnd.uniform(-22, 22)), 0)


def _vidros(N, m, q=0):
    """Os cinco vidros caíram da prateleira e quebraram no chão."""
    m.esconder(*N["vidros"]); g = vazio(nome="cacos"); m.novo(g); rnd = random.Random(12); cl = liso("caco_claro", (0.66, 0.68, 0.68), 0.06, brilho=1.0); br = lambda n, c: liso("frasco_" + n, c, 0.10, brilho=0.8)
    for x, y, rx, ry, rz, mt in ((0.66, 1.62, 0.30, 0.17, 20, agua_turva()), (0.98, 1.72, 0.15, 0.09, -30, agua_turva()), (0.80, 1.05, 0.13, 0.10, 15, liso("leite_mag", (0.70, 0.70, 0.69), 0.35, brilho=0.5))): m.novo(poca(x, y, rx, ry, 0.0045, int(x * 50), rz, mt))
    for cx, cy, n, mt in ((0.66, 1.62, 16, cl), (0.98, 1.72, 10, br("mel", (0.30, 0.24, 0.13))), (0.80, 1.05, 9, liso("magnesia", (0.74, 0.74, 0.73), 0.3, brilho=0.5)), (0.60, 1.80, 9, br("ambar", (0.050, 0.026, 0.012))), (1.10, 1.55, 8, cl), (0.55, 1.22, 7, br("claro", (0.52, 0.53, 0.52)))):
        for _ in range(n): a, r = rnd.uniform(0, 6.283), 0.20 * rnd.random() ** 0.6; caco(cx + r * math.cos(a), cy + r * math.sin(a), 0.002, rnd.uniform(0.012, 0.038), mt, g, rnd)
    for k, (x, y, rz) in ((0, (0.62, 1.68, 70)), (2, (1.02, 1.64, -40))):                # o fundo e o gargalo que ficaram inteiros
        f = vidro_frasco(k, 0, 0, 0, g); f.location = (x, y, 0.036); f.rotation_euler = (rad(90), 0, rad(rz))


# ── bicho ───────────────────────────────────────────────────────────
def cobra(m, pontos_, r=0.036, n=260):
    """Cobra grossa, de malhas escuras: o corpo segue os pontos e acaba na cabeça."""
    C_, comp = caminho_de(pontos_, n); T = np.gradient(C_, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N_ = 18; V, F, UV = [], [], []; up = np.array([0, 0, 1.0])
    for i in range(n):
        s = comp * (1 - i / (n - 1)); k = r * min(1.0, 0.50 + 0.5 * min(1.0, i / 40)) * (1.0 if s > 0.34 else 0.60 + 0.40 * ((s / 0.34) ** 0.8)); chato = 0.84
        if s < 0.115: t = s / 0.115; k = r * (0.62 + 0.52 * math.sin(math.pi * min(1, t * 1.02)) ** 0.9) * (1 if t > 0.12 else 0.45 + 4.6 * t); chato = 0.62                      # a cabeça: larga atrás, curta e chata
        la = np.cross(up, T[i]); la = la / (np.linalg.norm(la) + 1e-9); ci = np.cross(T[i], la)
        for j in range(N_ + 1): a = 2 * math.pi * j / N_ - math.pi / 2; V.append(tuple(C_[i] + la * math.cos(a) * k + ci * math.sin(a) * k * chato)); UV.append((i / (n - 1) * comp / 0.52, j / N_))
    w = N_ + 1; F = [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(n - 1) for j in range(N_)]; mt = foto_mat("ban_cobra", tx("cobra"), None, "UV", "FLAT", 1.0, 0.34); g = vazio(nome="cobra"); malha("corpo_cobra", V, F, mt, True, g, UV); ol = liso("olho_cobra", (0.70, 0.68, 0.55), 0.08, brilho=1.0); h = int(n - 1 - 0.052 / comp * n); la = np.cross(up, T[h]); la /= np.linalg.norm(la); ci = np.cross(T[h], la)
    for s in (-1, 1): p = C_[h] + la * s * r * 0.74 + ci * r * 0.42; bola(0.0095, *p, ol, pai=g, seg=12); q = p + la * s * 0.0055 + T[h] * 0.004 + ci * 0.003; bola(0.0050, *q, M("breu"), pai=g, seg=8, sz=1.5)
    b = C_[-1]; tubo([tuple(b), tuple(b + T[-1] * 0.035), tuple(b + T[-1] * 0.055 + ci * 0.004)], 0.0022, liso("lingua", (0.015, 0.008, 0.008), 0.4), g, res=2); m.novo(g); return g


def _cobra(N, m, q=0):
    """Uma cobra grossa sai do vaso, desce pelo lado e levanta a cabeça no meio do banheiro."""
    m.mover(N["vaso"]["tampa"], giro=(-94, 0, 0)); a = 16 * math.sin(q * math.pi / 2); s, c = math.sin(rad(a)), math.cos(rad(a)); bx, by = 1.50, 1.20; d = lambda f, l, z: (bx + f * 0.62 + l * (0.78), by - f * 0.78 + l * 0.62, z)
    cobra(m, [(0.36, 2.24, 0.262), (0.44, 2.21, 0.33), (0.545, 2.165, 0.415), (0.640, 2.120, 0.452), (0.715, 2.085, 0.36), (0.750, 2.050, 0.16), (0.800, 1.985, 0.045), (0.905, 1.860, 0.032), (1.16, 1.73, 0.031), (1.45, 1.80, 0.031), (1.60, 1.60, 0.031), (1.44, 1.38, 0.031), (1.18, 1.32, 0.031), (1.17, 1.12, 0.032), (1.36, 1.05, 0.060), d(-0.02, 0.01 + 0.06 * s, 0.17), d(0.0, 0.03 + 0.13 * s, 0.275), d(0.07, 0.03 + 0.19 * s, 0.335), d(0.155, 0.03 + 0.25 * s, 0.335)])


# ── água, bicho, coisa que cresce ───────────────────────────────────
def _chuveiro(N, m, q=0):
    """O chuveiro abriu sozinho e a água sai preta, de ferrugem: risca o azulejo e se junta no fundo da banheira."""
    for v in N["torn_b"]["volantes"]: m.mover(v, giro=(0, 130, 0))
    rnd = random.Random(7); g = vazio(nome="chuva"); m.novo(g); mt = liso("ban_ferrugem", (0.030, 0.019, 0.013), 0.08, brilho=1.0); cx, cy, z0, z1, passo = 1.38, 3.178, 1.892, 0.262, 0.52
    for _ in range(50):
        a, r, co, f = rnd.uniform(0, 6.283), 0.068 * math.sqrt(rnd.random()), rnd.uniform(0.20, 0.38), rnd.random() * passo; po = lambda z: (cx + r * math.cos(a) * (1 + 1.5 * (z0 - z) / (z0 - z1)), cy + r * math.sin(a) * (1 + 1.0 * (z0 - z) / (z0 - z1)) - 0.035 * (z0 - z), z); z = z0 + passo - f - q / 4 * passo
        while z > z1:
            a_, b_ = min(z, z0), max(z - co, z1)
            if a_ - b_ > 0.01: vara(po(a_), po(b_), 0.0034, mt, g, 5)
            z -= passo
    m.novo(agua_banheira(0.262, 0.006, 1.57 * q, (0.52, 0.12), mt)); gotas(m, (1.34, 3.13, 0.27), 30, 0.20, 0.17, (0.004, 0.008), 20 + int(q), mt)


def assenta(g, p, n, rz=0):
    """Põe g em p com o +Z dele para fora da superfície (n) e gira em volta dela."""
    g.location = p; g.rotation_euler = (Vector(n).to_track_quat("Z", "Y").to_matrix() @ Matrix.Rotation(rad(rz), 3, "Z")).to_euler()


def mariposa(pai, p, n, rz, e, abre, tom):
    """Mariposa de asa aberta; e = meia envergadura. abre = quanto as asas sobem, em graus."""
    g = vazio(0, 0, 0, 0, "mariposa", pai); assenta(g, p, n, rz); mt = liso("mariposa%d" % tom, ((0.022, 0.018, 0.014), (0.085, 0.062, 0.042), (0.26, 0.20, 0.14))[tom], 0.95, brilho=0.05); cl = liso("mariposa_c", (0.46, 0.38, 0.28), 0.95, brilho=0.05); c, s = math.cos(rad(abre)), math.sin(rad(abre))
    for l in (-1, 1):
        for w, h in (([(0.06, 0.30), (0.55, 0.66), (0.98, 0.72), (1.0, 0.50), (0.72, 0.10), (0.06, -0.06)], 0.0), ([(0.06, 0.02), (0.62, 0.06), (0.74, -0.24), (0.50, -0.62), (0.22, -0.60), (0.06, -0.28)], -0.02)): malha("asa", [(l * a * e * c, b * e, a * e * s + (0.05 + h) * e) for a, b in w], [tuple(range(len(w)))], mt, False, g)
        malha("pinta", [(l * a * e * c, b * e, a * e * s + 0.056 * e) for a, b in ((0.52, 0.50), (0.68, 0.52), (0.66, 0.34), (0.50, 0.32))], [(0, 1, 2, 3)], cl, False, g)
    bola(0.10 * e, 0, 0.02 * e, 0.07 * e, mt, sy=4.2, sz=0.9, pai=g, seg=10); [vara((l * 0.03 * e, 0.38 * e, 0.09 * e), (l * 0.24 * e, 0.74 * e, 0.14 * e), 0.0010, mt, g, 4) for l in (-1, 1)]
    for o in g.children: o.visible_shadow = False
    return g


GLOBO = (1.25, 1.85, H - 0.50 - 0.022 - 0.112 * 0.86)                                    # o meio do globo da lâmpada


def _mariposas(N, m, q=0):
    """Dezenas de mariposas cobrem o globo da lâmpada e voam em volta."""
    c = Vector(GLOBO); g = vazio(nome="mariposas"); m.novo(g); rnd = random.Random(21); v = (Vector(CAM["pos"]) - c).normalized(); la = v.cross(Vector((0, 0, 1))).normalized(); ci = la.cross(v)
    for k in range(17): a, r = 2.4 * k, 1.42 * math.sqrt((k + 0.5) / 17); d = (v * math.cos(r) + (la * math.cos(a) + ci * math.sin(a)) * math.sin(r)).normalized(); mariposa(g, c + d * 0.1135, d, rnd.uniform(0, 360), rnd.uniform(0.028, 0.044), (4, 26, 10, 40)[(k + int(q)) % 4], rnd.choice((0, 0, 1, 1, 2)))
    for k in range(13): a = 2 * math.pi * k / 13 + 0.5 * math.sin(k * 7); r = 0.19 + 0.20 * rnd.random(); h = rnd.uniform(-0.24, 0.20); f = 2 * math.pi * (q / 4 + rnd.random()); d = la * math.cos(a) + v * math.sin(a); p = c + d * r + Vector((0, 0, h)) + la * 0.035 * math.cos(f) + ci * 0.030 * math.sin(f); mariposa(g, p, (rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.8), math.degrees(f), rnd.uniform(0.030, 0.046), (52, -10, -38, 18)[(k + int(q)) % 4], rnd.choice((0, 1, 1, 2)))


def molde_barata():
    """Uma barata numa malha só (5 cm), de cabeça para +Y."""
    V, F = [], []

    def elip(cx, cy, cz, a, b, c, n=10, k=6):
        o = len(V); [V.append((cx + a * math.sin(math.pi * j / k) * math.cos(2 * math.pi * i / n), cy + b * math.sin(math.pi * j / k) * math.sin(2 * math.pi * i / n), cz + c * math.cos(math.pi * j / k))) for j in range(k + 1) for i in range(n)]; F.extend((o + j * n + i, o + j * n + (i + 1) % n, o + (j + 1) * n + (i + 1) % n, o + (j + 1) * n + i) for j in range(k) for i in range(n))

    def perna(a, b, w=0.0009):
        o = len(V); a, b = Vector(a), Vector(b); s = (b - a).cross(Vector((0, 0, 1))).normalized() * w; u = Vector((0, 0, w)); V.extend(tuple(p) for p in (a + s, a + u, a - s, b + s, b + u, b - s)); F.extend((o + i, o + (i + 1) % 3, o + 3 + (i + 1) % 3, o + 3 + i) for i in range(3))
    elip(0, -0.004, 0.0052, 0.0098, 0.0235, 0.0050); elip(0, 0.0175, 0.0058, 0.0082, 0.0075, 0.0046); elip(0, 0.0245, 0.0046, 0.0042, 0.0040, 0.0034)
    for s in (-1, 1):
        for y0, y1 in ((0.012, 0.024), (0.002, -0.002), (-0.006, -0.028)): perna((s * 0.007, y0, 0.004), (s * 0.018, (y0 + y1) / 2 + 0.002, 0.007)); perna((s * 0.018, (y0 + y1) / 2 + 0.002, 0.007), (s * 0.023, y1, 0.0006), 0.0007)
        perna((s * 0.002, 0.027, 0.005), (s * 0.012, 0.046, 0.010), 0.0006); perna((s * 0.012, 0.046, 0.010), (s * 0.017, 0.066, 0.005), 0.0005)
    o = malha("barata", V, F, liso("ban_barata", (0.034, 0.016, 0.009), 0.18, brilho=1.0)); me = o.data; bpy.data.objects.remove(o); return me


def _baratas(N, m, q=0):
    """Baratas saem do ralo da banheira, cobrem a louça e sobem pelo azulejo."""
    rnd = random.Random(33); me = molde_barata(); g = vazio(nome="baratas"); m.novo(g); L_ = []; X, Y = BAN
    for _ in range(34): L_.append(((rnd.uniform(0.10, 1.58), P - 0.0125, 0.62 + 0.76 * rnd.random() ** 1.4), (0, -1, 0)))
    for _ in range(12): L_.append(((0.0125, rnd.uniform(1.70, 2.52), rnd.uniform(0.45, 1.33)), (1, 0, 0)))
    n = lambda c, s: 3.3 if c > 0 else 2.2
    for _ in range(40):
        z = rnd.uniform(0.215, 0.545); d = _recuo(z); a = oval(0.745 - d, 0.365 - d, z, 0.085 * max(0.0, (0.55 - z) / 0.42), 0, n, 72); d2 = _recuo(z + 0.02); b = oval(0.745 - d2, 0.365 - d2, z + 0.02, 0.085 * max(0.0, (0.53 - z) / 0.42), 0, n, 72); i = rnd.randrange(2, 38) if rnd.random() < 0.75 else rnd.randrange(72); p, t, u = Vector(a[i]), Vector(a[(i + 1) % 72]) - Vector(a[i]), Vector(b[i]) - Vector(a[i]); nn = t.cross(u).normalized(); nn = nn if nn.dot(Vector((-p.x, -p.y, 0.3))) > 0 else -nn; L_.append(((X + p.x, Y + p.y, p.z), tuple(nn)))
    bo = oval(0.725, 0.345, 0.5862, 0, 0, n, 72)
    for _ in range(18): p = bo[rnd.randrange(72)]; L_.append(((X + p[0], Y + p[1], p[2]), (0, 0, 1)))
    for k, (p, nn) in enumerate(L_): o = bpy.data.objects.new("barata", me); bpy.context.scene.collection.objects.link(o); o.parent = g; rz = rnd.uniform(0, 360); assenta(o, p, nn, rz + 9 * math.sin(k + q * 1.6)); e = rnd.uniform(1.0, 1.55); o.scale = (e,) * 3; f = o.rotation_euler.to_matrix() @ Vector((0, 1, 0)); o.location = o.location + f * 0.020 * (0, 1, 2, 1)[(int(q) + k) % 4]


def _tapete(N, m, q=0):
    """Alguma coisa do tamanho de um gato anda de um lado para o outro embaixo do tapete."""
    t = N["tapete"]; o = [c for c in t.children if c.name.startswith("pano_tapete")][0]; m.esconder(o); w, d = 0.74, 0.46; cx, cy = 0.17 * q, 0.060 * math.sin(2.4 * q)

    def f(u, v):
        x, y = (u - 0.5) * w, (v - 0.5) * d; a, b = x - cx, y - cy; h = 0.185 * math.exp(-((a / 0.145) ** 2 + (b / 0.105) ** 2) ** 1.6) + 0.085 * math.exp(-(((a - 0.165) / 0.060) ** 2 + (b / 0.055) ** 2) ** 1.3); ru = 0.016 * math.sin(26 * math.hypot(a, b * 1.3)) * math.exp(-((math.hypot(a, b) - 0.17) / 0.07) ** 2); return (x, y, 0.004 + h + max(0.0, ru))
    m.novo(grade("pano_tapete_v", 110, 80, f, o.data.materials[0], t, 0.012))


def _pilha(N, m, q=1):
    """As três toalhas do banquinho vão virando quarenta e sete: a pilha cresce sozinha, torta, até o teto."""
    g = vazio(nome="pilha"); m.novo(g); rnd = random.Random(5); co = (((0.62, 0.60, 0.55), (0.10, 0.09, 0.10)), ((0.13, 0.12, 0.135), (0.60, 0.58, 0.53)), ((0.72, 0.70, 0.66), (0.10, 0.09, 0.10)), ((0.30, 0.29, 0.28), (0.68, 0.66, 0.61)))
    for k in range(3, 3 + round(44 * q)):
        i = rnd.choice((0, 1, 2, 2, 3)); c, b = co[i]; dobrada(2.69 + 0.050 * math.sin(k * 0.21) + rnd.uniform(-1, 1) * 0.008, 2.09 + 0.055 * math.sin(k * 0.16 + 2.0) + rnd.uniform(-1, 1) * 0.008, 0.602 + 0.0555 * (k - 3), 18 + 16 * math.sin(k * 0.37) + rnd.uniform(-5, 5), pano("ban_pil%d" % i, c, 0.5, 90, 0.2), pai=g, barra=pano("ban_pilb%d" % i, b, 0.5, 90, 0.2))


def _jarro(N, m, q=0):
    """O jarro saiu da bacia, está no ar e despeja água sozinho."""
    a = 2 * math.pi * q / 3; j = N["jarro"]; m.mover(j, (0.12 + 0.012 * math.cos(a), 0.215, 0.98 + 0.030 * math.sin(a)), (3 * math.sin(a + 1), 66 + 4 * math.cos(a), 4 * math.sin(a + 2))); bpy.context.view_layer.update(); b = j.matrix_world @ Vector((0.098, 0, 0.300)); g = vazio(nome="agua_jarro"); m.novo(g); mt = agua_escorre(); x, y = N["bacia"].location.x, N["bacia"].location.y
    fita_cai([(b.x + 0.004, b.y + 0.010, b.z + 0.012), tuple(b), ((b.x + 2 * x) / 3, (b.y + 2 * y) / 3 - 0.01, b.z - 0.30), (x, y, 0.080)], (0.046, 0.050, 0.036, 0.026), mt, (0.94, -0.34, 0), g, gordo=0.010); torno([(0.166, 0.0), (0.10, 0.0012), (0.05, -0.001), (0.022, 0.004), (0.001, 0.006)], x, y, 0.082, agua_turva(), 40, g); gotas(m, (x, y, 0.09), 14, 0.09, 0.09, (0.003, 0.006), 50 + int(q), mt)


def fios(curvas, mat, nome="fios", lados=4):
    """Muitos fios numa malha só. curvas = [(pontos (n × 3), raio na raiz, raio na ponta)]."""
    V, F = [], []
    for P_, r0, r1 in curvas:
        P_ = np.asarray(P_, float); n = len(P_)
        if n < 2: continue
        T = np.gradient(P_, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12; ref = np.array([0.0, 0, 1.0]) if abs(T[:, 2]).mean() < 0.85 else np.array([1.0, 0, 0]); la = np.cross(T, ref); la /= np.linalg.norm(la, axis=1, keepdims=True) + 1e-12; ci = np.cross(la, T); r = np.linspace(r0, r1, n)[:, None]; o = len(V)
        for j in range(lados): a = 2 * math.pi * j / lados; V.extend(map(tuple, P_ + (la * math.cos(a) + ci * math.sin(a)) * r))
        F.extend((o + j * n + i, o + ((j + 1) % lados) * n + i, o + ((j + 1) % lados) * n + i + 1, o + j * n + i + 1) for j in range(lados) for i in range(n - 1))
    return malha(nome, V, F, mat)


def cabelo_solto(): return liso("ban_cabelo", (0.010, 0.0095, 0.009), 0.34, brilho=0.55)


def _ralo(N, m, q=1):
    """Do ralo do chão brota cabelo preto, sem parar, e se espalha pelo ladrilho."""
    X, Y = N["ralo"].location.x, N["ralo"].location.y; rng = np.random.default_rng(6); cv = []
    for c in range(54):
        a0 = 2 * math.pi * c / 54 * 5.0 + rng.normal(0, 0.12); L_ = rng.uniform(0.45, 1.25) * (0.78 if math.sin(a0) > 0.5 else 1.0) * (0.72 if math.cos(a0) > 0.6 else 1.0); k = L_ * trecho(q, 0.10 * rng.random(), 0.80 + 0.20 * rng.random()); fa, f2 = rng.uniform(0, 6.283, 2); am, f = rng.uniform(0.25, 0.75), rng.uniform(4, 9)
        for w in range(9):
            Ls = max(0.03, k * rng.uniform(0.80, 1.0)); n = 44; s = np.linspace(0, Ls, n); an = a0 + am * np.sin(f * s + fa) + 0.35 * np.sin(2.3 * f * s + f2) + rng.normal(0, 0.05); ds = Ls / (n - 1); x = np.cumsum(np.cos(an)) * ds + rng.normal(0, 0.016); y = np.cumsum(np.sin(an)) * ds + rng.normal(0, 0.016); of = 0.010 * (w - 4) / 4 * (0.4 + np.sin(5 * s + w)); x, y = x - np.sin(an) * of, y + np.cos(an) * of
            z = 0.006 + 0.004 * rng.random() + 0.055 * trecho(q, 0, 0.5) * rng.random() * np.exp(-s / 0.10) + 0.012 * np.abs(np.sin(3.1 * s + w)) * np.exp(-s / 0.5); cv.append((np.stack([np.clip(X + x, 0.05, L - 0.02), Y + y, z], 1), 0.0024, 0.0010))
    m.novo(fios(cv, cabelo_solto(), "cabelo_ralo"))


def _galhos(N, m, q=1):
    """Os galhos da árvore empurraram a janela, entraram e crescem pela parede."""
    a, b = N["janela"]["folhas"]; ab = trecho(q, 0, 0.35); m.mover(a, giro=(0, 0, -62 * ab)); m.mover(b, giro=(0, 0, 74 * ab)); rng = np.random.default_rng(14); y = P - 0.030; cv = []; lim = np.array([[0.02, 0.10, 0.02], [L - 0.02, P + 0.9, H - 0.02]])
    ramos = [([(0.95, P + 0.75, 1.55), (0.72, P + 0.10, 1.62), (0.45, y - 0.06, 1.52), (0.20, y - 0.02, 1.62), (0.045, y - 0.12, 1.74), (0.035, 3.00, 1.62), (0.035, 2.68, 1.70), (0.035, 2.44, 1.52)], 0.021, 0.0),
             ([(0.60, P + 0.70, 2.55), (0.66, P + 0.08, 2.30), (0.40, y - 0.10, 2.42), (0.22, y - 0.03, 2.62), (0.10, y - 0.10, 2.86), (0.05, 3.02, 2.98)], 0.017, 0.10),
             ([(1.05, P + 0.75, 1.75), (0.92, P + 0.10, 1.78), (1.16, y - 0.09, 1.62), (1.30, y - 0.02, 1.76), (1.52, y - 0.02, 1.96), (1.70, y - 0.02, 2.20), (1.90, y - 0.02, 2.32)], 0.019, 0.05),
             ([(0.80, P + 0.75, 1.50), (0.78, P + 0.08, 1.56), (0.80, y - 0.14, 1.50), (0.84, y - 0.20, 1.24), (0.76, y - 0.16, 0.98), (0.90, 3.10, 0.72), (0.82, 2.92, 0.50)], 0.020, 0.12),
             ([(0.55, P + 0.75, 1.95), (0.60, P + 0.08, 2.00), (0.74, y - 0.34, 1.98), (0.92, 2.76, 2.12), (1.20, 2.44, 2.02), (1.42, 2.20, 2.16)], 0.016, 0.20)]

    def cresce(C_, r0, r1, t0, t1, niv):
        k = trecho(q, t0, t1); n = max(2, int(len(C_) * k)); semente = rng.integers(1 << 30)
        if k > 0.02: cv.append((C_[:n], r0 * (0.35 + 0.65 * k), r1))
        if niv == 3: return
        rn = np.random.default_rng(semente); T = np.gradient(C_, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; qt = (13, 5, 2)[niv]
        for j in range(qt):
            f = 0.26 + 0.70 * (j + rn.random()) / qt if niv == 0 else 0.25 + 0.65 * rn.random(); i = min(len(C_) - 1, int(f * len(C_))); v = rn.normal(0, 1, 3); v -= T[i] * (v @ T[i]); v /= np.linalg.norm(v); d = T[i] * 0.62 + v * 0.78; Lc = (0.44, 0.22, 0.11)[niv] * rn.uniform(0.55, 1.15); M_ = 16; p = C_[i].copy(); S = [p.copy()]
            for _ in range(M_): d = d + rn.normal(0, 0.17, 3); d /= np.linalg.norm(d); p = np.clip(p + d * Lc / M_, lim[0], lim[1]); p[1] = min(p[1], y) if niv or i > len(C_) * 0.24 else p[1]; S.append(p.copy())
            nasce = t0 + (t1 - t0) * f; cresce(np.array(S), r0 * (0.42 if niv == 0 else 0.55), r1 * 0.45, nasce, min(1.0, nasce + 0.30), niv + 1)
    for pts, r, t0 in ramos: C_, _ = caminho_de(pts, 90); C_ = C_ + 0.012 * np.stack([np.sin(np.linspace(0, 19, 90) + r * 900), np.zeros(90), np.cos(np.linspace(0, 23, 90) + r * 700)], 1); cresce(C_, r, 0.0045, t0, 0.90, 0)
    m.novo(fios(cv, liso("ban_galho", (0.026, 0.021, 0.017), 0.9, brilho=0.15), "galhos", 6))


def _olho(N, m, q=1):
    """O globo da lâmpada é um olho: ele gira devagar e para olhando para a câmera."""
    m.esconder(N["globo"]); c = Vector(GLOBO); g = vazio(*GLOBO, 0, "olho_l"); m.novo(g); R = 0.1125; al = (Vector(CAM["pos"]) - c).normalized(); s = trecho(q, 0, 1); d0 = Vector((-0.55, 0.35, 0.62)).normalized(); d = (d0.lerp(al, s) + Vector((0, 0, 0.55)) * math.sin(math.pi * s)).normalized()
    es = luz_mat("ban_esclera", 0.36, (1.0, 0.94, 0.88)); ir = luz_mat("ban_iris", 0.115, (0.9, 0.95, 1.0)); ir2 = luz_mat("ban_iris2", 0.045, (0.9, 0.95, 1.0)); pu = liso("ban_pupila", (0.0015, 0.0015, 0.0015), 0.06, brilho=1.0); ve = luz_mat("ban_veia", 0.10, (1.0, 0.35, 0.28))
    pe = [bola(R, 0, 0, 0, es, pai=g, seg=48), calota(R + 0.0010, d, 0, 33, ir, g), calota(R + 0.0014, d, 28.5, 34, ir2, g), calota(R + 0.0014, d, 13, 18, ir2, g, onda=1.2), calota(R + 0.0018, d, 0, 14, pu, g)]; e = d.cross(Vector((0, 0, 1))).normalized(); f = d.cross(e); rnd = random.Random(8)
    for k in range(20):
        t = 2 * math.pi * k / 20 + rnd.uniform(-0.12, 0.12); a = rnd.uniform(40, 56); pts = []
        while a < 128: q_ = d * math.cos(rad(a)) + (e * math.cos(t) + f * math.sin(t)) * math.sin(rad(a)); pts.append(tuple(q_ * (R + 0.0004))); a += 7; t += rnd.uniform(-0.11, 0.11)
        pe.append(tubo(pts, 0.0011, ve, g, "veia", res=3))
    for o in pe: o.lightgroup = "lamp"; o.visible_shadow = False


def _bruxa(N, m, q=0):
    """Uma mariposa-bruxa de oitenta centímetros pousada na parede, entre a janela e a porta. As asas abrem e fecham bem devagar."""
    g = vazio(1.50, P - 0.006, 2.30, 0, "bruxa"); g.rotation_euler = (0, rad(-7), 0); m.novo(g); U = 0.48; mt = foto_mat("ban_bruxa", tx("bruxa"), None, "UV", "FLAT", 0.62, 0.9, alfa="canal"); pe = liso("ban_bruxa_pelo", (0.050, 0.040, 0.032), 1.0, brilho=0.0); a = rad(9 + 15 * q); x0, x1, z0, z1 = -40 / 860 * U, U, -620 / 860 * U, 560 / 860 * U
    for s in (-1, 1):
        V, F, UV = [], [], []                                                          # a asa se curva um pouco para a parede na ponta
        for i in range(9):
            for j in range(2): x = x0 + (x1 - x0) * i / 8; V.append((s * x * math.cos(a), -0.018 - max(0.0, x) * math.sin(a) + 0.06 * (max(0.0, x) / U) ** 2 * math.sin(a), z0 if j == 0 else z1)); UV.append((i / 8, j))
        F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(8)]; malha("asa_b", V, F, mt, True, g, UV)
    bola(0.030, 0, -0.030, 0.075, pe, sz=1.35, pai=g, seg=16); bola(0.028, 0, -0.026, -0.070, pe, sz=3.4, pai=g, seg=16); bola(0.018, 0, -0.038, 0.128, pe, pai=g, seg=12)
    for s in (-1, 1): bola(0.0075, s * 0.013, -0.050, 0.134, liso("ban_bruxa_olho", (0.30, 0.26, 0.20), 0.08, brilho=1.0), pai=g, seg=10); tubo([(s * 0.008, -0.040, 0.142), (s * 0.055, -0.034, 0.215), (s * 0.120, -0.018, 0.262)], 0.0016, pe, g, "antena", res=3)


def _morcegos(N, m, q=0):
    """Morcegos grandes pendurados de cabeça para baixo no varão da cortina, embrulhados nas asas. Um deles olha para a câmera."""
    g = vazio(nome="morcegos"); m.novo(g); rnd = random.Random(17); pe = liso("ban_morcego", (0.030, 0.024, 0.020), 0.9, brilho=0.1); as_ = liso("ban_morcego_asa", (0.030, 0.025, 0.023), 0.85, brilho=0.12); ol = liso("ban_morcego_olho", (0.55, 0.50, 0.42), 0.06, brilho=1.0)
    for k, x in enumerate((0.46, 0.60, 0.76, 0.89, 1.05, 1.20, 1.34, 1.47)):
        e = rnd.uniform(1.15, 1.45); b = vazio(x, 2.585, VAR[2] - 0.006, rnd.uniform(-28, 28), "morcego", g); b.rotation_euler[0] = rad(5 * math.sin(q * math.pi / 2 + 1.7 * k)); b.scale = (e, e, e); ab = 1.0 if (k == 4 and int(q) in (1, 2)) else 0.0
        for s in (-1, 1): vara((s * 0.010, 0, 0.004), (s * 0.014, 0, -0.045), 0.0028, pe, b, 6)
        bola(0.026, 0, 0, -0.090, pe, sz=2.0, pai=b, seg=16); bola(0.021, 0, -0.008, -0.158, pe, pai=b, seg=14); bola(0.010, 0, -0.026, -0.163, pe, pai=b, seg=10)
        for s in (-1, 1):
            malha("orelha", [(s * 0.006, -0.006, -0.172), (s * 0.022, -0.004, -0.168), (s * 0.020, -0.010, -0.206)], [(0, 1, 2)], pe, False, b); bola(0.0040, s * 0.0085, -0.026, -0.155, ol, pai=b, seg=8)

            def asa(u, v, s=s, ab=ab): t = rad(-96 + 200 * u); r = 0.040 * math.sin(math.pi * min(1.0, 0.16 + 0.80 * v)) ** 0.7 + 0.004 + 0.003 * math.sin(5 * math.pi * u); fx, fy = s * r * math.cos(t) * 1.05, r * math.sin(t); ax, ay = s * (0.015 + 0.20 * u), -0.012 - 0.02 * math.sin(math.pi * u); z = -0.032 - 0.112 * v - 0.012 * abs(math.sin(3 * math.pi * u)) * v; za = -0.030 - (0.125 - 0.050 * u) * v - 0.016 * abs(math.sin(3 * math.pi * u)) * v; return (fx * (1 - ab) + ax * ab, fy * (1 - ab) + ay * ab, z * (1 - ab) + za * ab)
            grade("asa_m", 18, 12, asa, as_, b)
# ── roupa, sal, vapor: o que a casa fez com as coisas dela ──────────
def _chinelos(N, m, q=0):
    """Os dois chinelos andam: a cada olhada, um passo mais perto da câmera."""
    for o, (x, y) in zip(N["chinelos"], (((1.58, 1.97), (1.72, 1.84)), ((1.76, 1.53), (1.93, 1.37)), ((2.05, 1.05), (2.21, 0.88)))[int(q)]): m.mover(o, (x, y, o.location.z), abs_=True); o.rotation_euler[2] = rad(olha_camera(CAM, x, y))


def _balanca(N, m, q=0):
    """Em cima da balança, uma trouxa de pano branco bem amarrada, do tamanho de uma cabeça, com uma mancha escura embaixo. Alguma coisa dentro dela empurra o pano."""
    x, y = 0.92, 1.30; g = vazio(x, y, 0.056, 24, "trouxa"); m.novo(g); c = pano("ban_trouxa", (0.66, 0.64, 0.59), 0.6, 60, 0.35); rnd = random.Random(9); R = 0.150; co = liso("ban_cordao", (0.09, 0.065, 0.040), 0.9)

    def f(u, v):                                                                       # saco redondo, franzido até o nó
        a = 2 * math.pi * u; t = v; r = float(np.interp(t, (0, 0.06, 0.20, 0.42, 0.62, 0.80, 0.92, 1.0), (0.004, 0.080, 0.135, 0.152, 0.140, 0.092, 0.040, 0.024))); z = float(np.interp(t, (0, 0.06, 0.20, 0.42, 0.62, 0.80, 0.92, 1.0), (0.0, 0.002, 0.030, 0.110, 0.185, 0.238, 0.262, 0.285))); k = max(0.0, (t - 0.40) / 0.60); r *= 1 + 0.16 * k * math.sin(11 * a + 1.3) + 0.09 * k * math.sin(17 * a + 4) + 0.035 * math.sin(3 * a + 5 * t); d = (a - rad(306) + math.pi) % (2 * math.pi) - math.pi; r += 0.030 * (q + 1) * math.exp(-(d / 0.50) ** 2 - ((z - 0.125) / 0.065) ** 2); return (r * math.cos(a) * 1.06 + 0.05 * q * z, r * math.sin(a), z * (1 - 0.025 * q))
    grade("saco", 132, 40, f, c, g)
    for k in range(4):                                                                 # as quatro pontas do pano, depois do nó
        a = rad(90 * k + 38); d = Vector((math.cos(a), math.sin(a), 0)); l = Vector((-d.y, d.x, 0)); grade("ponta", 10, 14, lambda u, v, d=d, l=l, k=k: tuple(Vector((0, 0, 0.283)) + d * (0.012 + 0.120 * v) + l * ((u - 0.5) * (0.030 + 0.105 * v * (1 - 0.55 * v))) + Vector((0, 0, 0.060 * math.sin(math.pi * v * 0.86) - 0.052 * v * v + 0.010 * math.cos(9 * u + k)))), c, g, 0.003)
    for k in range(3): torno([(0.030, -0.005), (0.0355, 0), (0.030, 0.005)], 0, 0, 0.268 + 0.008 * k, co, 24, g)
    m.novo(poca(0.90, 1.17, 0.125, 0.075, 0.0040, 4, 15, agua_turva()))


def _embacado(N, m, q=1):
    """O espelho se embaça sozinho, devagar, e um dedo que não se vê desenha uma cara nele."""
    w, h, b = 0.46, 0.60, 0.044; k = max(0, min(7, round(q * 7))); o = plano(w - 2 * b, h - 2 * b, w / 2, -0.0100, h / 2, foto_mat("ban_emb%d" % k, tx("emb_%d" % k), None, "UV", "FLAT", 1.0, 0.75, alfa="canal"), 90, 0, N["armarinho"]["porta"], "embacado"); o.visible_shadow = False; m.novo(o)


def molde_deitado(x, y):
    """Quanto o sal afundou em (x, y), na banheira: a forma de um corpo de costas, a cabeça para −X, os braços abertos um pouco."""
    def cap(ax, ay, bx, by, ra, rb): dx, dy = bx - ax, by - ay; t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy))); return math.hypot(x - ax - dx * t, y - ay - dy * t) - (ra + (rb - ra) * t)
    y = y / 0.92; d = min(math.hypot((x + 0.535) / 1.12, y) - 0.088, cap(-0.44, 0, -0.36, 0, 0.055, 0.075), cap(-0.315, 0, -0.02, 0, 0.140, 0.120), *(v for s in (-1, 1) for v in (cap(-0.335, s * 0.115, -0.335, s * 0.150, 0.060, 0.050), cap(-0.335, s * 0.150, -0.10, s * 0.225, 0.046, 0.038), cap(-0.10, s * 0.225, 0.10, s * 0.215, 0.036, 0.034), cap(0.02, s * 0.062, 0.52, s * 0.085, 0.066, 0.040)))); return d


def _sal(N, m, q=1):
    """A banheira está cheia de sal grosso até a borda. Da cabeça para os pés, a forma de um corpo vai afundando nele, sem ninguém."""
    k_ = lambda x: (lambda t: trecho(q, 0.42 * t, 0.58 + 0.42 * t))(max(0.0, min(1.0, (x + 0.63) / 1.20))); f = lambda x, y: k_(x) * (-0.105 * suave((0.012 - molde_deitado(x, y)) / 0.050) + 0.016 * math.exp(-(molde_deitado(x, y) / 0.030) ** 2)) + 0.0035 * math.sin(23 * x + 7 * y) * math.sin(19 * y - 5 * x) + 0.0018 * math.sin(61 * x) * math.sin(57 * y)
    d = _recuo(0.545) + 0.0008; b = oval(0.745 - d, 0.365 - d, 0, 0, 0, lambda c, s: 3.3 if c > 0 else 2.2, 144)

    def g_(u, v):                                                                      # malha reta (a forma do corpo pede detalhe no meio), recortada na beira da banheira
        x, y = (2 * u - 1) * 0.70, (2 * v - 1) * 0.32; a = math.atan2(y / 0.32, x / 0.70); k = max(abs(2 * u - 1), abs(2 * v - 1)); i = int((a % (2 * math.pi)) / (2 * math.pi) * 144) % 144; p = b[i]; return (p[0] * k, p[1] * k, 0.545 + f(p[0] * k, p[1] * k) * (1 - k ** 14))
    o = grade("sal_b", 190, 96, g_, sal_mat()); o.data.materials.append(liso("ban_sal_molhado", (0.050, 0.046, 0.042), 0.42, brilho=0.6))
    for pl in o.data.polygons: c = pl.center; pl.material_index = int(molde_deitado(c.x, c.y) < -0.006 and k_(c.x) > 0.30)      # onde afundou, o sal está molhado e escuro
    o.location = (BAN[0], BAN[1], 0); m.novo(o); rnd = random.Random(2)
    for x, y, rx, ry in ((1.10, 2.52, 0.10, 0.05), (0.62, 2.50, 0.07, 0.035)): p = poca(x, y, rx, ry, 0.004, int(x * 9), 0, sal_mat()); m.novo(p); [p.data.vertices[k].co.__setitem__(2, 0.022 if k == 0 else 0.0) for k in range(len(p.data.vertices))]
    g = vazio(nome="graos"); m.novo(g); [bola(rnd.uniform(0.003, 0.006), rnd.uniform(0.45, 1.35), 2.50 + rnd.gauss(0, 0.055), 0.003, sal_mat(), pai=g, seg=6) for _ in range(90)]


def capa_no_gancho(x, y, z, pai, semente, comp=0.98):
    """A capa cinza de um Lavador pendurada pelo capuz, com a máscara de boca costurada dentro dele. Pivô no gancho; a frente é −Y."""
    g = vazio(x, y, z, 0, "capa_g", pai); c = pano("ban_capa", (0.105, 0.105, 0.112), 0.5, 70, 0.3); rnd = random.Random(semente); a, b = rnd.uniform(0, 6), rnd.uniform(-0.02, 0.02)

    def f(u, v):                                                                       # capuz, ombro e pano: um tubo só, aberto na frente do capuz
        t = 2 * math.pi * u - math.pi / 2; s = v * comp; k = min(1.0, s / 0.10); w = np.interp(s, (0, 0.05, 0.13, 0.24, 0.31, 0.40, comp), (0.012, 0.062, 0.086, 0.078, 0.112, 0.124, 0.142)); dp = np.interp(s, (0, 0.05, 0.13, 0.24, 0.31, 0.40, comp), (0.010, 0.050, 0.070, 0.058, 0.052, 0.050, 0.060)); pr = 0.013 * math.sin(6 * t + a + 2.2 * s) * min(1.0, max(0.0, (s - 0.24) / 0.25)); ce = -0.080; X, Y_ = (w + pr) * math.cos(t), (dp + pr) * math.sin(t)
        if Y_ < 0 and 0.055 < s < 0.235: fu = math.sin(math.pi * (s - 0.055) / 0.18) ** 0.5; q = max(0.0, 1 - (abs(X) / 0.060) ** 4); Y_ += 0.055 * fu * q                      # a abertura do capuz afunda, e ali aparece a máscara
        return (X + b * s, ce + Y_, -s)
    grade("capa_p", 96, 56, f, c, g, 0.004); ma = pano("ban_mascara", (0.62, 0.60, 0.55), 0.3, 120, 0.25); bola(0.058, 0, -0.082, -0.148, ma, sy=0.74, sz=1.34, pai=g, seg=26, nome="mascara"); br = liso("ban_linha", (0.012, 0.011, 0.011), 0.8); vara((-0.026, -0.1215, -0.180), (0.026, -0.1215, -0.180), 0.0022, br, g, 5); [vara((0.0105 * k - 0.021, -0.1225, -0.171), (0.0105 * k - 0.021 + 0.002, -0.1215, -0.189), 0.0016, br, g, 5) for k in range(5)]
    for s in (-1, 1): bola(0.0135, s * 0.022, -0.120, -0.136, liso("ban_sombra_olho", (0.20, 0.19, 0.175), 0.9, brilho=0.05), sy=0.30, sz=0.72, pai=g, seg=12)
    return g


def _capas(N, m, q=0):
    """No lugar das três toalhas estão penduradas três capas cinza, cada uma com a sua máscara de boca costurada."""
    m.esconder(*N["toalhas"])
    for k, t in enumerate(N["toalhas"]): m.novo(capa_no_gancho(t.location.x, t.location.y, t.location.z + 0.004, N["prateleira"], k + 2, (0.92, 1.02, 0.95)[k]))


def _roupao(N, m, q=1):
    """O roupão pendurado se enche, como se alguém o vestisse: o peito estufa e as mangas se levantam para a frente. Da gola não sai ninguém."""
    k = trecho(q, 0, 1); m.esconder(N["roupao"]); g = vazio(1.785, P, 1.80, 0, "roupao_v"); m.novo(g); c = pano("ban_roupao", (0.150, 0.145, 0.165), 0.5, 60, 0.3); e = pano("ban_gola", (0.60, 0.575, 0.53), 0.5, 60, 0.2); mix = lambda a, b, t=k: a + (b - a) * t; Y0 = mix(-0.112, -0.215)
    larg = lambda v: float(np.interp(v, (0, 0.04, 0.09, 0.22, 0.45, 0.70, 1.0), (0.066, 0.135, 0.198, 0.192, 0.158, 0.196, 0.232))); fundo = lambda v: float(np.interp(v, (0, 0.04, 0.09, 0.22, 0.45, 0.70, 1.0), (0.052, 0.074, 0.098, 0.132, 0.112, 0.146, 0.188)))

    def pele(a, v, fora=0.0):
        o = min(1.0, v / 0.11); w = mix(0.030 + 0.105 * o ** 0.6 - 0.014 * math.sin(math.pi * min(1, v * 1.7)) + 0.035 * v, larg(v)); dp = mix(0.030 + 0.030 * o ** 0.7 + 0.022 * v, fundo(v)); pr = mix(0.011, 0.014) * math.sin(a * 6 + v * 3) * v + fora; return ((w + pr) * math.cos(a), Y0 + (dp + pr) * math.sin(a), -1.06 * v - 0.060 * abs(math.cos(a)) * o), w

    def frente(px, v, fora=0.005): return pele(-math.acos(max(-0.97, min(0.97, px / pele(0, v)[1]))), v, fora)[0]
    grade("roupao_c", 72, 28, lambda u, v: pele(2 * math.pi * (u + 0.25) + math.pi, v)[0], c, g, 0.010); fu = pele(0, 0)[1]; torno([(fu * 0.99, 0), (0.001, -0.004)], 0, Y0, -0.010, M("breu"), 20, g).scale = (1, 0.80, 1)
    for s in (-1, 1):
        A = Vector((s * 0.085, Y0, -0.075)).lerp(Vector((s * 0.120, Y0, -0.105)), k); B = Vector((s * 0.150, Y0 - 0.005, -0.150)).lerp(Vector((s * 0.205, Y0 - 0.030, -0.150)), k); C_ = Vector((s * 0.172, Y0 - 0.015, -0.36)).lerp(Vector((s * 0.262, Y0 - 0.235, -0.235)), k); D = Vector((s * 0.166, Y0 - 0.030, -0.60)).lerp(Vector((s * 0.185, Y0 - 0.485, -0.105)), k); r = mix(0.040, 0.056); tubo([tuple(A), tuple(B), tuple(C_), tuple(D)], r, c, g, "manga"); d = (D - C_).normalized(); tubo([tuple(D - d * 0.030), tuple(D + d * 0.020), tuple(D + d * 0.050)], r + 0.006, e, g, "punho_r"); fi = torno([(r + 0.003, 0), (0.001, 0.0005)], *(D + d * 0.0502), M("breu"), 20, g); fi.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        vm = 0.985 if s > 0 else 0.44; cx = lambda v, s=s: s * (0.010 + mix(0.052, 0.080) * math.sin(math.pi * min(1.0, v / 0.44) ** 0.62) + 0.020 * max(0.0, 1 - v / 0.05))
        grade("gola", 4, 30, lambda u, t, s=s, vm=vm, cx=cx: frente(cx(t * vm) + (u - 0.5) * (0.050 if t * vm < 0.44 else 0.030), t * vm, 0.007 if s > 0 else 0.005), e, g, 0.004); tubo([frente(s * 0.004, 0.47, 0.020), frente(s * 0.020, 0.51, 0.018), frente(s * 0.030, 0.60, 0.012), frente(s * 0.034, 0.72 + 0.03 * s, 0.012)], 0.0095, e, g, "cinto")
    grade("cinto_c", 56, 2, lambda u, t: pele(2 * math.pi * u, 0.455 + 0.034 * t, 0.007)[0], e, g, 0.003); q_ = frente(0, 0.47, 0.014); bola(0.019, *q_, e, sy=0.6, pai=g, seg=12)


# ── a janela e o alto da porta ──────────────────────────────────────
def _maos(N, m, q=1):
    """A noite some atrás da janela, e uma a uma seis mãos se abrem contra o vidro, do lado de fora. As seis são a mesma mão, a esquerda."""
    jx, jw, jz, jh = JAN; m.esconder(N["janela"]["ceu"]); g = vazio(nome="escuro_janela"); m.novo(g); caixa(1.7, 0.02, 1.9, jx, P + 0.62, jz - 0.45, M("breu"), 0, pai=g)
    for dx, z, gi, e in ((0.225, 0.30, 12, 1.20), (-0.175, 0.62, 14, 1.25), (-0.110, 0.31, -8, 1.20), (0.165, 0.63, -13, 1.25), (0.110, 0.10, -7, 1.20), (-0.230, 0.10, 11, 1.20))[:round(6 * q)]: f = figura("mao", jx + dx, P + 0.050, jz + z, 0); f.scale = (e, e, e); f.rotation_euler = (rad(-84), rad(gi), 0); m.novo(f)
    m.novo(foco(jx, P - 0.75, 2.75, 16, (jx, P + 0.05, jz + 0.40), 52, "amb", 0.05))


def _bandeira(N, m, q=1):
    """Por cima da porta, no vidro da bandeira, um rosto sobe devagar e espia o banheiro. O vidro fica a dois metros e meio do chão."""
    p = N["porta"]; v = [c for c in p["g"].children if c.name.startswith("plano")][0]; m.material(v, M("vidro")); m.esconder(*p["fundo"]); g = vazio(nome="fundo_breu"); m.novo(g); caixa(1.3, 0.02, 2.9, PORTA[0], P + 1.1, 0, M("breu"), 0, pai=g); [caixa(0.02, 1.0, 2.9, PORTA[0] + k * 0.46, P + 0.62, 0, M("breu"), 0, pai=g) for k in (-1, 1)]; dz = 0.34 * (1 - trecho(q, 0, 1)); f = figura("espia", PORTA[0] + 0.155, P + 0.205, 2.445 - dz, 4); m.novo(f); clareia(m, f, CAM, 0.20, 1.0, alvo=(PORTA[0] + 0.15, P + 0.12, 2.44 - dz))


def _vaso(N, m, q=1):
    """A tampa do vaso está aberta. Uma cabeça de cabelo molhado sobe devagar de dentro dele, até os olhos passarem da borda, e para."""
    m.mover(N["vaso"]["tampa"], giro=(-94, 0, 0)); s = trecho(q, 0, 1); x, y = 0.425, 2.215; f = figura("cabeca_vaso", x, y, 0.105 + 0.235 * s, olha_camera(CAM, x, y)); m.novo(f); clareia(m, f, CAM, 0.12, 1.0, alvo=(x, y, 0.48)); m.novo(torno([(0.150, 0), (0.001, 0.0004)], x, y, 0.352, agua_turva(), 32)).scale = (1.25, 0.88, 1)


def _velhas(N, m, q=0):
    """Três velhas iguais, de camisola encharcada, sentadas dentro da banheira cheia, lado a lado. As três olham para a câmera."""
    m.novo(agua_banheira(0.47, 0.0025, 1.0))
    for x, y, e in ((0.44, 3.08, 1.0), (0.83, 3.03, 1.0), (1.22, 3.05, 1.0)): f = figura("velha_agua", x, y, 0.30, olha_camera(CAM, x, y)); m.novo(f); clareia(m, f, CAM, 0.08, 1.0, alvo=(x, y, 0.95))


def _penteia(N, m, q=0):
    """Sentada na beira da banheira, de costas, uma mulher penteia o cabelo molhado, que chega ao chão."""
    f = figura("penteia", 0.93, 2.70, 0, 168, int(q)); m.novo(f); clareia(m, f, CAM, 0.08, 1.0, alvo=(0.93, 2.68, 1.0))


def _barba(N, m, q=0):
    """1975: Olavo faz a barba diante do armarinho. O espelho mostra o banheiro vazio."""
    x, y = 0.735, 0.775; f = figura("barba", x, y, 0.022, -90, 0); m.novo(f)
    for o in filhos(f):
        o.visible_glossy = False      # é isto que esvazia o espelho
        if o.name.startswith("fita"): o.hide_render = True      # por trás, o suspensório fura a camisa


def _doze(N, m, q=0):
    """16 de dezembro de 1998: o Vigia 12 sentado no chão, encostado na banheira, os olhos enfaixados com papel, a lanterna acesa ao lado."""
    x, y = 1.02, 2.50; f = figura("doze_faixa", x, y, 0.012, 24); m.novo(f); estampa(m, f, "numero_12.png", 0.25, 0.194, 0.0, -0.02, ganho=1.7); clareia(m, f, CAM, 0.10, 1.0, alvo=(x, y, 0.7)); lanterna(m, 1.62, 2.32, 0.03, -62, (2.3, 2.0, 0.0))


def _lavada(N, m, q=0):
    """11 de novembro de 1998: o corpo da Dona Albertina na tábua em cima da banheira, coberto com um lençol molhado. Os olhos não fecharam."""
    g = vazio(0.815, 2.985, 0.588, -90, "tabua_b"); m.novo(g); caixa(0.46, 1.60, 0.030, 0, -0.02, 0, madeira("ban_tabua", (0.30, 0.20, 0.12), (0.17, 0.11, 0.065), 1, 0.8), 0.004, pai=g); f = figura("lavada", 0.815, 2.985, 0.619, -90); m.novo(f); clareia(m, f, CAM, 0.10, 1.0, alvo=(1.1, 3.0, 0.75))


# ── gente onde não cabe gente ───────────────────────────────────────
def _cocoras(N, m, q=0):
    """Um homem de terno, de cócoras em cima da tampa do vaso, olha para a câmera."""
    x, y = 0.415, VASO_Y; f = figura("empoleirado", x, y, 0.448, olha_camera(CAM, x, y)); m.novo(f); clareia(m, f, CAM, 0.10, 1.0, alvo=(x, y, 1.05))


def _em_pe(N, m, q=0):
    """A banheira está de pé, como um oratório, com velas no chão. Dentro dela, no lugar da santa, uma mulher de luto."""
    b = N["banheira"]; x, y = 0.93, 3.17; lo, ro = b.location.copy(), b.rotation_euler.copy(); m._g(lambda: (setattr(b, "location", lo), setattr(b, "rotation_euler", ro))); R = Matrix(((0, 1, 0), (0, 0, -1), (-1, 0, 0))); b.rotation_euler = (Matrix.Rotation(rad(20), 3, "Z") @ R).to_euler(); b.location = (x, y, 0.752)
    s, c = math.sin(rad(20)), math.cos(rad(20)); fx, fy = x + s * 0.330, y - c * 0.330; f = figura("enlutada", fx, fy, 0.058, 22); f.scale = (0.79,) * 3; m.novo(f); clareia(m, f, CAM, 0.10, 1.0, alvo=(fx, fy, 1.1)); velas_fila(m, [(x + s * r + c * t, y - c * r + s * t) for r, t in ((0.66, -0.40), (0.72, -0.24), (0.76, -0.08), (0.76, 0.08), (0.72, 0.24), (0.66, 0.40))], [(x + s * 0.80, y - c * 0.80)], 0.12, 7, 0.018)


def _vultos(N, m, q=0):
    """A cortina está fechada, e há sombra de gente em pé atrás dela. A cada olhada são mais: uma, três, cinco, com as mãos no pano."""
    C = N["cortina"]; corre(C, 1.0, m); p = C["pano"]; o = p.copy(); o.data = p.data.copy(); bpy.context.scene.collection.objects.link(o); o.parent = p.parent; o.matrix_parent_inverse = p.matrix_parent_inverse.copy(); o.scale = (1, 1, 1); o.location = p.location + Vector((0, -0.0045, 0)); o.name = "sombra_cortina"; o.visible_shadow = False; m.novo(o)
    for s in o.material_slots: s.material = foto_mat("ban_vultos%d" % int(q), tx("vultos_%d" % int(q)), None, "UV", "FLAT", 1.0, 0.9, alfa="canal")


def so_acima(g, z, c, r):
    """Tira da figura o que fica abaixo da altura z ou a mais de r do eixo c: o resto está dentro do cesto."""
    import bmesh
    bpy.context.view_layer.update()
    for o in filhos(g):
        if o.type != "MESH": continue
        b = bmesh.new(); b.from_mesh(o.data); w = o.matrix_world; fora = [v for v in b.verts if (lambda p: p.z < z or (p.z < z + 0.12 and math.hypot(p.x - c[0], p.y - c[1]) > r))(w @ v.co)]; bmesh.ops.delete(b, geom=fora, context="VERTS"); b.to_mesh(o.data); b.free()


def _davi(N, m, q=1):
    """Novembro de 1998: a tampa do cesto de roupa sobe devagar, e o Davi, escondido lá dentro, espia."""
    x, y = N["cesto"].location.x, N["cesto"].location.y; k = trecho(q, 0, 1); f = figura("menino", x, y - 0.005, -0.80 + 0.255 * k, olha_camera(CAM, x, y)); m.novo(f); so_acima(f, 0.485, (x, y), 0.160); m.mover(N["tampa_cesto"], (0, 0.0, 0.118 * k), (-37 * k, 0, 4 * k)); clareia(m, f, CAM, 0.10, 1.0, alvo=(x, y, 0.62))


ANOM = {"ban_torneira": _torneira, "ban_janela": _janela, "ban_porta_some": _porta_some, "ban_cortina": _cortina, "ban_corpo": _corpo, "ban_papel": _papel, "ban_cesto": _cesto, "ban_vidros": _vidros, "ban_cobra": _cobra, "ban_chuveiro": _chuveiro, "ban_baratas": _baratas, "ban_ralo": _ralo, "ban_galhos": _galhos, "ban_capas": _capas, "ban_olho": _olho, "ban_porta": _porta, "ban_tampa": _tampa, "ban_embacado": _embacado, "ban_mariposas": _mariposas, "ban_pilha": _pilha, "ban_jarro": _jarro, "ban_chinelos": _chinelos, "ban_roupao": _roupao, "ban_balanca": _balanca, "ban_tapete": _tapete, "ban_doze": _doze, "ban_velhas": _velhas, "ban_vaso": _vaso, "ela_banheiro": _ela, "ela_relance_banheiro": _relance, "ban_toalha": _toalha, "ban_espelho": _espelho, "ban_barba": _barba, "ban_davi": _davi, "ban_sal": _sal, "ban_bandeira": _bandeira, "ban_cocoras": _cocoras, "ban_maos": _maos, "ban_lavada": _lavada, "ban_em_pe": _em_pe, "ban_penteia": _penteia, "ban_vultos": _vultos, "ban_bruxa": _bruxa, "ban_morcegos": _morcegos}
QUADROS = {"ban_torneira": [0.08, 0.2, 0.32, 0.45, 0.52, 0.6, 0.7, 0.8, 0.9, 1.0], "ban_janela": [0.12, 0.25, 0.38, 0.5, 0.62, 0.75, 0.88, 1.0], "ban_cortina": [0.0, 0.16, 0.26, 0.36, 0.46, 0.56, 0.66, 0.78, 0.84, 1.0], "ban_corpo": [0.0, 0.22, 0.34, 0.46, 0.58, 0.7, 0.84, 1.0], "ban_cobra": [-1, -0.6, -0.2, 0.2, 0.6, 1], "ban_chuveiro": [0, 1, 2, 3], "ban_baratas": [0, 1, 2, 3], "ban_ralo": [0.1, 0.24, 0.38, 0.52, 0.66, 0.78, 0.9, 1.0], "ban_galhos": [0.12, 0.25, 0.38, 0.5, 0.62, 0.75, 0.88, 1.0], "ban_olho": [0.0, 0.16, 0.32, 0.48, 0.62, 0.76, 0.88, 1.0], "ban_porta": [0.05, 0.2, 0.34, 0.47, 0.6, 0.73, 0.86, 1.0], "ban_tampa": [0.0, 0.16, 0.32, 0.46, 0.6, 0.74, 0.88, 1.0], "ban_embacado": [0.0, 0.143, 0.286, 0.429, 0.571, 0.714, 0.857, 1.0], "ban_mariposas": [0, 1, 2, 3], "ban_pilha": [0.07, 0.16, 0.27, 0.38, 0.5, 0.62, 0.74, 0.87, 1.0], "ban_jarro": [0, 1, 2], "ban_chinelos": [0, 1, 2], "ban_roupao": [0.12, 0.26, 0.4, 0.52, 0.64, 0.76, 0.88, 1.0], "ban_balanca": [-1, -0.5, 0, 0.5, 1], "ban_tapete": [-1, -0.6, -0.2, 0.2, 0.6, 1], "ban_vaso": [0.0, 0.16, 0.32, 0.48, 0.62, 0.76, 0.88, 1.0], "ela_banheiro": [0, 1], "ban_espelho": [0, 1, 2], "ban_davi": [0.14, 0.28, 0.42, 0.56, 0.7, 0.85, 1.0], "ban_sal": [0.0, 0.16, 0.3, 0.44, 0.58, 0.72, 0.86, 1.0], "ban_bandeira": [0.15, 0.3, 0.45, 0.6, 0.75, 0.88, 1.0], "ban_maos": [0.0, 0.167, 0.333, 0.5, 0.667, 0.833, 1.0], "ban_penteia": [0, 1, 2, 3], "ban_vultos": [0, 1, 2], "ban_bruxa": [0, 0.25, 0.5, 0.75, 1], "ban_morcegos": [0, 1, 2, 3]}
NOITES = {"ban_torneira": [1, 2], "ban_janela": [1, 2], "ban_porta_some": [2, 3], "ban_cortina": [2, 3], "ban_corpo": [2, 3], "ban_papel": [1, 2], "ban_cesto": [1, 2], "ban_vidros": [1, 2], "ban_cobra": [1, 2], "ban_chuveiro": [1, 2], "ban_baratas": [1, 2], "ban_ralo": [2, 3], "ban_galhos": [2, 3], "ban_capas": [2, 3], "ban_olho": [2, 3], "ban_porta": [1, 2], "ban_tampa": [1, 2], "ban_embacado": [1, 2], "ban_mariposas": [1, 2], "ban_pilha": [2, 3], "ban_jarro": [2, 3], "ban_chinelos": [1, 2], "ban_roupao": [2, 3], "ban_balanca": [1, 2], "ban_tapete": [1, 2], "ban_doze": [2, 3], "ban_velhas": [2, 3], "ban_vaso": [2, 3], "ela_banheiro": [3], "ela_relance_banheiro": [1, 3], "ban_toalha": [1, 2], "ban_espelho": [2, 3], "ban_barba": [2, 3], "ban_davi": [1, 2], "ban_sal": [2, 3], "ban_bandeira": [2, 3], "ban_cocoras": [2, 3], "ban_maos": [2, 3], "ban_lavada": [3], "ban_em_pe": [2, 3], "ban_penteia": [2, 3], "ban_vultos": [2, 3], "ban_bruxa": [1, 2], "ban_morcegos": [1, 2]}
PODE = [("banheira", "molhada"), ("banheira", "afogada"), ("agua_b", "afogada"), ("afogada", "gotas"), ("banheira", "chuva"), ("agua_b", "banheira"), ("agua_jarro", "gotas"), ("galhos", "janela"), ("banheira", "galhos"), ("galhos", "roupao"), ("banheira", "velha_agua"), ("velha_agua", "velha_agua"), ("agua_b", "velha_agua"), ("tapetinho", "vela"), ("banheira", "penteia"), ("parede_N", "penteia")]
SO_LUZ = {"ban_luz": {"lamp": 0.0}}
