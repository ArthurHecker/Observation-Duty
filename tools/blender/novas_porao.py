"""CAM 9 · Porão: as aparições da rodada 7, todas da terceira noite, e as peças novas da casa parada (pecas_novas, chamada por comodo_porao.monta).
Cada função muda o cômodo parado e desfaz sozinha no fim. q de 0 a 1 nas que acontecem uma vez; número do quadro nas que se repetem. As pessoas e o sapo são de gente7_porao.py."""
from comodo_porao import *
import comodo_porao as C
import comum
from lore_porao import _soltas, _pregos_boca, _luz_em
from mathutils import noise

IMG = lambda n: "r7_porao_%s.png" % n
D_CAM = Vector((CAM["pos"][0] - PX, CAM["pos"][1] - PY, 0)).normalized()                # do poço para a câmera
LADO = Vector((-D_CAM.y, D_CAM.x, 0))                                                   # de través, para a direita de quem olha


# ── a casa parada ganhou: três lampiões, uma foice e o sal da equipe ──
def foice_forma(lamina, cabo, pai, chata=False, fio=None):
    """A foice de pé no plano da parede (x = 0 é a pedra): o cabo desce, a lâmina sai do alto para −Y e cai na ponta. chata = só o contorno, para a marca que ela deixou."""
    n = 28; V, F, A, B_ = [], [], [], []
    for i in range(n + 1):
        t = i / n; y, z = -0.56 * t, 1.885 + 0.10 * t - 0.36 * t * t; T = Vector((0, -0.56, 0.10 - 0.72 * t)).normalized(); d = Vector((0, -T.z, T.y)); w = 0.092 * (1 - t) ** 0.62 * (0.70 + 0.30 * min(1.0, t / 0.12)); p = Vector((0, y, z)); q = p + d * w; V += [tuple(p), tuple(q)]; A.append(tuple(q + Vector((-0.0045, 0, 0)))); B_.append(tuple(p + d * w * 0.56 + Vector((-0.0045, 0, 0))))
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]; o = malha("lamina", V, F, lamina, False, pai); C_ = [(0.0, 0.70), (0.014, 1.08), (-0.012, 1.50), (0.0, 1.80), (0.0, 1.90)]
    if chata:
        P_ = [(sum(c[0] * k for c, k in zip(C_, pesos)), 0.70 + 1.20 * j / 20) for j, pesos in ((j, [max(0.0, 1 - abs((0.70 + 1.20 * j / 20) - c[1]) / 0.40) for c in C_]) for j in range(21))]; malha("cabo_f", [(0, y + s * 0.0205, z) for y, z in P_ for s in (-1, 1)], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(20)], cabo, False, pai); return
    s = o.modifiers.new("esp", "SOLIDIFY"); s.thickness = 0.005; s.offset = 0; malha("fio_f", A + B_, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], fio, False, pai)
    tubo([(0, y, z) for y, z in C_], 0.0195, cabo, pai, res=6); cil(0.0225, 0.075, 0, 0, 1.865, lamina, pai=pai, lados=16); tubo([(0, 0.006, 1.20), (-0.012, 0.050, 1.215), (-0.016, 0.110, 1.228)], 0.0115, cabo, pai)


FY = 3.32                                                                               # onde a foice fica na parede da direita, por cima do barril


