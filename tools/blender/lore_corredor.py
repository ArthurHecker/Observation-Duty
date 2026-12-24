"""CAM 4 · Corredor: as cinco cenas da história. O pano de luto no espelho, as promessas de quem a Rosa curava, a ligação da Célia, o Doze de olhos tapados e a fila das fotos do porão.
Entram no cômodo por base.historia(), na última linha de comodo_corredor.py. As pessoas são de gente5b.py."""
from comodo_corredor import *
import comodo_corredor as C
from gente5b import estampa


def _poupa(m, luz, fator, *pecas):
    """Quem está quase encostado na lâmpada estoura em branco: para essas peças a lâmpada vale só `fator` da força; o resto do cômodo continua com a luz inteira."""
    fora, perto = bpy.data.collections.new("fora_da_lampada"), bpy.data.collections.new("so_perto_dela")
    for g in pecas:
        for o in [g] + filhos(g):
            if o.type in CORPO and o.name not in fora.objects: fora.objects.link(o); perto.objects.link(o)
    for c in fora.collection_objects: c.light_linking.link_state = "EXCLUDE"
    a = luz.light_linking.receiver_collection; luz.light_linking.receiver_collection = fora; m._g(lambda: setattr(luz.light_linking, "receiver_collection", a)); l = luz.copy(); l.data = luz.data.copy(); l.data.energy *= fator; bpy.context.scene.collection.objects.link(l); l.light_linking.receiver_collection = perto; m.novo(l)


def _luz_em(m, objs, forca, alvo, so_eles=False):
    """A mesma claridade de clareia, só para algumas peças. so_eles = ninguém mais faz sombra nesta luz (quem está na frente não apaga quem está atrás)."""
    objs = [o for o in objs if o.type in CORPO]; col = bpy.data.collections.new("so_dele"); [col.objects.link(o) for o in objs]; a = Vector(alvo); p = Vector(CAM["pos"]) + Vector((0, 0, -0.45)); p += (a - p).normalized() * 0.35; l = area(p.x, p.y, p.z, forca * (a - p).length ** 2, a - p, 0.5, "amb", (1, 1, 1)); l.light_linking.receiver_collection = col; m.novo(l)
    if so_eles: l.light_linking.blocker_collection = col


def _espelho_coberto(N, m, q=0):
    """Pano preto pesado amarrado por cima do espelho, como num velório. A ponta da moldura escapa do lado da câmera."""
    g = m.novo(figura("pano_espelho", 0.0, 6.12, 0, 90)); clareia(m, g, CAM, 0.16, 1.0, alvo=(0.06, 6.12, 2.0))


def _promessas(N, m, q=0):
    """Dezessete peças de madeira penduradas no teto por barbante: mãos, pés e cabeças lisas, todas viradas para a câmera."""
    g = m.novo(figura("promessas", 0, 0, 0, 0)); bpy.context.view_layer.update(); b = N["luz"].matrix_world.translation; _poupa(m, N["luz"], 0.05, *[o for o in filhos(g) if o.type == "MESH" and ((lambda c: math.hypot(c.x - b.x, c.y - b.y))(sum((o.matrix_world @ Vector(q) for q in o.bound_box), Vector()) / 8) < 0.62)]); clareia(m, g, CAM, 0.13, 1.0, alvo=(0.75, 4.5, 2.3))


def _ligacao(N, m, q=0):
    """Célia ao telefone, de frente para a câmera. Por cima dela, a outra, com os braços abertos dos dois lados."""
    T_ = N["telefone"]; m.esconder(T_["fone"], T_["fio"]); x, y = 0.66, 3.97; g = m.novo(figura("celia_fone", x, y, 0.016, 196)); e = figura("ela_dobrada", x + 0.18, y - 0.62, 0.012, 186); m.novo(e); bpy.context.view_layer.update()
    [m.material(o, foto_mat("tx_jornal_veu.png", os.path.join(TEX, "jornal_veu.png"), None, "UV", "FLAT", 0.80, 0.9)) for o in filhos(g) if o.type == "MESH" and o.name.startswith("jornal_c")]; f = [o for o in filhos(g) if o.name.startswith("fio_c")][0].matrix_world.translation; t = T_["g"].matrix_world @ Vector((-0.10, 0.08, 0.012)); P = []      # o fio enrolado vai do fone até o aparelho
    for k in range(361): u = k / 360; p = f.lerp(t, u) - Vector((0, 0, 0.16 * math.sin(math.pi * u) ** 1.2)); a = 2 * math.pi * 52 * u; r = 0.0075 * min(1, 9 * u, 9 * (1 - u)); P.append((p.x + r * math.cos(a), p.y + r * math.sin(a) * 0.7, p.z + r * math.sin(a) * 0.7))
    m.novo(tubo(P, 0.0028, liso("baquelite", (0.018, 0.017, 0.017), 0.16, brilho=0.8), res=2)); ro = [o for o in filhos(g) if o.name.startswith(("traje", "camisola"))]; _luz_em(m, ro, 0.12, (x, y, 1.1)); _luz_em(m, [o for o in filhos(g) if o not in ro], 0.46, (x, y, 1.4)); _luz_em(m, filhos(e), 0.30, (x + 0.1, y - 0.3, 1.7), True); _poupa(m, N["luz"], 0.06, e)      # a roupa dela fica escura contra a camisola clara de quem está atrás


