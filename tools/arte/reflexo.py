#!/usr/bin/env python3
"""O reflexo na tela apagada (derrota): junta as luzes de build/guarita/reflexo.npz (tools/blender/reflexo.py), espelha e grava reflexo.webp (só o vigia) e reflexo_ela.webp (os dois).
    python3 tools/arte/reflexo.py [previa.jpg]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
R = Path(__file__).resolve().parents[2]; z = np.load(R / "build/guarita/reflexo.npz"); PES = dict(amb=0.55, lamp=0.10, out=0.85, ir=0.55); ims = []
soma = lambda q: sum((v.mean(-1) if v.ndim == 3 else v) * p for v, p in ((z[f"{q}_{g}"].astype(np.float32), p) for g, p in PES.items()))
A, B = soma("voce"), soma("ela"); e = 1.35 / float(np.quantile(B, 0.985))                         # a mesma exposição nas duas: nada muda no vigia quando ela aparece
for nome, v in (("reflexo", A), ("reflexo_ela", B)):
    l = 1 - np.exp(-v * e); l = np.clip((l - 0.03) / 0.97, 0, 1) ** 1.12 * 0.62; h, w = l.shape; y, x = np.mgrid[0:h, 0:w].astype(np.float32); q = ((x / w - 0.5) * 2) ** 2 + ((y / h - 0.5) * 2) ** 2; l = l * np.clip(1.08 - 0.42 * q, 0, 1)      # o vidro escurece para as bordas
    im = Image.fromarray((np.clip(l, 0, 1)[:, ::-1] * 255).astype(np.uint8)).resize((960, 540), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.9)); a = np.asarray(im, np.float32); a = a + 0.22 * np.roll(a, (3, 5), (0, 1)); im = Image.fromarray(np.clip(a / 1.12, 0, 255).astype(np.uint8)).convert("RGB")      # o segundo reflexo, na face de dentro do vidro
    im.save(R / f"project/assets/guarita/{nome}.webp", quality=90, method=6); ims.append(im)
print("REFLEXO ok", [i.size for i in ims])
if len(sys.argv) > 1: j = Image.new("RGB", (1924, 540)); j.paste(ims[0], (0, 0)); j.paste(ims[1], (964, 0)); j.save(sys.argv[1], quality=88)
