#!/usr/bin/env python3
"""Desenha a planta de vigilância da casa (referência de design). Uso: python3 planta.py <saida.png>"""
import math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 2                      # supersampling
W, H = 1700, 1240
BG = (13, 13, 14)
INK = (232, 228, 218)
DIM = (120, 118, 112)
RED = (200, 32, 43)        # vermelho da família de jogos (#C8202B)
CONE = (232, 228, 218, 34)
MONO = "/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Regular.otf"
MONOB = "/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Bold.otf"

img = Image.new("RGB", (W * S, H * S), BG)
ov = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
do = ImageDraw.Draw(ov)


def P(x, y):
    return (x * S, y * S)


def F(size, bold=False):
    return ImageFont.truetype(MONOB if bold else MONO, size * S)


def rect(x0, y0, x1, y1, w=3, fill=None, col=INK):
    d.rectangle((*P(x0, y0), *P(x1, y1)), outline=col, width=w * S, fill=fill)


def line(pts, w=2, col=INK):
    d.line([P(*p) for p in pts], fill=col, width=w * S)


def dashed(pts, w=2, col=INK, on=10, off=8):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = int(L // (on + off)) + 1
        for i in range(n):
            a = i * (on + off) / L; b = min(1, (i * (on + off) + on) / L)
            if a >= 1: break
            line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], w, col)


def text(x, y, s, size=18, col=INK, bold=False, anchor="la"):
    d.text(P(x, y), s, font=F(size, bold), fill=col, anchor=anchor)


def door(x, y, horiz=True, gap=46):
    # abre um vão na parede (pinta o fundo) e desenha o arco da porta
    if horiz:
        d.rectangle((*P(x, y - 3), *P(x + gap, y + 3)), fill=BG)
        d.arc((*P(x - gap, y - gap), *P(x + gap, y + gap)), 270, 360, fill=DIM, width=S)
        line([(x, y), (x, y - gap)], 1, DIM)
    else:
        d.rectangle((*P(x - 3, y), *P(x + 3, y + gap)), fill=BG)
        d.arc((*P(x - gap, y - gap), *P(x + gap, y + gap)), 0, 90, fill=DIM, width=S)
        line([(x, y), (x + gap, y)], 1, DIM)


