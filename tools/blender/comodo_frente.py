"""CAM 1 · Frente. Na ponta do alpendre, a 3 m, olhando para o portão: a porta da casa e o alpendre à esquerda, jardim, muro, van, o poste com a CAM 0 e a guarita no fundo."""
from exterior import *
from mobilia import espada_alta, some_peca, veste_cor, varal, pano_fino, pano_escrito, voa, marca, olha_camera, velas_fila
from medo import escurece, sombra
from elenco import reparte
from comum import linha_sal

GIRA = 16                                                                              # graus para a direita da fachada: a porta da frente precisa caber inteira
CAM = dict(pos=(5.2, 2.4, 3.0), alvo=(5.2 - math.cos(math.radians(GIRA)) * 9, 2.4 + math.sin(math.radians(GIRA)) * 9), lente=16, inclina=21, ir=520)
PIVO = 0.27
LOCAL = dict(amb=0.85, k=0.17, suave=1.2)
DIA = dict(out=0.22, media=116)                                                            # de dia a claridade vem do céu, e não de uma janela
FRESTA = ((0, 207, 1280, 720), (180, 24, 520, 56), (519, 37, 557, 42))                                         # onde o céu não pode aparecer: vãos entre o chão e os muros, e no beiral
MURO = (1.62, 7.0)


COVA = (1.75, 4.20)                                                                     # o pedaço de terra limpa no meio do gramado


def coisas(N):
    """O que a família deixou do lado de fora: banco, botas, vassoura, vaso, regador, anão, gato de pedra, o toco com o machado e o varal."""
    b = vazio(-2.40, 0.38, PISO, 180, "banco_alp"); modelo("painted_wooden_bench", 0, 0, 0, 0, larg=1.22, pai=b, tom=2.4); N["banco"] = b; N["planta"] = espada_alta(-3.42, 0.50, 5); N["planta"].location.z = PISO
    N["planta2"] = espada_alta(1.30, 0.30, 9); N["planta2"].location.z = PISO
    N["botas"] = _par(0.24, 0.30, PISO, 176); v = vazio(-1.46, 0.335, PISO, 0, "vassoura"); v.rotation_euler = (rad(8.5), 0, rad(6)); modelo("wooden_broom", 0, 0, 0, 0, pai=v, tom=1.2); N["vassoura"] = v
    N["gato"] = vazio(1.62, 1.92, PISO + 0.57, 200, "gato"); modelo("concrete_cat_statue", 0, 0, 0, 0, alt=0.34, pai=N["gato"]); N["regador"] = vazio(0.95, 2.36, 0.0, 150, "regador"); modelo("watering_can_metal_01", 0, 0, 0, 0, esc=1.35, pai=N["regador"]); N["anao"] = vazio(0.66, 3.72, 0.0, 200, "anao"); modelo("garden_gnome", 0, 0, 0, 0, alt=0.56, pai=N["anao"], tom=1.25)
    t = vazio(3.15, 4.95, 0.0, 20, "toco"); tr = textura("casca_toco", "dirt_floor", 0.5, (0.70, 0.60, 0.50), rel=2.0, mundo=False, rugos=1.0); torno([(0.235, -0.05), (0.205, 0.05), (0.195, 0.40)], 0, 0, 0, tr, 28, t); torno([(0.195, 0.400), (0.001, 0.404)], 0, 0, 0, madeira("cerne", (0.46, 0.34, 0.21), (0.30, 0.21, 0.13), rugos=0.9), 28, t); N["toco"] = t
    N["machado"] = machado(3.15, 4.95, 0.395, 164, 38)
    lx, ly, lz = ARANDELA; ab = liso("arandela_b", (0.16, 0.16, 0.16), 0.5, 0.5); torno([(0.075, 0), (0.075, 0.014), (0.058, 0.026)], lx, ly, lz, ab, 22, ry=90); bola(0.046, lx + 0.058, ly, lz, liso("arandela_v", (0.36, 0.36, 0.34), 0.25)); [caixa(0.10, 0.004, 0.010, lx + 0.05, ly + dy, lz - 0.005, ab, 0) for dy in (-0.052, 0.052)]
    va = varal(2.70, 6.25, 4.60, 6.25, 1.74); N["varal"] = va; [o.data.materials.__setitem__(0, pano_fino("lencol_varal", (0.60, 0.59, 0.56), 0.42)) for o in va["panos"]]


