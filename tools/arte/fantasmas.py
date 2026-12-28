#!/usr/bin/env python3
"""Quem só a câmera fantasma mostra, e o rosto dela no fim: as figuras saem do 3D já no lugar e com luz (tools/blender/assombra.py); aqui viram cinza com transparência.
  python3 tools/arte/fantasmas.py            tudo          python3 tools/arte/fantasmas.py casa [id]  os da casa, em assets/ela/casa, e project/data/fantasmas.json
  python3 tools/arte/fantasmas.py perto      o rosto dela, de perto (assets/ela/vidro.webp)"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
R = Path(__file__).resolve().parents[2]; S = R / "project/assets/ela"; S.mkdir(parents=True, exist_ok=True)
suave = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))
borra = lambda a, k: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(k)), np.float32) / 255

def perto():
    """O rosto dela encostado, no escuro (build/assombra/ela_perto.png): some para baixo e para os lados, e o que está longe da luz é só preto."""
    a = np.asarray(Image.open(R / "build/assombra/ela_perto.png").convert("RGBA"), np.float32) / 255; h, w = a.shape[:2]; A = a[..., 3]; g = a[..., 1]; hi = np.quantile(g[A > 0.9][::7], 0.995); L = np.clip(g / hi, 0, 1)
    y, x = np.mgrid[0:1:h * 1j, 0:1:w * 1j]; some = suave((1.0 - y) / 0.34) * suave(x / 0.10) * suave((1 - x) / 0.10); luz = np.clip(0.02 + 0.98 * L ** 1.05, 0, 1); al = A * some
    o = np.stack([luz * 255] * 3 + [al * 255], -1).clip(0, 255).astype(np.uint8); o[al < 0.004] = 0; Image.fromarray(o, "RGBA").save(S / "vidro.webp", quality=90, method=6, exact=True); print("vidro", (w, h), round((S / "vidro.webp").stat().st_size / 1e3), "KB")


BAIXA = {"sala_caixao": 0.62, "ban_tina": 0.60}                                         # muito pano branco: queimava na imagem


def da_casa(ids=()):
    """Os corpos montados no 3D, no lugar deles do cômodo. São pessoas de verdade, com a luz que tinham: só dá para ver através delas, mais nos pés que no rosto."""
    D, F = R / "build/assombra", S / "casa"; F.mkdir(exist_ok=True); arq = R / "project/data/fantasmas.json"; J = json.loads(arq.read_text()) if arq.is_file() else {}; total = 0
    for f in sorted(D.glob("*.json")):
        nome = f.stem; d = json.loads(f.read_text()); qs = sorted(d["q"], key=int)
        if ids and nome not in ids: continue
        ims = {q: np.asarray(Image.open(D / f"{nome}_{q}.png").convert("RGBA"), np.float32) / 255 for q in qs}
        claro = np.concatenate([a[..., 1][a[..., 3] > 0.9][::7] for a in ims.values()]); lo, hi = np.quantile(claro, [0.01, 0.992]); J[nome] = dict(comodo=d["comodo"], v=d.get("v", []), q=[])
        for q in qs:
            a = ims[q]; A = a[..., 3]; L = borra(np.clip((a[..., 1] - lo) / (hi - lo), 0, 1), 0.5); h, w = A.shape; pe = suave((np.arange(h)[:, None] / h - 0.55) / 0.45)
            luz = np.clip(0.015 + 0.94 * L ** 1.10, 0, 1) * BAIXA.get(nome, 1.0); al = A * (0.86 - 0.40 * pe) * (0.80 + 0.20 * L)
            o = np.stack([luz * 255] * 3 + [al * 255], -1).clip(0, 255).astype(np.uint8); o[al < 0.004] = 0; Image.fromarray(o, "RGBA").save(F / f"{nome}_{q}.webp", quality=88, method=6, exact=True); total += (F / f"{nome}_{q}.webp").stat().st_size
            J[nome]["q"].append([*[round(v, 5) for v in d["q"][q]["ret"]], d["q"][q]["dist"]])
        print(nome, len(qs), "quadro(s)")
    arq.write_text(json.dumps(J, ensure_ascii=False, indent="\t") + "\n"); print("casa:", round(total / 1e3), "KB")


if __name__ == "__main__":
    q = sys.argv[1:]
    if q[:1] in ([], ["casa"]): da_casa(q[1:])
    if q[:1] in ([], ["perto"]): perto()
