import json, subprocess, sys, time
from pathlib import Path
SD = "/opt/ai/sdcpp-src/build/bin/sd-cli"
MODELO = "/opt/ai/models/sd_turbo-f16-q8_0.gguf"
TAESD = "/opt/ai/models/taesd.safetensors"
cfg = json.loads(Path(sys.argv[1]).read_text()); out_dir = Path(sys.argv[2]); out_dir.mkdir(parents=True, exist_ok=True)
only = set(sys.argv[3:])
for it in cfg["itens"]:
    if only and it["id"] not in only: continue
    out = out_dir / f'{it["id"]}.png'
    if out.exists() and not only: continue
    suf = {"cctv": cfg["_cctv"], "ext": cfg["_ext"]}.get(it.get("k"), "")
    t = time.time()
    r = subprocess.run(["nice","-n","15",SD,"-m",MODELO,"-p",it["p"]+suf,"-W",str(it.get("w",640)),"-H",str(it.get("h",448)),
        "--steps","4","--cfg-scale","1.0","--sampling-method","euler","-s",str(it["seed"]),"-t","2",
        "--taesd",TAESD,"-o",str(out)], capture_output=True, text=True)
    print(f'{it["id"]}: {"ok" if r.returncode==0 else "ERRO "+r.stderr[-300:]} em {time.time()-t:.0f}s', flush=True)
print("FIM", flush=True)
