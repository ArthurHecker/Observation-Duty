#!/usr/bin/env python3
"""A folha da §17.2: cada câmera do jogo ao lado da referência aprovada → docs/prints/lado_a_lado.jpg. Rode depois de tools/prints.py (usa os prints dele)."""
import os
from PIL import Image, ImageDraw, ImageFont
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R, P = os.path.join(RAIZ, "docs", "referencias", "cameras"), os.path.join(RAIZ, "docs", "prints"); W, H = 960, 540
CAMS = [("CAM 0 · Guarita", "cam0_guarita", "etapa_3/cam0_guarita"), ("CAM 1 · Frente", "cam1_frente", "etapa_3/cam1_frente"), ("CAM 2 · Sala", "cam2_sala", "etapa_3/cam2_sala"), ("CAM 3 · Cozinha", "cam3_cozinha", "etapa_3/cam3_cozinha"), ("CAM 4 · Corredor", "cam4_corredor", "etapa_3/cam4_corredor"),
        ("CAM 5 · Quarto do Davi", "cam5_quarto_davi", "etapa_4/cam5_davi"), ("CAM 6 · Quarto da Vó", "cam6_quarto_vo", "etapa_3/cam6_vo"), ("CAM 7 · Porão", "cam7_porao", "etapa_5/cam7_porao")]
f = ImageFont.truetype(os.path.join(RAIZ, "project", "assets", "fontes", next(x for x in sorted(os.listdir(os.path.join(RAIZ, "project", "assets", "fontes"))) if x.endswith(".ttf"))), 30)
tem = [c for c in CAMS if os.path.isfile(os.path.join(P, c[2] + ".jpg"))]; im = Image.new("RGB", (2 * W + 30, len(tem) * (H + 60) + 10), (14, 14, 15)); d = ImageDraw.Draw(im)
for i, (nome, ref, jogo) in enumerate(tem):
    y = 10 + i * (H + 60); d.text((10, y + 4), nome + "   referência  |  jogo", font=f, fill=(225, 225, 222))
    for k, arq in enumerate((os.path.join(R, ref + ".jpg"), os.path.join(P, jogo + ".jpg"))): im.paste(Image.open(arq).convert("RGB").resize((W, H), Image.LANCZOS), (10 + k * (W + 10), y + 46))
im.save(os.path.join(P, "lado_a_lado.jpg"), quality=86); print("docs/prints/lado_a_lado.jpg", len(tem), "câmeras")