def saco_deitado(x, y, z, rz, w=0.48, d=0.34, h=0.145, semente=1, pai=None):
    """Saco de sal fechado e deitado: gordo no meio, as duas pontas costuradas, SAL GROSSO por cima."""
    g = vazio(x, y, z, rz, "saco_d", pai); e = semente * 3.7; n, k = 30, 22; V, uv, F = [], [], []; pano_ = foto_mat("tx_" + IMG("saco"), os.path.join(TEX, IMG("saco")), None, "UV", "FLAT", 1.0, 0.95)
    for lado in (1, -1):
        b0 = len(V)
        for j in range(k + 1):
            for i in range(n + 1): X, Y = 2 * i / n - 1, 2 * j / k - 1; b = max(0.0, (1 - abs(X) ** 3.2) * (1 - abs(Y) ** 2.8)) ** 0.46; V.append((X * w / 2 * (1 - 0.05 * (1 - Y * Y) * X ** 4), Y * d / 2 * (1 - 0.06 * (1 - X * X) * Y ** 4), h / 2 + lado * h / 2 * b + 0.011 * noise.noise((X * 2.3, Y * 2.0, e + lado)) * b)); uv.append((0.5 + X / 2, 0.5 + Y / 2))
        F += [(b0 + j * (n + 1) + i, b0 + j * (n + 1) + i + 1, b0 + (j + 1) * (n + 1) + i + 1, b0 + (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)]
    malha("saco_c", V, F, pano_, True, g, uv); li = pano("linha_saco", (0.60, 0.55, 0.43), 0.6, 120, 0.3)
    for s in (-1, 1): tubo([(s * w / 2 * (0.952 + 0.045 * abs(2 * j / 12 - 1) ** 2 + 0.006 * (-1) ** j), (2 * j / 12 - 1) * d / 2 * 0.98, h / 2) for j in range(13)], 0.0065, li, g, res=3)
    return g


def pecas_novas(N):
    """Rodada 7: na parede de pedra da direita, três lampiões apagados numa tábua de ganchos (abaixo de onde aparece o escrito) e uma foice por cima do barril; no chão da frente, à direita, três sacos de sal empilhados."""
    fe = liso("ferro_gancho", (0.10, 0.098, 0.094), 0.45, 0.4, brilho=0.5); g = N["lampioes"] = vazio(nome="lampioes"); caixa(0.028, 1.02, 0.085, L - 0.014, 0.87, 0.785, N["tab"], 0.005, pai=g); N["lampioes_l"] = []
    for y, rz in ((0.50, 15), (0.87, -25), (1.24, 40)): tubo([(L - 0.026, y, 0.842), (L - 0.070, y, 0.842), (L - 0.115, y, 0.818), (L - 0.133, y, 0.843)], 0.0055, fe, g, res=5); N["lampioes_l"].append(modelo("Lantern_01", L - 0.115, y, 0.428, rz, alt=0.40, pai=g, tom=2.6))
    f = N["foice"] = vazio(L - 0.028, FY, 0, 0, "foice"); foice_forma(liso("ferro_foice", (0.075, 0.073, 0.070), 0.45, 0.2, brilho=0.4), madeira("cabo_foice", (0.150, 0.100, 0.062), (0.080, 0.052, 0.032), 2, 0.7), f, fio=liso("fio_foice", (0.74, 0.74, 0.72), 0.35, 0.0, brilho=0.7))
    k = N["gancho"] = vazio(nome="gancho_foice"); tubo([(L + 0.004, FY - 0.050, 1.822), (L - 0.030, FY - 0.050, 1.822), (L - 0.052, FY - 0.050, 1.826), (L - 0.058, FY - 0.050, 1.850)], 0.0060, fe, k, res=5); tubo([(L + 0.004, FY + 0.026, 1.05), (L - 0.040, FY + 0.026, 1.05), (L - 0.052, FY + 0.026, 1.068)], 0.0050, fe, k, res=5)
    s = N["sacos"] = vazio(nome="sacos"); [saco_deitado(2.20 + dx, 0.33 + dy, 0.020 + 0.131 * i, rz, semente=i + 2, pai=s) for i, (dx, dy, rz) in enumerate(((0, 0, -84), (0.012, -0.010, -80), (-0.010, 0.008, -88)))]


# ── ajuda das cenas ────────────────────────────────────────────────
def _tx(n, ganho=1.0, rugos=0.9): return foto_mat("tx_" + IMG(n), os.path.join(TEX, IMG(n)), None, "UV", "FLAT", ganho, rugos)
def _solta(cx): return [o for o in _soltas() if abs(o.location.x - cx) < 0.03]          # uma das tábuas caídas, pelo x dela
def _so_curvas(g): return [o for o in filhos(g) if o.type in ("MESH", "CURVE", "CURVES")]


def _discreta(*gs, sombra_=True):
    """Só a câmera vê e só faz sombra: não rebate luz longe dali. É o que mantém pequena a parte da imagem que muda a cada quadro."""
    for g in gs:
        for o in [g] + filhos(g): o.visible_diffuse = o.visible_glossy = False; o.visible_shadow = sombra_ and o.visible_shadow
    return gs[0]


def _claro(gs, forca, alvo):
    """A claridade de clareia feita no próprio material: luz de uma direção só, a da câmera, sem sombra. Como nenhuma luz entra na cena, nada muda em volta da figura, e o pedaço da imagem que se mexe fica pequeno."""
    d = (Vector(CAM["pos"]) + Vector((0, 0, -0.45)) - Vector(alvo)).normalized()
    for o in gs:
        if o.type not in ("MESH", "CURVE", "CURVES"): continue
        o.lightgroup = "amb"
        for s in o.material_slots:
            mt = s.material; b = mt and mt.node_tree and next((n for n in mt.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not b or mt.name.startswith("claro"): continue
            k = "claro %s %g %.2f" % (mt.name, forca, d.x)
            if k not in base._mats:
                n = mt.copy(); n.name = "claro " + mt.name; nt = n.node_tree; b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); c, e = b.inputs["Base Color"], b.inputs["Emission Color"]
                if c.is_linked: nt.links.new(c.links[0].from_socket, e)
                else: e.default_value = tuple(c.default_value)
                ge = nt.nodes.new("ShaderNodeNewGeometry"); pr = nt.nodes.new("ShaderNodeVectorMath"); pr.operation = "DOT_PRODUCT"; pr.inputs[1].default_value = d; nt.links.new(ge.outputs["Normal"], pr.inputs[0]); mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; mx.inputs[1].default_value = 0.0; nt.links.new(pr.outputs["Value"], mx.inputs[0]); vz = nt.nodes.new("ShaderNodeMath"); vz.operation = "MULTIPLY"; vz.inputs[1].default_value = forca / (4 * math.pi); nt.links.new(mx.outputs[0], vz.inputs[0]); nt.links.new(vz.outputs[0], b.inputs["Emission Strength"]); n.cycles.emission_sampling = "NONE"; base._mats[k] = n
            s.link = "OBJECT"; s.material = base._mats[k]


def _so_para(l, *gs):
    """Esta luz só chega nestas peças."""
    c = bpy.data.collections.new("so_para"); [c.objects.link(o) for g in gs for o in _so_curvas(g) + ([g] if g.type == "MESH" else [])]; l.light_linking.receiver_collection = c; return l


def _tampa_fora(N, m, tudo=False):
    """O poço sem tampa. tudo = nem no chão sobra tábua."""
    m.esconder(N["tabuas"], *_pregos_boca(), *(_soltas() if tudo else _solta(PX + 0.92)))


def _tabuas_novas(N, m, *quais):
    """O poço tampado com tábuas inteiras, de través para quem olha. quais = a distância de cada uma ao centro, para o lado da câmera."""
    m.esconder(N["tabuas"], *_pregos_boca()); gr = math.degrees(math.atan2(LADO.y, LADO.x))
    for ro in quais: comp, sem, gira = {0.475: (0.82, 41, 1.5), 0.285: (1.12, 42, -1), 0.095: (1.24, 43, 0.8), -0.100: (1.22, 44, -2), -0.300: (1.06, 45, 1.2)}[ro]; p = Vector((PX, PY, 0)) + D_CAM * ro - LADO * comp / 2; m.novo(tabua(comp, 0.178, 0.034, N["tab"], None, 0.0, sem, p.x, p.y, ALT + 0.002, 0, 0, gr + gira))
    return gr


def _cor_corda(): return pano("corda", (0.42, 0.35, 0.24), 1.0, 200, 0.4)
def _corda_dentro(N, m):
    """Sem as tábuas, vê-se que a corda do balde continua para dentro do poço."""
    m.esconder(N["corda"]); m.novo(tubo([(1.42, 1.10, 0.29), (1.52, 1.28, 0.20), (1.62, 1.20, 0.036), (1.80, 1.32, 0.036), (1.66, 1.50, 0.05), (1.70, 1.60, 0.45), (1.84, 1.66, 0.645), (1.915, 1.68, 0.60), (1.945, 1.69, 0.45), (1.95, 1.69, 0.06)], 0.011, _cor_corda(), None, res=8))


def _corda_rolo(N, m):
    """A corda enrolada no chão, ao lado do balde."""
    m.esconder(N["corda"]); m.novo(tubo([(1.42, 1.10, 0.29), (1.50, 1.15, 0.17), (1.56, 1.17, 0.05)] + [(1.665 + (0.118 - 0.0012 * i) * math.cos(2.9 + i * 0.7), 1.16 + (0.118 - 0.0012 * i) * math.sin(2.9 + i * 0.7), 0.036 + 0.0011 * i) for i in range(1, 32)], 0.011, _cor_corda(), None, res=5))


def _tb(N):
    """As cinco tábuas da boca, pela ponta de cada uma: esquerda e direita da frente, esquerda e direita do meio, a inteira do fundo."""
    return [min(N["tabuas"].children, key=lambda o: abs(o.location.x - x) + abs(o.location.y - y)) for x, y in ((-0.66, -0.26), (0.66, -0.20), (-0.62, 0.02), (0.63, 0.06), (-0.68, 0.36))]


# ── força 1 ────────────────────────────────────────────────────────
def _sem_tabuas(N, m, q=0):
    """As tábuas do Olavo sumiram, e as caídas também: a boca do poço está aberta."""
    _tampa_fora(N, m, True); _corda_dentro(N, m)


def _monte(N, m, q=0):
    """Um monte de terra fresca no chão da frente, com a pá fincada."""
    x, y = 1.19, 1.93; m.esconder(N["pa"]); te = textura("terra_fresca", "dirt_floor", 0.55, (0.52, 0.43, 0.33), rel=2.6, sujeira=0.45, suj_esc=3.0, rugos=1.0); g = vazio(nome="monte"); m.novo(g); rnd = random.Random(6)

    def alto(px, py):
        a = math.atan2(py / 0.86, px); R = 0.47 * (1 + 0.15 * noise.noise((math.cos(a) * 1.4, math.sin(a) * 1.4, 5.3))); r = min(1.0, math.hypot(px, py / 0.86) / R); return 0.35 * max(0.0, math.cos(r * math.pi / 2)) ** 1.15 + (0.036 * noise.noise((px * 8, py * 8, 1.7)) + 0.016 * noise.noise((px * 23, py * 23, 4.1))) * (1 - r ** 6)

    def f(u, v): a = 2 * math.pi * u; R = 0.47 * (1 + 0.15 * noise.noise((math.cos(a) * 1.4, math.sin(a) * 1.4, 5.3))); px, py = math.cos(a) * v * R * 1.02, math.sin(a) * v * R * 0.86 * 1.02; return (x + px, y + py, 0.016 + alto(px, py) - 0.030 * v ** 10)
    grade("monte", 96, 34, f, te, g)
    for _ in range(46): a, r = rnd.uniform(0, 6.283), 0.15 + 0.42 * rnd.random() ** 0.6; px, py = math.cos(a) * r, math.sin(a) * r * 0.86; t = rnd.uniform(0.010, 0.030) * (1.2 - r); b = bola(t, x + px, y + py, 0.018 + alto(px, py) + t * 0.25, te, sx=rnd.uniform(0.9, 1.4), sy=rnd.uniform(0.8, 1.2), sz=0.75, pai=g, seg=8); b.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), 0)
    p = modelo("rusted_spade_01", x + 0.06, y + 0.02, 0.150, -30, alt=1.16, tom=1.25); p.rotation_euler = (rad(8), rad(13), rad(-30)); m.novo(p); clareia(m, p, CAM, 0.06, 1.0, alvo=(x, y, 0.8))


