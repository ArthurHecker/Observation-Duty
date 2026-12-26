#!/usr/bin/env python3
"""A folha da §17.2: cada câmera do jogo ao lado da referência aprovada → docs/prints/lado_a_lado.jpg. Rode depois de tools/prints.py (usa os prints dele)."""
import glob, json, os
from PIL import Image, ImageDraw, ImageFont
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R, P = os.path.join(RAIZ, "docs", "referencias", "cameras"), os.path.join(RAIZ, "docs", "prints"); W, H = 960, 540
D = json.load(open(os.path.join(RAIZ, "project", "data", "rooms.json"), encoding="utf-8")); REF = {"davi": "quarto_davi", "vo": "quarto_vo"}      # nas referências estes dois têm outro nome
NOME = {l.split(" | ")[0][7:]: l.split(" | ")[1] for l in open(os.path.join(RAIZ, "tools", "dados", "textos.txt"), encoding="utf-8") if l.startswith("COMODO_")}
CAMS = [(f"CAM {D['comodos'][c]['cam']} · {NOME[c]}", os.path.join(R, f"cam{D['comodos'][c]['cam']}_{REF.get(c, c)}.jpg"), sorted(glob.glob(os.path.join(P, "etapa_*", f"cam{D['comodos'][c]['cam']}_{c}.jpg")))[:1]) for c in D["ordem"]]
f = ImageFont.truetype(os.path.join(RAIZ, "project", "assets", "fontes", next(x for x in sorted(os.listdir(os.path.join(RAIZ, "project", "assets", "fontes"))) if x.endswith(".ttf"))), 30)
tem = [c for c in CAMS if c[2] and os.path.isfile(c[1])]; im = Image.new("RGB", (2 * W + 30, len(tem) * (H + 60) + 10), (14, 14, 15)); d = ImageDraw.Draw(im)
for i, (nome, ref, jogo) in enumerate(tem):
    y = 10 + i * (H + 60); d.text((10, y + 4), nome + "   referência  |  jogo", font=f, fill=(225, 225, 222))
    for k, arq in enumerate((ref, jogo[0])): im.paste(Image.open(arq).convert("RGB").resize((W, H), Image.LANCZOS), (10 + k * (W + 10), y + 46))
im.save(os.path.join(P, "lado_a_lado.jpg"), quality=86); print("docs/prints/lado_a_lado.jpg", len(tem), "câmeras")
