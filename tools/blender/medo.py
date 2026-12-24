"""Rodada 5: as aparições que ficam paradas e os roubos. Peças que mais de um cômodo usa.
Nada aqui pula na tela: cada coisa fica onde está até alguém reportar e limpar."""
import numpy as np
from mobilia import *


def buraco_chao(m, x, y, rx, ry, eixo="Y", longe=(0, -1), z=0.0, semente=1, larg=0.115, c1=(0.26, 0.19, 0.13), c2=(0.15, 0.10, 0.07)):
    """O assoalho cedeu: fundo negro, a beira quebrada na linha das tábuas, a grossura do piso aparecendo do lado de lá e as tábuas arrancadas para fora.
    eixo = para onde correm as tábuas; longe = a direção que se afasta da câmera."""
    rnd = random.Random(semente); g = vazio(x, y, z, 0 if eixo == "Y" else -90, "buraco"); a, b = (rx, ry) if eixo == "Y" else (ry, rx); lado = 1 if (longe[1] if eixo == "Y" else longe[0]) > 0 else -1
    fundo = liso("fundo_buraco", (0.0012, 0.0011, 0.001), 1.0, brilho=0.0); corte = liso("corte_tabua", (0.40, 0.29, 0.19), 0.9, brilho=0.1); tab = madeira("tabua_q", c1, c2, 1, 0.8); n = max(3, round(2 * a / larg)); w = 2 * a / n; V, F = [], []; Vc, Fc = [], []
    for k in range(n):
        u = -a + w * (k + 0.5); meia = b * math.sqrt(max(0.05, 1 - (u / a) ** 2)); fim = {}
        for s in (-1, 1):
            q = s * meia * rnd.uniform(0.86, 1.10); solta = rnd.random() < (0.62 if s == lado else 0.40); comp = rnd.uniform(0.24, 0.46)
            if solta:                                                                  # a tábua levantou pela ponta quebrada e continua presa do lado de fora
                h = vazio(u, q + s * comp, 0.004, 0, "tabua_solta", g); h.rotation_euler[0] = -s * rad(rnd.uniform(15, 44)); caixa(w * 0.93, comp, 0.022, 0, -s * comp / 2, 0, tab, 0.003, pai=h); [caixa(w * rnd.uniform(0.10, 0.24), rnd.uniform(0.05, 0.13), 0.016, w * p, -s * (comp + 0.03), 0.002, tab, 0.002, pai=h, rz=rnd.uniform(-9, 9)) for p in (-0.30, 0.02, 0.31)]; fim[s] = [q + s * comp * 0.96] * 4
            else: fim[s] = [q + rnd.uniform(-0.035, 0.035) for _ in range(4)]
            if not solta and s == lado:
                i0 = len(Vc); xs = [u - w / 2 + w * p / 3 for p in range(4)]; Vc += [(xx, yy, 0.0042) for xx, yy in zip(xs, fim[s])] + [(xx, yy - s * rnd.uniform(0.035, 0.050), 0.0042) for xx, yy in zip(xs, fim[s])]; Fc += [(i0 + p, i0 + p + 1, i0 + p + 5, i0 + p + 4) for p in range(3)]
        i0 = len(V); xs = [u - w / 2 + w * p / 3 for p in range(4)]; V += [(xx, yy, 0.0034) for xx, yy in zip(xs, fim[-1])] + [(xx, yy, 0.0034) for xx, yy in zip(xs, fim[1])]; F += [(i0 + p, i0 + p + 1, i0 + p + 5, i0 + p + 4) for p in range(3)]
    malha("fundo", V, F, fundo, False, g)
    if Vc: malha("corte", Vc, Fc, corte, False, g)
    for _ in range(9): t = rnd.uniform(0, 6.283); d = rnd.uniform(1.25, 1.7); caixa(rnd.uniform(0.012, 0.035), rnd.uniform(0.08, 0.20), 0.012, a * d * math.cos(t), b * d * math.sin(t), 0.004, tab, 0.002, rz=rnd.uniform(0, 180), pai=g)
    m.novo(g); return g


def abre_tapete(m, o, y0, y1, folga=0.03):
    """Tira do tapete o pedaço entre y0 e y1 (o buraco levou junto)."""
    import bmesh
    if o.type != "MESH": return [abre_tapete(m, p, y0, y1, folga) for p in filhos(o) if p.type == "MESH"]      # o tapete é um grupo com o pano dentro
    m.esconder(o); c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); c.hide_render = False; w = c.matrix_world; rnd = random.Random(5); b = bmesh.new(); b.from_mesh(c.data)
    bmesh.ops.delete(b, geom=[v for v in b.verts if y0 - folga * rnd.random() < (w @ v.co).y < y1 + folga * rnd.random()], context="VERTS"); b.to_mesh(c.data); b.free(); m.novo(c); return c


