#!/usr/bin/env python3
"""Põe no ar a versão atual do jogo (build/web), se tudo passar.
    python3 tools/publica.py [ensaio=1]
Confere os textos, importa, roda os testes sem janela, exporta para a web e só então troca a pasta. A versão que estava no ar fica em build/web.antes.
Se algo falhar, nada muda no ar. O resultado, bom ou ruim, fica em build/publica.txt. Na fila de render é a linha "py:tools/publica.py", depois do último cômodo.
ensaio=1: faz tudo menos a troca; a exportação fica em build/web.novo."""
import fcntl, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ThreadPoolExecutor
from fecha import ESPERA, GODOT, R, godot_aberto

# dois de cada vez, os demorados em partes que não dependem uma da outra (nucleo: os grupos do teste; telas: os três formatos)
TESTES = [("nucleo_test", "so=cerco,lavadores,relatorio,semente,agenda"), ("nucleo_test", "so=vozes_e_visitas,ja_vividos,aula,depois_da_aula,noites,robos,finais,paradas"), ("regras_test",), ("sustos_test",), ("telas_test", "so=0"), ("telas_test", "so=1"), ("telas_test", "so=2"),
          ("rodada8_test",), ("rodada10_test", "so=bolinha,erros,queda,mora,fantasmas"), ("rodada10_test", "so=quarto,larga,guardado,tamanho,termica"), ("rodada9_test", "so=guarda,so_com_ela,moradores,nao_olham,vultos"), ("rodada9_test", "so=errada,letras,escuta,termica,quarto,avo"), ("virada_test", "so=menu,noites,opcoes,arquivo,almoxarifado,cobertura,gire"), ("virada_test", "so=prologo,dia,laudo,gameover,jogo"), ("mira_test",), ("portas_test",), ("perfil_test",), ("shader_check",), ("parse_check",), ("textos",)]
B = os.path.join(R, "build"); DIARIO = os.path.join(B, "publica.txt")


def diz(*l):
    t = time.strftime("%d-%m %H:%M ") + " ".join(str(x) for x in l); print("PUBLICA", t, flush=True)
    with open(DIARIO, "a", encoding="utf8") as f: f.write(t + "\n")


