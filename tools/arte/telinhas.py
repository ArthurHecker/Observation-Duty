#!/usr/bin/env python3
"""O que aparece no posto de vigia: as etiquetas das doze telinhas e uma foto de cada câmera, para as cenas em que as telas não são ao vivo
(CAM 0 e a mesa vista de longe). Saída: build/tex/etiq_<n>.png e tela_<cômodo>.png.   uso: python3 tools/arte/telinhas.py [etiquetas]"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(R, "tools", "blender")); T = os.path.join(R, "build", "tex")
import tom
TELAS = ["guarita", "frente", "sala", "cozinha", "corredor", "davi", "vo", "porao", "banheiro", "jardim", "sotao"]


def fonte(t):
    for f in ("project/assets/fontes/DejaVuSansMono-Bold.ttf", "project/assets/fontes/CourierPrime-Bold.ttf"):
        if os.path.isfile(os.path.join(R, f)): return ImageFont.truetype(os.path.join(R, f), t)
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", t)


def etiqueta(k):
    """Plaquinha preta ao lado da tela: CAM em cima e o número grande, para ler de longe. A 12ª, de reserva, está em branco e riscada."""
    w, h = 384, 288; im = Image.new("RGB", (w, h), (20, 21, 23)); d = ImageDraw.Draw(im); d.rounded_rectangle((10, 10, w - 11, h - 11), 22, outline=(96, 96, 92), width=5)
    if k < len(TELAS):
        for t, f, y in (("CAM", fonte(72), 68), (str(k), fonte(172), 182)): b = d.textbbox((0, 0), t, font=f); d.text(((w - b[2] + b[0]) / 2 - b[0], y - (b[3] + b[1]) / 2), t, font=f, fill=(228, 228, 220))
    else: [d.line([(70 + 9 * q, 206 - 5 * q), (310 - 6 * q, 88 + 8 * q)], fill=(92, 92, 88), width=5) for q in range(3)]
    im = im.filter(ImageFilter.GaussianBlur(1.0)); a = np.asarray(im, np.float32) + np.random.default_rng(k).normal(0, 3, (h, w, 1)); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(T, "etiq_%d.png" % k))


def foto(c):
    """A câmera do cômodo na primeira noite, já no tom do jogo, pequena."""
    P = os.path.join(R, "build", "placas", c); n = next((q for q in (1, 2, 3) if os.path.isfile(os.path.join(P, f"n{q}.npz"))), None)
    if n is None: return False
    z = np.load(os.path.join(P, f"n{n}.npz")); d = {g: z[g].astype(np.float32) for g in tom.GRUPOS}; cena = json.load(open(os.path.join(P, "cena.json"))); cfg = cena.get("local") or {}; m = tom.mapa_ganho(d, cfg=cfg); d = tom.aplica_ganho(d, m); pv = cena.get("pivo", 0.33); ex = tom.calibra(d, c if c in tom.ALVO else "sala", pivo=pv, suave=cfg.get("suave"))
    l = tom.revela(d, exposicao=ex); q = np.clip(np.where(l <= 0.0031308, l * 12.92, 1.055 * np.maximum(l, 1e-9) ** (1 / 2.4) - 0.055), 0, 1); q = np.clip(q * 1.2, 0, 1) ** 0.85; q = pv + (q - pv) * (cfg.get("suave") or tom.LOCAL["suave"]); q = np.clip(0.07 + 0.86 * q, 0, 1)
    Image.fromarray((q * 255).astype(np.uint8)).convert("RGB").resize((512, 288), Image.LANCZOS).save(os.path.join(T, f"tela_{c}.png")); Image.open(os.path.join(T, f"tela_{c}.png")).resize((256, 144), Image.LANCZOS).save(os.path.join(R, "project", "assets", "guarita", f"mini_{c}.webp"), quality=82, method=6); return True


for k in range(12): etiqueta(k)
if "etiquetas" not in sys.argv[1:]: print([c for c in TELAS if foto(c)])
