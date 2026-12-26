#!/usr/bin/env python3
"""Fecha um cômodo cujo render acabou: empacota, põe no jogo e refaz as páginas dele em Aparicoes/.
    python3 tools/fecha.py <comodo> … [so=paginas]
Na fila de render é a linha "py:tools/fecha.py <comodo>", logo depois do cômodo: a pasta Aparicoes/ se enche sozinha.
Só um Godot por vez mexe no projeto: espera a trava build/godot.trava e qualquer Godot já aberto nele.
Não publica nada, e não dispensa o olho: depois disto, olhe Aparicoes/<cam>_<comodo>/00_todas.jpg."""
import fcntl, glob, json, os, re, shutil, subprocess, sys, tempfile, time

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PLACAS = os.path.join(R, "project", "assets", "placas")
GODOT = os.path.join(R, "engine", "godot"); ESPERA = 3600


def roda(nome, *c, **k):
    t = time.time(); r = subprocess.run(c, cwd=R, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, **k)
    ruim = [l for l in r.stdout.splitlines() if re.search(r"SCRIPT ERROR|Parse Error|Traceback|^\w*Error|REPETE|de fora", l)]
    print(f"FECHA {nome}: {'ok' if r.returncode == 0 else 'saiu com ' + str(r.returncode)} em {time.time() - t:.0f} s", *ruim[:12], sep="\n   ", flush=True); return r


def godot_aberto():
    """Um Godot (editor, teste ou exportação) aberto neste projeto."""
    for p in glob.glob("/proc/[0-9]*/cmdline"):
        try: c = open(p, "rb").read().split(b"\0"); d = os.readlink(os.path.join(os.path.dirname(p), "cwd"))
        except OSError: continue
        if c and c[0].decode(errors="replace").endswith("/godot"):
            q = c[c.index(b"--path") + 1].decode(errors="replace") if b"--path" in c else "."
            if os.path.realpath(os.path.join(d, q)).startswith(os.path.realpath(R)): return True
    return False


def fecha(c, tudo):
    cam = json.load(open(os.path.join(R, "project", "data", "rooms.json"), encoding="utf-8"))["comodos"].get(c, {}).get("cam")
    if cam is None:                                                                         # cena que não é câmera do jogo (a casa 13 do final): só empacota e importa
        ok = roda("empacota " + c, sys.executable, "tools/empacota.py", c).returncode == 0; roda("importa", GODOT, "--headless", "--path", "project", "--import"); print("FECHADO", c, "sem páginas", flush=True); return ok
    if tudo:
        roda("confere " + c, sys.executable, "tools/confere_resto.py", c); roda("recortes " + c, "blender", "-b", "--factory-startup", "-P", "tools/blender/recorte.py", "--", c)      # a silhueta de quem percebe o olhar
        vg = os.path.join(PLACAS, c + ".vg"); antes = os.path.join(R, "build", "placas_antigas", "vg"); os.makedirs(antes, exist_ok=True)
        if os.path.isfile(vg) and not os.path.isfile(os.path.join(antes, c + ".vg")): shutil.copy2(vg, antes)
        if roda("empacota " + c, sys.executable, "tools/empacota.py", c).returncode: return False
        roda("mistura " + c, sys.executable, "tools/cruza.py", "grava", c); roda("dados", sys.executable, "tools/dados/gera_dados.py"); roda("regiões " + c, sys.executable, "tools/regioes.py", c)      # o que não cabe na mesma imagem não sai junto; e onde cada aparição está, para o alfinete
        roda("telinhas", sys.executable, "tools/arte/telinhas.py"); roda("importa", GODOT, "--headless", "--path", "project", "--import")
    pasta = os.path.join(R, "Aparicoes", f"{int(cam)}_{c}")
    with tempfile.TemporaryDirectory() as t:
        roda("páginas " + c, "tools/aparicoes.sh", "comodo=" + c, "saida=" + t, env={**os.environ, "XDG_DATA_HOME": os.path.join(t, "dados")})
        novas = os.path.join(t, os.path.basename(pasta)); n = len(os.listdir(novas)) if os.path.isdir(novas) else 0
        if not n: print("FECHA", c, "sem página nenhuma: a pasta ficou como estava", flush=True); return False
        if os.path.isdir(pasta): shutil.rmtree(pasta)
        shutil.copytree(novas, pasta)
    roda("índice", sys.executable, "tools/aparicoes/monta.py"); print(f"FECHADO {c}: {n} páginas em Aparicoes/{os.path.basename(pasta)}", flush=True); return True


def main():
    com = [a for a in sys.argv[1:] if "=" not in a]; tudo = "so=paginas" not in sys.argv
    with open(os.path.join(R, "build", "godot.trava"), "w") as trava:
        fcntl.flock(trava, fcntl.LOCK_EX); t = time.time()
        while godot_aberto():
            if time.time() - t > ESPERA: print("FECHA: há um Godot aberto no projeto há tempo demais; nada feito", flush=True); return 1
            time.sleep(5)
        return 0 if all([fecha(c, tudo) for c in com]) else 1


if __name__ == "__main__": sys.exit(main())
