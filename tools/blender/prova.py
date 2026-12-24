"""Render rápido de um cômodo para olhar: blender -b --factory-startup -P prova.py -- <comodo> <saida.png> [larg] [amostras] [estado=...] [anom=...]"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, numpy as np
import base, render
A = sys.argv[sys.argv.index("--") + 1:]
kv = dict(a.split("=", 1) for a in A if "=" in a); A = [a for a in A if "=" not in a]
nome, saida = A[0], A[1]; larg = int(A[2]) if len(A) > 2 else 640; am = int(A[3]) if len(A) > 3 else 16
base.cena_nova(); mod = importlib.import_module("comodo_" + nome)
t0 = time.time(); arg = {"ano": int(kv["ano"])} if "ano" in kv else {}
R = mod.monta(**arg); print("MONTA %.1fs" % (time.time() - t0))
if "noite" in kv and int(kv["noite"]) in getattr(mod, "ESTADOS", {}): mod.ESTADOS[int(kv["noite"])](R)
if "anom" in kv:
    m = base.Muda(); mod.ANOM[kv["anom"]](R, m) if "q" not in kv else mod.ANOM[kv["anom"]](R, m, float(kv["q"]))
render.prepara(am, larg, larg * 9 // 16); t0 = time.time()
d = render.renderiza(limpa_="crua" not in kv); print("RENDER %.1fs" % (time.time() - t0))
pesos = dict(render.PESOS)
if "pesos" in kv: pesos.update(zip(base.GRUPOS, map(float, kv["pesos"].split(","))))
ex = float(kv.get("expo", getattr(mod, "EXPO", 1.0)))
l = render.revela(d, pesos, ex); f = render.filtro(l, metade=larg >= 1100, grao=float(kv.get("grao", 0.02)), pivo=float(kv.get("pivo", getattr(mod, "PIVO", 0.33))))
render.salva_png(f, saida)
c = f[f.shape[0] // 8: -f.shape[0] // 8, f.shape[1] // 8: -f.shape[1] // 8] * 255
print("TOM media %.0f p5 %.0f p95 %.0f" % (c.mean(), np.percentile(c, 5), np.percentile(c, 95)), "| grupos", {g: round(float(d[g].mean()), 3) for g in base.GRUPOS})
if "luz" in kv: np.savez_compressed(kv["luz"], **{k: v.astype(np.float16) for k, v in d.items()})
render.fim()