def machado(x, y, z, rz, sobe=34):
    """Machado cravado: o gume em (x, y, z), o cabo saindo para −Y do grupo e subindo `sobe` graus."""
    a = vazio(x, y, z, rz, "machado"); q = vazio(0, 0, 0.055, 0, "lam", a); q.rotation_euler = (rad(-90 - sobe), 0, 0); modelo("wooden_axe", 0, -0.02, -0.56, 0, pai=q, tom=1.7); return a


def _par(x, y, z, rz, alt=0.36): g = vazio(x, y, z, rz, "botas"); modelo("rubber_boots", 0, 0, 0, 0, alt=alt, pai=g, so="dirt", tom=3.4); return g


def monta():
    N = tudo({}, GRUPOS_EXT, 1.0, 75.0); sem_vidro(N); coisas(N); camera(**CAM)
    ch = liso("chapa_portao", (0.105, 0.110, 0.115), 0.55, 0.15)                             # a metade de baixo do portão é de chapa: a tela miúda do modelo, desta distância, virava chuvisco
    for f in N["folhas"]: caixa(1.10, 0.014, 0.62, -f["s"] * 0.60, 0, 0.09, ch, 0.004, pai=f)
    N["l_van"].data.energy *= 3.0                                                           # dá para ver o banco onde os Lavadores estão sentados
    for o in [o for o in filhos(N["cam0"]) if o.name.startswith("camera_veu")]: o.scale = [c * 1.45 for c in o.scale]        # a CAM 0 no poste tem de ser reconhecida como câmera
    return N


def estado2(N):
    N["sal"] = [linha_sal(-1.10, 0.14, -0.10, 0.14, 0.05), linha_sal(-1.75, 6.72, 0.55, 6.72, 0.06, semente=4)]; N["sal"][0].location.z = PISO; N["sal"][1].location.z = 0.03; a = arruda(-0.6, 0.10, PISO + 2.0, 180, esc=1.5); a2 = arruda(0.77, 6.80, 1.62, 0, esc=1.2); N["arr"] = [a, a2]


def estado3(N):
    esconde(*N["sal"], *N["arr"]); a = linha_sal(-1.10, 0.14, -0.10, 0.14, 0.055, 0.9, 1); a.location.z = PISO; b = linha_sal(-1.75, 6.72, 0.55, 6.72, 0.06, 0.9, 4); b.location.z = 0.03; arruda(-0.6, 0.10, PISO + 2.0, 180, True, esc=1.5); arruda(0.77, 6.80, 1.62, 0, True, esc=1.2)
    for i, (x, y) in enumerate(((-1.35, 1.55), (0.12, 1.62), (-1.30, 3.35), (0.18, 4.2), (-1.36, 5.3), (0.15, 6.2))): vela(x, y, (0.10, 0.07, 0.12, 0.08, 0.06, 0.09)[i], 0.026, PISO if y < 2 else 0.0, semente=i)


def _portao(N, m, q=0):
    for f, a in zip(N["folhas"], (1.0, 0.16)): m.mover(f, giro=(0, 0, -f["s"] * a * (q or 46)))


def _vulto(N, m, q=0): m.novo(figura("vulto", *((-1.54, 13.75), (-0.35, 12.7), (-0.25, 11.5))[int(q)], 0.0, (8, 12, 16)[int(q)], 0))


RASTRO = [(-0.42, 6.62), (-0.24, 5.70), (0.46, 5.02), (1.18, 4.62), (1.98, 4.34), (2.86, 4.10), (3.62, 3.92)]          # do portão, pelas lajes e pelo gramado limpo, até embaixo da câmera


