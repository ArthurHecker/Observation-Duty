"""Assa um cômodo: placa inteira por noite + recortes por anomalia (o recorte é achado sozinho).
    blender -b --factory-startup -P assa.py -- <comodo> [am=32] [so=id,id] [noites=1,2,3] [refaz=1] [previa=1] [sai=pasta] [cheio=1] [base=1]
    blender -b --factory-startup -P assa.py -- <comodo> troca=x0,y0,x1,y1[;x0,y0,x1,y1…] [am=32]      a casa mudou só dentro destes retângulos: ver troca()
Saída: build/placas/<comodo>/{n1.npz, n2_0.npz…, <id>_n1_<q>.npz}. Já feito não refaz: dá para interromper e continuar.
Nas noites 2 e 3 o recorte de uma anomalia aproveita o da noite anterior e só assa de novo os pedaços que o dia de limpeza mudou.
Dentro do retângulo de uma anomalia só se assa onde ela mudou alguma coisa; o resto é a própria placa da noite (cheio=1 desliga os dois atalhos)."""
import sys, os, time, json, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy, base, render, alcance
from tom import revela, GRUPOS
A = sys.argv[sys.argv.index("--") + 1:]; kv = dict(a.split("=", 1) for a in A if "=" in a); nome = [a for a in A if "=" not in a][0]
AM = int(kv.get("am", 32)); so = kv["so"].split(",") if "so" in kv else None; NOITES = [int(x) for x in kv.get("noites", "1,2,3").split(",")]; refaz = "refaz" in kv
TROCA = [[int(v) for v in t.split(",")] for t in kv.get("troca", "").split(";") if t]
SAI = kv.get("sai") or os.path.join(base.RAIZ, "build", "placas", nome); os.makedirs(SAI, exist_ok=True)
CAT = {a["id"]: a for a in json.load(open(os.path.join(base.RAIZ, "project", "data", "anomalies.json"), encoding="utf-8"))}
W, H = 1280, 720; w, h = 320, 180; T0 = time.time(); log = lambda *a: print("ASSA", "%5.0fs" % (time.time() - T0), *a, flush=True)
base.cena_nova(); mod = importlib.import_module("comodo_" + nome); render.BORDA = getattr(mod, "BORDA", True); PES = getattr(mod, "PESOS", render.PESOS); EX = getattr(mod, "EXPO", 1.0); MIN = getattr(mod, "NOITE_MIN", 1)


def curto(v):
    """float16 com 7 bits de fração (erro de 0,4%, invisível): o arquivo fica um quarto menor."""
    u = v.astype(np.float16).view(np.uint16); w = np.minimum((u & 0x7FFF).astype(np.uint32) + 4, 0x7BFF) & ~np.uint32(7); return ((u & 0x8000) | w.astype(np.uint16)).view(np.float16)


def grava(arq, d, rect, campos):
    np.savez_compressed(arq + ".tmp.npz", rect=np.array(rect), **{k: curto(d[k]) if k in GRUPOS else d[k].astype(np.float16) for k in campos}); os.replace(arq + ".tmp.npz", arq)


ACHA = int(kv.get("acha", getattr(mod, "ACHA", 10)))                                   # amostras da imagem pequena: cômodo com lampião ou luar por uma fresta pede mais


def rapida():
    """Imagem pequena: mesma semente, então só muda o que mudou. Sai limpa do granulado: sem isso, os caminhos de luz que esbarram na coisa nova parecem mudança na imagem inteira."""
    d = render.renderiza(None, True, ACHA, w, h); cam = {g: 1.0 - np.exp(-d[g] * EX * (0.7 if g == "ir" else 1)) for g in GRUPOS}; return np.stack([np.clip(cam[g], 0, 1) ** (1 / 2.2) for g in GRUPOS])


