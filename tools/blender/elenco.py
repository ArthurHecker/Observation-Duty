"""Elenco: cada figura é montada uma vez (pano simulado, cabelo) e guardada em build/figuras/<nome>.blend; os cômodos só carregam.
Monta: blender -b --factory-startup -P elenco.py -- [falta=1] [nome ...]
falta=1 pula as que já foram montadas e conferidas a olho (build/figuras/vistas.json: nome → hora do arquivo que foi visto)."""
import json, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import gente as G

PASTA = os.path.join(RAIZ, "build", "figuras")
VIRA = [(0, 0), (14, 0.05), (28, 0.1), (42, 0.15), (56, 0.2)]
FIG = {
    "ela_pe": lambda: G.ela_em_pe(variantes=VIRA + [(0, 0.16), (0, 0.34), (0, 0.5)], ir=9.0),        # v0–v4 cabeça virando; v5–v7 dedos
    "ela_pe_dir": lambda: G.ela_em_pe(variantes=[(-a, d) for a, d in VIRA], ir=9.0, lado=-1),
    "ela_sentada": lambda: G.ela_sentada(variantes=VIRA, ir=9.0),
    "mao": lambda: G2().mao(), "pes": lambda: G2().pes(), "vulto": lambda: G2().vulto(), "agachado": lambda: G2().agachado(), "rasteja": lambda: G2().rasteja(), "inquilino": lambda: G2().inquilino(), "enlutada": lambda: G2().enlutada(), "bandido": lambda: G2().bandido(), "bandido_vidro": lambda: G2().bandido_vidro(), "cracha_azul": lambda: G2().cracha_azul(), "vigia": lambda: G2().vigia(), "vigia_casa": lambda: G2().vigia_casa(), "costas": lambda: G2().costas(), "bandido_muro": lambda: G2().bandido_muro(), "nelson": lambda: G2().nelson(), "celia": lambda: G2().celia(), "menino": lambda: G2().menino(),
    "lavador_van": lambda: G2().lavador(1, True),
    "albertina": lambda: G.albertina_1979(variantes=[0, 0.2, 0.42, 0.66, 0.9]),
}


DE_FRENTE = ("ela_olha", "ela_rua", "ela_fim", "ela_espelho")                                                     # quem está com o rosto à mostra: o brilho fica na própria pupila


def G2():
    import gente2
    return gente2


def G3():
    import gente3
    return gente3


for _n in ("lavador_fila", "ladrao_carrega", "ladrao_revira", "ladrao_morto", "ladrao_sentado", "ladrao_dobrado", "ladrao_teto", "ladrao_pernas", "ladrao_sofa", "onze", "padeiro", "sem_rosto", "grita", "comprida", "comprida_olha", "pendente", "pelo_joelho", "debaixo", "ponte", "encapuzado", "no_canto", "meninas", "jantar", "ela_olha", "ela_rua", "ela_fim", "ela_espelho", "lencol", "lavador_banco"):
    FIG[_n] = lambda n=_n: getattr(G3(), n)()                                           # rodada 5: o ladrão, quem toca o interfone e as que ficam paradas


def G4():
    import gente4
    return gente4


for _n in ("rosa_foto", "olavo_foto"):
    FIG[_n] = lambda n=_n: getattr(G4(), n)()                                           # rodada 6: a família e os vigias de antes, em carne e osso


for _m in ("gente5a", "gente5b", *sorted(f[:-3] for f in os.listdir(os.path.dirname(os.path.abspath(__file__))) if re.match(r"gente7_\w+\.py$", f))):                                                       # as cenas da história (lore_*.py): cada arquivo diz, em FIGURAS = "...", quem ele sabe montar
    _a = os.path.join(os.path.dirname(os.path.abspath(__file__)), _m + ".py")
    if os.path.isfile(_a):
        _q = re.search(r'^FIGURAS = "([^"]*)"', open(_a, encoding="utf-8").read(), re.M)
        for _n in (_q.group(1).split() if _q else []): FIG[_n] = lambda m=_m, n=_n: getattr(__import__(m), n)()


def figura(nome, x=0, y=0, z=0, rz=0, v=0, pai=None):
    """Traz a figura pronta para a cena. v = variante visível."""
    arq = os.path.join(PASTA, nome + ".blend")
    if not os.path.isfile(arq): raise SystemExit("falta a figura " + nome)
    with bpy.data.libraries.load(arq) as (de, para): para.objects = list(de.objects)
    novos = [o for o in para.objects if o]
    for o in novos: bpy.context.scene.collection.objects.link(o)
    r = [o for o in novos if o.parent is None][0]; g = vazio(x, y, z, rz, nome, pai); r.parent = g; g["gente"] = nome
    variante(g, v)
    if nome.startswith("ela_") and nome not in DE_FRENTE: _olhos_acesos(novos)
    return g