def _pegadas(N, m, q=0):
    """Rastro molhado de um pé só, comprido demais, aos pulos: entra pelo portão, atravessa o gramado e vem parar debaixo da câmera. De perto dá para contar os dedos."""
    rnd = random.Random(3); L_ = [math.dist(a, b) for a, b in zip(RASTRO, RASTRO[1:])]; tot = sum(L_); s = 0.16; pe = foto_mat("tx_pegada.png", os.path.join(TEX, "pegada.png"), None, "UV", "FLAT", 0.9, 0.45, alfa="canal")

    def chao(x, y): return 0.070 if abs(x + 0.6) < 0.68 else altura(x, y) + 0.007

    def deita(mt, cx, cy, larg, alt, g, sobe):
        c, n = math.cos(g), math.sin(g); o = grade("mancha_nova", 10, 18, lambda u, v: (lambda x, y: (x, y, chao(x, y) + sobe))(cx + (u - 0.5) * larg * c - (v - 0.5) * alt * n, cy + (u - 0.5) * larg * n + (v - 0.5) * alt * c), mt); o.visible_shadow = False; m.novo(o)
    while s < tot:
        k, r = 0, s
        while r > L_[k]: r -= L_[k]; k += 1
        a, b = RASTRO[k], RASTRO[k + 1]; f = r / L_[k]; x, y = a[0] + (b[0] - a[0]) * f + rnd.gauss(0, 0.022), a[1] + (b[1] - a[1]) * f + rnd.gauss(0, 0.022); g = math.atan2(b[1] - a[1], b[0] - a[0]) - math.pi / 2 + rad(rnd.uniform(-7, 7))
        for k in range(3): deita(pe, x, y, 0.205, 0.437, g, 0.0012 * k)                       # três camadas: a terra encharcada fica quase preta, e o desenho dos dedos não se perde no mato
        for _ in range(4): px, py = x + rnd.gauss(0, 0.10), y + rnd.gauss(0, 0.13); t = torno([(1, 0), (0.95, 0.0010), (0.001, 0.0012)], px, py, chao(px, py) + 0.001, liso("agua_pe", (0.010, 0.010, 0.011), 0.2, brilho=0.7), 14); e = rnd.uniform(0.006, 0.017); t.scale = (e, e * rnd.uniform(0.8, 1.3), 1); t.visible_shadow = False; m.novo(t)      # pingos
        s += 0.60


def _janela(N, m, q=0):
    """A cortina acende forte e uma sombra passa por trás dela."""
    v = N["vidraca"]; m.material(v, luz_img("cortina_forte", "janela_sala.png", 1.9)); m.luz(N["l_janela"], 120); x = (0.42, 0.10, -0.24)[int(q)]; s = plano(0.86, 1.52, 0, 0, 0, foto_mat("silhueta", os.path.join(TEX, "silhueta.png"), None, "UV", "FLAT", 1.0, 1.0, alfa="canal"), 90, 90); s.location = (v.matrix_world.translation.x + 0.012, 1.64 + x, PISO + 0.82 + 0.74); s.visible_shadow = False; m.novo(s)


def _balanco(N, m, q=0): m.mover(N["balanco"], giro=(q, 0, 0))


def _luz_van(N, m): m.luz(N["l_van"], 46)                                              # quando eles descem, a luz de dentro fica acesa sobre o banco vazio


def _van_vazia(N, m, q=0): m.esconder(*N["ocup"]); _luz_van(N, m)


def _lugar(k):
    """O lugar de quem ficou caído na casa, ou foi embora: a van com um a menos no banco."""
    def f(N, m, q=0): m.esconder(N["ocup"][k])
    return f


def _quinto_fig(N, m):
    x0, x1, y = N["van_x"]; f = figura("lavador_banco", x0 + 0.94, y + 0.10, 0.02, 4, 1); f.scale = (0.96, 0.96, 0.96); m.novo(f); c = plano(0.095, 0.135, x0 + 0.97, y - 0.155, 0.86, foto_mat("cracha12", os.path.join(TEX, "cracha12.png"), None, "UV", "FLAT", 1.5, 0.5), 90, 4); m.novo(c); return f


def _quinto(N, m, q=0): _quinto_fig(N, m)


def _so_quinto(N, m, q=0): m.esconder(*N["ocup"]); _quinto_fig(N, m); _luz_van(N, m)


def _bandidos(N, m, q=0):
    """Dois homens: um montado na grade, outro já no jardim. As lanternas cortam o mato."""
    for v, x, y, z, rz in ((0, MURO[0], MURO[1], 0.89, 90), (1, MURO[0] - 1.25, MURO[1] - 1.75, 0.02, -24)):
        f = figura("bandido_muro", x, y, z, rz, v); m.novo(f); bpy.context.view_layer.update(); l = next(o.get(f"lan{v}") for o in filhos(f) if o.get(f"lan{v}") is not None); R = Matrix.Rotation(rad(rz), 3, "Z"); p = Vector((x, y, z)) + R @ Vector(l[:3]); d = R @ Vector(l[3:]); p += d * 0.05; a = p + d * 4; m.novo(foco(p.x, p.y, p.z, 170, tuple(a), 34, "out"))


