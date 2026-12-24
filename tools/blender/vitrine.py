"""Vitrine: põe as peças de mobilia.py lado a lado num chão neutro, vistas de cima como nas câmeras, para ver se dá para reconhecer cada uma.
    blender -b --factory-startup -P vitrine.py -- saida.png [folha=1|2|3|4] [larg=1280] [am=6]"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base, render, tom
from mobilia import *
A = sys.argv[sys.argv.index("--") + 1:]; kv = dict(a.split("=", 1) for a in A if "=" in a); saida = [a for a in A if "=" not in a][0]; F = int(kv.get("folha", 1)); L = int(kv.get("larg", 1280)); base.cena_nova(); t0 = time.time()
al = textura("vit_p", "worn_plaster_wall", 2.6, (0.80, 0.79, 0.74), rel=0.6, sujeira=0.3); pi = textura("vit_c", "old_wooden_floor_02", 2.0, (0.70, 0.57, 0.45), rel=1.0, sujeira=0.4); W = 5.2; caixa(W + 2, 3.6, 0.05, W / 2, 1.2, -0.05, pi, 0); caixa(W + 2, 0.1, 3, W / 2, 2.55, 0, al, 0)


def pedestal(x, y, h=0.7, w=0.42): caixa(w, w, h, x, y, 0, M("escura"), 0.006); return h


if F == 1:
    paneleiro(0.75, 2.49, 1.75); tranca_alho(1.55, 2.49, 1.85); relogio_parede(2.05, 2.49, 1.75, 0); caixa(0.30, 0.008, 0.42, 2.6, 2.494, 1.55, foto_mat("tx_folhinha", os.path.join(TEX, "folhinha.png"), None, "UV"), 0.002); oratorio(3.25, 2.49, 1.45); crucifixo(3.95, 2.49, 1.7); pipa(4.7, 2.49, 1.85)
    for x, f in ((0.3, lambda x, h: pinguim(x, 1.7, h)), (0.9, lambda x, h: escorredor(x, 1.7, h)), (1.5, lambda x, h: pao_tabua(x, 1.7, h)), (2.1, lambda x, h: fruteira(x, 1.7, h)), (2.7, lambda x, h: telefone(x, 1.7, h)), (3.3, lambda x, h: santa(x, 1.7, h)), (3.9, lambda x, h: [xicara(x + 0.1, 1.7, h), prato(x - 0.08, 1.72, h, 0.1, None, 75)]), (4.5, lambda x, h: [pote_vidro(x - 0.1 + 0.12 * k, 1.7, h) for k in range(3)])): f(x, pedestal(x, 1.7))
    engradado(0.4, 0.7); latao_leite(1.15, 0.7); tapete_trancado(2.05, 0.6, 0.42, 0.28); cesto_la(2.9, 0.7); trem(4.0, 0.6)
elif F == 2:
    televisao(0.6, 1.9, 0); mesa_centro(1.8, 1.8); caminho(1.8, 1.8, 0.42, 1.05, 0.26); roca(3.1, 1.9, 0); cabideiro(4.05, 1.9); abajur(4.75, 1.9); lousa(0.6, 0.6, 0); modelo("rubber_boots", 1.5, 0.5, 0, 0, pai=None, so="dirt"); modelo("vintage_suitcase", 2.2, 0.6, 0, 10, so="_01_"); modelo("marble_bust_01", 3.0, 0.6, 0, 0); modelo("garden_gnome", 3.6, 0.6, 0, 0); modelo("metal_trash_can", 4.4, 0.7, 0, 0, so="_rust", alt=0.8)
elif F == 5:                                                                               # o machado no toco, em quatro posições, e o que mais for difícil de ler de cima
    import comodo_frente as cf
    for i, (rz, so) in enumerate(((125, 34), (40, 34), (-50, 40), (215, 55))):
        x = 0.6 + i * 1.3; torno([(0.235, -0.05), (0.205, 0.05), (0.195, 0.40), (0.001, 0.404)], x, 1.0, 0, madeira("cerne", (0.46, 0.34, 0.21), (0.30, 0.21, 0.13), rugos=0.9), 28); cf.machado(x, 1.0, 0.395, rz, so)
    modelo("planter_box_01", 0.9, 2.1, 0, 0, larg=1.05); modelo("wicker_basket_01", 2.2, 2.1, 0, 0, larg=0.46); g = varal(3.0, 2.2, 5.0, 2.2, 1.7)
elif F == 4:                                                                               # o que fica do lado de fora
    modelo("painted_wooden_bench", 0.8, 1.9, 0, 0, larg=1.36); modelo("rubber_boots", 1.95, 1.9, 0, 0, alt=0.34, so="dirt"); modelo("garden_gnome", 2.6, 1.9, 0, 0); modelo("concrete_cat_statue", 3.3, 1.9, 0, 0); modelo("watering_can_metal_01", 4.0, 1.9, 0, 0); modelo("metal_trash_can", 4.8, 1.9, 0, 0, so="_rust"); modelo("wooden_broom", 0.4, 0.6, 0, 0); modelo("wooden_axe", 1.3, 0.6, 0, 0); modelo("rusted_spade_01", 2.2, 0.6, 0, 0); camera_vigia(3.2, 0.6, 0.8, (3.2, -2, 0.4), esc=1.75); modelo("dead_tree_trunk", 4.4, 0.6, 0, 0, larg=0.9)
    for n in ("painted_wooden_bench", "rubber_boots", "garden_gnome", "concrete_cat_statue", "watering_can_metal_01", "metal_trash_can", "wooden_broom", "wooden_axe", "rusted_spade_01"):
        ob = [o for o in bpy.context.scene.objects if o.get("peca") and o.name.startswith(n)]; print("VITRINE", n, sorted({o.get("peca") for o in bpy.context.scene.objects if o.get("peca") and n.split("_")[1] in o.get("peca")})[:6])
        g = modelo(n, 0, 0, -30); bpy.context.view_layer.update(); c = [o.matrix_world @ Vector(b) for o in filhos(g) if o.type == "MESH" for b in o.bound_box]; print("VITRINE  tamanho", [round(max(p[i] for p in c) - min(p[i] for p in c), 3) for i in range(3)], "de", [round(min(p[i] for p in c) + (30 if i == 2 else 0), 3) for i in range(3)])
else:
    g = varal(0.2, 1.9, 2.6, 1.9); camera_vigia(3.1, 1.7, 1.5, (3.1, -1.5, 0.6)); modelo("security_camera_01", 3.7, 1.7, 1.4, 0); modelo("spinning_wheel_01", 4.5, 1.8, 0, -60); modelo("wheelchair_01", 0.6, 0.6, 0, 20); modelo("fern_02", 1.6, 0.7, 0, 0, so="_a"); modelo("potted_plant_01", 2.4, 0.7, 0, 0, alt=1.1); modelo("bull_head", 3.2, 0.7, 0, 0); modelo("wine_barrel_01", 4.0, 0.7, 0, 0); modelo("painted_wooden_shelves", 4.9, 0.7, 0, 0)
lampada(2.6, 0.7, 3.0, 0.5, 70); mundo(0.45, (0.62, 0.62, 0.62)); camera((W / 2, -1.75, 2.75), (W / 2, 1.6), 19, 33, 40); render.prepara(int(kv.get("am", 6)), L, L * 9 // 16); d = render.renderiza(); f = render.filtro(render.revela(d, dict(render.PESOS), 1.0), metade=False, grao=0, pivo=0.30, suave=0.9); render.salva_png(f, saida); print("VITRINE %.0f s" % (time.time() - t0)); render.fim()
