"""O contorno de uma pessoa recortado na cama (vo_buraco_gente): máscara (branco = buraco) e pontos do contorno, em metros no quarto."""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "build", "tex")
meio = [(0.098 * math.cos(math.radians(a)), 1.505 + 0.120 * math.sin(math.radians(a))) for a in range(78, -56, -22)] + [(0.052, 1.385), (0.115, 1.350), (0.185, 1.318), (0.228, 1.245), (0.268, 1.12), (0.310, 0.98), (0.345, 0.84), (0.378, 0.74), (0.385, 0.67), (0.350, 0.640), (0.318, 0.690), (0.292, 0.80), (0.250, 0.95), (0.205, 1.08), (0.172, 1.160), (0.152, 1.06), (0.148, 0.98), (0.172, 0.87), (0.192, 0.76), (0.195, 0.62), (0.170, 0.45), (0.158, 0.32), (0.128, 0.12), (0.150, 0.045), (0.185, 0.000), (0.120, -0.022), (0.068, 0.020), (0.064, 0.12), (0.066, 0.32), (0.056, 0.48), (0.040, 0.66), (0.0, 0.745)]
p = [(0.0, 1.627)] + meio + [(-x, y) for x, y in meio[-2::-1]]; n = len(p); Q = []; p = [np.array(q, float) for q in p]
for k in range(n):
    a, b, c, d = p[k - 1], p[k], p[(k + 1) % n], p[(k + 2) % n]
    for t in np.arange(5) / 5: Q.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
Q = np.array(Q) * 0.90; e, l = np.array([0.62, -0.785]), np.array([0.785, 0.62]); W = np.array([0.462, 2.165]) + Q[:, 1:] * e + Q[:, :1] * l; x, y = W.T
if (x * np.roll(y, -1) - y * np.roll(x, -1)).sum() < 0: W = W[::-1]
json.dump([[round(float(a), 4), round(float(b), 4)] for a, b in W], open(os.path.join(S, "r7_vo_silhueta.json"), "w")); k = 4; w, h = 745, 1030; im = Image.new("L", (w * k, h * k), 0)
ImageDraw.Draw(im).polygon([((a - 0.115) / 1.49 * w * k, (1 - (b - 0.30) / 2.06) * h * k) for a, b in W], fill=255); im.resize((w, h), Image.LANCZOS).save(os.path.join(S, "r7_vo_silhueta.png")); print(len(W), W.min(0), W.max(0))