INTERFONE = (1.00, 7.54, 10)                                                            # quem toca fica a meio metro da caixinha, que está na face do pilar virada para a rua, olhando para a casa
ARANDELA = (0.95, 7.08, 1.56)                                                           # a luz do interfone, no lado do pilar que a câmera vê


def _visita(N, m, q=0):
    """Quem toca o interfone, encostado nele e olhando para o portão: 0 Seu Nelson, 1 o Tião da padaria, 2 a Onze. A luz do pilar acende."""
    x, y, rz = INTERFONE; f = figura(("nelson", "padeiro", "onze")[int(q)], x, y, 0.12, rz, 0); m.novo(f)
    lx, ly, lz = ARANDELA; m.novo(bola(0.050, lx + 0.060, ly, lz, liso("arandela_acesa", (1, 1, 1), 0.5, emite=9.0, cor_e=(1.0, 0.86, 0.62)), seg=16)); l = ponto(lx + 0.30, ly - 0.10, lz + (0.06, 0.40, 0.40)[int(q)], (9.5, 4.0, 7.5)[int(q)], "out", 0.06, (1.0, 0.86, 0.62)); l.visible_camera = False; m.novo(l)      # a do Nelson fica mais baixa, para entrar debaixo da aba do chapéu; de perto demais o rosto estourava
    clareia(m, f, CAM, (0.75, 0.32, 0.50)[int(q)], 1.0, alvo=(x, y, 1.4))


def _chapeu(N, m, q=0):
    from gente2 import chapeu
    c = chapeu(0.77, 6.98, 1.985, 24); c.scale = (1.25, 1.25, 1.25); m.novo(c)


def _abre(N, m, q=1.0):
    """A porta da frente aberta para dentro. No escuro da sala, um resto de claridade corre pelo chão do alpendre."""
    p = N["porta"]; m.mover(p["folha"], giro=(0, 0, 104 * q)); m.esconder(*[o for o in filhos(p["g"]) if o.type == "MESH" and o.data.materials and o.data.materials[0] == M("breu")]); h = vazio(-0.6, 0, PISO, 0, "sala_porta"); ch = textura("hall_piso", "old_wooden_floor_02", 2.0, (0.70, 0.57, 0.45), rel=0.6, sujeira=0.4); al = textura("hall_par", "worn_plaster_wall", 2.4, (0.52, 0.49, 0.42), rel=0.6, sujeira=0.5)
    caixa(3.4, 3.2, 0.02, 0, -1.72, -0.022, ch, 0, pai=h); caixa(0.05, 3.2, 2.9, -1.35, -1.72, 0, al, 0, pai=h); caixa(3.4, 0.05, 2.9, 0, -3.3, 0, al, 0, pai=h); caixa(0.05, 3.2, 2.9, 1.7, -1.72, 0, M("breu"), 0, pai=h); caixa(3.4, 3.2, 0.03, 0, -1.72, 2.88, M("breu"), 0, pai=h); m.novo(h); l = ponto(-0.45, -1.15, PISO + 2.05, 4.5, "out", 0.12, (1.0, 0.78, 0.50)); l.visible_camera = False; m.novo(l)


ANAO = [(1.95, 3.50, 0.0), (2.85, 3.30, 0.0), (2.95, 1.92, PISO + 0.57)]


def _anao(N, m, q=0): x, y, z = ANAO[int(q)]; m.mover(N["anao"], (x, y, z), abs_=True); N["anao"].rotation_euler = (rad(-6 * int(q)), 0, rad(olha_camera(CAM, x, y)))


def _sangue(N, m, q=0):
    """Alguém foi arrastado do portão até a porta."""
    [marca(m, "sangue_arrasto.png", -0.62 + d, 4.88, 0.070 + 0.002 * k, 1.05, 3.75, 0, r, 0.55) for k, (d, r) in enumerate(((0, 0), (0.06, 180)))]; [marca(m, "sangue_arrasto.png", -0.58 + d, 1.10, PISO + 0.004 + 0.002 * k, 1.05, 1.66, 0, r, 0.55) for k, (d, r) in enumerate(((0, 180), (0.05, 0)))]; [marca(m, "sangue_poca.png", -0.60, y, z, 0.95, 0.30, 0, 0, 0.55) for y, z in ((2.17, PISO - 0.137), (2.48, PISO - 0.277))]