def pano_em_cima(m, g, cx, cy, larg, comp, rz=0, mat=None, folga=0.007, cai=0.17, queda=2.4, n=46, bico=0.010):
    """Um pano largado em cima de g (a toalhinha no rosto de um morto): assenta no que encontra embaixo e cai dos lados."""
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update(); dep = bpy.context.evaluated_depsgraph_get(); V, F = [], []
    for o in filhos(g):
        if o.type != "MESH" or o.hide_render: continue
        e = o.evaluated_get(dep); k = len(V); V += [e.matrix_world @ v.co for v in e.data.vertices]; F += [[k + i for i in p.vertices] for p in e.data.polygons]
    bv = BVHTree.FromPolygons(V, F); c, s = math.cos(rad(rz)), math.sin(rad(rz)); du, dv = larg / n, comp / n; Z = np.full((n + 1, n + 1), -9.0); X = np.zeros((n + 1, n + 1, 2))
    for i in range(n + 1):
        for j in range(n + 1):
            a, b = (i / n - 0.5) * larg, (j / n - 0.5) * comp; X[i, j] = (cx + a * c - b * s, cy + a * s + b * c); h = bv.ray_cast(Vector((X[i, j, 0], X[i, j, 1], 4.0)), Vector((0, 0, -1)))[0]; Z[i, j] = h.z + folga if h else -9.0
    base = Z.copy(); Z = np.maximum(Z, Z.max() - cai)
    for _ in range(n):                                                                 # pano não despenca: a inclinação tem limite
        for ax, d in ((0, du), (1, dv)):
            for sinal in (1, -1): W = np.roll(Z, sinal, ax) - queda * d; idx = [slice(None)] * 2; idx[ax] = 0 if sinal == 1 else -1; W[tuple(idx)] = -9.0; Z = np.maximum(Z, W)
    for _ in range(4): Q = np.pad(Z, 1, mode="edge"); Z = np.maximum(base, (Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:] + 2 * Z) / 6)

    def p(u, v):
        i, j = min(n, round(u * n)), min(n, round(v * n)); x, y = X[i, j]; b = bico * abs(math.sin((u if v in (0, 1) else v) * math.pi * 7)) if u in (0, 1) or v in (0, 1) else 0.0; return (x + (x - cx) * b * 6, y + (y - cy) * b * 6, Z[i, j] - b)
    o = grade("pano_em_cima", n, n, p, mat or pano("croche_b", (0.74, 0.72, 0.66), 0.9, 60, 0.12), None, 0.004); m.novo(o); return o


def escurece(g, k=0.5, so=None):
    """A figura absorve mais luz: perto de uma lâmpada, camisola e pele claras estouram em branco e o rosto some. k multiplica a cor de cada material dela."""
    feitos = {}
    for o in filhos(g):
        if o.type not in CORPO or (so and not any(q in o.name for q in so)): continue
        for sl in o.material_slots:
            mt = sl.material
            if not mt or not mt.use_nodes: continue
            if mt.name not in feitos:
                c = mt.copy(); feitos[mt.name] = c; nt = c.node_tree
                for no in list(nt.nodes):
                    if no.type != "BSDF_PRINCIPLED": continue
                    e = no.inputs["Base Color"]
                    if e.is_linked:
                        x = nt.nodes.new("ShaderNodeMixRGB"); x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1.0; x.inputs[2].default_value = (k, k, k, 1); nt.links.new(e.links[0].from_socket, x.inputs[1]); nt.links.new(x.outputs[0], e)
                    else: e.default_value = [q * k for q in e.default_value[:3]] + [1]
                    no.inputs["Specular IOR Level"].default_value *= k                    # o cabelo também para de brilhar em riscos brancos
            sl.link = "OBJECT"; sl.material = feitos[mt.name]
    return g


def facho(m, de, para, energia=70, abertura=34, grupo="out"):
    """A luz da lanterna de quem está roubando."""
    l = foco(*de, energia, para, abertura, grupo); m.novo(l); return l


def gaveta(x, y, z, w, d, h, mat, rz=0, rx=0, pai=None):
    """Gaveta solta, aberta em cima (frente = −Y)."""
    g = vazio(x, y, z, rz, "gaveta", pai); g.rotation_euler[0] = rad(rx); caixa(w, d, 0.008, 0, 0, 0, mat, 0, pai=g); caixa(w + 0.03, 0.018, h + 0.02, 0, -d / 2, -0.008, mat, 0.004, pai=g); caixa(w, 0.010, h - 0.02, 0, d / 2, 0, mat, 0.002, pai=g); [caixa(0.010, d, h - 0.02, s * w / 2, 0, 0, mat, 0.002, pai=g) for s in (-1, 1)]; bola(0.013, 0, -d / 2 - 0.020, h / 2, M("latao"), pai=g, seg=10); return g


