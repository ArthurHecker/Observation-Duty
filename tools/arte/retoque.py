#!/usr/bin/env python3
"""Passada leve de imagem por IA sobre um render, para a pele e o cabelo perderem a cara de computador (precisa de SD_CLI, SD_MODELO e SD_TAESD).
    python3 tools/arte/retoque.py davi 0.35:3 0.45:8 …   → build/rostos/davi_ia_<força>_<semente>.png
    python3 tools/arte/retoque.py davi usa 0.45 8        → build/rostos/davi_pronto.png (fotos.py prefere este)"""
import os, subprocess, sys, time
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fotos as F
PEDE = {"davi": "black and white night photograph from an intercom camera, seen from above, top of the head of a child with wet dark messy hair and short fringe, only the forehead visible at the bottom edge, long pale thin fingers touching the glass, empty cobblestone street at night, an old van parked, lamp post, grainy, realistic"}


def entrada(q):
    a = F.fios(F.cinza(F.tem(q))) if q == "davi" else F.cinza(F.tem(q)); im = Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).convert("RGB").resize((512, 512), Image.LANCZOS); p = os.path.join(F.ROSTOS, q + "_entra.png"); im.save(p); return p


if __name__ == "__main__":
    q, r = sys.argv[1], sys.argv[2:]
    if r and r[0] == "usa": Image.open(os.path.join(F.ROSTOS, f"{q}_ia_{r[1]}_{r[2]}.png")).save(os.path.join(F.ROSTOS, q + "_pronto.png")); print(q + "_pronto.png"); sys.exit()
    p = entrada(q)
    for par in r or ["0.30:3", "0.40:3", "0.40:11", "0.50:5", "0.50:19", "0.60:7"]:
        f, s = par.split(":"); t = time.time(); x = subprocess.run(["nice", "-n", "13", os.environ["SD_CLI"], "-m", os.environ["SD_MODELO"], "--taesd", os.environ["SD_TAESD"], "-p", PEDE[q], "-W", "512", "-H", "512", "--steps", "8", "--cfg-scale", "1.0", "--sampling-method", "euler", "-i", p, "--strength", f, "-s", s, "-o", os.path.join(F.ROSTOS, f"{q}_ia_{f}_{s}.png"), "-t", "2"], capture_output=True, text=True)
        print("RETOQUE", q, par, "ok" if x.returncode == 0 else "ERRO " + x.stderr[-300:], "%.0fs" % (time.time() - t), flush=True)
