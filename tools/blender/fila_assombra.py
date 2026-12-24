#!/usr/bin/env python3
"""Um passo da fila de render: os fantasmas da casa (tools/blender/assombra.py) e, em seguida, o recorte final deles.
  py:tools/blender/fila_assombra.py [id …] [esc=1.5] [am=28]"""
import re, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]
p = subprocess.Popen(["nice", "-n", "11", "blender", "-b", "--factory-startup", "-P", str(R / "tools/blender/assombra.py"), "--", *sys.argv[1:]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
for l in p.stdout:
    if re.match(r"ASSOMBRA|.*(Error|line \d)", l) and "Not freed" not in l and "EGL" not in l: print(l.rstrip(), flush=True)
p.wait(); subprocess.run([sys.executable, str(R / "tools/arte/fantasmas.py"), "casa", *[a for a in sys.argv[1:] if "=" not in a]], check=True)
