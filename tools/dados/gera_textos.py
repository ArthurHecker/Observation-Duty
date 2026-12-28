#!/usr/bin/env python3
"""tools/dados/textos.txt + laudos.txt → project/localization/translations.csv (o arquivo que o Godot lê). Confere repetição e o que falta."""
import csv, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import novas
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = os.path.join(R, "tools", "dados"); T = {}


def le(arq, pre="", troca=False):
    aqui = set()
    for n, l in enumerate(open(os.path.join(D, arq), encoding="utf-8"), 1):
        l = l.rstrip("\n")
        if not l.strip() or l.startswith("#"): continue
        p = [x.strip() for x in l.split(" | ")]
        if len(p) != 3 or not all(p): sys.exit(f"{arq}:{n}: linha torta: {l}")
        k = pre + p[0]
        if k in (aqui if troca else T): sys.exit(f"{arq}:{n}: chave repetida: {k}")
        aqui.add(k)
        T[k] = [x.replace("\\n", "\n") for x in p[1:]]


le("textos.txt"); le("textos_r8.txt"); le("laudos.txt", "LAUDO_"); le("textos_r9.txt", troca=True); le("textos_r10.txt", troca=True)      # a rodada 9 troca o texto de chaves antigas
for b in novas.le():                                                                      # o laudo das aparições novas vem na ficha de cada uma
    if "LAUDO_" + b["id"] in T: sys.exit("laudo repetido: " + b["id"])
    T["LAUDO_" + b["id"]] = [b["laudo"], b["report"]]
for k, (a, b) in T.items():
    if a.count("%") != b.count("%"): sys.exit("quantidade de % diferente: " + k)
fal = [a["id"] for a in json.load(open(os.path.join(R, "project", "data", "anomalies.json"), encoding="utf-8")) if "LAUDO_" + a["id"] not in T]
if fal: sys.exit("sem laudo: " + ", ".join(fal))
# chaves escritas no código que não existem aqui
usa = set()
for d, _, fs in os.walk(os.path.join(R, "project", "scripts")):
    for f in fs:
        if f.endswith(".gd"): usa |= set(re.findall(r'tr\("([A-Z][A-Za-z0-9_]+)"\)', open(os.path.join(d, f), encoding="utf-8").read()))
falta = sorted(k for k in usa if k not in T)
if falta: print("AVISO, usadas no código e sem texto:", ", ".join(falta))
s = os.path.join(R, "project", "localization", "translations.csv")
with open(s, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["keys", "pt_BR", "en"]); [w.writerow([k, *v]) for k, v in T.items()]
print(len(T), "textos")