def folha_presa(img, y, z, larg, alt, torto=0.0):
    """Folha de papel pregada na parede de pedra da direita, com as pontas de baixo levantadas. (y, z) = o prego, no alto."""
    g = vazio(L - 0.004, y, z, -90, "folha_d"); g.rotation_euler[1] = rad(torto); grade("folha", 14, 12, lambda u, v: ((u - 0.5) * larg, -0.005 - 0.040 * (1 - v) ** 2.6 * (0.30 + 0.70 * abs(2 * u - 1) ** 1.6), (v - 1) * alt + 0.018), _tx(img), g); bola(0.010, 0, -0.012, 0, M("ferro"), sy=0.6, pai=g, seg=10); return g


def _desenhos(N, m, q=0):
    """Quatro desenhos do Davi pregados na parede de pedra: em todos há o poço, e alguém dentro dele."""
    g = vazio(nome="desenhos"); m.novo(g)
    for img, y, z, t in (("desenho_0", 1.17, 1.79, 3), ("desenho_1", 0.63, 1.76, -3), ("desenho_2", 1.13, 1.38, -2), ("desenho_3", 0.60, 1.35, 4)): folha_presa(img, y, z, 0.51, 0.374, t).parent = g
    clareia(m, g, CAM, 0.10, 1.0, alvo=(L, 0.9, 1.4))


def _lampioes(N, m, q=0):
    """Os três lampiões da parede da direita estão acesos."""
    for g in N["lampioes_l"]:
        x, y, z = g.location
        for o in filhos(g): a = o.visible_shadow; m._g(lambda o=o, a=a: setattr(o, "visible_shadow", a)); o.visible_shadow = False
        b = bola(0.028, x, y, z + 0.167, luz_mat("chama_lamp", 60, (1.0, 0.78, 0.48)), sz=1.9, seg=12); b.lightgroup = "out"; b.visible_shadow = False; m.novo(b, ponto(x - 0.36, y, z + 0.24, 3.4, "out", 0.05, (1.0, 0.76, 0.48)))


CESTO = ((0, 0, 0), (6, 0.004, -2), (13, 0.010, -4), (18, 0.014, -3), (12, 0.006, 1), (3, -0.004, 2), (0, 0, 0), (8, -0.008, 3))      # quanto levanta de um lado, quanto escorrega, quanto gira


def _cesto(N, m, q=0):
    """O cesto está de boca para baixo, e alguma coisa empurra ele por dentro: um lado levanta, treme e cai."""
    m.esconder(N["cesto"]); inc, anda, gira = CESTO[int(q) % len(CESTO)]; b = modelo("wicker_basket_01", 0, 0, 0, 0, larg=0.46, tom=1.6); bpy.context.view_layer.update(); P_ = [o.matrix_world @ w.co for o in filhos(b) if o.type == "MESH" for w in o.data.vertices]; h, d = max(p.z for p in P_), max(p.y for p in P_) - min(p.y for p in P_); rz = 14 + gira; f = Vector((-math.sin(rad(rz)), math.cos(rad(rz)), 0)); c = Vector((0.60, 1.47, 0)) + f * d / 2
    p = vazio(c.x + anda, c.y - anda, 0.016, rz, "cesto_p"); m.novo(p); p.rotation_euler[0] = rad(-inc); b.parent = p; b.location = (0, -d / 2, h); b.rotation_euler = (math.pi, 0, 0); _discreta(p)


def _foice_no_sal(m):
    f = vazio(nome="foice_cravada"); foice_forma(liso("ferro_foice_p", (0.42, 0.41, 0.40), 0.40, 0.1, brilho=0.7), madeira("cabo_foice_p", (0.34, 0.24, 0.155), (0.19, 0.13, 0.082), 2, 0.7), f, fio=liso("fio_foice_p", (0.86, 0.86, 0.84), 0.35, 0.0, brilho=0.7)); r = Euler((rad(134), 0, rad(240)))
    f.rotation_euler = r; f.location = Vector((2.16, 0.34, 0.350)) - r.to_matrix() @ Vector((0, -0.56, 1.625)); m.novo(f)                      # a ponta entra um palmo no saco de cima
    rasgo = comum._sal_monte(lambda s: Vector((2.05 + s * 0.35, 0.30 + s * 0.55, 0)), lambda s: Vector((-0.84, 0.54, 0)), 0.26, 0.075, lambda s: 1.0, 5, None); rasgo.location.z = 0.420; m.novo(rasgo)
    a = 0.30; chao = comum._sal_monte(lambda s: Vector((1.915 + a * 0.10 * math.sin(s * 9), 0.08 + s, 0)), lambda s: Vector((-1.0, 0.0, 0)), 0.52, 0.15, lambda s: 1.0, 7, None); m.novo(chao)