def papeis(m, pontos, z=0.005, cor=(0.66, 0.63, 0.55), larg=0.15):
    """Papéis espalhados: folhas soltas, meio dobradas."""
    rnd = random.Random(len(pontos)); mt = liso("papel_solto", cor, 0.9, brilho=0.1)
    for i, (x, y) in enumerate(pontos):
        a = rnd.uniform(0, 6.283); w, d = larg * rnd.uniform(0.7, 1.1), larg * 1.35; c, s = math.cos(a), math.sin(a); f = rnd.uniform(0.006, 0.030)
        m.novo(grade("papel_s", 6, 8, lambda u, v: (x + (u - 0.5) * w * c - (v - 0.5) * d * s, y + (u - 0.5) * w * s + (v - 0.5) * d * c, z + 0.0006 * i + f * (2 * v - 1) ** 2 * u), mt))


def calota(raio, d, a0, a1, mat, pai, n=64, k=14, onda=0.0, nome="calota"):
    """Pedaço de esfera em volta da direção d, entre os ângulos a0 e a1 (graus)."""
    d = Vector(d).normalized(); e = d.cross(Vector((0, 0, 1))).normalized(); f = d.cross(e)

    def p(u, v):
        t = u * 2 * math.pi; a = rad(a0 + (a1 - a0) * v + onda * math.sin(t * 9) * v); q = d * math.cos(a) + (e * math.cos(t) + f * math.sin(t)) * math.sin(a); return tuple(q * raio)
    return grade(nome, n, k, p, mat, pai)


def olho_gigante(x, y, z, olha, raio=0.62, abre=(27, 30), pai=None, pele=(0.50, 0.42, 0.36)):
    """Um olho do tamanho da janela, de pálpebras enrugadas, olhando para `olha`."""
    g = vazio(x, y, z, 0, "olho_gigante", pai); d = (Vector(olha) - Vector((x, y, z))).normalized(); br, nt, N_, L_, b = novo_mat("olho_branco"); v = coord(nt, "Object"); r = ruido(nt, v, 7, 9, 0.72, 2.2); c = rampa(nt, r, 0.49, 0.515, (0.30, 0.10, 0.08), (0.66, 0.62, 0.56)); r2 = ruido(nt, v, 7, 9, 0.72, 2.2); c = mistura(nt, c, rampa(nt, r2, 0.515, 0.56, (1, 1, 1), (1, 1, 1)), 1.0); L_.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.12; b.inputs["Specular IOR Level"].default_value = 0.7
    bola(raio, 0, 0, 0, br, pai=g, seg=64); ir = liso("iris_g", (0.11, 0.085, 0.055), 0.15, brilho=0.7); calota(raio * 1.004, d, 9, 25, ir, g, onda=0.35); calota(raio * 1.008, d, 24.0, 26.5, liso("iris_b", (0.012, 0.010, 0.008), 0.2, brilho=0.6), g); calota(raio * 1.008, d, 0, 10.5, liso("pupila_g", (0.0015, 0.0015, 0.0015), 0.08, brilho=0.8), g)
    for t in range(46): a = 2 * math.pi * t / 46; e = d.cross(Vector((0, 0, 1))).normalized(); f = d.cross(e); q = lambda k: (d * math.cos(rad(k)) + (e * math.cos(a) + f * math.sin(a)) * math.sin(rad(k))) * raio * 1.009; tubo([tuple(q(11.5)), tuple(q(17 + 3 * (t % 2))), tuple(q(23.2))], 0.0022 + 0.0014 * (t % 3), liso("iris_f", (0.30, 0.25, 0.17), 0.3), g, res=2)
    pm, nt, N_, L_, b = novo_mat("palpebra"); v = coord(nt, "Object", (1, 1, 3.2)); c = rampa(nt, ruido(nt, v, 9, 8, 0.65, 0.6), 0.30, 0.72, tuple(k * 0.45 for k in pele), pele); L_.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.55; bu = N_.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = 0.9; bu.inputs["Distance"].default_value = 0.02; L_.new(ruido(nt, v, 14, 8, 0.7, 1.0), bu.inputs["Height"]); L_.new(bu.outputs[0], b.inputs["Normal"])
    fr = Vector((1, 0, 0))
    for s, ab in ((1, abre[0]), (-1, abre[1])):                                        # pálpebras: gomos que fecham de cima e de baixo, com a beira grossa
        def pal(u, v, s=s, ab=ab):
            az = rad(-88 + 176 * u); borda = ab * max(0.0, math.cos(az)) ** 0.8; el = rad(borda + (88 - borda) * v); R = raio * (1.045 + 0.05 * math.exp(-(v / 0.05) ** 2) + 0.018 * math.sin(v * 30) * (1 - v)); return (R * math.cos(el) * math.cos(az), R * math.cos(el) * math.sin(az), s * R * math.sin(el))
        grade("palpebra", 80, 60, pal, pm, g, 0.02)
        for k in range(26): az = rad(-66 + 132 * k / 25); borda = rad(ab * max(0.0, math.cos(az)) ** 0.8); R = raio * 1.09; p0 = Vector((R * math.cos(borda) * math.cos(az), R * math.cos(borda) * math.sin(az), s * R * math.sin(borda))); p1 = p0 + Vector((0.10 * math.cos(az), 0.10 * math.sin(az), s * -0.012)); p2 = p1 + Vector((0.05, 0.05 * math.sin(az), s * 0.05)); tubo([tuple(p0), tuple(p1), tuple(p2)], 0.0048, liso("cilio", (0.01, 0.009, 0.008), 0.6), g, res=3)
    return g