def _cruz(x, y, h, rz, cai, k):
    g = vazio(x, y, 0, rz, "cruz_j"); g.rotation_euler[0] = rad(cai); mt = madeira("cruz_m", (0.11, 0.09, 0.07), (0.05, 0.04, 0.03), rugos=0.9); caixa(0.075, 0.028, h + 0.08, 0, 0, -0.08, mt, 0.004, pai=g); caixa(h * 0.60, 0.026, 0.075, 0, -0.024, h * 0.66, mt, 0.004, pai=g, ry=(-4, 3, 6, -2)[k % 4]); return g


def _cruzes(N, m, q=0):
    """Doze cruzes de sarrafo fincadas no jardim, viradas para a câmera."""
    for k, (x, y) in enumerate(((0.95, 3.35), (1.60, 3.22), (2.25, 3.42), (1.12, 4.02), (1.82, 3.95), (2.50, 4.12), (0.98, 4.72), (1.62, 4.70), (2.30, 4.86), (1.30, 5.45), (1.98, 5.55), (2.62, 5.60))): m.novo(_cruz(x, y, (0.72, 0.60, 0.66, 0.78)[k % 4], olha_camera(CAM, x, y) + (6, -9, 3, -4)[k % 4], (3, -4, 2, 6)[k % 4], k))


def _cova(N, m, q=0):
    """Uma cova aberta no gramado, com a terra amontoada do lado e a pá fincada."""
    cx, cy = COVA; rz = math.radians(28); c, s = math.cos(rz), math.sin(rz); rnd = random.Random(4); fz = [(rnd.uniform(3, 9), rnd.uniform(3, 9), rnd.uniform(0, 6)) for _ in range(6)]; R = 1.30

    def local(x, y): dx, dy = x - cx, y - cy; return dx * c + dy * s, -dx * s + dy * c                                                # u = ao longo da cova, v = para longe da câmera

    def z(x, y):
        u, v = local(x, y); n = sum(math.sin(a * x * 2 + f) * math.sin(b * y * 2 + f) for a, b, f in fz) / 6; mo = 0.44 * math.exp(-((v - 0.78) / 0.27) ** 2 - (u / 0.72) ** 4) * (1 + 0.5 * n); b = 0.05 * math.exp(-((abs(v) - 0.42) / 0.10) ** 2) * (abs(u) < 1.0); borda = max(abs(x - cx), abs(y - cy)) / R; k = max(0.0, min(1.0, (1.0 - borda) / 0.12)); h = altura(x, y) + 0.006 + (mo + b + 0.018 * n) * k
        return -0.95 + 0.05 * n if abs(u) < 0.92 + 0.02 * n and abs(v) < 0.36 + 0.02 * n else h
    J = N["jardim"]; a = J.data; m._g(lambda: setattr(J, "data", a)); J.data = a.copy()
    for v in J.data.vertices:
        if max(abs(v.co.x - cx), abs(v.co.y - cy)) < R - 0.10: v.co.z -= 1.3
    m.novo(grade("terra_c", 150, 150, lambda u, v: (cx - R + 2 * R * u, cy - R + 2 * R * v, z(cx - R + 2 * R * u, cy - R + 2 * R * v)), textura("terra_cova", "dirt_floor", 0.9, (0.62, 0.52, 0.42), rel=2.4, sujeira=0.3, rugos=1.0), None, 0, False))
    p = vazio(cx - 0.78 * s + 0.35 * c, cy + 0.78 * c + 0.35 * s, 0.30, 40, "pa"); p.rotation_euler[0] = rad(9); modelo("rusted_spade_01", 0, 0, 0, 0, pai=p, tom=1.4); m.novo(p)


def _velas(N, m, q=0):
    """Doze velas acesas em volta de uma."""
    cx, cy = COVA; P = [(cx + 0.78 * math.cos(math.radians(30 * k + 8)), cy + 0.78 * math.sin(math.radians(30 * k + 8))) for k in range(12)]; velas_fila(m, P, [(cx - 0.4, cy), (cx + 0.4, cy)], 0.16, 16, 0.026); m.novo(vela(cx, cy, 0.34, 0.040, 0.0, True, energia=0, semente=40)); m.novo(circulo_sal(cx, cy, 1.0, 0.05))