def _foice(N, m, q=0):
    """A foice saiu do gancho: ficou a marca dela na pedra, mais clara que o resto da parede, e ela está cravada nos sacos de sal, com o sal escorrendo do rasgo."""
    _foice_no_sal(m); m.esconder(N["foice"]); g = vazio(L - 0.0025, FY, 0, 0, "marca_foice"); m.novo(g); p = textura("pedra_limpa", "old_stone_wall", 2.1, (2.05, 1.97, 1.84), rel=1.6, sujeira=0.0); foice_forma(p, p, g, True)
    for o in filhos(g): o.visible_shadow = False


# ── força 2 ────────────────────────────────────────────────────────
def _potes_acesos(N, m, q=1.0):
    """Os potes de conserva acendem por dentro, um de cada vez, até a prateleira inteira brilhar."""
    ps = N["potes"]; n = max(1, round(q * len(ps))); ordem = random.Random(3).sample(range(len(ps)), len(ps)); lz = luz_mat("pote_luz", 3.4, (1.0, 0.82, 0.55)); niveis_ = {}
    for i in ordem[:n]:
        g = ps[i]; o = next(c for c in g.children if c.type == "MESH" and c.data.materials and c.data.materials[0].name.startswith("cons_")); a = (o.lightgroup, o.visible_diffuse, o.visible_shadow); m._g(lambda o=o, a=a: (setattr(o, "lightgroup", a[0]), setattr(o, "visible_diffuse", a[1]), setattr(o, "visible_shadow", a[2]))); m.material(o, lz); o.lightgroup = "out"; o.visible_diffuse = o.visible_shadow = False; niveis_.setdefault(round(g.location.z, 1), []).append(g)
    par = N["casca"]["E"]
    for z, gs in niveis_.items():
        for k in {round(-g.location.x * 2.2) for g in gs}:                             # uma luz larga para cada trecho da prateleira que já acendeu
            c = [g for g in gs if round(-g.location.x * 2.2) == k]; y = 2.10 - sum(g.location.x for g in c) / len(c); l = area(3.70, y, z + 0.16, 0.85 * len(c), (1, 0, -0.10), 0.34, "out", (1.0, 0.80, 0.52), 0.16); l.visible_camera = l.visible_glossy = False; m.novo(_so_para(l, N["prat"], par))
    l = area(3.78, 2.10, 0.95, 6.5 * n / len(ps), (-1, -0.15, -0.75), 1.0, "out", (1.0, 0.80, 0.52), 0.9); l.visible_camera = l.visible_glossy = False; m.novo(l)


def _foto(k, x, z, torta, y, e=0.92):
    g = vazio(x, y, z, 0, "foto_vigia"); g.rotation_euler[1] = rad(torta); g.scale = (e, 1, e); la, al = 0.250, 0.331; grade("img", 6, 8, lambda u, v: ((u - 0.5) * la, -0.005 - 0.028 * (1 - v) ** 2.4 * (0.6 + 0.4 * (u if k % 2 else 1 - u)), (v - 1) * al + 0.020), _tx("foto_%d" % (k % 12), 1.12, 0.6), g); bola(0.007, 0, -0.008, 0.002, M("ferro"), sy=0.6, pai=g, seg=8); return g


def _muitas_fotos(N, m, q=0):
    """Vinte e três fotos novas em volta das quatro da viga: um retrato para cada vigia, todos de costas. O lugar vazio continua vazio."""
    g = vazio(nome="muitas_fotos"); m.novo(g); k = 0; rnd = random.Random(12); w = P - 0.006
    for y, z, xs in ((w, 1.960, (1.06, 1.33, 1.60, 1.87, 2.14, 2.41, 2.68, 2.95)), (P - 0.182, VIGA_Z + 0.045, (0.655, 1.19, 1.73, 2.27, 2.81, 3.37)), (w, 1.215, (0.66, 0.92, 1.18, 1.44, 2.02, 2.28, 2.54, 2.80, 3.33))):
        for x in xs: _foto(k * 5, x + rnd.uniform(-0.008, 0.008), z + rnd.uniform(-0.012, 0.008), rnd.uniform(-3.2, 3.2), y).parent = g; k += 1


PUXA = (((1.42, 1.10, 0.012), 0), ((1.47, 1.25, 0.016), 9), ((1.525, 1.40, 0.020), 13), ((1.560, 1.545, 0.045), 5), ((1.555, 1.555, 0.30), 1), ((1.68, 1.615, 0.725), 70), ((1.99, 1.69, 0.67), 128), None)      # onde o balde está em cada quadro e quanto tombou na direção do poço


def _puxada(N, m, q=0.0):
    """A corda estica sozinha e entra no poço; o balde vai atrás, sobe pela pedra, vira na beira e cai lá dentro."""
    k = int(round(q * 7)); m.esconder(N["corda"], N["balde"])
    if k >= 4: a = (0.40, 1, 1, 0.22)[k - 4]; tb = _tb(N); m.mover(tb[2], giro=(0, -36 * a, 0)); m.mover(tb[0], (-0.02 * a, -0.11 * a, 0), (0, 0, 7 * a))      # as tábuas dão passagem
    if PUXA[k] is None: return
    (x, y, z), inc = PUXA[k]; al = Vector((1.84, 1.66, 0) if k < 3 else (PX, PY, 0)) - Vector((x, y, 0)); b = vazio(x, y, z, math.degrees(math.atan2(al.y, al.x)) - 90, "balde_p"); b.rotation_euler[0] = rad(-inc); m.novo(b); modelo("wooden_bucket_01", 0, 0, 0, 40, alt=0.30, pai=b, tom=0.9); bpy.context.view_layer.update(); a = b.matrix_world @ Vector((0, 0, 0.283)); reto = lambda p, r, n=5: [tuple(Vector(p).lerp(Vector(r), i / n)) for i in range(n + 1)]
    pts = reto(a, (1.835, 1.660, 0.632)) + [(1.905, 1.68, 0.60)] + reto((1.945, 1.69, 0.50), (1.95, 1.69, 0.06), 3) if k < 5 else reto(a, (a.x + 0.05, a.y + 0.01, max(0.10, a.z - 0.16)), 2) + reto((a.x + 0.055, a.y + 0.01, a.z - 0.24), (a.x + 0.06, a.y + 0.01, 0.05), 3); c = tubo(pts, 0.011, _cor_corda(), None, res=4); m.novo(c); _discreta(b, c)


