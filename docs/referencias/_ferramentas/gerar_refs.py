import json, subprocess, sys, time
from pathlib import Path
SD = "/opt/ai/sdcpp-src/build/bin/sd-cli"
MODELO = "/opt/ai/models/sd_turbo-f16-q8_0.gguf"
TAESD = "/opt/ai/models/taesd.safetensors"
cfg = json.loads(Path(sys.argv[1]).read_text()); out_dir = Path(sys.argv[2])
only = set(sys.argv[3:])
for it in cfg["itens"]:
    if only and it["id"] not in only: continue
    out = out_dir / f'{it["id"]}.png'
    if out.exists() and not only: continue
    cctv = it["id"] not in ("05_interfone", "06_retrato_dona", "07_guarita", "10_rosto_final")
    prompt = it["p"] + (cfg["_cctv"] if cctv else "")
    t = time.time()
    r = subprocess.run(["nice","-n","15",SD,"-m",MODELO,"-p",prompt,"-W",str(it["w"]),"-H",str(it["h"]),
        "--steps","4","--cfg-scale","1.0","--sampling-method","euler","-s",str(it["seed"]),"-t","2",
        "--taesd",TAESD,"-o",str(out)], capture_output=True, text=True)
    print(f'{it["id"]}: {"ok" if r.returncode==0 else "ERRO "+r.stderr[-300:]} em {time.time()-t:.0f}s', flush=True)
print("FIM", flush=True)