def _pneu(N, m, q=0): m.mover(N["balanco"], giro=(-58, 0, 0))


def _alguem_banco(N, m, q=0): f = figura("ela_sentada", -2.38, 0.46, PISO + 0.03, 172, int(q)); m.novo(f); clareia(m, f, CAM, 0.55, 1.6)


def _escrito(N, m, q=0): m.material(N["varal"]["panos"][0], pano_escrito("lencol_escrito", (0.60, 0.59, 0.56), "nao_olhe.png", 0.42))


def _arvore(N, m, q=0):
    """Pendurada pelos joelhos no galho do balanço, de cabeça para baixo, olhando para a câmera. Embaixo do galho o fundo é escuro; em cima, qualquer figura se perde nos ramos."""
    x, y = -1.05, 4.50; f = figura("pelo_joelho", x, y, 3.23, olha_camera(CAM, x, y)); m.novo(f); reparte(f); clareia(m, f, CAM, 0.45, 1.6, alvo=(x, y, 2.2))


def _varal(N, m, q=0):
    """Alguém parado atrás do lençol: a luz da rua desenha a pessoa no pano, e a cabeça passa do arame."""
    f = figura("ela_pe", 3.23, 6.50, 0.0, 6, 0); m.novo(f); l = ponto(2.72, 7.6, 2.3, 60, "lamp", 0.05, (1.0, 0.8, 0.52)); l.visible_camera = False; m.novo(l)


def _farol(N, m, q=0):
    """Os faróis acendem sozinhos, com a van vazia de motorista."""
    v = N["van"]; bpy.context.view_layer.update(); x, y, _ = v.matrix_world.translation; ac = luz_mat("farol_aceso", 90, (1.0, 0.90, 0.72))
    for o in filhos(v):
        if o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name == "farol": m.material(o, ac); g = o.lightgroup; m._g(lambda o=o, g=g: setattr(o, "lightgroup", g)); o.lightgroup = "out"
    for d in (0.24, 1.48): p = (x + 4.53, y + d, 0.78); l = foco(*p, 900, (p[0] + 6, p[1] - 0.6, 0.2), 74, "out", 0.05, (1.0, 0.90, 0.72)); m.novo(l); m.novo(bola(0.115, p[0] + 0.015, p[1], p[2], luz_mat("farol_aceso", 90, (1.0, 0.90, 0.72)), sx=0.25)).lightgroup = "out"


def _banco_voa(N, m, q=0):
    """O banco saiu do alpendre e está no ar, em cima do gramado, de frente para a câmera."""
    x, y = 0.75, 3.85; voa(m, N["banco"], q, x + 2.40, y - 0.38, 0.62, 12, -14, olha_camera(CAM, x, y) - 180 + 24, 0.4); clareia(m, N["banco"], CAM, 0.45, 1.0, alvo=(x, y, 1.3))


def _botas(N, m, q=0):
    """Doze pares de botas em fila no gramado, todos com o bico virado para a porta da casa."""
    for k, (x, y) in enumerate((a, b) for b in (3.25, 4.05, 4.85) for a in (0.80, 1.42, 2.04, 2.66)): m.novo(_par(x + 0.05 * (k % 3 - 1), y, 0.0, math.degrees(math.atan2(x + 0.6, y)) * -1 + (4, -6, 3, -3)[k % 4], 0.42))


def _gatos(N, m, q=0):
    """O gato de pedra e mais onze, todos olhando para a câmera."""
    m.mover(N["gato"], giro=(0, 0, olha_camera(CAM, 1.62, 1.92) - 200))
    for x, y in ((0.75, 3.05), (1.45, 3.15), (2.20, 3.10), (2.85, 3.55), (1.10, 3.85), (1.90, 3.92), (2.60, 4.40), (1.35, 4.70), (2.15, 5.00), (0.95, 5.65), (1.75, 5.75)): g = vazio(x, y, 0.0, olha_camera(CAM, x, y), "gato_"); modelo("concrete_cat_statue", 0, 0, 0, 0, alt=0.36, pai=g); m.novo(g)


