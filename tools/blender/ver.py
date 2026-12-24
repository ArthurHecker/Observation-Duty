#!/usr/bin/env python3
"""Mexe na luz de um render guardado (npz) sem renderizar de novo e põe ao lado da referência.
    python3 tools/blender/ver.py prova.npz saida.jpg [amb=1 lamp=1 out=1 ir=0 expo=1 ganho=1.2 suave=0.66] [ref=arquivo.jpg]"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tom import *
from PIL import Image
kv = dict(a.split("=", 1) for a in sys.argv[3:]); d = {k: v.astype(np.float32) for k, v in np.load(sys.argv[1]).items()}
pes = {g: float(kv.get(g, PESOS[g])) for g in GRUPOS}
f = filtro(revela(d, pes, float(kv.get("expo", 1))), metade=d["amb"].shape[1] >= 1100, ganho=float(kv.get("ganho", 1.2)), suave=float(kv.get("suave", 0.66)), pivo=float(kv.get("pivo", 0.33)), grao=0.02)


def tom(a):
    h, w = a.shape; c = a[h // 8:-h // 8, w // 8:-w // 8]; return "media %.0f p5 %.0f p95 %.0f" % (c.mean(), np.percentile(c, 5), np.percentile(c, 95))
im = Image.fromarray((f * 255).astype(np.uint8)); print("RENDER", tom(np.asarray(im, np.float32)))
if "ref" in kv:
    r = Image.open(kv["ref"]).convert("L"); print("REF   ", tom(np.asarray(r, np.float32))); r = r.resize((960, 540)); im = im.resize((960, 540), Image.LANCZOS)
    j = Image.new("L", (1930, 540)); j.paste(r, (0, 0)); j.paste(im, (970, 0)); im = j
im.save(sys.argv[2], quality=90)
