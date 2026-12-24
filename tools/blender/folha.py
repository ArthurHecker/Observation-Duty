"""Folha de conferência: várias anomalias de um cômodo numa imagem só, pequenas e rápidas.
    blender -b --factory-startup -P folha.py -- <comodo> <saida.png> <noite> [id[:q],id…] [larg=480] [am=6] [col=3] [rec=x0,y0,x1,y1 (0–1)] [zoom=x0,y0,x1,y1 zl=1600] [mede=1: quanto cada uma muda; ponha base primeiro]"""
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