def _machado(N, m, q=0):
    """O machado saiu do toco e está cravado na porta, com a madeira aberta em volta da lâmina."""
    a = N["machado"]; m.mover(a, (-0.50, 0.050, PISO + 1.58), abs_=True); a.rotation_euler = (rad(104), rad(14), rad(180)); m._g(lambda: setattr(a, "scale", (1, 1, 1))); a.scale = (1.5,) * 3; fr = liso("fresta_porta", (0.004, 0.004, 0.004), 0.95, brilho=0.0); la = liso("lasca", (0.52, 0.40, 0.27), 0.9); rnd = random.Random(8)
    for x, z, w, h, g in ((-0.52, 1.50, 0.050, 0.44, 4), (-0.66, 1.62, 0.030, 0.30, -7), (-0.40, 1.40, 0.026, 0.26, 9)): p = [(-w, 0), (-w * 0.5, h * 0.35), (0, h * 0.5), (w * 0.6, h * 0.3), (w, 0.02), (w * 0.5, -h * 0.38), (0, -h * 0.5), (-w * 0.6, -h * 0.3)]; c, s = math.cos(rad(g)), math.sin(rad(g)); m.novo(malha("rasgo_porta", [(x + a_ * c - b_ * s, 0.0335, PISO + z + a_ * s + b_ * c) for a_, b_ in p], [tuple(range(8))], fr, False))
    for k in range(9): m.novo(caixa(0.018, 0.012, rnd.uniform(0.10, 0.20), -0.52 + rnd.uniform(-0.17, 0.17), 0.045, PISO + 1.50 + rnd.uniform(-0.24, 0.16), la, 0.002, ry=rnd.uniform(-35, 35)))


ELA = [(-1.30, 3.35, 0.0), (0.60, 1.20, PISO)]                                          # na beira da cerca viva; depois, já em cima do alpendre, contra a parede lisa


def _ela(N, m, q=0): x, y, z = ELA[int(q)]; g = figura("ela_olha", x, y, z, olha_camera(CAM, x, y)); m.novo(g); clareia(m, g, CAM, 0.30, 1.8)


def _familia(N, m, q=0):
    """De dia: a família volta. Célia acena para a câmera; Davi olha para a guarita."""
    m.novo(figura("celia", -0.30, 3.75, 0.05, 80, 0)); m.novo(figura("menino", -0.98, 4.55, 0.05, 234, 0)); m.esconder(N["van"], *N["ocup"]); [m.mover(f, giro=(0, 0, -f["s"] * 78)) for f in N["folhas"]]


# ── rodada 5: ficam paradas até alguém limpar ──────────────────────
def _comprida(N, m, q=0):
    """Do lado de fora do muro, uma mulher de quase três metros, curvada por cima da grade, olhando para a câmera."""
    x, y, z = 1.45, 7.45, 0.12; g = figura("comprida_olha", x, y, z, olha_camera(CAM, x, y)); escurece(g, 2.3, ("corpo",)); reparte(g); m.novo(g); clareia(m, g, CAM, 2.6, 1.9, 0.9, alvo=(x, y, 2.6))      # quase três vezes o normal: com o poste pelas costas, na tela do jogo ela sumia no muro


def _encapuzados(N, m, q=0):
    """Três pessoas com um saco de pano na cabeça, paradas lado a lado no meio do gramado, viradas para a câmera."""
    g = vazio(nome="tres_gramado")
    for x, y, v in ((1.08, 3.66, 2), (1.50, 4.30, 0), (1.40, 5.04, 1)): figura("encapuzado", x, y, altura(x, y) + 0.01, olha_camera(CAM, x, y), v, g)
    m.novo(g); clareia(m, g, CAM, 0.45, 1.2, alvo=(1.33, 4.33, 1.2))


def _maos_terra(N, m, q=0):
    """Braços saindo do gramado até o cotovelo, com a mão aberta."""
    g = vazio(nome="maos_terra"); rnd = random.Random(7)
    for k, (x, y) in enumerate(((1.55, 3.10), (1.95, 3.75), (2.35, 3.20), (1.50, 3.95), (2.45, 4.15), (2.85, 3.55), (1.45, 4.95), (1.90, 4.55), (2.25, 5.05), (3.05, 4.10), (2.80, 4.60))):
        a = vazio(x, y, altura(x, y) + (0.36, 0.47, 0.41)[k % 3], olha_camera(CAM, x, y) + rnd.uniform(-35, 35), "mao_t", g); a.rotation_euler[0] = rad(rnd.uniform(-12, 10)); a.rotation_euler[1] = rad(rnd.uniform(-14, 14)); e = 1.90; f = figura("mao", 0, 0, 0, 0, 0, a); f.scale = (e * (1 if k % 2 else -1), 1.55, e); f.rotation_euler = (rad(-90), 0, 0)
    m.novo(g); clareia(m, g, CAM, 1.5, 1.2, alvo=(2.1, 4.0, 0.4))