def raiz(pts, r0, r1, mat, pai):
    """Raiz que afina de r0 a r1 pelo caminho pts."""
    o = tubo(pts, r0, mat, pai, "raiz", res=5); n = len(pts) - 1
    for i, p in enumerate(o.data.splines[0].points): p.radius = 1 - (1 - r1 / r0) * (i / n) ** 0.85
    return o


def _raizes(N, m, q=0):
    """Raízes grossas furam o teto em cima do poço, se torcem juntas e descem até a água; quatro delas passam por cima da beira e se agarram no chão."""
    _tampa_fora(N, m); _corda_rolo(N, m); g = vazio(nome="raizes"); m.novo(g); rnd = random.Random(9); mt = madeira("raiz_po", (0.36, 0.265, 0.175), (0.155, 0.108, 0.066), 2, 0.85); cx, cy = PX + 0.035, PY + 0.03
    for i in range(10):
        a0 = 2 * math.pi * i / 10 + rnd.uniform(-0.3, 0.3); p0 = rnd.uniform(0.20, 0.60); r0 = (0.052, 0.034, 0.044, 0.028, 0.048)[i % 5]; gi = rnd.choice((-1, 1)) * rnd.uniform(0.9, 2.2); f1, f2, am = rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0.045, 0.085); fim = rnd.uniform(0.02, 0.10); pts = []
        for j in range(20): t = j / 19; z = H + 0.02 - (H + 0.02 - fim) * t; k = min(1.0, t / 0.62); ro = p0 * (1 - k) ** 1.15 + (0.035 + 0.075 * (i % 3) / 2) * k; a = a0 + gi * t; w = am * (1 - 0.45 * k) * min(1.0, 5 * t); pts.append((cx + ro * math.cos(a) + w * math.sin(12 * t + f1), cy + ro * math.sin(a) + w * math.sin(14 * t + f2), z))
        raiz(pts, r0, 0.011, mt, g)
        for _ in range(5): j = rnd.randint(2, 11); x, y, z = pts[j]; b = rnd.uniform(0, 6.283); c = rnd.uniform(0.07, 0.17); d = rnd.uniform(0.20, 0.50); raiz([(x, y, z), (x + c * 0.6 * math.cos(b), y + c * 0.6 * math.sin(b), z - d * 0.10), (x + c * math.cos(b), y + c * math.sin(b), z - d * 0.45), (x + c * 0.75 * math.cos(b + 0.5), y + c * 0.75 * math.sin(b + 0.5), z - d * 0.75), (x + c * 0.9 * math.cos(b + 0.9), y + c * 0.9 * math.sin(b + 0.9), z - d)], rnd.uniform(0.008, 0.013), 0.002, mt, g)
    for ang, r0, f1 in ((153, 0.030, 0.4), (199, 0.036, 2.0), (243, 0.033, 3.9), (285, 0.028, 5.1)): raiz([(cx + ro * math.cos(rad(ang) + 0.13 * math.sin(1.25 * j + f1)), cy + ro * math.sin(rad(ang) + 0.13 * math.sin(1.25 * j + f1)), z) for j, (ro, z) in enumerate(((0.03, 1.42), (0.06, 1.18), (0.15, 0.96), (0.32, 0.79), (0.48, 0.685), (0.60, 0.670), (0.695, 0.640), (0.695, 0.500), (0.678, 0.330), (0.680, 0.170), (0.715, 0.055), (0.800, 0.034), (0.890, 0.030), (0.970, 0.026)))], r0, 0.006, mt, g)
    te = textura("terra_fresca", "dirt_floor", 0.55, (0.52, 0.43, 0.33), rel=2.6, sujeira=0.45, suj_esc=3.0, rugos=1.0); [bola(rnd.uniform(0.010, 0.026), PX + 0.86 * math.cos(a) * k, PY + 0.86 * math.sin(a) * k, 0.030, te, sz=0.7, pai=g, seg=8) for a, k in ((rnd.uniform(3.9, 5.4), rnd.uniform(0.86, 1.15)) for _ in range(14))]; _claro(filhos(g), 0.30, (cx, cy, 1.1)); _discreta(g)


def _santos(N, m, q=0):
    """Seis santos de gesso, de mãos postas, em fila na frente do poço: o resplendor está no lugar, a cabeça não."""
    m.esconder(N["balde"], N["corda"], *_solta(PX - 0.98)); g = vazio(nome="santos"); m.novo(g); ge = liso("gesso_q", (0.66, 0.64, 0.58), 0.9, brilho=0.1); ma = liso("manto_s", (0.13, 0.19, 0.34), 0.5); ou = liso("ouro_s", (0.86, 0.68, 0.32), 0.40, 0.1, brilho=0.6); c = Vector((PX, PY, 0)) + D_CAM * 1.02; rnd = random.Random(4)
    for k in range(6):
        p = c + LADO * (k - 2.5) * 0.234 + D_CAM * rnd.uniform(-0.012, 0.012); s = santa(p.x, p.y, 0.024, olha_camera(CAM, p.x, p.y) + rnd.uniform(-9, 9), (0.62, 0.56, 0.66, 0.58, 0.64, 0.55)[k], g, False); bola(1.0, 0, 0.002, 0.177, ma, 0.0310, 0.0190, 0.0135, s, seg=20)
        for l in (-1, 1): tubo([(l * 0.026, 0.002, 0.174), (l * 0.036, -0.008, 0.152), (l * 0.027, -0.030, 0.130), (l * 0.006, -0.038, 0.138)], 0.0088, ma, s, res=4)
        torno([(0.0130, 0.182), (0.0105, 0.190), (0.0108, 0.1985), (0.0088, 0.2020), (0.0070, 0.1975), (0.001, 0.1965)], 0, 0, 0, ge, 18, s, ry=(6, -9, 4, -5, 10, -4)[k]); tingir(s, (1.0, 1.7, 0.75, 1.35, 0.9, 1.9)[k])
        tubo([(0.0285 * math.cos(a), 0.012, 0.2285 + 0.0285 * math.sin(a)) for a in (2 * math.pi * j / 20 for j in range(20))], 0.0019, ou, s, ciclico=True, res=3); tubo([(0, 0.019, 0.160), (0, 0.016, 0.185), (0, 0.012, 0.202)], 0.0014, ou, s, res=3)
        for j in range(12): a = 2 * math.pi * (j + 0.5) / 12; tubo([((0.0285 + e) * math.cos(a), 0.012, 0.2285 + (0.0285 + e) * math.sin(a)) for e in (0, 0.0045, 0.009)], 0.0013, ou, s, res=2)
    _claro(filhos(g), 0.18, (c.x, c.y, 0.3)); _discreta(g)