def _doze(N, m, q=0):
    """O Doze sentado na passadeira, com as mãos nos olhos. A lanterna acesa no chão ilumina a parede."""
    x, y = 0.80, 4.36; g = m.novo(figura("doze_olhos", x, y, 0.016, 180)); estampa(m, g, "numero_12.png", 0.25, 0.194, 0.0, -0.02, ganho=1.7); clareia(m, g, CAM, 0.42, 1.0, alvo=(x, y, 0.7)); lanterna(m, 1.30, 4.94, 0.0, 17, (1.50, 4.34, 0.46), 70, 46)


def _giz(N, m, img, x, y, lado, ganho):
    """Desenho riscado na passadeira: acompanha a onda do tapete (uma folha reta some debaixo dele)."""
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update(); dep = bpy.context.evaluated_depsgraph_get(); V, F = [], []
    for o in filhos(N["passadeira"]):
        if o.type == "MESH": e = o.evaluated_get(dep); k = len(V); V += [e.matrix_world @ q.co for q in e.data.vertices]; F += [[k + i for i in p.vertices] for p in e.data.polygons]
    bv = BVHTree.FromPolygons(V, F)

    def f(u, v): p = Vector((x - (u - 0.5) * lado, y - (v - 0.5) * lado, 0.5)); h = bv.ray_cast(p, Vector((0, 0, -1)))[0]; return (p.x, p.y, (h.z if h else 0.014) + 0.0025)
    o = grade("papel_giz", 48, 48, f, foto_mat("tx_" + img, os.path.join(TEX, img), None, "UV", "FLAT", ganho, 0.9, alfa="canal")); o.visible_shadow = False; m.novo(o)


FILA = [("rosa_costas", 0.80, 1.10, 0), ("albertina_costas", 1.08, 2.25, 3), ("olavo_costas", 0.42, 2.75, -2), ("doze_costas", 1.07, 4.02, 2)]


def _quatro(N, m, q=0):
    """Rosa, Albertina, Olavo e o Doze em fila, de costas, e o lugar do próximo riscado a giz no tapete."""
    for nome, x, y, rz in FILA:
        g = m.novo(figura(nome, x, y, 0.014 if 0.34 < x < 1.16 else 0.0, rz)); clareia(m, g, CAM, {"rosa_costas": 0.33, "albertina_costas": 0.08, "olavo_costas": 0.14}.get(nome, 0.19), 1.0, alvo=(x, y, 1.2))
        if nome == "albertina_costas": escurece(g, 0.50)                                 # a camisola clara, debaixo da lâmpada, estoura
        if nome == "doze_costas": estampa(m, g, "veu_costas.png", 0.32, 0.136, 0.0, -0.01, marca="costas_n")
    _giz(N, m, "pes_giz.png", 0.72, 4.92, 0.46, 1.25)


PODE = [("celia_fone", "passadeira"), ("ela_dobrada", "passadeira"), ("doze_olhos", "passadeira"), ("pano_espelho", "ornate_mirror_01"), ("rosa_costas", "passadeira"), ("albertina_costas", "passadeira"), ("olavo_costas", "passadeira"), ("doze_costas", "passadeira"), ("lanterna", "passadeira"), ("doze_olhos", "estampa"), ("doze_costas", "estampa")]
ANOM = {"cor_espelho_coberto": _espelho_coberto, "cor_promessas": _promessas, "cor_ligacao": _ligacao, "cor_doze_olhos": _doze, "cor_quatro_costas": _quatro}
NOITES = {"cor_espelho_coberto": [1, 2], "cor_promessas": [2, 3], "cor_ligacao": [2, 3], "cor_doze_olhos": [3], "cor_quatro_costas": [3]}
QUADROS = {}
