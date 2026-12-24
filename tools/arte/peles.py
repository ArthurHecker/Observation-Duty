#!/usr/bin/env python3
"""As peles dos corpos: fotos de pele do MakeHuman (CC0, pacote "makehuman_system_assets_cc0"), preparadas para o render.
    python3 tools/arte/peles.py <pasta com os *_diffuse.png do pacote>
Grava em tools/blender/mh/: pele_<quem>.jpg (a cor dividida pela cor média: 0,5 = a cor que o Blender der) e pele_<quem>_r.jpg (o relevo: rugas e poros).
O tronco, que as roupas sempre cobrem, sai liso."""
import glob, os, sys
import numpy as np
from PIL import Image
SAI = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "blender", "mh")
QUEM = {"velha": "old_caucasian_female", "velho": "old_caucasian_male", "mulher": "middleage_caucasian_female", "homem": "middleage_caucasian_male", "moca": "young_caucasian_female", "moco": "young_caucasian_male"}
T = 2048


def borra(a, r):
    """Três médias seguidas em cada eixo: quase uma gaussiana de raio r."""
    n = max(1, int(round(r * 0.94))); a = a.astype(np.float64)
    for eixo in (0, 1):
        for _ in range(3): q = np.concatenate([np.repeat(a.take([0], eixo), n + 1, eixo), a, np.repeat(a.take([-1], eixo), n, eixo)], eixo).cumsum(eixo); w = 2 * n + 1; a = (q.take(range(w, q.shape[eixo]), eixo) - q.take(range(0, q.shape[eixo] - w), eixo)) / w
    return a.astype(np.float32)


def bola(x, y, rx, ry, borda=0.6):
    yy, xx = np.mgrid[0:T, 0:T].astype(np.float32); d = np.hypot((xx - x) / rx, (yy - y) / ry); return np.clip((1 - d) / borda, 0, 1)


for quem, pasta in QUEM.items():
    a = glob.glob(os.path.join(sys.argv[1], pasta + "__*diffuse.png"))
    if not a: print("falta", pasta); continue
    im = np.asarray(Image.open(a[0]).convert("RGB").resize((T, T), Image.LANCZOS), np.float32) / 255; li = np.where(im <= 0.04045, im / 12.92, ((im + 0.055) / 1.055) ** 2.4)
    k = T / 900                                                                         # as medidas abaixo são da folha vista em 900 px
    liso = borra(li, 26); m = np.zeros((T, T), np.float32)
    for x, y, r in ((293, 270, 22), (393, 270, 22), (343, 560, 46), (343, 510, 40)): m = np.maximum(m, bola(x * k, y * k, r * k, r * k))
    li = li * (1 - m[..., None]) + liso * m[..., None]
    couro = np.zeros((T, T), np.float32); couro[int(150 * k):int(772 * k), int(572 * k):int(776 * k)] = 1; couro[int(372 * k):int(558 * k), int(668 * k):] = 0; couro = borra(couro, 14); lu = li @ np.array([0.30, 0.59, 0.11], np.float32); pele = np.median(li[int(200 * k):int(400 * k), int(240 * k):int(440 * k)].reshape(-1, 3), 0)
    raspado = np.clip((float(pele @ np.array([0.30, 0.59, 0.11])) * 0.72 - borra(lu, 5)) * 9, 0, 1) * couro; raspado = borra(raspado, 4)      # o cabelo raspado da foto vira couro claro: o nosso cabelo nasce por cima
    li = li * (1 - 0.72 * raspado[..., None]) + pele * 0.86 * 0.72 * raspado[..., None]
    n = np.clip(li / pele * 0.5, 0, 1); d = np.clip(n ** (1 / 2.2), 0, 1)
    Image.fromarray((d * 255).astype(np.uint8)).save(os.path.join(SAI, f"pele_{quem}.jpg"), quality=90, optimize=True)
    lu = li @ np.array([0.30, 0.59, 0.11], np.float32); r = (lu - borra(lu, 9)) / (borra(lu, 9) + 0.02) + 0.5 * (lu - borra(lu, 2.2)) / (borra(lu, 2.2) + 0.02); r = np.clip(0.5 + r * 1.5, 0, 1)
    Image.fromarray((r * 255).astype(np.uint8)).save(os.path.join(SAI, f"pele_{quem}_r.jpg"), quality=88, optimize=True); print("ok", quem, pele.round(3), os.path.getsize(os.path.join(SAI, f"pele_{quem}.jpg")) // 1024, "KB")
