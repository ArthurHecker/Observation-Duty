"""Folha de conferência: várias anomalias de um cômodo numa imagem só, pequenas e rápidas.
    blender -b --factory-startup -P folha.py -- <comodo> <saida.png> <noite> [id[:q],id…] [larg=480] [am=6] [col=3] [rec=x0,y0,x1,y1 (0–1)] [zoom=x0,y0,x1,y1 zl=1600] [mede=1: quanto cada uma muda; ponha base primeiro]
    … auto=1 [am=6] [cel=480] [col=4]    rápida: acha sozinha o pedaço que mudou e assa só ele, no tamanho do jogo, com o nome e uma miniatura do cômodo embaixo. É a que se usa para conferir cenas novas"""
import sys, os, time, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, base, render
A = sys.argv[sys.argv.index("--") + 1:]; kv = dict(a.split("=", 1) for a in A if "=" in a); A = [a for a in A if "=" not in a]; nome, saida, noite = A[0], A[1], int(A[2])
L = int(kv.get("larg", 480)); am = int(kv.get("am", 6)); base.cena_nova(); mod = importlib.import_module("comodo_" + nome); render.BORDA = getattr(mod, "BORDA", True); R = mod.monta(); t0 = time.time()
for n in range(2, noite + 1):
    if n in getattr(mod, "ESTADOS", {}): mod.ESTADOS[n](R)
