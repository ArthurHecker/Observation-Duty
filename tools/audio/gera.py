#!/usr/bin/env python3
"""Gera todo o som do jogo: ondas em build/som, MP3 para a página em build/som_web, OGG para o Android em project/assets/audio e o índice.
  python3 tools/audio/gera.py [id …]     (sem id: tudo; precisa de docker para o ffmpeg)"""
import json, os, shutil, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; os.chdir(R)
from som import *
from efeitos import SONS
from lacos import LACOS
from musica import MUSICAS
import vozes

W, M, O = R / "build/som", R / "build/som_web", R / "project/assets/audio"; quer = set(sys.argv[1:]); I = json.loads((O / "indice.json").read_text()) if quer and (O / "indice.json").exists() else {}
T = {k: R / f"build/som_tmp/{k}" for k in ("mp3", "ogg")}; shutil.rmtree(R / "build/som_tmp", ignore_errors=True); [p.mkdir(parents=True, exist_ok=True) for p in (*T.values(), W)]; M.mkdir(exist_ok=True); O.mkdir(exist_ok=True)
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)


def poeno(k, x, laco, grupo, guarita=0):
    if laco: x = np.where(np.abs(x) > 0.6, np.sign(x) * (0.6 + 0.28 * np.tanh((np.abs(x) - 0.6) / 0.28)), x)
    assert np.isfinite(x).all() and np.abs(x).max() <= 0.905, f"{k} estoura: {np.abs(x).max():.2f}"
    grava(W / f"{k}.wav", x); grava(T["ogg"] / f"{k}.wav", x); grava(T["mp3"] / f"{k}.wav", np.concatenate([x[-n(0.1):], x, x[: n(0.16)]]) if laco else x)
    I[k] = {"dur": round(len(x) / SR, 4), "laco": int(laco), "grupo": grupo, "guarita": guarita}


def ganho(x, a): x = x * 10 ** ((a - db(x)) / 20); return x


for k, x in (vozes.todas().items() if not quer or any(q.startswith("v_") for q in quer) else ()):
    if quer and k not in quer: continue
    if k == "v_vinheta": grava(W / "v_vinheta.wav", fim(x)); continue
    if k == "v_reza_nelson": poeno("reza_nelson", ganho(x, -27), True, "efeitos", 1); continue
    poeno(k, fim(x), False, "voz")
for k, (f, p) in SONS.items():
    if quer and k not in quer: continue
    x = fim(norma(f(), p)); a = np.abs(x); poeno(k, fim(x[: len(x) - int(np.argmax(a[::-1] > 0.0016)) + 200]), False, "efeitos", int(k in ("radio_bip", "cadeira")))
for k, (f, a, g) in LACOS.items():
    if not quer or k in quer: poeno(k, ganho(f(), a), True, "efeitos", g)
for k, (f, a, l, g) in MUSICAS.items():
    if quer and k not in quer: continue
    x = ganho(f(), a); poeno(k, x if l else fim(x * min(1, 0.88 / np.abs(x).max()), 0.002, 0.3), bool(l), "efeitos" if k in ("mic_caixinha", "assobio") else "musica", g)
subprocess.run(["docker", "run", "--rm", "-v", f"{R}/build/som_tmp:/in", "-v", f"{M}:/mp3", "-v", f"{O}:/ogg", "--entrypoint", "sh", "node:22-alpine", "-c",
  "apk add --no-cache ffmpeg >/dev/null 2>&1; set -e; for f in /in/mp3/*.wav; do n=$(basename $f .wav); ffmpeg -loglevel error -y -i $f -ac 1 -c:a libmp3lame -b:a 56k /mp3/$n.mp3; done; for f in /in/ogg/*.wav; do n=$(basename $f .wav); ffmpeg -loglevel error -y -i $f -ac 1 -c:a libvorbis -q:a 2 /ogg/$n.ogg; done; " f"chown {os.getuid()}:{os.getgid()} /mp3/* /ogg/*.ogg"], check=True)
(O / "indice.json").write_text(json.dumps(I, indent=0, sort_keys=True)); shutil.rmtree(R / "build/som_tmp")
print(f"{len(I)} sons, {sum(v['dur'] for v in I.values()):.0f} s, MP3 {sum(p.stat().st_size for p in M.glob('*.mp3')) / 1e6:.1f} MB, OGG {sum(p.stat().st_size for p in O.glob('*.ogg')) / 1e6:.1f} MB")