ESC = (0.92, 1.56, 1.66, 2.72)                                                          # o vão da escada no chão: x de começo e fim, y de um lado e do outro


def _escadaria(N, m, q=0):
    """Uma escada de pedra que desce, no chão onde não havia nada: os degraus vêm do lado do altar e somem no escuro, por baixo de quem olha."""
    import bmesh
    x0, x1, y0, y1 = ESC; ch = bpy.data.objects["chao"]; m.esconder(ch, N["casca"]["piso"], *_solta(PX - 0.98)); me = ch.data.copy(); o = bpy.data.objects.new("chao_vao", me); bpy.context.scene.collection.objects.link(o); m.novo(o); bm = bmesh.new(); bm.from_mesh(me); f = 0.035; bmesh.ops.delete(bm, geom=[k for k in bm.faces if (lambda c: x0 - f < c.x < x1 + f and y0 - f < c.y < y1 + f)(k.calc_center_median())], context="FACES"); bm.to_mesh(me); bm.free()
    g = vazio(nome="escadaria"); m.novo(g); pd = base._mats["pedra_po"]; pc = textura("pedra_poco", "stone_wall_04", 1.1, (0.92, 0.88, 0.80), rel=1.8, sujeira=0.45, suj_esc=1.6, mundo=False); tx = lambda n, k: textura(n, "damaged_plaster", 1.3, (0.80 * k, 0.76 * k, 0.67 * k), rel=1.0, sujeira=0.35, suj_esc=2.2, mundo=False); piso_, quina, es = tx("degrau_po", 0.85), tx("degrau_qn", 1.45), tx("degrau_esc", 0.30); xc, lg = (x0 + x1) / 2, x1 - x0; ru, su = 0.158, 0.165; y2 = y1 - 10 * ru - 0.04; ym, cy = (y1 + y2) / 2, y1 - y2 + 0.1
    claros = [caixa(0.10, cy, 1.9, x0 - 0.05, ym, -1.9, pd, 0, pai=g), caixa(0.10, cy, 1.9, x1 + 0.05, ym, -1.9, pd, 0, pai=g), caixa(lg + 0.2, 0.10, 0.60, xc, y1 + 0.05, -0.60, pd, 0, pai=g), caixa(lg, 0.14, 0.20, xc, y0 - 0.07, -0.20, pc, 0.014, pai=g)]; caixa(lg + 0.2, 0.05, 1.9, xc, y2, -1.9, M("breu"), 0, pai=g); caixa(lg + 0.2, y0 - y2, 0.05, xc, (y0 + y2) / 2 - 0.10, -0.21, pd, 0, pai=g); rnd = random.Random(2)
    for k in range(10):
        t = -0.070 - su * k; yf = y1 - ru * (k + 1); d = caixa(lg, ru + 0.030, 0.60, xc, yf + ru / 2 + 0.015, t - 0.60, piso_ if k < 5 else es, 0.010, pai=g)
        if k < 5: claros += [d, caixa(lg - 0.004, 0.034, 0.026, xc, yf + 0.010, t - 0.022, quina, 0.007, pai=g, ry=rnd.uniform(-0.3, 0.3))]      # a quina gasta de cada degrau é mais clara
    for a, b, n, fixo, ao_x in ((y0 - 0.11, y1 + 0.11, 7, x0 - 0.055, 0), (y0 - 0.11, y1 + 0.11, 7, x1 + 0.055, 0), (x0, x1, 4, y0 - 0.055, 1), (x0, x1, 4, y1 + 0.055, 1)):      # a moldura, da mesma pedra do poço
        for k in range(n): c = (b - a) / n; p = a + c * (k + 0.5); h = 0.036 + rnd.uniform(0, 0.008); claros.append(caixa(*((c - 0.007, 0.112) if ao_x else (0.112, c - 0.007)), h + 0.05, p if ao_x else fixo, fixo if ao_x else p, -0.05, pc, 0.013, pai=g))
    _luz_em(m, claros, 0.17, (xc, 2.35, -0.25))


def _sua_mesa(N, m, q=0):
    """A sua mesa da guarita no meio do porão: o monitor ligado mostra este poço, e a cadeira está virada para ele."""
    import exterior
    m.esconder(*_solta(PX - 0.98)); x, y, rz = 1.22, 2.12, -20; g = vazio(x, y, 0.020, rz, "mesa_g"); m.novo(g); md = textura("mesa_gp", "brown_planks_03", 1.3, (0.66, 0.54, 0.43), rel=0.5, sujeira=0.35, mundo=False); caixa(0.96, 0.55, 0.035, 0, 0, 0.705, md, 0.004, pai=g); [caixa(0.90, 0.02, 0.09, 0, s * 0.245, 0.614, md, 0.003, pai=g) for s in (-1, 1)]; [caixa(0.05, 0.05, 0.705, sx * 0.445, sy * 0.240, 0, md, 0.004, pai=g) for sx in (-1, 1) for sy in (-1, 1)]
    mo, t = exterior.monitor_tubo(0.10, -0.045, 0.741, 4, g); t.data.materials[0] = tela_acesa(IMG("monitor"), 1.7); t.lightgroup = "out"
    for o in filhos(mo):
        if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("led"): o.lightgroup = "out"
    modelo("vintage_radio_transceiver", -0.285, -0.02, 0.741, 9, larg=0.32, pai=g); l_ = modelo("desk_lamp_arm_01", 0.405, 0.10, 0.741, -30, alt=0.42, pai=g); torno([(0.034, 0), (0.038, 0.085), (0.035, 0.085), (0.031, 0.012), (0.001, 0.012)], 0.385, -0.17, 0.741, M("louca"), 22, g)
    cx, cy = 1.17, 1.49; c = exterior.cadeira({}, cx, cy, math.degrees(math.atan2(PX - cx, cy - PY)), False); c.location.z = 0.020; m.novo(c); clareia(m, g, CAM, 0.05, 1.0, alvo=(x, y, 0.7)); clareia(m, c, CAM, 0.10, 1.0, alvo=(cx, cy, 0.6))
    f = Vector((math.sin(rad(rz + 4)), -math.cos(rad(rz + 4)), 0)); p = Vector((x, y, 0)) + f * 0.30 + Vector((0.09, -0.03, 0.98)); l = area(p.x, p.y, p.z, 2.6, (f.x, f.y, -0.35), 0.30, "out", (0.80, 0.88, 1.0)); l.visible_camera = l.visible_glossy = False; m.novo(l)


