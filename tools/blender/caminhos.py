#!/usr/bin/env python3
"""As figuras prontas (build/figuras/*.blend) guardam o caminho inteiro das fotos de pele, roupa e textura. Se a pasta do projeto mudou de lugar, ou se a figura foi montada numa cópia, este passo aponta tudo para o projeto daqui.
    python3 tools/blender/caminhos.py [figura …]        (na fila: py:tools/blender/caminhos.py)"""
import os, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try: import bpy
except ImportError: bpy = None


def arruma(nome):
    arq = os.path.join(R, "build", "figuras", nome + ".blend"); bpy.ops.wm.open_mainfile(filepath=arq); mudou, falta = 0, []
    for im in bpy.data.images:
        q = bpy.path.abspath(im.filepath) if im.filepath else ""
        if not q or q.startswith(R + os.sep): continue
        novo = next((os.path.join(R, q[q.index(p) + 1:]) for p in ("/tools/blender/", "/build/", "/project/", "/docs/") if p in q), "")
        if novo and os.path.isfile(novo): im.filepath = novo; mudou += 1
        else: falta.append(q)
    if mudou: bpy.ops.wm.save_as_mainfile(filepath=arq, compress=True)
    if mudou or falta: print("CAMINHOS", nome, mudou, "arrumados" + ("; Error: faltam %s" % falta if falta else ""), flush=True)


if bpy: bpy.context.preferences.filepaths.save_version = 0; [arruma(n) for n in sys.argv[sys.argv.index("--") + 1:]]; print("CAMINHOS fim", flush=True)
else:
    nomes = sys.argv[1:] or sorted(f[:-6] for f in os.listdir(os.path.join(R, "build", "figuras")) if f.endswith(".blend"))
    r = subprocess.run(["nice", "-n", "11", "blender", "-b", "--factory-startup", "-P", os.path.abspath(__file__), "--", *nomes], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    print("\n".join(l for l in r.stdout.splitlines() if l.startswith("CAMINHOS") or "Error" in l)); sys.exit(r.returncode)