def caixas(a, b, lim=0.024, maxn=6):
    """Retângulos (na imagem cheia) que cobrem o que mudou entre duas imagens pequenas.
    Compara médias 5 × 5: o granulado de caminhos que mudaram some, a mudança de verdade fica."""
    from tom import _caixa
    d = np.stack([np.abs(_caixa(x - y, 2)) for x, y in zip(a, b)]).max(0); m = d > lim
    if not m.any(): return []
    cs = []; vis = np.zeros_like(m)
    for y, x in zip(*np.where(m)):
        if vis[y, x]: continue
        st = [(y, x)]; vis[y, x] = True; x0 = x1 = x; y0 = y1 = y
        while st:
            cy, cx = st.pop(); x0, x1, y0, y1 = min(x0, cx), max(x1, cx), min(y0, cy), max(y1, cy)
            for i in range(max(0, cy - 3), min(h, cy + 4)):
                for j in range(max(0, cx - 3), min(w, cx + 4)):
                    if m[i, j] and not vis[i, j]: vis[i, j] = True; st.append((i, j))
        q = d[y0:y1 + 1, x0:x1 + 1]; n = int((q > lim).sum())
        if n >= 14 or q.max() > lim * 3: cs.append([x0, y0, x1 + 1, y1 + 1])             # sobra de ruído: poucos pontos, fraca
    mudou = True
    while mudou:                                                                      # junta caixas próximas
        mudou = False
        for i in range(len(cs)):
            for j in range(i + 1, len(cs)):
                a_, b_ = cs[i], cs[j]; u = [min(a_[0], b_[0]), min(a_[1], b_[1]), max(a_[2], b_[2]), max(a_[3], b_[3])]; ar = lambda c: (c[2] - c[0]) * (c[3] - c[1])
                if len(cs) > maxn or ar(u) < 1.25 * (ar(a_) + ar(b_)) + 120: cs[i] = u; cs.pop(j); mudou = True; break
            if mudou: break
    f = W // w; mg = 4; return [[int(v) * f for v in (max(0, c[0] - mg), max(0, c[1] - mg), min(w, c[2] + mg), min(h, c[3] + mg))] for c in cs]


def uniao(cs): return [min(c[0] for c in cs), min(c[1] for c in cs), max(c[2] for c in cs), max(c[3] for c in cs)]


def cheia(rect): return render.renderiza(rect, True, AM, W, H)


def corta(a, b):
    r = [max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])]; return r if r[2] > r[0] and r[3] > r[1] else None


area = lambda r: (r[2] - r[0]) * (r[3] - r[1])


def funde(cs):
    """Junta retângulos que se cruzam, ou que juntos quase não crescem."""
    cs = [list(c) for c in cs]; mudou = True
    while mudou:
        mudou = False
        for i in range(len(cs)):
            for j in range(i + 1, len(cs)):
                u = uniao((cs[i], cs[j]))
                if corta(cs[i], cs[j]) or area(u) < 1.15 * (area(cs[i]) + area(cs[j])): cs[i] = u; cs.pop(j); mudou = True; break
            if mudou: break
    return cs


CHAMADA = 24000                                                                        # abrir mais um render custa o mesmo que assar uns tantos pontos