def _sapo(N, m, q=0):
    """Um sapo enorme, de boca costurada, sentado na beira do poço, em cima das tábuas. A papada enche e esvazia."""
    _tabuas_novas(N, m, 0.475, 0.285, 0.095, -0.100, -0.300); _corda_rolo(N, m); p = Vector((PX, PY, 0)) + D_CAM * 0.175; g = figura("por_sapo", p.x, p.y, ALT + 0.036, olha_camera(CAM, p.x, p.y) + 8, int(round(q))); g.scale = (1.3,) * 3; m.novo(g); _claro(filhos(g), 0.26, (p.x, p.y, ALT + 0.2)); _discreta(g)


def _ceu(N, m, q=0):
    """O poço está cheio até a boca, e a água reflete um céu de dia, com sol, nuvens e pássaros."""
    _tampa_fora(N, m); m.esconder(N["corda"]); _corda_rolo(N, m); r, n, k = 0.480, 64, 12; mt = tela_acesa(IMG("ceu"), 0.80); next(b for b in mt.node_tree.nodes if b.type == "BSDF_PRINCIPLED").inputs["Roughness"].default_value = 0.10; V, uv, F = [(0, 0, 0)], [(0.5, 0.5)], []; giro = math.atan2(D_CAM.y, D_CAM.x) + math.pi / 2
    for j in range(1, k + 1):
        for i in range(n): a = 2 * math.pi * i / n; d = r * j / k; x, y = d * math.cos(a), d * math.sin(a); V.append((x, y, 0.0016 * math.sin(d * 60) * (1 - j / k))); c, s = math.cos(-giro), math.sin(-giro); uv.append((0.5 + 0.485 * (x * c - y * s) / r, 0.5 + 0.485 * (x * s + y * c) / r))
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + (j - 1) * n + i, 1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j - 1) * n + (i + 1) % n) for j in range(1, k) for i in range(n)]; o = malha("ceu_agua", V, F, mt, True, None, uv); o.location = (PX, PY, ALT - 0.034); o.lightgroup = "out"; o.visible_diffuse = False; m.novo(o)
    l = area(PX, PY, ALT - 0.02, 2.4, (0, 0, 1), 0.85, "out", (0.85, 0.92, 1.0)); l.data.shape = "DISK"; l.visible_camera = l.visible_glossy = False; m.novo(_so_para(l, N["poco"], bpy.data.objects["alcapao"]))


def marfim():
    """Dente de verdade: claro e liso, mais escuro perto da raiz."""
    if "marfim_po" in base._mats: return base._mats["marfim_po"]
    mt, nt, nos, li, b = base.novo_mat("marfim_po"); sp = nos.new("ShaderNodeSeparateXYZ"); li.new(nos.new("ShaderNodeTexCoord").outputs["Object"], sp.inputs[0]); c = base.rampa(nt, sp.outputs["Z"], 0.02, 0.14, (0.44, 0.34, 0.20), (0.93, 0.89, 0.78)); c = base.mistura(nt, c, base.rampa(nt, base.ruido(nt, base.coord(nt, "Object", (55, 55, 5)), 1.0, 4, 0.6), 0.36, 0.64, (0.84, 0.79, 0.70), (1, 1, 1)), 0.8); li.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.26; b.inputs["Specular IOR Level"].default_value = 0.5; base._mats["marfim_po"] = mt; return mt


def dente(w, t, h, tipo, mat, pai, semente=1):
    """Um dente de pé, a raiz em z = 0: estreito no colo, largo na coroa. w = largura, t = grossura; tipo: i de cortar, c canino, m de moer."""
    e = semente * 2.3; fino = {"i": 0.55, "c": 0.40, "m": 0.05}[tipo]; expo = 3.6 if tipo == "m" else 2.7; colo, onde = (0.76, 0.55) if tipo == "m" else (0.60, 0.78)

    def f(u, v):
        a = 2 * math.pi * u; c, s = math.cos(a), math.sin(a); k = (abs(c) ** expo + abs(s) ** expo) ** (-1 / expo); ex, ey = c * k, s * k
        if v < 0.66: j = v / 0.66; la = colo + (1 - colo) * math.sin(math.pi / 2 * min(1.0, j / onde)); return (ex * w / 2 * la * (1 + 0.02 * noise.noise((ex * 2, j * 3, e))), ey * t / 2 * (0.82 + 0.18 * math.sin(math.pi * min(1.0, j / 0.8))) * (1 - fino * j ** 1.3), h * 0.86 * j)
        j = (v - 0.66) / 0.34; q = 1 - j; px, py = ex * w / 2 * q, ey * t / 2 * 0.95 * (1 - fino) * q; z = h * (0.86 + 0.14 * math.sqrt(max(0.0, 1 - q ** 3)))
        if tipo == "c": z = h * (0.86 + 0.30 * j ** 0.8)
        if tipo == "m": z = h * (0.86 + 0.06 * math.sqrt(max(0.0, 1 - q ** 4)) + 0.15 * abs(math.sin(math.pi * px / (w * 0.54))) * abs(math.sin(math.pi * py / (t * 0.54))) * (1 - q ** 6))
        return (px, py, z)
    return grade("dente", 44, 30, f, mat, pai)


def _dentes(N, m, q=0):
    """As pedras da beirada viraram dentes de gente: os de cortar na frente, os de moer atrás. O poço é uma boca aberta."""
    _tampa_fora(N, m); _corda_rolo(N, m); m.esconder(*[o for o in N["poco"].children if o.name.startswith("caixa") and o.location.z > ALT * 0.7]); g = vazio(PX, PY, 0, 0, "dentes_p"); m.novo(g); mf = marfim(); frente = math.degrees(math.atan2(D_CAM.y, D_CAM.x)); n = 16; rnd = random.Random(8)
    for k in range(n):
        d = (k - (n - 1) / 2) * 360 / n; ad = abs(d); tp, w, t, h = ("i", 0.206, 0.135, 0.330) if ad < 40 else (("c", 0.194, 0.150, 0.315) if ad < 60 else (("m", 0.200, 0.168, 0.270) if ad < 110 else ("m", 0.206, 0.180, 0.255))); a = rad(frente + d); e = vazio(0.545 * math.cos(a), 0.545 * math.sin(a), 0.425, frente + d + 90 + rnd.uniform(-4, 4), "dente_e", g); e.rotation_euler[0] = rad(rnd.uniform(0, 6)); e.rotation_euler[1] = rad(rnd.uniform(-3, 3)); dente(w, t, h * rnd.uniform(0.95, 1.05), tp, mf, e, k)
    _claro(filhos(g), 0.13, (PX, PY, 0.6)); _discreta(g)


