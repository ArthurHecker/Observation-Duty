#!/usr/bin/env python3
"""Baixa os modelos e texturas CC0 do Poly Haven listados em tools/ativos.json para build/ativos/ (fora do git).

    python3 tools/buscar_ativos.py            tudo o que falta
    python3 tools/buscar_ativos.py nome ...   só alguns

Servem só para renderizar as imagens das câmeras no Blender: nenhum modelo vai dentro do jogo.
"""
import json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(RAIZ, "build", "ativos")
UA = {"User-Agent": "asset-fetch/1.0"}


def baixar(url):
    for tent in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return r.read()
        except Exception as e:
            erro = e
    raise erro


def gravar(caminho, dados):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "wb") as f:
        f.write(dados)


def modelo(nome, res="1k"):
    pasta = os.path.join(DEST, "modelos", nome)
    if os.path.exists(os.path.join(pasta, ".ok")):
        return None
    f = json.loads(baixar("https://api.polyhaven.com/files/" + nome))["gltf"][res]["gltf"]
    for rel, info in f["include"].items():
        gravar(os.path.join(pasta, rel), baixar(info["url"]))
    gravar(os.path.join(pasta, nome + ".gltf"), baixar(f["url"]))
    gravar(os.path.join(pasta, ".ok"), b"")
    return nome


def textura(nome, res="2k"):
    pasta = os.path.join(DEST, "texturas", nome)
    if os.path.exists(os.path.join(pasta, ".ok")):
        return None
    f = json.loads(baixar("https://api.polyhaven.com/files/" + nome))
    for mapa, arq in (("Diffuse", "cor"), ("nor_gl", "normal"), ("Rough", "rugos")):
        if mapa in f:
            gravar(os.path.join(pasta, arq + ".jpg"), baixar(f[mapa][res]["jpg"]["url"]))
    gravar(os.path.join(pasta, ".ok"), b"")
    return nome


if __name__ == "__main__":
    m = json.load(open(os.path.join(RAIZ, "tools", "ativos.json")))
    so = set(sys.argv[1:])
    trab = [(modelo, n) for n in dict.fromkeys(m["modelos"]) if not so or n in so] + [(textura, n) for n in m["texturas"] if not so or n in so]
    falhas = []

    def um(t):
        try:
            return t[0](t[1])
        except Exception as e:
            falhas.append((t[1], str(e)))
    with ThreadPoolExecutor(6) as ex:
        feitos = [r for r in ex.map(um, trab) if r]
    print("baixados:", len(feitos), "| falhas:", falhas)