def roda(*c, env=None): return subprocess.run(c, cwd=R, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", env={**os.environ, **(env or {})})


def testa():
    def um(c):
        with tempfile.TemporaryDirectory() as t:                                          # o progresso salvo de quem joga neste computador não entra na conta
            r = roda("tools/run_tests.sh", *c, env={"SEM_IMPORT": "1", "XDG_DATA_HOME": t})
        if r.returncode: diz("falhou:", *c, "|", *[l.strip() for l in r.stdout.splitlines() if re.search(r"FALHA|SCRIPT ERROR|Parse Error|NENHUM TESTE", l)][:6])
        return r.returncode
    with ThreadPoolExecutor(2) as f: return [c[0] for c, x in zip(TESTES, f.map(um, TESTES)) if x]


def falta_arte():
    """O que a derrota, a foto e ela na rua usam sai de renders da fila. Se um deles não saiu (a máquina ficou sem memória, por exemplo), a cena rodaria vazia ou com a imagem antiga: melhor não publicar."""
    A = os.path.join(R, "project", "assets"); I = json.load(open(os.path.join(A, "placas", "indice.json"), encoding="utf8")); g = open(os.path.join(R, "project", "scripts", "ui", "tela_gameover.gd"), encoding="utf8").read(); f = []
    f += [f"{c}: {a}" for c, a in sorted(set(re.findall(r'"(guarita|fim|fim_perto)", "(fim_\w+)"', g))) if a != "fim_perto" and a not in I.get(c, [])] + [f"placa {c}" for c in ("guarita", "fim", "fim_perto") if not os.path.isfile(os.path.join(A, "placas", c + ".vg"))]
    im = {"guarita/reflexo": "arte/reflexo.py", "guarita/reflexo_ela": "arte/reflexo.py", "guarita/caida_dois": "arte/foto_dois.py", "foto/dois": "arte/foto_dois.py", "ela/vidro": "blender/assombra.py:retrato", **{f"guarita/janela_ela{k}": "" for k in range(1, 7)}}
    marcas = os.path.join(B, "marcas_arte.json"); M = json.load(open(marcas, encoding="utf8")) if os.path.isfile(marcas) else {}
    for n, quem in im.items():
        i = os.path.join(A, n + ".webp"); quem, _, fn = quem.partition(":")
        if not os.path.isfile(i): f.append(os.path.relpath(i, A)); continue
        if not quem: continue
        g = os.path.join(R, "tools", quem); velha = os.path.getmtime(i) < os.path.getmtime(g) - 86400 / 4                          # de antes de o gerador mudar
        if fn:                                                                            # gerador que faz muitas imagens: só conta a função que desenha esta
            h = hashlib.md5(re.search(r"^def %s\(.*?(?=^\S)" % fn, open(g, encoding="utf8").read(), re.S | re.M).group(0).encode()).hexdigest(); velha = velha and M.get(n) != h
            if not velha: M[n] = h
        if velha: f.append(os.path.relpath(i, A) + " (antiga)")
    with open(marcas, "w", encoding="utf8") as m: json.dump(M, m)
    return f


def confere(d):
    """A pasta exportada está inteira?"""
    h = os.path.join(d, "index.html")
    if not os.path.isfile(h): return "sem index.html"
    p = [f for f in os.listdir(d) if f.endswith(".pck")]
    if len(p) != 1 or os.path.getsize(os.path.join(d, p[0])) < 50e6: return "pacote do jogo faltando ou pequeno demais: %s" % p
    if p[0][:-4] not in open(h, encoding="utf8").read(): return "index.html não aponta para " + p[0]
    return next(("falta " + f for f in ("index.js", "index.wasm", "version.txt") if not os.path.isfile(os.path.join(d, f))), "")


def troca(novo):
    ar, sai, antes = (os.path.join(B, n) for n in ("web", "web.sai", "web.antes"))
    if os.path.isdir(sai): shutil.rmtree(sai)
    if os.path.isdir(ar): os.rename(ar, sai)
    os.rename(novo, ar)
    if os.path.isdir(sai):
        if os.path.isdir(antes): shutil.rmtree(antes)
        os.rename(sai, antes)


def main():
    novo = os.path.join(B, "web.novo")
    f = falta_arte()
    if f: diz("nada foi trocado: falta render:", ", ".join(f)); return 1
    with open(os.path.join(B, "godot.trava"), "w") as trava:
        fcntl.flock(trava, fcntl.LOCK_EX); t = time.time()
        while godot_aberto():
            if time.time() - t > ESPERA: diz("há um Godot aberto no projeto há tempo demais; nada feito"); return 1
            time.sleep(5)
        i = roda(GODOT, "--headless", "--path", "project", "--import"); e = [l for l in i.stdout.splitlines() if re.search(r"SCRIPT ERROR|Parse Error", l)]
        if i.returncode or e: diz("a importação falhou:", *e[:4]); return 1
        if testa(): diz("nada foi trocado: a versão no ar continua a de antes"); return 1
        if os.path.isdir(novo): shutil.rmtree(novo)
        x = roda("tools/export_web.sh", env={"OUT_DIR": novo}); falta = "a exportação saiu com %d" % x.returncode if x.returncode else confere(novo)
        if falta: diz("nada foi trocado:", falta, "|", *x.stdout.splitlines()[-3:]); return 1
        v = open(os.path.join(novo, "version.txt"), encoding="utf8").read().strip().splitlines()[0]
        if "ensaio=1" in sys.argv: diz("ensaio ok:", v); return 0
        troca(novo); diz("no ar:", v); return 0


if __name__ == "__main__": sys.exit(main())
