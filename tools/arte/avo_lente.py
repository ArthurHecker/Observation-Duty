#!/usr/bin/env python3
"""O rosto da Vó encostado na lente (raridade da rodada 9): é a mesma foto do retrato da sala, de perto, vista por uma câmera infravermelha.
   python3 tools/arte/avo_lente.py            → project/assets/ela/avo.webp (640×360, cinza)"""
import os, numpy as np
from PIL import Image, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
I = Image.open(os.path.join(R, "build", "tex", "ret_vo.png")).convert("L"); W, H = I.size
L, A = 640, 360; cx, cy = 0.462 * W, 0.352 * H; larg = 0.94 * W                     # o nariz fica no meio da imagem
y, x = np.mgrid[0:A, 0:L].astype(np.float32); u, v = (x - L / 2) / (L / 2), (y - A / 2) / (L / 2); r = np.sqrt(u * u + v * v)
k = 1.0 - 0.30 * np.exp(-(r / 0.62) ** 2)                                            # de perto, a lente aberta aumenta o meio do rosto e puxa as bordas para trás
sx, sy = cx + u * k * larg / 2, cy + v * k * larg / 2
a = np.asarray(I.filter(ImageFilter.GaussianBlur(0.6)), np.float32); a = np.pad(a, 2, mode="edge"); sx, sy = np.clip(sx, 0, W - 1) + 2, np.clip(sy, 0, H - 1) + 2
x0, y0 = np.floor(sx).astype(int), np.floor(sy).astype(int); fx, fy = sx - x0, sy - y0
b = (a[y0, x0] * (1 - fx) + a[y0, x0 + 1] * fx) * (1 - fy) + (a[y0 + 1, x0] * (1 - fx) + a[y0 + 1, x0 + 1] * fx) * fy
b = b / 255.0; b = np.clip((b - 0.06) / 0.80, 0, 1) ** 0.86                          # pele clara no infravermelho
luz = 0.34 + 0.86 * np.exp(-((u / 0.74) ** 2 + ((v + 0.03) / 0.56) ** 2))            # a luz sai da própria câmera: estoura no nariz e na testa, some nas bordas
b = np.clip(b * luz, 0, 1); b = b / (1.0 + 0.22 * b) * 1.18
g = np.random.default_rng(13).normal(0, 0.018, b.shape); s = Image.fromarray((np.clip(b + g, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.5))
s.save(os.path.join(R, "project", "assets", "ela", "avo.webp"), quality=90, method=6); print("avo.webp", s.size, "médio %.2f" % (np.asarray(s).mean() / 255))