def onde_muda(a, b, r, lim=0.012, t=8):
    """Os pedaços de r (imagem cheia) onde duas imagens pequenas diferem, com uma régua mais fina que a de `caixas`: ladrilhos de 32 pontos e mais um de folga em volta.
    Três janelas: mudança pequena e forte conta na de 5 pontos, sombra larga e fraca na de 13, onde o granulado se anula. A régua afrouxa quando há poucas amostras.
    Dois pedaços viram um só quando sai mais barato assar os dois juntos."""
    from tom import _caixa
    k = lim * max(1.0, (16 / ACHA) ** 0.5); m = np.max([np.stack([np.abs(_caixa(x - y, j)) for x, y in zip(a, b)]).max(0) > k * f for j, f in ((2, 2.5), (4, 1.5), (6, 1.0))], 0); g = np.zeros((-(-h // t), -(-w // t)), bool); yy, xx = np.where(m); g[yy // t, xx // t] = True
    q = np.pad(g, 1); g = np.max([q[1 + i:q.shape[0] - 1 + i, 1 + j:q.shape[1] - 1 + j] for i in (-1, 0, 1) for j in (-1, 0, 1)], 0); f = W // w * t; vis = np.zeros_like(g); cs = []
    for y, x in zip(*np.where(g)):
        if vis[y, x]: continue
        st = [(y, x)]; vis[y, x] = True; c = [x, y, x + 1, y + 1]
        while st:
            cy, cx = st.pop(); c = [min(c[0], cx), min(c[1], cy), max(c[2], cx + 1), max(c[3], cy + 1)]
            for i, j in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= i < g.shape[0] and 0 <= j < g.shape[1] and g[i, j] and not vis[i, j]: vis[i, j] = True; st.append((i, j))
        c = corta([int(v) * f for v in c], r)
        if c: cs.append(c)
    while len(cs) > 1:
        ganho, i, j = min((area(uniao((cs[i], cs[j]))) - area(cs[i]) - area(cs[j]) - CHAMADA, i, j) for i in range(len(cs)) for j in range(i + 1, len(cs)))
        if ganho > 0 and not any(corta(cs[i], cs[j]) for i in range(len(cs)) for j in range(i + 1, len(cs))): break
        if ganho > 0: i, j = next((i, j) for i in range(len(cs)) for j in range(i + 1, len(cs)) if corta(cs[i], cs[j]))      # pedaço que se cruza com outro: junta, senão a beira macia de um apagaria o outro
        cs[i] = uniao((cs[i], cs[j])); cs.pop(j)
    return cs


VISTA = {}                                                                             # (anomalia, noite) → as imagens pequenas dela, por quadro
VIS = {}                                                                               # (anomalia, noite, quadro) → onde se vê, da câmera, o que a cena mexeu
LAMP = {}                                                                              # (anomalia, noite, quadro) → quantas lâmpadas a cena acende a mais que a casa


def lampadas(): return sum(o.type == "LIGHT" and not o.hide_render for o in bpy.context.scene.objects)


def casa(noite, k):
    """A imagem pequena da casa da noite, com k lâmpadas quase apagadas a mais. O Cycles sorteia entre as lâmpadas que existem: uma a mais troca o granulado da imagem inteira.
    Com o mesmo número dos dois lados o sorteio é o mesmo, e sobra só a mudança de verdade. Chame com a cena já desfeita."""
    if k <= 0: return peq[noite]
    if (noite, k) not in peq:
        L = []
        for i in range(k):
            d = bpy.data.lights.new("nula", "AREA"); d.energy = 1e-6; d.size = 0.1; o = bpy.data.objects.new("nula", d); o.location = (0, 0, -60); o.lightgroup = "amb"; bpy.context.scene.collection.objects.link(o); L.append((o, d))
        render.prepara(AM, W, H); peq[(noite, k)] = rapida()
        for o, d in L: bpy.data.objects.remove(o, do_unlink=True); bpy.data.lights.remove(d)
    return peq[(noite, k)]


def olha(aid, func, m, q, noite):
    """A imagem pequena da cena num quadro, e quantas lâmpadas ela tem a mais que a casa."""
    func(R, m, q); render.prepara(AM, W, H); v = rapida(); LAMP[(aid, noite, q)] = lampadas() - LAMPS; alcanca(aid, m, noite, q); return v


def alcanca(aid, m, noite, q):
    """Desfaz a cena, e guarda em VIS onde se vê, da câmera, o que ela mexeu (antes e depois). Se a conta falhar, vale só a comparação das imagens."""
    vs = []
    try: nomes = m.tocados(); vs.append(alcance.depois(m, W, H))
    except Exception as e: nomes = set(); log("alcance:", aid, repr(e)[:120])
    m.desfazer()
    try: vs.append(alcance.antes(nomes, W, H))
    except Exception as e: log("alcance:", aid, repr(e)[:120])
    VIS[(aid, noite, q)] = [alcance.folga(v, W, H) for v in vs if v]


def pedacos(aid, n, noite, c):
    """O que assar de novo para a anomalia da noite `n` valer na `noite`: onde a casa mudou de uma para a outra, e onde ela mesma ficou diferente.
    None = não compensa (o recorte mudou de lugar, ou quase tudo mudou)."""
    r = json.load(open(os.path.join(SAI, f"{aid}_n{n}.json")))["rect"]; a, b = VISTA.get((aid, n)), VISTA[(aid, noite)]
    if a is None or c[0] < r[0] - 8 or c[1] < r[1] - 8 or c[2] > r[2] + 8 or c[3] > r[3] + 8: return None
    cs = [k for q in b for k in caixas(a[q].astype(np.float32), b[q].astype(np.float32))]
    for k in range(n + 1, noite + 1): cs += json.load(open(os.path.join(SAI, f"n{k}.json"))) if os.path.isfile(os.path.join(SAI, f"n{k}.json")) else []
    P = funde([x for x in (corta(k, r) for k in cs) if x]); return (r, P) if sum(map(area, P)) < 0.6 * area(r) else None


def remenda(aid, func, qs, n, noite, r, P, am_):
    """Copia os quadros da noite `n` e assa por cima só os pedaços P."""
    feito = 0
    for i, q in enumerate(qs):
        z = np.load(os.path.join(SAI, f"{aid}_n{n}_{i}.npz")); d = {k: z[k].astype(np.float32) for k in z.files}; ri = [int(v) for v in d.pop("rect")]; ps = [x for x in (corta(p, ri) for p in P) if x]
        if ps:
            m = base.Muda(); func(R, m, q); render.prepara(am_, W, H)
            for p in ps:
                e = render.renderiza(p, True, am_, W, H); feito += area(p)
                for g in GRUPOS: d[g][p[1] - ri[1]:p[3] - ri[1], p[0] - ri[0]:p[2] - ri[0]] = e[g]
            m.desfazer()
        grava(os.path.join(SAI, f"{aid}_n{noite}_{i}.npz"), d, ri, GRUPOS)
    return feito


PLACA = {}                                                                             # noite → a placa inteira, como está no disco


def placa_de(noite):
    if noite not in PLACA:
        arq = os.path.join(SAI, f"n{noite}")
        if noite == MIN: z = np.load(arq + ".npz"); PLACA[noite] = {g: z[g].astype(np.float32) for g in GRUPOS}
        else:
            d = {g: v.copy() for g, v in placa_de(noite - 1).items()}
            for i in range(len(json.load(open(arq + ".json")))):
                z = np.load(arq + f"_{i}.npz"); r = [int(v) for v in z["rect"]]
                for g in GRUPOS: d[g][r[1]:r[3], r[0]:r[2]] = z[g]
            PLACA[noite] = d
    return PLACA[noite]


def pena(p, n=14, ate=(0, 0, W, H)):
    """Peso de um pedaço: 1 no meio, sumindo aos poucos na beira (menos na beira da imagem, ou de `ate`)."""
    def eixo(t, a, b): r = np.clip((np.arange(t) + 0.5) / n, 0, 1); return np.minimum(r if a else 1.0, r[::-1] if b else 1.0) * np.ones(t)
    return np.outer(eixo(p[3] - p[1], p[1] > ate[1], p[3] < ate[3]), eixo(p[2] - p[0], p[0] > ate[0], p[2] < ate[2])).astype(np.float32)


def pedaco_a_pedaco(func, q, noite, r, P, am_):
    """O retângulo r da anomalia: a placa da noite, com os pedaços P assados por cima."""
    d = {g: placa_de(noite)[g][r[1]:r[3], r[0]:r[2]].copy() for g in GRUPOS}
    if P: m = base.Muda(); func(R, m, q); render.prepara(am_, W, H)
    for p in P:
        e = render.renderiza(p, True, am_, W, H); k = pena(p)
        for g in GRUPOS: t = d[g][p[1] - r[1]:p[3] - r[1], p[0] - r[0]:p[2] - r[0]]; t += (e[g] - t) * k
    if P: m.desfazer()
    return d


def com_folga(r, am_, n=16):
    """Assa um retângulo com sobra em volta (a limpeza de ruído precisa dela) e devolve só ele."""
    f = [max(0, r[0] - n), max(0, r[1] - n), min(W, r[2] + n), min(H, r[3] + n)]; d = render.renderiza(f, True, am_, W, H); return {k: v[r[1] - f[1]:r[3] - f[1], r[0] - f[0]:r[2] - f[0]] for k, v in d.items()}


def difere(a, b, r, lim=0.02, t=8):
    """Os pedaços de r (imagem cheia) onde a e b, já cortados nele, diferem de verdade: ladrilhos de t pontos, com mais um de folga em volta. Junta os que se tocam."""
    from tom import _caixa
    m = np.stack([np.abs(_caixa(np.sqrt(np.maximum(a[g], 0)) - np.sqrt(np.maximum(b[g], 0)), 2)) for g in GRUPOS]).max(0) > lim; lh, lw = m.shape; k = np.zeros((-(-lh // t), -(-lw // t)), int); yy, xx = np.where(m); np.add.at(k, (yy // t, xx // t), 1)
    cs = [corta([r[0] + (x - 1) * t, r[1] + (y - 1) * t, r[0] + (x + 2) * t, r[1] + (y + 2) * t], r) for y, x in zip(*np.where(k >= 4))]; return funde(cs)


def troca(noite, velha):
    """A casa mudou só dentro dos retângulos TROCA (uma porta que passou a ficar aberta, uma maçaneta do outro lado). Assa de novo esses pedaços na placa da noite e, em cada
    recorte já feito que passa por eles, só o lugar em que a anomalia mexe; no resto o recorte recebe a placa nova. `velha` = a placa de antes. Pode interromper e repetir:
    os recortes vêm antes da placa, então o que já foi feito só é assado outra vez."""
    render.prepara(AM, W, H); nova = {g: v.copy() for g, v in velha.items()}; dentro = []; feito = 0
    for t in TROCA:
        e = com_folga(t, AM); k = pena(t); dentro.append(e); feito += area(t)
        for g in GRUPOS: p = nova[g][t[1]:t[3], t[0]:t[2]]; p += (e[g] - p) * k
    pula = kv.get("depois")                                                             # retomando uma troca interrompida: os recortes até este já foram
    for aid, func in mod.ANOM.items():
        if pula: pula = None if aid == pula else pula; continue
        info = os.path.join(SAI, f"{aid}_n{noite}.json")
        if not os.path.isfile(info): continue
        j = json.load(open(info))
        if "igual" in j:
            if any(corta(t, json.load(open(os.path.join(SAI, f"{aid}_n{j['igual']}.json")))["rect"]) for t in TROCA): log("OLHE:", aid, noite, "usa o recorte da noite", j["igual"], "e passa pela troca; se a casa ali é outra nesta noite, refaça com so=" + aid)
            continue
        for i, q in enumerate(j["quadros"]):
            arq = os.path.join(SAI, f"{aid}_n{noite}_{i}.npz"); z = np.load(arq); d = {k: z[k].astype(np.float32) for k in z.files}; todo = [int(v) for v in d.pop("rect")]; h_, w_ = d["amb"].shape
            r = [todo[0], todo[3] - h_, todo[0] + w_, todo[3]]; xs = [x for x in (corta(t, r) for t in TROCA) if x]; mexe = []      # às vezes falta a primeira linha ou a última coluna (empacota.le)
            if not xs: continue
            for x in xs:
                la = lambda im: {g: im[g][x[1]:x[3], x[0]:x[2]] for g in GRUPOS}; meu = {g: d[g][x[1] - r[1]:x[3] - r[1], x[0] - r[0]:x[2] - r[0]] for g in GRUPOS}; mexe += [(p, x) for p in difere(meu, la(velha), x)]
                for g in GRUPOS: meu[g][:] = la(nova)[g]
            if mexe:
                m = base.Muda(); func(R, m, q); render.prepara(AM, W, H)
                for p, x in mexe:
                    e = com_folga(p, AM); k = pena(p, ate=x); feito += area(p)
                    for g in GRUPOS: v = d[g][p[1] - r[1]:p[3] - r[1], p[0] - r[0]:p[2] - r[0]]; v += (e[g] - v) * k
                m.desfazer(); log("troca", aid, noite, "quadro", i, [p for p, _ in mexe])
            grava(arq, d, todo, GRUPOS)
    arq = os.path.join(SAI, f"n{noite}")
    if noite == MIN:
        hora = os.stat(arq + ".npz"); z = np.load(arq + ".npz"); d = {k: z[k].astype(np.float32) for k in z.files}
        for t, e in zip(TROCA, dentro):
            for k in ("alb", "nrm", "z"): d[k][t[1]:t[3], t[0]:t[2]] = e[k]
        d.update(nova); grava(arq + ".npz", d, (0, 0, W, H), ("alb", "nrm", "z") + GRUPOS); os.utime(arq + ".npz", ns=(hora.st_atime_ns, hora.st_mtime_ns))      # a data é a da placa inteira: o empacota.py joga fora recorte mais velho do que ela
    else:
        cs = json.load(open(arq + ".json"))
        while cs and cs[-1] in TROCA: cs.pop()                                          # já passou por aqui: põe a nova no lugar
        for t in TROCA: grava(arq + f"_{len(cs)}.npz", {g: nova[g][t[1]:t[3], t[0]:t[2]] for g in GRUPOS}, t, GRUPOS); cs.append(t)
        json.dump(cs, open(arq + ".json", "w"))
    log("troca", noite, TROCA, "%.1f%% de uma placa" % (100 * feito / (W * H)))


peq = {}; VELHAS = {n: placa_de(n) for n in range(MIN, max(NOITES) + 1)} if TROCA else {}
for noite in range(1, max(NOITES) + 1):
    if noite < MIN: continue
    if noite == MIN: R = mod.monta(**({"ano": 1998} if nome == "vo" else {}))
    if noite in getattr(mod, "ESTADOS", {}): mod.ESTADOS[noite](R)
    if TROCA:
        if noite in NOITES: troca(noite, VELHAS[noite])
        continue
    render.prepara(AM, W, H); peq[noite] = rapida(); LAMPS = lampadas(); arq = os.path.join(SAI, f"n{noite}")
    if noite == MIN:
        if refaz or not os.path.isfile(arq + ".npz"):
            if not so: d = cheia(None); grava(arq + ".npz", d, (0, 0, W, H), ("alb", "nrm", "z") + GRUPOS); log("placa", noite, "luz", {g: round(float(d[g].mean()), 3) for g in GRUPOS})
        json.dump(dict(pos=list(bpy.context.scene.camera.location), rot=[list(r) for r in bpy.context.scene.camera.matrix_world.to_3x3()], lente=bpy.context.scene.camera.data.lens, sensor=bpy.context.scene.camera.data.sensor_width,
                       luzes=[dict(g=o.lightgroup, p=list(o.matrix_world.translation), w=o.data.energy, t=o.data.type) for o in bpy.data.objects if o.type == "LIGHT" and not o.hide_render and not o.name.startswith("vizinho")], expo=EX, pivo=getattr(mod, "PIVO", 0.33), pesos=PES), open(os.path.join(SAI, "cena.json"), "w"))
    elif not so and noite in NOITES and (refaz or not os.path.isfile(arq + ".json")):
        cs = caixas(peq[noite - 1], peq[noite]); [grava(arq + f"_{i}.npz", cheia(c), c, GRUPOS) for i, c in enumerate(cs)]; json.dump(cs, open(arq + ".json", "w")); log("estado", noite, cs)
    if noite not in NOITES or "base" in kv: continue                                   # base=1: só a casa, sem nenhuma aparição
    for aid, func in mod.ANOM.items():
        nn = getattr(mod, "NOITES", {}).get(aid) or CAT[aid]["noites"]
        if noite not in nn or (so and aid not in so): continue
        qs = getattr(mod, "QUADROS", {}).get(aid, [0]); m = base.Muda(); info = os.path.join(SAI, f"{aid}_n{noite}.json")
        tres = sorted(set((qs[0], qs[len(qs) // 2], qs[-1])), key=qs.index)
        if "alcance" in kv:                                                            # alcance=1: só confere se o recorte que já existe cobre o objeto inteiro
            if noite != min(nn) or not os.path.isfile(info): continue
            for q in tres: func(R, m, q); alcanca(aid, m, noite, q)
            jo = json.load(open(info)); vs = [v for q in tres for v in VIS.get((aid, noite, q), [])]
            if vs and "rect" in jo:
                u, r = uniao(vs), jo["rect"]; falta = max(r[0] - u[0], r[1] - u[1], u[2] - r[2], u[3] - r[3]) - alcance.FOLGA; log("CURTO" if falta > 6 else "inteiro", aid, r, u, falta)
            continue
        if os.path.isfile(info) and not refaz:
            if "igual" not in json.load(open(info)) and any(k > noite and k in NOITES and not os.path.isfile(os.path.join(SAI, f"{aid}_n{k}.json")) for k in nn):      # falta uma noite seguinte: ela vai querer comparar com esta
                for q in tres: VISTA.setdefault((aid, noite), {})[q] = olha(aid, func, m, q, noite).astype(np.float16)
            continue
        # recorte: união do que mudou no primeiro, no meio e no último quadro
        cs = []
        for q in tres: ultimo = olha(aid, func, m, q, noite); VISTA.setdefault((aid, noite), {})[q] = ultimo.astype(np.float16); cs += caixas(casa(noite, LAMP[(aid, noite, q)]), ultimo)
        cs += [v for q in tres for v in VIS.get((aid, noite, q), [])]
        if not cs: log("NADA MUDOU em", aid, noite); continue
        c = uniao(cs); f = W // w
        ant = [n for n in nn if n < noite and os.path.isfile(os.path.join(SAI, f"{aid}_n{n}.json"))]; igual = None            # a base não mudou ali? aproveita o recorte da noite anterior
        for n in ant:
            jo = json.load(open(os.path.join(SAI, f"{aid}_n{n}.json")));
            if "igual" in jo: continue
            r = jo["rect"]; a_, b_ = (peq[k][:, r[1] // f:r[3] // f, r[0] // f:r[2] // f] for k in (n, noite))
            if (np.abs(a_ - b_).max(0) > 0.05).mean() < 0.004: igual = n
        if igual: json.dump(dict(igual=igual), open(info, "w")); log(aid, noite, "igual à noite", igual); continue
        am_ = AM if len(qs) < 6 else max(14, AM * 2 // 3); zero = None; tam = []
        for n in reversed([] if "cheio" in kv else ant):
            if "igual" in json.load(open(os.path.join(SAI, f"{aid}_n{n}.json"))): continue
            rp = pedacos(aid, n, noite, c)
            if rp:
                feito = remenda(aid, func, qs, n, noite, *rp, am_); json.dump(dict(rect=rp[0], quadros=[float(q) for q in qs], de=n), open(info, "w")); log(aid, noite, "remendo da noite", n, rp[1], "%.0f%%" % (100 * feito / (area(rp[0]) * len(qs)))); break
        else: n = None
        if n: continue
        for i, q in enumerate(qs):                                                      # do 2º quadro em diante, só o pedaço que difere do 1º
            V = VISTA[(aid, noite)]; cq = c
            if q not in V: V[q] = olha(aid, func, m, q, noite).astype(np.float16)
            v = V[q].astype(np.float32); l0, lq = LAMP[(aid, noite, qs[0])], LAMP[(aid, noite, q)]
            if i == 0: zero = v
            else:
                k = caixas(zero, v, 0.018) if l0 == lq else caixas(casa(noite, l0), zero, 0.018) + caixas(casa(noite, lq), v, 0.018); k = uniao(k) if k else [c[0], c[1], c[0] + 32, c[1] + 32]; k = [max(k[0], c[0]), max(k[1], c[1]), min(k[2], c[2]), min(k[3], c[3])]
                if k[2] > k[0] and k[3] > k[1] and area(k) < 0.75 * area(c): cq = k
            P = onde_muda(casa(noite, lq), v, cq)
            if "cheio" not in kv and sum(map(area, P)) + CHAMADA * len(P) < 0.9 * area(cq) + CHAMADA: d = pedaco_a_pedaco(func, q, noite, cq, P, am_)
            else: P = [cq]; func(R, m, q); render.prepara(am_, W, H); d = render.renderiza(cq, True, am_, W, H); m.desfazer()
            grava(os.path.join(SAI, f"{aid}_n{noite}_{i}.npz"), d, cq, GRUPOS); tam.append(round(100 * sum(map(area, P)) / area(c)))
        json.dump(dict(rect=c, quadros=[float(q) for q in qs]), open(info, "w")); log(aid, noite, c, "%.0f%%" % ((c[2] - c[0]) * (c[3] - c[1]) / W / H * 100), len(qs), "quadro(s)", tam)
for aid, (cena, muda, qs, noite) in ({} if TROCA or "base" in kv else getattr(mod, "EXTRA", {})).items():
    info = os.path.join(SAI, f"{aid}_n{noite}.json")
    if (so and aid not in so) or noite not in NOITES or (os.path.isfile(info) and not refaz): continue
    base.cena_nova(); base._mats.clear(); R = cena()
    for i, q in enumerate(qs): muda(R, q); render.prepara(AM, W, H); grava(os.path.join(SAI, f"{aid}_n{noite}_{i}.npz"), render.renderiza(None, True, AM, W, H), (0, 0, W, H), GRUPOS); log(aid, noite, "quadro", i)
    json.dump(dict(rect=[0, 0, W, H], quadros=[float(q) for q in qs]), open(info, "w"))
render.fim(); log("PRONTO", nome)
