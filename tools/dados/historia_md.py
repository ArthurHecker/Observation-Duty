#!/usr/bin/env python3
"""Refaz a seção 13 de docs/HISTORIA.md: as cenas das rodadas 7 e 8 que contam a história, tiradas da linha `historia:` das fichas (tools/dados/novas/*.txt)."""
import json, os, re, sys
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import novas
D = os.path.join(R, "docs", "HISTORIA.md"); T = "## 13. Mudanças de 25 a 27-12-2026"; VELHO = "## 13. Mudanças de 25 e 26-12-2026"
CAM = {c: v["cam"] for c, v in json.load(open(os.path.join(R, "project", "data", "rooms.json"), encoding="utf-8"))["comodos"].items()}
NOME = {l.split(" | ")[0][7:]: l.split(" | ")[1].strip() for l in open(os.path.join(R, "tools", "dados", "textos.txt"), encoding="utf-8") if l.startswith("COMODO_")}
fs = [b for b in novas.le() if b.get("historia")]; cs = sorted({b["comodo"] for b in fs}, key=lambda c: int(CAM.get(c, 99)))
L = [T, "", "**A casa ganhou três câmeras.** O banheiro (CAM 6) aparece desde a noite 1, o jardim dos fundos (CAM 4) desde a noite 2 e o sótão (CAM 10) na noite 3. A CAM 0,",
     "que mostra a sua guarita por fora, deixou de ser enfeite: é por ela que se confere se quem tocou o interfone é gente.", "",
     f"**Mais {len(fs)} cenas contam a história.** Como as de antes, cada uma fica parada (ou se mexe devagar) na frente da câmera até alguém reportar, e o laudo do dia seguinte dá a pista.", ""]
for c in cs:
    L += [f"### {NOME.get(c, c)} (CAM {CAM.get(c, '?')})", "", "| O que aparece | De quando é | O que conta |", "|---|---|---|"] + ["| %s | %s | %s |" % (b["titulo"], *[x.strip() for x in b["historia"].split(" | ", 1)]) for b in fs if b["comodo"] == c] + [""]
L += ["", open(os.path.join(R, "tools", "dados", "historia_r8.md"), encoding="utf-8").read().rstrip("\n")]      # a seção 14, escrita à mão
L += ["", open(os.path.join(R, "tools", "dados", "historia_r9.md"), encoding="utf-8").read().rstrip("\n")]      # a 15
L += ["", open(os.path.join(R, "tools", "dados", "historia_r10.md"), encoding="utf-8").read().rstrip("\n")]     # e a 16
s = open(D, encoding="utf-8").read().replace(VELHO, T); s = s[:s.index(T)].rstrip("\n") if T in s else s.rstrip("\n"); open(D, "w", encoding="utf-8").write(s + "\n\n" + "\n".join(L).rstrip("\n") + "\n"); print(len(fs), "cenas em", len(cs), "cômodos")
