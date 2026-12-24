#!/usr/bin/env python3
"""A foto de 1979 na hora da derrota: ao lado dela, sentadas, aparecem duas pessoas que não estavam lá, a Rosa e o Olavo (a mãe e o marido, os dois vigias de antes).
As duas vêm de uma cena em três dimensões com a perspectiva da própria foto (tools/blender/foto_cena.py → build/foto/dois_cena.png); aqui elas ganham o papel: a mesma cor para cada claridade, o mesmo desfoque, o mesmo grão, e quem está na frente continua na frente.
    python3 tools/arte/foto_dois.py [cena.png] [saida]   → project/assets/foto/dois.webp"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fotos as F
R = F.R; W, H = 1372, 988; rnd = np.random.default_rng(79); A = sys.argv[1:]; CENA = A[0] if A else os.path.join(R, "build", "foto", "dois_cena.png"); SAI = A[1] if len(A) > 1 else os.path.join(F.FOTO, "dois.webp")
base = np.asarray(Image.open(os.path.join(F.FOTO, "frente.webp")).convert("RGB"), np.float32); LUMA = np.array([0.299, 0.587, 0.114], np.float32)


def borra(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
def forma(pts, borda, t=(W, H)): m = Image.new("L", (t[0] * 2, t[1] * 2)); ImageDraw.Draw(m).polygon([(x * 2, y * 2) for x, y in pts], fill=255); return np.asarray(m.filter(ImageFilter.GaussianBlur(borda * 2)).resize(t, Image.BOX), np.float32) / 255


def tons():
    """A cor que cada claridade tem nesta foto: as duas pessoas entram com o mesmo papel."""
    a = base[60:930, 60:1310].reshape(-1, 3); l = a @ LUMA; b = np.linspace(8, 200, 25); m = [(a[(l > x - 5) & (l < x + 5)].mean(0) if ((l > x - 5) & (l < x + 5)).sum() > 200 else None) for x in b]; k = [i for i, v in enumerate(m) if v is not None]
    return lambda v: np.stack([np.interp(v, b[k], np.array([m[i][c] for i in k])) for c in range(3)], -1)


# quem fica na frente deles: ela, a cadeira dela e a cama
ELA = [(470, 520), (466, 494), (484, 486), (482, 330), (494, 320), (530, 313), (562, 306), (564, 284), (570, 262), (590, 243), (612, 237), (636, 243), (656, 262), (664, 290), (658, 318), (650, 344), (682, 362), (702, 402), (722, 440), (729, 466), (716, 498), (740, 520), (780, 560), (806, 600), (836, 745), (770, 775), (762, 850), (700, 866), (640, 868), (606, 838), (520, 806), (436, 760), (478, 650)]
CAMA = [(46, 488), (262, 486), (300, 505), (334, 552), (352, 610), (384, 700), (408, 860), (360, 941), (46, 941)]
livre = np.clip(1 - forma(ELA, 1.6) - forma(CAMA, 1.6), 0, 1); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); livre *= ((xx > 46) & (xx < 1326) & (yy > 46) & (yy < 942)).astype(np.float32); TOM = tons()
c = np.asarray(Image.open(CENA).convert("RGBA").resize((W, H), Image.LANCZOS), np.float32) / 255; al = c[..., 3]; l = (c[..., :3] @ LUMA) * al                                                                 # multiplicado pela transparência, para borrar sem halo
l, al = borra(l, 1.25), borra(al, 1.25); l = np.clip(l / np.maximum(al, 1e-3), 0, 1)
l = np.clip(0.035 + 0.80 * l ** 1.12, 0, 0.80); beira = np.clip(np.minimum(np.minimum(xx - 46, 1326 - xx), np.minimum(yy - 46, 942 - yy)) / 210, 0, 1); l *= 0.70 + 0.30 * beira                                    # os cantos da foto são mais escuros
gr = (borra(np.clip(0.5 + rnd.normal(0, 0.10, (H, W)), 0, 1), 0.7) - 0.5) * 140; base = base + (TOM(np.clip(l * 255 + gr, 6, 205)) - base) * (al * livre)[..., None]
o = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA"); o.putalpha(Image.open(os.path.join(F.FOTO, "frente.webp")).convert("RGBA").getchannel("A")); o.save(SAI, quality=90, method=6); print(SAI)
