#!/usr/bin/env python3
"""As roupas prontas do MakeHuman (CC0, pacote "makehuman_system_assets_cc0"), preparadas para o render.
    python3 tools/arte/roupas.py <pasta com os arquivos do pacote> [nome…]
Grava em tools/blender/mh/: clothes__<nome>.obj.gz e .mhclo.gz (a peça e como ela se prende ao corpo), roupa_<nome>_c.jpg (a cor vezes a sombra das dobras) e roupa_<nome>_n.jpg (o relevo)."""
import glob, gzip, os, sys
import numpy as np
from PIL import Image
SAI = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "blender", "mh"); T = 1024
quais = sys.argv[2:] or sorted({os.path.basename(f).split("__")[0] for f in glob.glob(os.path.join(sys.argv[1], "*__*.mhclo"))})
for n in quais:
    p = lambda fim: os.path.join(sys.argv[1], f"{n}__{n}{fim}")
    if not os.path.exists(p(".obj")) or not os.path.exists(p("_diffuse.png")): print("falta", n); continue
    for e in (".obj", ".mhclo"): open(os.path.join(SAI, f"clothes__{n}{e}.gz"), "wb").write(gzip.compress(open(p(e), "rb").read(), 9, mtime=0))
    im = lambda a: Image.open(a).convert("RGB").resize((T, T), Image.LANCZOS); c = np.asarray(im(p("_diffuse.png")), np.float32) / 255
    if os.path.exists(p("_ao.png")): c = c * (0.25 + 0.75 * np.asarray(im(p("_ao.png")), np.float32) / 255)
    Image.fromarray((c * 255).clip(0, 255).astype(np.uint8)).save(os.path.join(SAI, f"roupa_{n}_c.jpg"), quality=88, optimize=True)
    if os.path.exists(p("_normal.png")): im(p("_normal.png")).save(os.path.join(SAI, f"roupa_{n}_n.jpg"), quality=90, optimize=True)
    print("ok", n, sum(os.path.getsize(f) for f in glob.glob(os.path.join(SAI, f"*{n}*"))) // 1024, "KB")
