#!/usr/bin/env python3
"""Confere os textos do jogo: chave sem português ou sem inglês, %d e %s trocados entre as línguas, chave usada e inexistente, chave sobrando
e texto visível escrito direto no código. Sai com erro se achar alguma coisa (roda em tools/run_tests.sh)."""
import csv, glob, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); P = os.path.join(R, "project"); ruins = 0


def ruim(*a):
    global ruins
    ruins += 1; print("FALHA", *a)


L = list(csv.reader(open(os.path.join(P, "localization", "translations.csv"), encoding="utf-8"))); assert L[0] == ["keys", "pt_BR", "en"], L[0]; T = {}
for l in L[1:]:
    if len(l) != 3: ruim("linha com", len(l), "colunas:", l[:1]); continue
    if l[0] in T: ruim("chave repetida:", l[0])
    T[l[0]] = l[1:]
marca = lambda s: sorted(re.findall(r"%[-+0-9.]*[a-z]", s.replace("%%", "")))      # "15% mais" é porcentagem, não marca
for k, (pt, en) in T.items():
    if not pt.strip(): ruim("sem português:", k)
    if not en.strip(): ruim("sem inglês:", k)
    if marca(pt) != marca(en): ruim("marcas diferentes:", k, marca(pt), marca(en))
    if len(pt) > 24 and pt == en and k != "RADIO_NOMES": ruim("inglês igual ao português:", k)
    if "  " in pt or "  " in en or "—" in pt + en: ruim("espaço duplo ou travessão:", k)
fontes = glob.glob(os.path.join(P, "scripts", "**", "*.gd"), recursive=True); cod = {f: open(f, encoding="utf-8").read() for f in fontes}; tudo = "\n".join(cod.values()); dados = "\n".join(open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(P, "data", "*.json")))
literais = set(re.findall(r'"([A-Za-z0-9_%]+)"', tudo)) | set(re.findall(r'"([A-Za-z0-9_]+)"', dados)); fixas = set(re.findall(r'\btr\("([^"]+)"\)', tudo))
for k in sorted(fixas - set(T)): ruim("usada no código e sem texto:", k)
prefixos = set(re.findall(r'"([A-Z][A-Z0-9]*_)"', tudo)) | set(re.findall(r'"([A-Z][A-Z0-9]*_)[%][sd]"', tudo)) | {m.split("%")[0] for m in literais if "%" in m and re.match(r"[A-Z0-9]+_", m)}
sobra = sorted(k for k in T if k not in literais and not any(k.startswith(p) for p in prefixos | {"FIM_NOME_"} if p) and not k.endswith("_T"))
if sobra: print("aviso: sem uso aparente:", len(sobra), " ".join(sobra[:40]))
NOMES = {"VÉU · ", "English", "Português"}                                              # a marca e os nomes das línguas não se traduzem
visivel = re.compile(r'(?:\.text\s*=\s*|rotulo\(|botao\(|papel\(|titulo\(|legenda\()\s*"([^"]*)"')
for f, t in cod.items():
    for i, l in enumerate(t.split("\n"), 1):
        l = "" if l.lstrip().startswith("#") else l.split("  #")[0]
        for m in visivel.findall(l):
            if m not in NOMES and re.search(r"[A-Za-zÀ-ú]{3,}", re.sub(r"%[-+ 0-9.]*[a-z]", "", m)) and m not in T and "fps" not in m: ruim("texto escrito no código:", os.path.relpath(f, P) + ":" + str(i), repr(m))
        for m in re.findall(r'"([^"]*[áàâãéêíóôõúçÁÀÂÃÉÊÍÓÔÕÚÇ][^"]*)"', l):
            if m not in NOMES and "print" not in l and "push_" not in l and "erro" not in l.lower(): ruim("texto com acento no código:", os.path.relpath(f, P) + ":" + str(i), repr(m[:70]))
print("ok", len(T), "textos em português e inglês;", len(fixas), "chaves fixas no código"); print("resultado:", ruins, "falha(s)"); sys.exit(1 if ruins else 0)