def camera(x, y, ang, fov, rng, label, night, clip, col=INK):
    a0, a1 = math.radians(ang - fov / 2), math.radians(ang + fov / 2)
    pts = [P(x, y)] + [P(x + rng * math.cos(a0 + (a1 - a0) * k / 24), y + rng * math.sin(a0 + (a1 - a0) * k / 24)) for k in range(25)]
    m = Image.new("L", (W * S, H * S), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    c = Image.new("L", (W * S, H * S), 0); dc = ImageDraw.Draw(c)
    for r in clip: dc.rectangle((*P(r[0], r[1]), *P(r[2], r[3])), fill=255)
    for r in (clip_out.get(label) or []): dc.rectangle((*P(r[0], r[1]), *P(r[2], r[3])), fill=0)
    from PIL import ImageChops
    m = ImageChops.multiply(m, c).point(lambda v: v * 34 // 255)
    layer = Image.new("RGBA", (W * S, H * S), (*INK, 0)); layer.putalpha(m)
    ov.alpha_composite(layer)
    cams_draw.append((x, y, ang, col))
    return label, night


def cam_body(x, y, ang, col=INK):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    body = [(x - 10 * c + 7 * s, y - 10 * s - 7 * c), (x + 12 * c + 7 * s, y + 12 * s - 7 * c),
            (x + 12 * c - 7 * s, y + 12 * s + 7 * c), (x - 10 * c - 7 * s, y - 10 * s + 7 * c)]
    d.polygon([P(*p) for p in body], fill=col)
    d.ellipse((*P(x - 4, y - 4), *P(x + 4, y + 4)), fill=RED)


cams_draw = []
clip_out = {"CAM 1 · FRENTE": [(360, 420, 1360, 1110)]}


# ── terreno, rua, portão ───────────────────────────────────────────
text(60, 34, "RUA DOS CIPRESTES, 14  ·  PLANTA DE VIGILÂNCIA", 30, bold=True)
text(60, 74, "VÉU – SANEAMENTO ESPIRITUAL  ·  O.S. 0413/98  ·  VIGIA 13", 18, DIM)
# rua
d.rectangle((*P(40, 110), *P(1660, 170)), fill=(22, 22, 24))
text(1640, 140, "RUA (PARALELEPÍPEDO)", 15, DIM, anchor="rm")
# muro do terreno
rect(60, 170, 1640, 1180, 2, col=DIM)
d.rectangle((*P(560, 166), *P(680, 174)), fill=BG)          # vão do portão
for k in range(7):
    line([(566 + k * 18, 170), (566 + k * 18, 182)], 2, INK)     # grade
text(620, 196, "PORTÃO", 14, DIM, anchor="mm")
# van
rect(700, 118, 900, 162, 2)
text(800, 140, "VAN BRANCA · 4 LAVADORES", 13, INK, anchor="mm")
# poste
d.ellipse((*P(520, 186), *P(536, 202)), outline=INK, width=2 * S)
text(540, 214, "poste", 12, DIM, anchor="la")
# guarita
rect(120, 210, 300, 360, 4, fill=(26, 25, 24))
text(210, 270, "GUARITA", 18, bold=True, anchor="mm")
text(210, 296, "(você)", 15, DIM, anchor="mm")
d.rectangle((*P(296, 250), *P(304, 320)), fill=(60, 58, 52))  # janela
# jardim
text(980, 260, "JARDIM (mato alto)", 16, DIM)
for (cx, cy) in [(420, 300), (1180, 300), (1290, 360), (1500, 560), (1500, 820)]:
    d.ellipse((*P(cx - 26, cy - 26), *P(cx + 26, cy + 26)), outline=(70, 70, 66), width=2 * S)

# ── casa ───────────────────────────────────────────────────────────
X0, X1, Y0 = 360, 1360, 420
rect(X0, Y0, X1, 470, 2, col=DIM)                                # varanda
text(X0 + 10, 446, "VARANDA", 13, DIM, anchor="lm")
rect(X0, 470, X1, 1110, 5)                                       # casa
# paredes internas
line([(860, 470), (860, 720)], 4)                                # sala | cozinha
line([(X0, 720), (X1, 720)], 4)                                  # frente | fundos
line([(760, 720), (760, 1110)], 4)                               # davi | corredor
line([(920, 720), (920, 1110)], 4)                               # corredor | vó
# portas
door(560, 470, True)                                             # porta da frente
door(860, 580, False)                                            # sala → cozinha
door(778, 720, True, 120)                                        # sala → corredor (arco largo)
door(760, 900, False)                                            # corredor → davi
door(920, 790, False)                                            # corredor → vó (perto da câmera, como na maquete)
# piso de tábua (linhas finas)
for x in range(X0 + 24, X1, 24):
    for (ya, yb) in [(472, 718), (722, 1108)]:
        if 758 < x < 762 or 918 < x < 922 or 858 < x < 862: continue
        line([(x, ya), (x, yb)], 1, (34, 33, 31))
# nomes
text(610, 640, "SALA", 22, bold=True, anchor="mm")
text(1110, 640, "COZINHA", 22, bold=True, anchor="mm")
text(840, 1060, "CORREDOR", 15, bold=True, anchor="mm")
text(560, 1060, "QUARTO DO DAVI", 18, bold=True, anchor="mm")
text(1140, 1060, "QUARTO DA VÓ", 20, bold=True, col=RED, anchor="mm")
text(1140, 1084, "onde ela morreu", 14, RED, anchor="mm")

# móveis — sala
rect(400, 500, 600, 540, 2, col=DIM); text(500, 520, "sofá", 12, DIM, anchor="mm")
rect(400, 570, 450, 620, 2, col=DIM); rect(640, 500, 690, 550, 2, col=DIM)
rect(720, 490, 780, 516, 2, col=DIM); text(750, 503, "relógio", 11, DIM, anchor="mm")
rect(380, 660, 520, 700, 2, col=DIM); text(450, 680, "cristaleira", 12, DIM, anchor="mm")
d.ellipse((*P(500, 560), *P(700, 650)), outline=(70, 68, 64), width=S)
# cozinha
rect(1040, 560, 1200, 640, 2, col=DIM); text(1120, 600, "mesa", 12, DIM, anchor="mm")
rect(1290, 490, 1345, 545, 2, col=DIM); text(1317, 518, "gel.", 12, DIM, anchor="mm")
rect(880, 490, 1000, 530, 2, col=DIM); text(940, 510, "fogão a lenha", 11, DIM, anchor="mm")
rect(1290, 600, 1345, 700, 2, col=DIM); text(1317, 650, "pia", 12, DIM, anchor="mm")
# davi
rect(390, 760, 470, 900, 2, col=DIM); text(430, 830, "cama", 12, DIM, anchor="mm")
rect(650, 740, 740, 790, 2, col=DIM); text(695, 765, "guarda-roupa", 10, DIM, anchor="mm")
d.ellipse((*P(560, 960), *P(610, 1010)), outline=DIM, width=2 * S); text(585, 985, "cavalo", 10, DIM, anchor="mm")
# vó
d.rectangle((*P(924, 724), *P(1356, 1106)), fill=(30, 15, 16))
for x in range(936, 1356, 24): line([(x, 724), (x, 1106)], 1, (44, 26, 26))
text(1050, 762, "QUARTO DA VÓ", 20, bold=True, col=RED, anchor="mm")
text(1050, 786, "(a foto de 1979)", 12, RED, anchor="mm")
# o quarto da foto de 1979, visto de cima (o CAM 6 olha da quina de cima à direita para a janela)
rect(1212, 741, 1352, 902, 2, col=INK); text(1282, 806, "cama", 12, INK, anchor="mm")
text(1282, 824, "(colcha de renda)", 10, DIM, anchor="mm")
rect(1236, 910, 1331, 944, 2, col=DIM); text(1283, 927, "baú", 10, DIM, anchor="mm")
d.rectangle((*P(1257, 1104), *P(1333, 1116)), fill=(60, 58, 52)); text(1295, 1094, "janela (renda)", 10, DIM, anchor="mm")
for k in range(9): d.arc((*P(1110 + k * 16, 1094), *P(1126 + k * 16, 1106)), 0, 180, fill=DIM, width=S)
text(1180, 1086, "cortina", 10, DIM, anchor="mm")
d.ellipse((*P(1220, 1066), *P(1240, 1086)), outline=INK, width=2 * S); text(1230, 1056, "abajur", 10, DIM, anchor="mm")
rect(958, 860, 1207, 1032, 1, col=(150, 90, 90)); text(1000, 872, "tapete", 10, (170, 110, 110), anchor="lm")
rect(985, 1080, 1040, 1104, 2, col=DIM); text(1012, 1070, "flores", 10, DIM, anchor="mm")
rect(922, 990, 932, 1034, 2, col=INK); text(940, 1012, "retrato (luto)", 10, DIM, anchor="lm")
d.ellipse((*P(922, 930), *P(932, 940)), fill=(230, 190, 120)); text(940, 935, "arandela", 10, DIM, anchor="lm")
d.ellipse((*P(1122, 990), *P(1168, 1036)), outline=INK, width=2 * S)
text(1145, 1048, "cadeira de balanço", 10, INK, anchor="mm"); text(1145, 1062, "onde ela morreu", 10, RED, anchor="mm")
# alçapão + porão (debaixo do tapete, na frente da cadeira)
rect(1058, 906, 1136, 970, 2, col=RED); line([(1058, 906), (1136, 970)], 2, RED); line([(1136, 906), (1058, 970)], 2, RED)
text(1097, 986, "alçapão", 11, RED, anchor="mm")
dashed([(940, 740), (1340, 740), (1340, 1100), (940, 1100), (940, 740)], 2, RED, 6, 8)
text(1335, 1124, "PORÃO (embaixo do quarto da Vó)", 13, RED, anchor="rm")

# ── câmeras ─────────────────────────────────────────────────────────
cams = [
    camera(1350, 424, 200, 62, 900, "CAM 1 · FRENTE", "N1", [(60, 170, 1640, 1180)]),
    camera(850, 480, 145, 85, 620, "CAM 2 · SALA", "N1", [(360, 470, 860, 720)]),
    camera(1350, 480, 150, 80, 620, "CAM 3 · COZINHA", "N1", [(860, 470, 1360, 720)]),
    camera(840, 1100, 270, 40, 700, "CAM 4 · CORREDOR", "N1", [(760, 720, 920, 1110), (760, 470, 860, 720)]),
    camera(370, 730, 40, 85, 600, "CAM 5 · QUARTO DO DAVI", "N2", [(360, 720, 760, 1110)]),
    camera(1350, 730, 128, 100, 600, "CAM 6 · QUARTO DA VÓ", "N1", [(920, 720, 1360, 1110)]),
    camera(528, 194, 168, 45, 300, "CAM 0 · GUARITA (do poste)", "N1", [(60, 170, 520, 420)]),
]
img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"))
d = ImageDraw.Draw(img)
for c_ in cams_draw: cam_body(*c_)
# rótulos das câmeras
labels = {"CAM 1 · FRENTE": (1372, 418, "la"), "CAM 2 · SALA": (846, 452, "rs"), "CAM 3 · COZINHA": (1372, 500, "la"),
          "CAM 4 · CORREDOR": (846, 1150, "ms"), "CAM 5 · QUARTO DO DAVI": (372, 752, "ls"),
          "CAM 6 · QUARTO DA VÓ": (1372, 730, "la"), "CAM 0 · GUARITA (do poste)": (120, 384, "la")}
for lab, night in cams:
    x, y, an = labels[lab]
    text(x, y, f"{lab}  [{night}]", 14, INK, True, an)
# porão: câmera da noite 3
text(1372, 1040, "CAM 7 · PORÃO  [N3]", 14, RED, True, "la")

# ── rota dos Lavadores e caminho da mancha ─────────────────────────
dashed([(800, 165), (620, 165), (620, 300), (594, 440), (594, 520), (760, 660), (828, 730), (828, 818), (935, 818)], 3, INK, 4, 9)
text(905, 186, "rota dos Lavadores", 13, INK)
mancha = [(1097, 938), (1010, 880), (960, 830), (900, 815), (852, 790), (852, 740), (720, 640), (572, 520), (572, 440), (460, 340), (304, 290)]
for (x0, y0), (x1, y1) in zip(mancha, mancha[1:]):
    line([(x0, y0), (x1, y1)], 4, RED)
    ang = math.atan2(y1 - y0, x1 - x0); mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    d.polygon([P(mx + 12 * math.cos(ang), my + 12 * math.sin(ang)),
               P(mx + 10 * math.cos(ang + 2.5), my + 10 * math.sin(ang + 2.5)),
               P(mx + 10 * math.cos(ang - 2.5), my + 10 * math.sin(ang - 2.5))], fill=RED)
text(80, 520, "caminho da Mancha:\nporão → quarto da Vó\n→ corredor → sala\n→ frente → GUARITA", 13, RED)

# ── legenda ────────────────────────────────────────────────────────
lx, ly = 1400, 210
rect(lx, ly, 1625, 400, 1, col=DIM)
text(lx + 14, ly + 18, "LEGENDA", 15, bold=True)
d.polygon([P(lx + 20, ly + 52), P(lx + 42, ly + 44), P(lx + 42, ly + 60)], fill=INK); text(lx + 54, ly + 52, "câmera + visão", 13, anchor="lm")
dashed([(lx + 16, ly + 84), (lx + 46, ly + 84)], 3, INK, 4, 6); text(lx + 54, ly + 84, "rota dos Lavadores", 13, anchor="lm")
line([(lx + 16, ly + 114), (lx + 46, ly + 114)], 4, RED); text(lx + 54, ly + 114, "caminho da Mancha", 13, anchor="lm")
text(lx + 16, ly + 146, "[N1] liberada na noite 1", 13, DIM, anchor="lm")
text(lx + 16, ly + 170, "piso: tábua corrida", 13, DIM, anchor="lm")

# grão de papel
out = img.resize((W, H), Image.LANCZOS)
rnd = Image.effect_noise((W, H), 18).convert("L").filter(ImageFilter.GaussianBlur(0.6))
out = Image.blend(out, Image.merge("RGB", (rnd, rnd, rnd)), 0.05)
out.save(sys.argv[1], quality=92)
print("ok", sys.argv[1])