def _ladrao_morto(N, m, q=0):
    """O ladrão morto no gramado, de braços abertos, com velas acesas em volta. Ele não chegou nem na porta."""
    cx, cy = 1.80, 4.30; velas_fila(m, [(cx + 1.12 * math.cos(math.radians(30 * k + 8)), cy + 0.84 * math.sin(math.radians(30 * k + 8))) for k in range(12)], [(cx - 0.5, cy), (cx + 0.5, cy)], 0.15, 15, 0.026); g = figura("ladrao_morto", cx, cy, 0.05, 78, 0); m.novo(g); clareia(m, g, CAM, 0.36, 1.0, alvo=(cx, cy, 0.1))


def _varal_sumiu(N, m, q=0): m.esconder(*N["varal"]["panos"])


def _sombra(N, m, q=0): sombra(m, "sombra_pe.png", 1.62, 4.15, 0.09, 2.20, 2.90, 0, 52, 1.18)                          # no gramado, dos pés para o portão: é a sombra de alguém parado bem embaixo da câmera


ESTADOS = {2: estado2, 3: estado3}
ANOM = {"frente_portao": _portao, "frente_vulto_rua": _vulto, "frente_pegadas": _pegadas, "frente_janela_acesa": _janela, "frente_balanco": _balanco, "frente_van_vazia": _van_vazia, **{"frente_lugar_%d" % k: _lugar(k) for k in range(3)}, "frente_quinto": _quinto, "frente_so_quinto": _so_quinto, "frente_bandidos": _bandidos, "frente_visita": _visita, "frente_chapeu": _chapeu, "ela_frente": _ela, "frente_familia": _familia,
        "frente_porta": _abre, "frente_anao": _anao, "frente_sangue": _sangue, "frente_cruzes": _cruzes, "frente_cova": _cova, "frente_velas": _velas, "frente_pneu": _pneu, "frente_banco_alguem": _alguem_banco, "frente_escrito": _escrito, "frente_arvore": _arvore, "frente_varal": _varal, "frente_farol": _farol,
        "frente_banco_voa": _banco_voa, "frente_botas": _botas, "frente_gatos": _gatos, "frente_machado": _machado,
        "frente_comprida": _comprida, "frente_encapuzados": _encapuzados, "frente_maos_terra": _maos_terra, "frente_ladrao_morto": _ladrao_morto, "frente_varal_sumiu": _varal_sumiu, "frente_sombra": _sombra}
QUADROS = {"frente_portao": [34, 42, 50], "frente_janela_acesa": [0, 1, 2], "frente_balanco": [-26, -18, -9, 9, 18, 26], "ela_frente": [0, 1], "frente_porta": [round((k + 1) / 7, 3) for k in range(7)], "frente_anao": [0, 1, 2], "frente_banco_voa": [0, 1, 2], "frente_visita": [0, 1, 2]}
NOITES = {"frente_van_vazia": [1, 2, 3], **{"frente_lugar_%d" % k: [1, 2, 3] for k in range(3)}, "frente_quinto": [3], "frente_so_quinto": [3], "frente_visita": [1, 2, 3], "frente_chapeu": [3], "ela_frente": [3], "frente_familia": [3], "frente_porta": [1, 2, 3], "frente_bandidos": [1, 2, 3],
          "frente_comprida": [2, 3], "frente_encapuzados": [2, 3], "frente_maos_terra": [2, 3], "frente_ladrao_morto": [2, 3], "frente_varal_sumiu": [1, 2], "frente_sombra": [1, 2, 3]}
PODE = [("banco_alp", "ela_sentada"), ("machado", "toco"), ("machado", "porta"), ("bandido_muro", "grade"), ("bandido_muro", "caixa"), ("agachado", "arvore"), ("agachado", "barbas"), ("balanco", "arvore"), ("arvore", "barbas")]
historia(globals())
