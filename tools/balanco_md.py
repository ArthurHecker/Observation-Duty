#!/usr/bin/env python3
"""Escreve docs/BALANCO.md a partir da medida dos robôs:  tools/balance.sh 200 > build/balanco.txt && python3 tools/balanco_md.py build/balanco.txt"""
import datetime, json, os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
linhas = [json.loads(l[l.index("{"):]) for l in open(sys.argv[1], encoding="utf-8") if '"vence"' in l]
D = {(l["n"], l["r"]): l for l in linhas}; N = json.load(open(os.path.join(RAIZ, "project", "data", "nights.json")))
META = {1: 88, 2: 58, 3: 42}; ROBOS = [("passivo", "Quem não joga"), ("novato", "Novato"), ("medio", "Jogador médio"), ("bom", "Jogador bom")]
q = linhas[0]["q"]; pct = lambda n, r: 100.0 * D[(n, r)]["vence"] / D[(n, r)]["q"]
hora = lambda h: "%02d:%02d" % (int(h), int(h % 1 * 60)) if h else "não perde"
t = [f"# Equilíbrio das noites\n", f"Medido em {datetime.date.today():%d-%m-%Y} com robôs que jogam a simulação de verdade do jogo, com todos os eventos do roteiro ligados: **{q} noites por combinação**, cada uma com um sorteio diferente. Todo número de equilíbrio está em `project/data/nights.json`.\n",
     "## Vitórias na primeira tentativa\n", "| | Noite 1 | Noite 2 | Noite 3 |", "|---|---|---|---|", "| **Meta (jogador médio)** | " + " | ".join(f"**{META[n]}%**" for n in (1, 2, 3)) + " |"]
for r, nome in ROBOS: t.append(f"| {nome} | " + " | ".join("%.0f%%" % pct(n, r) for n in (1, 2, 3)) + " |")
fora = [n for n in (1, 2, 3) if abs(pct(n, "medio") - META[n]) > 10]; vence = [n for n in (1, 2, 3) if D[(n, "passivo")]["vence"]]
t.append("\n" + ("O jogador médio fica a até 10 pontos da meta nas três noites." if not fora else "**Fora da meta (mais de 10 pontos):** Noite " + ", ".join(map(str, fora)) + ".") + " " + ("Quem não joga perde sempre." if not vence else "**Quem não joga ainda vence** na Noite " + ", ".join(map(str, vence)) + "."))
t += ["\n## Como é uma noite\n", "| Noite | Jogador | Anomalias | Resolve | Erros | Noites em que ela chega ao vidro | Hora em que perde (mediana) |", "|---|---|---|---|---|---|---|"]
for n in (1, 2, 3):
    for r, nome in ROBOS: l = D[(n, r)]; t.append(f"| {n} | {nome} | {l['anom']:.1f} | {l['resolve']:.0f}% | {l['erros']:.1f} | {100 * l['perto'][5] / l['q']:.0f}% | {hora(l['morre'])} |".replace(".", ","))
t += ["\n## Notas de quem vence\n", "| Noite | Jogador | S | A | B | C | D |", "|---|---|---|---|---|---|---|"]
for n in (1, 2, 3):
    for r, nome in ROBOS[1:]: l = D[(n, r)]["letras"]; t.append(f"| {n} | {nome} | " + " | ".join(str(l.get(k, 0)) for k in "SABCD") + " |")
t += ["\n## Os números de cada noite\n", "| | Noite 1 | Noite 2 | Noite 3 |", "|---|---|---|---|"]
for nome, f in (("Duração", lambda c: "%.1f min" % (c["segundos_por_hora"] * 6 / 60)), ("Intervalo entre anomalias, antes das 3", lambda c: "%d a %d s" % tuple(c["intervalo"][0][1:])), ("Intervalo depois das 3", lambda c: "%d a %d s" % tuple(c["intervalo"][-1][1:])), ("Leves / médias / fortes, à meia-noite", lambda c: " / ".join("%.0f%%" % (100 * v) for v in c["forca"][0][1:])), ("Leves / médias / fortes, no fim da noite", lambda c: " / ".join("%.0f%%" % (100 * v) for v in c["forca"][-1][1:])), ("Sutil / média / óbvia", lambda c: " / ".join("%.0f%%" % (100 * v) for v in c["mistura"])), ("Anomalias para cada passo dela", lambda c: ", ".join(map(str, c["cerco"]["passos"]))), ("Tempo com ela no vidro", lambda c: "%d s" % c["cerco"]["vidro_seg"]), ("Anomalias ao mesmo tempo, no máximo", lambda c: str(c["max_ativas"]))): t.append(f"| {nome} | " + " | ".join(f(N[str(n)]).replace(".", ",") for n in (1, 2, 3)) + " |")
t += ["\n## Os robôs\n", "Eles olham uma câmera por vez, percebem uma mudança com uma certa chance por olhada (sutil, média, óbvia), demoram para mandar e às vezes erram o tipo. De tempos em tempos olham pela janela, para saber se ainda falta resolver alguma coisa, e atendem o interfone. Cada regra do Manual eles cumprem com uma chance: 45% o novato, 75% o médio, 95% o bom.\n", "| Jogador | Olha cada câmera por | Percebe (sutil / média / óbvia) | Erra o tipo |", "|---|---|---|---|", "| Novato | 4,5 a 7,5 s | 12 / 40 / 80% | 14% |", "| Jogador médio | 3,5 a 6 s | 22 / 58 / 92% | 8% |", "| Jogador bom | 2,6 a 4,2 s | 42 / 80 / 98% | 4% |",
     "\n**O que isto não mede:** se é divertido, se assusta e se uma pessoa de verdade percebe as mudanças numa tela de celular. Os robôs percebem por sorteio, e não por memória: decorar a casa pode ser mais difícil ou mais fácil do que a conta supõe. Isso só jogando.\n", "## Medir de novo\n", "```bash\ntools/balance.sh 200 passivo,novato,medio,bom > build/balanco.txt\npython3 tools/balanco_md.py build/balanco.txt\n```\n", "Mudou alguma coisa em `nights.json`? Rode antes com 40 noites (`tools/balance.sh 40 medio`) para acertar o rumo."]
open(os.path.join(RAIZ, "docs", "BALANCO.md"), "w", encoding="utf-8").write("\n".join(t) + "\n"); print("docs/BALANCO.md", "fora da meta: " + str(fora) if fora else "na meta")