def maos_beira(m, pontos, esc=1.25, comp=1.45):
    """Mãos que saem de baixo e agarram a beira: pontos (x, y, z, para onde apontam os dedos em graus, com que inclinação)."""
    g = vazio(nome="maos_beira"); m.novo(g)
    for i, (x, y, z, rz, sobe) in enumerate(pontos):
        b = vazio(x, y, z, rz, "mao_b", g); b.rotation_euler[0] = rad(sobe); e = 1 if i % 2 else -1; f = figura("mao", 0, 0, 0, 0, 0, b); f.scale = (esc * e, comp, esc)
    return g


def maos_sobem(m, pontos, esc=1.2, comp=2.05):
    """Braços que sobem do chão até a beira da cama, com a palma virada para ela: pontos (x, y, z do pulso, para onde olha a palma em graus, quanto o braço se inclina para fora). O corte do braço fica debaixo do piso."""
    g = vazio(nome="maos_sobem"); m.novo(g)
    for i, (x, y, z, rz, fora) in enumerate(pontos):
        b = vazio(x, y, z, rz, "mao_b", g); b.rotation_euler[0] = rad(-90 - fora); e = 1 if i % 2 else -1; f = figura("mao", 0, 0, 0, 0, 0, b); f.scale = (esc * e, comp, esc)
    return g


def sombra(m, img, x, y, z, larg, alt, rx=90, rz=0, forca=1.0):
    """Sombra de alguém, sem ninguém para fazer a sombra: a silhueta escurece a parede ou o chão (imagens de sombras.py)."""
    mt = foto_mat("tx_" + img, os.path.join(TEX, img), None, "UV", "FLAT", 1.0, 1.0, alfa="canal")
    for no in mt.node_tree.nodes:                                                          # sombra não reflete: vista de raspão contra o poste, a metade de cima clareava e sumia
        if no.type == "BSDF_PRINCIPLED":
            no.inputs["Specular IOR Level"].default_value = 0.0; e = no.inputs["Alpha"]
            if forca != 1.0 and e.is_linked: k = mt.node_tree.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.use_clamp = True; k.inputs[1].default_value = forca; mt.node_tree.links.new(e.links[0].from_socket, k.inputs[0]); mt.node_tree.links.new(k.outputs[0], e)
    o = plano(larg, alt, x, y, z, mt, rx, rz, None, "marca_sombra"); o.visible_shadow = False; m.novo(o); return o


def lanterna(m, x, y, z, rz, para=None, energia=16, abertura=46):
    """A lanterna que ficou acesa no chão (o facho sai para onde rz aponta: 0 = −Y)."""
    g = vazio(x, y, z + 0.027, rz, "lanterna"); cil(0.017, 0.15, 0, 0.02, 0, liso("lan_p", (0.03, 0.03, 0.03), 0.4), "Y", 14, pai=g); cil(0.026, 0.045, 0, -0.075, 0, liso("lan_c", (0.05, 0.05, 0.05), 0.4), "Y", 16, pai=g); m.novo(g); d = Vector((math.sin(rad(rz)), -math.cos(rad(rz)), 0)); p = Vector((x, y, z + 0.03)) + d * 0.12
    m.novo(foco(p.x, p.y, p.z, energia, tuple(para or (p + d * 2 + Vector((0, 0, 0.10)))), abertura, "out")); return g