import tom
render.prepara(am, L, L * 9 // 16); B0 = render.renderiza(); MAPA = tom.mapa_ganho(B0, cfg=getattr(mod, "LOCAL", None))
ZL = int(kv.get("zl", 1600)); ZA = ZL * 9 // 16; ZR = [int(float(v) * (ZL, ZA)[i % 2]) for i, v in enumerate(kv["zoom"].split(","))] if "zoom" in kv else None      # zoom: só um pedaço, em tamanho maior
ids = A[3].split(",") if len(A) > 3 else [k for k in mod.ANOM]; ims = []; pes = dict(render.PESOS); pes.update(getattr(mod, "PESOS", {}))
if "pesos" in kv: pes.update(zip(base.GRUPOS, map(float, kv["pesos"].split(","))))
PV = getattr(mod, "PIVO", 0.33); G0 = tom.aplica_ganho(B0, MAPA); SV = MAPA[2]["suave"]; EXPO = tom.calibra(G0, nome, pes, PV, SV); print("FOLHA tom expo %.2f" % EXPO, "média %.0f p5 %.0f p95 %.0f" % tom.mede(tom.filtro(tom.revela(G0, pes, EXPO), metade=False, grao=0, pivo=PV, suave=SV)), "alvo", tom.ALVO[nome], flush=True)
if "auto" in kv:                                                                       # cada cena: uma olhada pequena na imagem toda, depois só o pedaço que mudou, grande
    from PIL import Image, ImageDraw, ImageFont
    CW = int(kv.get("cel", 480)); CH = CW * 7 // 9; w, h = 320, 180; W, H = 1280, 720; col = int(kv.get("col", 4))
    try: F1 = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf", 17)
    except OSError: F1 = ImageFont.load_default()
    def olha():                                                                        # mesma semente: fora do que mudou, os pontos são iguais
        render.prepara(6, w, h); d = render.renderiza(None, False, 6, w, h); return d, np.stack([np.clip(1 - np.exp(-d[g] * EXPO * (0.7 if g == "ir" else 1)), 0, 1) ** (1 / 2.2) for g in base.GRUPOS])
    def revela(d, r=None, cheio=(720, 1280)): d = tom.aplica_ganho(d, MAPA, r, cheio) if r else tom.aplica_ganho(d, MAPA); return Image.fromarray((render.filtro(render.revela(d, pes, EXPO), metade=False, grao=0, pivo=PV, suave=SV) * 255).astype(np.uint8))
    def caixas(a, b, lim=0.024):                                                       # a régua do render final (assa.py): médias de 5 × 5, manchas pequenas e fracas são ruído
        df = np.stack([np.abs(tom._caixa(x - y, 2)) for x, y in zip(a, b)]).max(0); m = df > lim; vis = np.zeros_like(m); cs = []
        for y, x in zip(*np.where(m)):
            if vis[y, x]: continue
            st = [(y, x)]; vis[y, x] = True; pts = []
            while st:
                cy, cx = st.pop(); pts.append((cy, cx))
                for i2 in range(max(0, cy - 3), min(h, cy + 4)):
                    for j2 in range(max(0, cx - 3), min(w, cx + 4)):
                        if m[i2, j2] and not vis[i2, j2]: vis[i2, j2] = True; st.append((i2, j2))
            ys, xs = zip(*pts); y0, y1, x0, x1 = min(ys), max(ys) + 1, min(xs), max(xs) + 1; v = df[y0:y1, x0:x1]; v = float(v[v > lim].sum())
            if len(pts) >= 14 or df[y0:y1, x0:x1].max() > lim * 3: cs.append((v, x0, y0, x1, y1))
        return sorted(cs, reverse=True)
    d0, p0 = olha(); cels = []
    for i in ids:
        k, _, q = i.partition(":"); m = base.Muda()
        if k != "base": mod.ANOM[k](R, m, float(q) if q else getattr(mod, "QUADROS", {}).get(k, [0])[0])
        d1, p1 = olha(); cs = [] if k == "base" else caixas(p1, p0); mini = revela(d1).convert("RGB")
        if not cs: r = [0, 0, W, H]; nota = "" if k == "base" else "NADA MUDOU"
        else:                                                                          # as manchas que somam 92% da mudança: luz e sombra fracas longe da figura não esticam o pedaço
            tot = sum(c[0] for c in cs); ac = 0; us = []
            for c in cs:
                us.append(c); ac += c[0]
                if ac >= 0.92 * tot: break
            r = [max(0, min(c[1] for c in us) * 4 - 24), max(0, min(c[2] for c in us) * 4 - 24), min(W, max(c[3] for c in us) * 4 + 24), min(H, max(c[4] for c in us) * 4 + 24)]
            nota = "%.0f%% da imagem, %d mancha(s)" % (100 * (r[2] - r[0]) * (r[3] - r[1]) / (W * H), len(cs))
        gde = (r[2] - r[0]) * (r[3] - r[1]) > 0.36 * W * H; e = 2 if gde else 1; z = [v // e for v in r]; render.prepara(am, W // e, H // e); d = render.renderiza(z, True, am, W // e, H // e); m.desfazer()
        g = revela(d, z, (H // e, W // e)).convert("RGB"); f = min(CW / g.width, CH / g.height, 2.0); g = g.resize((max(1, round(g.width * f)), max(1, round(g.height * f))), Image.LANCZOS)
        c = Image.new("RGB", (CW, CH + 94), (22, 22, 22)); c.paste(g, ((CW - g.width) // 2, (CH - g.height) // 2)); ImageDraw.Draw(mini).rectangle([r[0] // 4, r[1] // 4, r[2] // 4 - 1, r[3] // 4 - 1], outline=(255, 210, 60)); c.paste(mini.resize((160, 90), Image.LANCZOS), (0, CH + 4))
        t = ImageDraw.Draw(c); t.text((170, CH + 12), i, font=F1, fill=(255, 255, 255)); t.text((170, CH + 40), nota, font=F1, fill=(255, 120, 90) if "NADA" in nota else (150, 150, 150)); cels.append(c); print("FOLHA", i, "%.0fs" % (time.time() - t0), nota, flush=True)
        n = len(cels); j = Image.new("RGB", (min(n, col) * (CW + 6), -(-n // col) * (CH + 100)), (0, 0, 0)); [j.paste(x, (a % col * (CW + 6), a // col * (CH + 100))) for a, x in enumerate(cels)]; j.save(saida + ".tmp.png"); os.replace(saida + ".tmp.png", saida)      # salva a cada cena: se o tempo acabar, fica o que já saiu
    render.fim(); sys.exit(0)
for i in ids:
    k, _, q = i.partition(":"); m = base.Muda()
    if k != "base": mod.ANOM[k](R, m, float(q) if q else getattr(mod, "QUADROS", {}).get(k, [0])[0])
    render.prepara(am, L, L * 9 // 16); d = render.renderiza(*((ZR, True, am, ZL, ZA) if ZR else ())); m.desfazer(); d = tom.aplica_ganho(d, MAPA, ZR, (ZA, ZL)) if ZR else tom.aplica_ganho(d, MAPA); f = render.filtro(render.revela(d, pes, EXPO), metade=False, grao=0.008, pivo=PV, suave=SV)
    if "rec" in kv: x0, y0, x1, y1 = map(float, kv["rec"].split(",")); h, w = f.shape; f = f[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    pct = ""
    if "mede" in kv and not ZR:                                                         # quanto da imagem muda (mais de 12 níveis), sem grão: antecipa a §17.3
        fl = render.filtro(render.revela(d, pes, EXPO), metade=False, grao=0, pivo=PV, suave=SV) * 255; fl = tom._caixa(fl, 1)
        if k == "base": BASE = fl
        elif "BASE" in globals(): dd = np.abs(fl - BASE) > 12; pct = "%.2f%%" % (dd.mean() * 100)
    ims.append(f); print("FOLHA", i, "%.0fs" % (time.time() - t0), pct, flush=True)
c = int(kv.get("col", 3)); h, w = ims[0].shape; li = -(-len(ims) // c); j = np.zeros((li * (h + 4), c * (w + 4)), np.float32)
for i, f in enumerate(ims): y, x = i // c * (h + 4), i % c * (w + 4); j[y:y + h, x:x + w] = f
render.salva_png(j, saida); render.fim()
