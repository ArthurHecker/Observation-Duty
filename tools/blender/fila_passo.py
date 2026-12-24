#!/usr/bin/env python3
"""Passos da fila que juntam o Blender e o acabamento, um depois do outro (se um falhar, a fila avisa e segue para a próxima linha):
  py:tools/blender/fila_passo.py reflexo     o vigia e ela no vidro apagado do monitor (derrota)
  py:tools/blender/fila_passo.py dois        a foto de 1979 com os dois ao lado da avó, e a foto caída na mesa
  py:tools/blender/fila_passo.py dois_mesa   só a segunda metade: a foto caída na mesa
  py:tools/blender/fila_passo.py ela_perto   o rosto dela no vidro da janela
  py:tools/blender/fila_passo.py ela         o acabamento das figuras dela na rua (as camadas já renderizadas)"""
import re, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]


def blender(script, *a):
    p = subprocess.Popen(["nice", "-n", "11", "blender", "-b", "--factory-startup", "-P", str(R / "tools/blender" / script), "--", *a], cwd=R, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); erro = False
    for l in p.stdout:
        if "Not freed" in l or "EGL" in l: continue
        if re.match(r"(COR|FOTO|REFLEXO|ASSOMBRA|FIGURA)\b|.*(Error|line \d)", l): print(l.rstrip(), flush=True); erro |= "Error" in l
    if p.wait() or erro: raise SystemExit(f"PASSO: {script} deu Error ({p.returncode})")


def arte(script, *a): subprocess.run([sys.executable, str(R / "tools/arte" / script), *a], cwd=R, check=True)


def reflexo(): blender("reflexo.py"); arte("reflexo.py")
def dois(): blender("foto_cena.py"); arte("foto_dois.py"); dois_mesa()
def dois_mesa(): blender("guarita_cor.py", "caida", "larg=2000", "am=32", "so=dois", "base=1"); arte("guarita.py")          # larg = a da base já renderizada (build/guarita)
def ela_perto(): blender("assombra.py", "ela_perto"); arte("fantasmas.py", "perto")
def ela(): arte("guarita.py", "ela")


if __name__ == "__main__":
    for q in sys.argv[1:] or [sys.exit(__doc__)]: {"reflexo": reflexo, "dois": dois, "dois_mesa": dois_mesa, "ela_perto": ela_perto, "ela": ela}[q](); print("PASSO", q, "ok", flush=True)