# ── força 3 ────────────────────────────────────────────────────────
def gola_pedra(y, z, ry, rz, mat, pai, sobe=0.034, abre=1.55, semente=1):
    """A pedra que abraça o que sai da parede da direita: um lábio irregular em volta de uma oval, da mesma textura da parede."""
    e = semente * 4.1

    def f(u, v):
        a = 2 * math.pi * u; k = 0.86 + (abre - 0.86) * v; r = 1 + 0.10 * noise.noise((math.cos(a) * 1.8, math.sin(a) * 1.8, e)) * v; alto = sobe * (math.sin(math.pi * min(1.0, v / 0.50) / 2) if v < 0.28 else max(0.0, math.cos(math.pi / 2 * (v - 0.28) / 0.72)) ** 1.2 * math.sin(math.pi * 0.28)) * (1 + 0.45 * noise.noise((math.cos(a) * 2.6, math.sin(a) * 2.6, e + v * 1.5))); return (L + 0.012 * (1 - min(1.0, v / 0.12)) - alto + 0.004 * v ** 6, y + math.sin(a) * ry * k * r, z + math.cos(a) * rz * k * r)
    return grade("gola_p", 60, 16, f, mat, pai)


def _emparedado(N, m, q=0):
    """Alguém preso dentro da parede de pedra: só o rosto, de olhos abertos, e as duas mãos do lado de fora."""
    y, z, e = 0.92, 1.45, 1.22; g = figura("por_emparedado", L - 0.045 * e, y, z, -90, 0); g.scale = (e,) * 3; m.novo(g); pd = base._mats["pedra_po"]; h = vazio(nome="gola"); m.novo(h); gola_pedra(y, z - 0.032 * e, 0.080 * e, 0.112 * e, pd, h, 0.040, 1.50, 1)
    for s, dy, dz in ((1, -0.27, -0.135), (-1, 0.255, -0.345)): gola_pedra(y + dy * e, z + dz * e, 0.040 * e, 0.036 * e, pd, h, 0.030, 1.9, 2 + s)
    rnd = random.Random(3); [bola(rnd.uniform(0.012, 0.030), L - rnd.uniform(0.04, 0.24), y + rnd.uniform(-0.42, 0.40), 0.030, pd, sx=1.3, sy=rnd.uniform(0.8, 1.2), sz=0.7, pai=h, seg=8) for _ in range(16)]; clareia(m, g, CAM, 0.24, 1.0, alvo=(L, y, z))


def _guardados(N, m, q=0):
    """Cinco Lavadores encostados na parede do fundo, dos dois lados do altar: duros, de cabeça baixa, guardados como vassouras."""
    m.esconder(N["barril"], N["pa"])
    for x, y, rz, v, inc, lz, tom in ((0.26, 3.30, 5, 1, 7.0, 0.10, 1), (0.78, 3.32, -3, 0, 6.5, 0.10, 1), (2.76, 3.31, -5, 2, 7.0, 0.0, 0.75), (3.30, 3.33, 4, 1, 6.0, 0.0, 0.42), (3.84, 3.30, -2, 0, 7.5, 0.0, 0.55)):
        g = figura("por_guardado", x, y, 0.022, rz, v); g.rotation_euler[0] = rad(-inc); m.novo(g)
        if lz: clareia(m, g, CAM, lz, 1.0, alvo=(x, y, 1.2))
        else: tingir(g, tom)                                                            # estes três estão bem na frente do lampião da equipe


def _pesca(N, m, q=0):
    """1920: Joaquim, que fez a casa em cima do poço, sentado na beira com as pernas para dentro, pescando. A linha desce no escuro, e alguma coisa puxa."""
    _tampa_fora(N, m); _corda_dentro(N, m); x, y = 1.932, 2.078; g = figura("por_pescador", x, y, ALT, math.degrees(math.atan2(PX - x, y - PY)), int(q)); m.novo(g); fio = [o for o in filhos(g) if o.type == "CURVE"]; _claro([o for o in filhos(g) if o not in fio], 0.12, (x, y, 1.1)); _claro(fio, 0.45, (PX, PY, 1.1)); _discreta(g)


def _empurra(N, m, q=0.0):
    """Duas mãos compridas saem do escuro do poço e empurram a tábua da frente por baixo: ela sobe torta, devagar, e torna a baixar."""
    k = suave_(q); gr = _tabuas_novas(N, m, 0.095, -0.100, -0.300); _corda_rolo(N, m); c = Vector((PX, PY, 0)) + D_CAM * 0.285 - LADO * 0.56; t = tabua(1.12, 0.178, 0.034, N["tab"], None, 0.0, 42, c.x, c.y, ALT + 0.002 + 0.20 * k - 0.56 * math.sin(rad(9 * k)), -25 * k, -9 * k, gr - 1); m.novo(t)
    p = Vector((PX, PY, 0)) + D_CAM * 0.30; g = figura("bracos_poco", p.x, p.y, -0.575 + 0.265 * k, -54); g.scale = (1.08,) * 3; m.novo(g); _claro(filhos(g), 0.28, (p.x, p.y, 0.7)); _discreta(g, t)


suave_ = lambda t: (lambda k: k * k * (3 - 2 * k))(max(0.0, min(1.0, t)))

PODE = [("por_sapo", "tabua"), ("por_sapo", "poco"), ("por_pescador", "poco"), ("por_pescador", "chao"), ("por_emparedado", "parede_E"), ("por_emparedado", "gola"), ("gola", "parede_E"), ("por_guardado", "chao"), ("por_guardado", "caixa"), ("bracos_poco", "tabuas"), ("bracos_poco", "chao"), ("bracos_poco", "piso"), ("bracos_poco", "poco"), ("monte", "chao"), ("rusted_spade_01", "monte"), ("raizes", "poco"), ("raizes", "caixa"), ("raizes", "alcapao"), ("dentes_p", "poco"), ("lampioes", "parede_E"), ("gancho_foice", "foice"), ("sacos", "chao"), ("mesa_g", "chao"), ("cadeira_gua", "chao"), ("santos", "chao")]
ANOM = {"por_sem_tabuas": _sem_tabuas, "por_monte": _monte, "por_desenhos": _desenhos, "por_lampioes": _lampioes, "por_cesto": _cesto, "por_foice": _foice, "por_potes_acesos": _potes_acesos, "por_muitas_fotos": _muitas_fotos, "por_corda": _puxada, "por_raizes": _raizes, "por_santos": _santos, "por_escadaria": _escadaria, "por_sua_mesa": _sua_mesa, "por_sapo": _sapo, "por_ceu": _ceu,
        "por_dentes": _dentes, "por_emparedado": _emparedado, "por_guardados": _guardados, "por_pesca": _pesca, "por_empurra": _empurra}
NOITES = {k: [3] for k in ANOM}
QUADROS = {"por_cesto": [0, 1, 2, 3, 4, 5, 6, 7], "por_potes_acesos": [0.06, 0.24, 0.42, 0.6, 0.8, 1.0], "por_corda": [k / 7 for k in range(8)], "por_sapo": [0, 1, 2, 3, 4], "por_pesca": [0, 1, 2, 3, 4, 5], "por_empurra": [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]}