def _olhos_acesos(novos, sai=0.022, cresce=1.4):
    """No infravermelho os olhos dela brilham por trás do cabelo: o brilho sai um pouco do rosto, até o meio das mechas."""
    tem = lambda o, n: o.type == "MESH" and any(sl.material and sl.material.name.split(".")[0] == n for sl in o.material_slots)
    pup = [o for o in novos if tem(o, "pupila")]
    for o in [o for o in novos if tem(o, "olho_ir")]:
        viz = [p for p in pup if p.parent == o.parent]
        if not viz: continue
        d = o.location - min(viz, key=lambda p: (p.location - o.location).length).location
        o.location = o.location + d.normalized() * sai; o.scale = o.scale * cresce


def _pecas(g, nome=""): return [o for o in filhos(g) if o.type in CORPO and not o.hide_render and o.name.startswith(nome)]


def reparte(g, meia=0.062, alto=0.10, baixo=0.16):
    """Reparte o cabelo dela: tira só as mechas que passam na frente dos olhos, para o rosto aparecer entre as outras."""
    bpy.context.view_layer.update(); q = [o.matrix_world @ v.co for o in _pecas(g, "olhos") for v in o.data.vertices]; c = sum(q, Vector()) / len(q); gi = g.matrix_world.to_3x3().inverted()
    for o in _pecas(g, "cabelo"):
        m = int(o.get("fio", 0))
        if not m or o.type != "CURVES": continue
        mw = np.array(gi @ o.matrix_world.to_3x3()); p = pontos(o) @ mw.T + np.array(gi @ (o.matrix_world.translation - c)); na_frente = (np.abs(p[:, 0]) < meia) & (p[:, 1] < 0.03) & (p[:, 2] > -baixo) & (p[:, 2] < alto); fora = np.repeat(na_frente.reshape(-1, m).any(1), m)      # cada fio são m pontos seguidos
        o.data = o.data.copy(); a = o.data.attributes["radius"].data; r = np.empty(len(p), np.float32); a.foreach_get("value", r); r[fora] = 0; a.foreach_set("value", r)


def ergue(g, graus, z0=1.52, z1=1.68, eixo=(-0.12, 1.60)):
    """Ergue o rosto dela: tudo o que fica acima do pescoço gira para trás, com a dobra espalhada entre z0 e z1. Medidas da figura em pé, sem escala."""
    bpy.context.view_layer.update(); inv = g.matrix_world.inverted()
    for o in _pecas(g):
        o.data = o.data.copy(); mt = np.array(inv @ o.matrix_world); mi = np.linalg.inv(mt); P = pontos(o) @ mt[:3, :3].T + mt[:3, 3]; t = np.clip((P[:, 2] - z0) / (z1 - z0), 0, 1); a = rad(graus) * t * t * (3 - 2 * t); y, z = P[:, 1] - eixo[0], P[:, 2] - eixo[1]
        P = np.stack([P[:, 0], eixo[0] + y * np.cos(a) + z * np.sin(a), eixo[1] - y * np.sin(a) + z * np.cos(a)], 1); poe_pontos(o, P @ mi[:3, :3].T + mi[:3, 3])


def variante(g, v):
    for o in [o for o in filhos(g) if o.name.split(".")[0] in [f"v{i}" for i in range(12)]]:
        on = o.name.split(".")[0] == f"v{v}"
        for q in [o] + filhos(o): q.hide_render = not on


if __name__ == "__main__":
    import time
    os.makedirs(PASTA, exist_ok=True); A = sys.argv[sys.argv.index("--") + 1:]; V = os.path.join(PASTA, "vistas.json"); vistas = json.load(open(V)) if "falta=1" in A and os.path.isfile(V) else {}
    for n in [n for n in A if "=" not in n] or list(FIG):
        arq = os.path.join(PASTA, n + ".blend")
        if n in vistas and os.path.isfile(arq) and vistas[n] == int(os.path.getmtime(arq)): print("FIGURA", n, "já montada e conferida", flush=True); continue
        cena_nova(); t = time.time(); FIG[n](); bpy.context.scene.use_nodes = False
        for o in list(bpy.data.objects):                                              # fixa modificadores para carregar rápido
            if o.type == "MESH" and o.modifiers: G.aplica(o)
        for o in bpy.data.objects: o.hide_render = False
        bpy.data.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=arq, compress=True); print("FIGURA %s %.0fs %.1f MB" % (n, time.time() - t, os.path.getsize(arq) / 1e6), flush=True)
