"""Rostos e fotos antigas por IA local (stable-diffusion.cpp + SD-Turbo).
    SD_CLI=… SD_MODELO=… SD_TAESD=… python3 tools/arte/rostos.py [id …]
Saída bruta em build/rostos/ (fora do git). O tratamento e a escolha ficam em tools/arte/fotos.py."""
import json, os, subprocess, sys, time
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[2]; cfg = json.loads((RAIZ / "tools/arte/rostos.json").read_text()); sai = RAIZ / "build/rostos"; sai.mkdir(parents=True, exist_ok=True); so = set(sys.argv[1:])
for it in cfg["itens"]:
    arq = sai / (it["id"] + ".png")
    if (so and it["id"] not in so) or (arq.exists() and not so): continue
    t = time.time(); c = ["nice", "-n", "13", os.environ["SD_CLI"], "-m", os.environ["SD_MODELO"], "--taesd", os.environ["SD_TAESD"], "-p", it["p"] + cfg.get(it.get("k"), ""), "-W", str(it.get("w", 512)), "-H", str(it.get("h", 512)), "--steps", str(it.get("passos", 4)), "--cfg-scale", "1.0", "--sampling-method", "euler", "-s", str(it["seed"]), "-t", "2", "-o", str(arq)]
    if "de" in it: c += ["-i", str(sai / it["de"]) if not it["de"].startswith("docs/") else str(RAIZ / it["de"]), "--strength", str(it.get("forca", 0.45))]
    r = subprocess.run(c, capture_output=True, text=True); print(it["id"], "ok" if r.returncode == 0 else "ERRO " + r.stderr[-300:], "%.0fs" % (time.time() - t), flush=True)
print("ROSTOS PRONTOS", flush=True)
