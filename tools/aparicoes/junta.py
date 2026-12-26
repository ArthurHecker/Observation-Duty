#!/usr/bin/env python3
"""Junta os nomes e a história das aparições antigas (nomes.txt, historia.txt) com os das fichas da rodada 7 (tools/dados/novas/*.txt)
em build/aparicoes/, de onde as páginas e o índice leem. Quem chama é o tools/aparicoes.sh e o monta.py."""
import os, sys
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); D = os.path.join(R, "build", "aparicoes")
sys.path.insert(0, os.path.join(R, "tools", "dados"))
import novas


def junta():
    os.makedirs(D, exist_ok=True); fs = novas.le(); ant = lambda n: open(os.path.join(R, "tools", "aparicoes", n), encoding="utf-8").read().rstrip("\n").split("\n"); tem = {l.split(" | ")[0] for l in ant("nomes.txt")}
    nomes = ant("nomes.txt") + [" | ".join([b["id"], b["titulo"]] + ([b["mira"].replace(" ", "")] if b.get("mira") else [])) for b in fs if b["id"] not in tem]
    hist = ant("historia.txt") + [f"{b['id']} | {b['historia'].split(' | ', 1)[0].strip()} | {b['historia'].split(' | ', 1)[1].strip()}" for b in fs if b.get("historia")]
    for n, l in (("nomes.txt", nomes), ("historia.txt", hist)): open(os.path.join(D, n), "w", encoding="utf-8").write("\n".join(l) + "\n")
    return D


if __name__ == "__main__": print(junta())
