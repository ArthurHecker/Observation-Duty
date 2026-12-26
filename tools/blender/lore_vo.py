"""CAM 6 · Quarto da Vó: as cinco cenas da história. A casa põe de volta, parado, um instante do que aconteceu ali.
Entram no cômodo por base.historia(), na última linha de comodo_vo.py. As pessoas são de gente5b.py."""
from comodo_vo import *
import comodo_vo as C
from gente5b import estampa
from mobilia import topo, comida, LOUCA, face_louca, louca_filete


def _cadeira_foto(N, m, x=2.25, y=3.77, rz=14):
    """A cadeira de balanço de volta no lugar da foto de 1979, virada para o tapete, sem o xale."""
    c = N["cadeira"]; b = c["base"]; m.mover(b, (x, y, 0), abs_=True); b.rotation_euler[2] = rad(rz)
    if c["xale"]: m.esconder(c["xale"])


def _pilha(x, y, tipos, pai, modelos, semente):
    """Louça usada empilhada às pressas: rasos, fundos, tigelas e pires misturados, cada peça fora do prumo e pousada onde encosta de verdade na de baixo."""
    import numpy as np
    rnd = random.Random(semente); g = vazio(x, y, 0, 0, "pilha", pai); z = dx = dy = 0.0; an = np.linspace(0, 6.283, 28, endpoint=False); ra = np.linspace(0, 1, 26)
    for k, t in enumerate(tipos):
        if k:
            nx, ny = dx * 0.7 + rnd.gauss(0, 0.0075), dy * 0.7 + rnd.gauss(0, 0.0075); (ru, hu), (rl, hl) = face_louca(tipos[k - 1], True), face_louca(t, False); r = ra * rl[-1]; X, Y = np.outer(r, np.cos(an)) + nx - dx, np.outer(r, np.sin(an)) + ny - dy; d = np.hypot(X, Y); cima = np.where(d <= ru[-1], np.interp(d, ru, hu), -9.0)
            z += float((cima - np.interp(r, rl, hl)[:, None]).max()) + 0.0006; dx, dy = nx, ny
        inc = (rad(rnd.gauss(0, 0.9 if k else 0)), rad(rnd.gauss(0, 0.9 if k else 0)), rnd.uniform(0, 6.28))
        for mo in modelos[t]: o = mo.copy(); bpy.context.scene.collection.objects.link(o); o.parent = g; o.location = (dx, dy, z); o.rotation_euler = inc; o.hide_render = False
    return g


def _pratos(N, m, q=0):
    """Sete pilhas de louça usada em roda na beira do tapete e, no meio, uma bandeja servida para alguém que comeria no chão."""
    g = m.novo(vazio(nome="pilhas")); mod = {t: louca_filete(t, g) for t in LOUCA}
    for a, f in mod.values(): a.hide_render = f.hide_render = True
    mo = mod["fundo"][0]; bpy.context.view_layer.update(); chao = lambda x, y, a, b: max(topo(x + a * i, y + b * j, 0.5) for i in (-1, -0.5, 0, 0.5, 1) for j in (-1, -0.5, 0, 0.5, 1)) + 0.0008; zb = chao(2.75, 2.72, 0.29, 0.22)      # o tapete tem o relevo do alçapão: cada peça pousa na altura dele
    for i, (x, y, tipos) in enumerate(((1.98, 2.55, "rrftrrftrp"), (1.96, 2.90, "frrtrfp"), (3.52, 2.35, "rrrftrffrtrrp"), (3.55, 2.85, "rfrrtfr"), (2.42, 2.02, "rrtrf"), (3.05, 1.95, "frrftrrtp"), (3.40, 3.35, "rrfrt"))): z = chao(x, y, 0.06, 0.06); _pilha(x, y, [{"r": "raso", "f": "fundo", "t": "tigela", "p": "pires"}[c] for c in tipos], g, mod, 11 + i).location.z = z
    b = vazio(2.75, 2.72, zb, 8, "bandeja", g); md = madeira("bandeja_m", (0.20, 0.120, 0.070), (0.11, 0.062, 0.036), 0, 0.4); caixa(0.56, 0.40, 0.014, 0, 0, 0, md, 0.006, pai=b); [caixa(0.56, 0.016, 0.030, 0, s * 0.196, 0.006, md, 0.004, pai=b) for s in (-1, 1)]; [caixa(0.016, 0.40, 0.030, s * 0.274, 0, 0.006, md, 0.004, pai=b) for s in (-1, 1)]
    p = mo.copy(); bpy.context.scene.collection.objects.link(p); p.parent = b; p.location = (-0.055, 0.0, 0.014); p.scale = (1.18,) * 3; p.hide_render = False
    comida(-0.055, 0.0, 0.014, b)
    al = aluminio(); torno([(0.0001, 0), (0.017, 0.0015), (0.021, 0.006), (0.0205, 0.0068), (0.016, 0.003), (0.0001, 0.0016)], 0.105, -0.060, 0.016, al, 22, b).scale.y = 1.45; tubo([(0.105, -0.032, 0.021), (0.106, 0.03, 0.021), (0.108, 0.105, 0.019)], 0.0042, al, b)
    cop = liso("copo_v", (0.70, 0.72, 0.72), 0.06, brilho=0.9, alfa=0.42); torno([(0.030, 0), (0.0335, 0.004), (0.039, 0.115), (0.0365, 0.115), (0.031, 0.010), (0.001, 0.008)], 0.200, 0.085, 0.015, cop, 26, b); torno([(0.0305, 0.009), (0.0352, 0.088), (0.001, 0.088)], 0.200, 0.085, 0.015, liso("agua_c", (0.42, 0.44, 0.44), 0.04, brilho=0.9, alfa=0.55), 26, b)


