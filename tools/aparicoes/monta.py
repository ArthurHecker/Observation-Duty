#!/usr/bin/env python3
"""O índice da pasta Aparicoes: uma folha com todas as fotos de cada câmera (00_todas.jpg) e o LEIA-ME.md.
    python3 tools/aparicoes/monta.py [pasta]"""
import json, os, re, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guarita import R, P, SONS, fonte, quebra
from junta import junta

A = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, "Aparicoes"); J = lambda n: json.load(open(os.path.join(R, "project", "data", n + ".json"), encoding="utf-8"))
AN = {a["id"]: a for a in J("anomalies")}; TX = {}
for arq in ("textos", "laudos"):
    for l in open(os.path.join(R, "tools", "dados", arq + ".txt"), encoding="utf-8"):
        if " | " in l and not l.startswith("#"): k, pt = l.split(" | ")[:2]; TX[k.strip()] = pt.strip()
NOME = {l.split(" | ")[0]: l.split(" | ")[1].strip() for l in open(os.path.join(junta(), "nomes.txt"), encoding="utf-8") if " | " in l and l[0] != "#"}; NOME.update({p[0]: p[1] for p in P})
COL, W, H = 5, 380, 214
fer = lambda a: TX["F_" + a["ferramenta"].upper()].lower() if a.get("ferramenta") else ""; OLHA = {1: "percebe quem olha", 2: "gente: quebra a câmera"}      # data/anomalies.json, "encara"
h_ = os.path.join(R, "build", "aparicoes", "historia.txt"); HIST = {q[0].strip(): (q[1].strip(), q[2].strip()) for q in (l.rstrip("\n").split(" | ") for l in open(h_, encoding="utf-8") if " | " in l and l[0] != "#")} if os.path.isfile(h_) else {}

NO = J("nights"); noites = lambda a: ", ".join(str(int(n)) for n in a["noites"] if a["comodo"] == "*" or a["comodo"] in NO[str(int(n))]["cameras"])      # a câmera do cômodo precisa já existir: o sótão só entra na terceira noite


num = lambda f: int(f.split("_")[0])


def folha(pasta, fs):
    c = [Image.open(os.path.join(pasta, f)).convert("RGB").crop((28, 28, 1148, 658)).resize((W, H), Image.LANCZOS) for f in fs]; li = -(-len(fs) // COL); alt = H + 92; o = Image.new("RGB", (COL * (W + 14) + 14, li * alt + 14), "#0b0b0c"); d = ImageDraw.Draw(o)
    for i, f in enumerate(fs):
        x, y = 14 + i % COL * (W + 14), 14 + i // COL * alt; o.paste(c[i], (x, y)); i_ = re.sub(r"^\d+_|\.jpg$", "", f); ls = quebra(d, f"{num(f)}. {NOME.get(i_, i_)}", fonte(19), W)[:2]
        for n, l in enumerate(ls): d.text((x, y + H + 7 + n * 23), l, font=fonte(19), fill="#efede8")
        if i_ in AN: d.text((x, y + H + 7 + len(ls) * 23), ", ".join(q for q in ("só na " + fer(AN[i_]) if fer(AN[i_]).startswith("câmera") else "só no " + fer(AN[i_]) if fer(AN[i_]) else "", OLHA.get(AN[i_].get("encara"), "")) if q), font=fonte(17, 500), fill="#d8656a")
    o.save(os.path.join(pasta, "00_todas.jpg"), quality=84)


def main():
    ps = sorted((p for p in os.listdir(A) if re.match(r"\d+_", p) and os.path.isdir(os.path.join(A, p))), key=lambda p: int(p.split("_")[0])); L = []; tot = 0; HI = []
    for p in ps:
        fs = sorted((f for f in os.listdir(os.path.join(A, p)) if re.match(r"\d+_", f) and f != "00_todas.jpg"), key=num)      # há cômodo com mais de 99
        if not fs: continue
        folha(os.path.join(A, p), fs); cam, com = p.split("_", 1); gua = com == "guarita"; tot += 0 if gua else len(fs)
        L += ["", f"## CAM {cam}: {'a sua guarita, vista por fora' if com == 'camera_zero' else TX['COMODO_' + com]} ({len(fs)})" if not gua else f"## Na guarita ({len(fs)})", ""]
        if gua: L += ["Quase nada daqui se reporta. Cada página diz o que fazer.", ""]
        L += [f"![{com}]({p}/00_todas.jpg)", "", "| Nº | O que acontece | Onde se vê | Fique olhando e… | Noites |" if not gua else "| Nº | O que acontece | O que fazer | Noites |", "|---|---|---|---|---|" if not gua else "|---|---|---|---|"]
        for f in fs:
            i = re.sub(r"^\d+_|\.jpg$", "", f); lk = f"[{NOME.get(i, i)}]({p}/{f})"
            if gua: q = [x for x in P if x[0] == i][0]; L.append(f"| {num(f)} | {lk} | {q[4][0]} | {q[3]} |"); continue
            if i in HIST: HI.append(f"| {lk} | CAM {cam} | {noites(AN[i])} | {HIST[i][0]} | {HIST[i][1]} |")
            a = AN[i]; olha = {1: "**ela percebe, e pode matar**", 2: "a pessoa quebra a câmera"}.get(a.get("encara"), "–")
            L.append(f"| {num(f)} | {lk}{' ⭐' if a.get('evidencia') else ''} | {fer(a) or 'câmera comum'} | {olha} | {noites(a)} |")
    topo = ["# Aparições do Vigia 13", "", f"São **{tot} aparições que valem reporte**, uma imagem para cada uma. Na imagem: a foto da câmera com a mudança marcada em vermelho e a bolinha no melhor lugar, o cômodo como era antes e, do lado direito, como reportar. ⭐ marca as evidências: registre antes de apontar.", "",
            "**Para reportar, toque em Reportar, leve a bolinha até o que mudou e solte.** Vale qualquer parte do que mudou. Se for um ladrão, a polícia é chamada sozinha.", "",
            "O retângulo vermelho e a foto do cômodo normal só existem aqui. No jogo, nada mostra como era antes.", "", "Cada partida sorteia quais aparecem e a que horas."]
    falta = [TX["COMODO_" + c] for c in J("rooms")["ordem"] if not any(p.endswith("_" + c) and p[0] != "0" or c == "guarita" for p in ps)]
    if falta: topo += ["", "**Ainda faltam:** " + ", ".join(falta) + ". O desenho novo desses cômodos está sendo feito."]
    if HI: topo += ["", f"## As {len(HI)} cenas da história", "", "Cada uma é um instante do que aconteceu nesta casa, ou do que está para acontecer, parado na frente da câmera. O laudo do dia seguinte dá o fato em poucas palavras. **Aqui embaixo está tudo contado.**", "", "| O que aparece | Câmera | Noites | De quando é | O que conta |", "|---|---|---|---|---|", *HI]
    fim = ["", "## Sons, sem imagem", "", "Só se ouvem, e servem para assustar: " + ", ".join(SONS) + "."]
    open(os.path.join(A, "LEIA-ME.md"), "w", encoding="utf-8").write("\n".join(topo + L + fim) + "\n"); print(tot, "aparições;", len(ps), "pastas")


main()