def _rosa_morta(N, m, q=0):
    """1951, 03:33: Rosa morreu na cadeira, olhando o tapete. A filha, de pé, a mão no encosto, já está olhando no lugar dela."""
    _cadeira_foto(N, m); r = figura("rosa_morta", 2.25, 3.77, 0.0, 14); a = figura("albertina_moca", 2.91, 3.80, 0.012, -32); m.novo(r, a)
    clareia(m, r, CAM, 0.16, 1.0, alvo=(2.25, 3.55, 1.10)); clareia(m, a, CAM, 0.10, 1.0, alvo=(2.91, 3.80, 1.25))


def _coberta(N, m, q=0):
    """11-11-1998, de manhã: a avó na cadeira, coberta pela colcha até embaixo, e o menino no chão ao lado, esperando com ela."""
    _cadeira_foto(N, m); g = figura("coberta_vo", 2.25, 3.77, 0.0, 14); cm = foto_mat("colcha_cena", os.path.join(TEX, "colcha_croche.png"), None, "UV", "FLAT", 0.92, mofo=0.0, rel=0.7); cm.node_tree.nodes["Mapping"].inputs["Scale"].default_value = (4.6, 6.4, 1); m.novo(g)
    for o in filhos(g):
        if o.name.startswith("colcha_c"): o.data.materials.clear(); o.data.materials.append(cm)
    x, y = 2.88, 3.36; d = figura("davi_chao", x, y, 0.012, 8); m.novo(d); clareia(m, g, CAM, 0.05, 1.0, alvo=(2.3, 3.5, 0.9)); clareia(m, d, CAM, 0.12, 1.0, alvo=(x, y, 0.4)); m.esconder(*N["chinelos"])


def _olavo_desce(N, m, q=0):
    """1975: o alçapão aberto e o Olavo já dentro até o peito, o martelo numa mão, a outra puxando a tampa por cima da cabeça."""
    m.mover(N["alcapao"], giro=(-75, 0, 0)); g = figura("olavo_alcapao", 2.80, 2.62, -0.90, -45); m.novo(g); clareia(m, g, CAM, 0.28, 1.0, alvo=(2.80, 2.62, 0.45))


def _vigia(N, m, q=0):
    """24-12-1998: um vigia com o seu uniforme e o seu número, sentado na cadeira da Vó, olhando o alçapão."""
    c = N["cadeira"]; b = c["base"].location; g = figura("vigia_balanco", b.x, b.y, b.z, 14); m.novo(g)
    if c["xale"]: m.esconder(c["xale"])
    estampa(m, g, "numero_13.png", 0.26, 0.20, 0.0, 0.03, ganho=1.35); clareia(m, g, CAM, 0.15, 1.0, alvo=(b.x, b.y - 0.1, 0.95))


PODE = [("pilhas", "tapete"), ("pilhas", "franjas"), ("cadeira_base", "rosa_morta"), ("cadeira_base", "albertina_moca"), ("cadeira_base", "coberta_vo"), ("cadeira_base", "vigia_balanco"), ("estampa", "vigia_balanco"), ("albertina_moca", "tapete"), ("davi_chao", "tapete"), ("coberta_vo", "davi_chao"), ("olavo_alcapao", "alcapao"), ("olavo_alcapao", "piso"), ("olavo_alcapao", "caixa"), ("olavo_alcapao", "chao")]
ANOM = {"vo_pratos": _pratos, "vo_rosa_morta": _rosa_morta, "vo_coberta": _coberta, "vo_olavo_desce": _olavo_desce, "vo_vigia_cadeira": _vigia}
NOITES = {"vo_pratos": [1, 2], "vo_rosa_morta": [2], "vo_coberta": [2], "vo_olavo_desce": [3], "vo_vigia_cadeira": [3]}
QUADROS = {}
