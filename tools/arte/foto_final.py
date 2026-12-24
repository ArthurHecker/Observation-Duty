#!/usr/bin/env python3
"""A foto do final verdadeiro: a mesma foto de 1979, a cadeira vazia e ela de pé ao lado, de olhos fechados, em paz.
Montagem sobre a foto original: braços, mãos e pano da camisola são os dela na foto; o rosto é um retrato de olhos fechados (build/rostos/paz_*.png, tools/arte/rostos.py)
e a cadeira vazia é um render (tools/blender/foto_final.py). Fora da área mexida, a foto é a mesma.
    python3 tools/arte/foto_final.py [paz_a]   → build/fotos/final.png; depois: python3 tools/arte/fotos.py final"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); J = lambda *a: os.path.join(R, *a); FOTOS = J("build", "fotos"); SRC = J("docs", "referencias", "rodada1", "bruto", "04_quarto_vo.png")
E = 2; W, H = 640 * E, 448 * E                                                          # trabalha no dobro da foto e reduz no fim
CORPO = [(262, 140), (258, 131), (256, 120), (261, 109), (270, 100), (282, 95), (293, 96), (301, 102), (307, 111), (310, 124), (307, 134), (301, 141), (305, 147), (314, 152), (320, 160), (326, 172), (331, 186), (337, 196), (342, 206), (339, 216), (330, 223), (322, 219), (318, 229), (308, 226), (296, 226), (281, 224), (266, 226), (252, 223), (240, 224), (232, 221), (226, 209), (225, 200), (232, 191), (236, 176), (240, 163), (246, 151), (254, 146)]


def pol(pts, borra=0.8, dx=0, dy=0, k=1.0, px=0, py=0):
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(((x - px) * k + px + dx) * E, ((y - py) * k + py + dy) * E) for x, y in pts], fill=255); return m.filter(ImageFilter.GaussianBlur(borra * E))


def fundo(im):
    """A foto sem ela e sem a cadeira: a cortina, a parede e o tapete continuam."""
    a = np.asarray(im, np.float32).copy(); o = a.copy(); r = np.random.default_rng(3)
    cort = a[60:300, 164:208]; faixa = np.concatenate([cort, cort[:, ::-1], cort], 1); o[60:300, 206:206 + 88] = faixa[:, :88] * np.linspace(0.95, 0.80, 88)[None, :, None]      # a cortina segue até o fim do varão
    lin = a[118:192, 346:360].mean((0, 1)); par = np.repeat(np.repeat(lin[None, None], 190, 0), 96, 1) * np.linspace(1.04, 0.62, 190)[:, None, None] * np.linspace(0.84, 1.03, 96)[None, :, None] + r.normal(0, 3, (190, 96, 1)); o[118:308, 294:390] = par      # a parede lisa, mais escura perto do chão
    ch = a[300:318, 420:560]; tb = np.concatenate([ch[:, ::-1], ch], 1); ts = np.concatenate([tb[::-1], tb], 0)[:, 34:240]; o[284:320, 196:402] = ts * np.linspace(0.55, 1.0, 36)[:, None, None]
    tap = a[318:446, 400:560]; t = np.concatenate([tap[:, ::-1], tap], 1)[:, 60:60 + 232]; o[318:446, 186:418] = t; bl = np.asarray(Image.fromarray(np.clip(o, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(2)), np.float32)
    for y0, x0, x1 in ((284, 196, 402), (318, 186, 418)): o[y0 - 3:y0 + 4, x0:x1] = bl[y0 - 3:y0 + 4, x0:x1]
    m = Image.new("L", (640, 448), 0); d = ImageDraw.Draw(m); d.polygon([(252, 92), (300, 88), (318, 104), (330, 150), (350, 190), (350, 236), (392, 272), (404, 330), (414, 372), (404, 412), (300, 424), (250, 408), (196, 372), (184, 344), (208, 316), (204, 214), (216, 140), (246, 132)], fill=255); m = np.asarray(m.filter(ImageFilter.GaussianBlur(3)), np.float32)[..., None] / 255
    return Image.fromarray(np.clip(a * (1 - m) + o * m, 0, 255).astype("uint8")), m


def quad(a, dst, src):
    """Leva o quadrilátero src (TL, TR, BR, BL, em pontos da foto) para dst, devolvendo a cor em cada ponto de destino e quem está dentro."""
    M = []; y = []
    for (X, Y), (x, z) in zip(dst, src): M += [[X, Y, 1, 0, 0, 0, -x * X, -x * Y], [0, 0, 0, X, Y, 1, -z * X, -z * Y]]; y += [x, z]
    c = np.linalg.solve(np.array(M, float), np.array(y, float)); yy, xx = np.mgrid[0:H, 0:W].astype(float); X, Y = xx / E, yy / E; q = c[6] * X + c[7] * Y + 1; return (c[0] * X + c[1] * Y + c[2]) / q, (c[3] * X + c[4] * Y + c[5]) / q


def pega(a, x, y):
    h, w = a.shape[:2]; x = np.clip(x, 0, w - 1.001); y = np.clip(y, 0, h - 1.001); i, j = x.astype(int), y.astype(int); u, v = (x - i)[..., None], (y - j)[..., None]; return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v


def cabeca(arq, g, cx, topo, larg, brilho=1.0):
    """A cabeça do retrato de olhos fechados (build/rostos/paz_*.png), recortada pelo cabelo claro contra o fundo escuro."""
    K = CAB[os.path.basename(arq)[:-4]]; a = np.asarray(Image.open(arq).convert("RGB"), np.float32); cima = np.roll(a[1:TOPO + 1][::-1], 31, 1); f = np.linspace(0, 1, 24)[:, None, None]; a[:24] = a[:24] * f + np.roll(a[:24], 31, 1) * (1 - f); a = np.concatenate([cima, a]); lum = a.mean(2); h, w = lum.shape      # o retrato corta o alto do cabelo: ele continua, espelhado, até fechar a curva
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); d.polygon([(x, y + TOPO) for x, y in K["cabelo"]], fill=255); m = np.asarray(m.filter(ImageFilter.GaussianBlur(9)), np.float32) / 255
    r = Image.new("L", (w, h), 0); [ImageDraw.Draw(r).polygon([(x, y + TOPO) for x, y in K[q]], fill=255) for q in ("rosto", "nucleo")]; r = np.asarray(r.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255; claro = np.asarray(Image.fromarray(lum.astype("uint8")).filter(ImageFilter.GaussianBlur(3)), np.float32); al = np.maximum(r, m * np.clip((claro - K["fundo"]) / 46, 0, 1))
    x0, x1, y0, y1 = K["caixa"]; k = larg / (x1 - x0); a = np.clip(a * brilho * np.array([1.0, 0.985, 0.94]), 0, 255); o = Image.fromarray(np.dstack([a, al * 255]).astype("uint8"), "RGBA").crop((x0, y0 + TOPO, x1, y1 + TOPO)).resize((int(larg * E), int((y1 - y0) * k * E)), Image.LANCZOS); g.alpha_composite(o, (int((cx - larg / 2) * E), int(topo * E))); return o


# contorno do cabelo e do rosto em cada retrato (512 × 512); caixa = o recorte que vai para a foto
TOPO = 80
CAB = {"paz_a": {"cabelo": [(300, -66), (222, -58), (160, -34), (120, 10), (84, 70), (70, 130), (74, 200), (130, 262), (186, 286), (215, 330), (300, 345), (372, 300), (420, 280), (470, 250), (506, 190), (508, 110), (486, 40), (440, -14), (376, -50)], "nucleo": [(300, -46), (232, -40), (176, -18), (134, 24), (100, 84), (88, 146), (94, 206), (140, 246), (190, 262), (372, 280), (412, 256), (452, 224), (482, 176), (482, 108), (458, 44), (416, 0), (364, -34)], "rosto": [(176, 60), (170, 180), (186, 262), (214, 318), (232, 360), (240, 420), (300, 440), (356, 420), (372, 330), (392, 250), (392, 120), (350, 40), (260, 16)], "fundo": 62, "caixa": (60, 512, -70, 440)}}
SEM = {"rosto": "paz_a"}


def monta(rosto=None):
    im = Image.open(SRC).convert("RGB"); ft = np.asarray(im, np.float32); bg, mf = fundo(im); g = bg.resize((W, H), Image.LANCZOS).convert("RGBA"); mud = Image.fromarray((mf[..., 0] * 255).astype("uint8")).resize((W, H)); rosto = rosto or SEM["rosto"]
    # ela, de pé ao lado da cadeira: os braços e as mãos são os da foto; a saia é o pano da mesma camisola, que agora cai reto
    k = 0.90; px, py = 283, 97; XS = 389; dx, dy = XS - 283, 78 - 97; ombro = lambda y: (y - py) * k + py + dy; cint = ombro(212); barra = 352.0
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); yy /= E; xx /= E; t = np.clip((yy - cint) / (barra - cint), 0, 1); meia = 33 + 15 * t ** 0.9; u = (xx - XS - 2.0 * np.sin(t * 2.0)) / meia
    X, Y = quad(ft, [(XS - 33, cint - 6), (XS + 33, cint - 6), (XS + 49, barra), (XS - 47, barra)], [(321, 279), (369, 270), (389, 343), (316, 349)]); pano = pega(ft, X, Y); med = pano[(np.abs(u) < 0.9) & (yy > cint) & (yy < barra)].mean(0)
    pano = med + (pano - med) * 0.80; pano *= (1.10 - 0.30 * np.clip(u * 0.5 + 0.5, 0, 1) ** 1.3 - 0.30 * t ** 2.2 - 0.30 * np.clip(np.abs(u) - 0.72, 0, 1) * 2.0)[..., None]; saia = Image.fromarray(np.clip(pano, 0, 255).astype("uint8")).convert("RGBA"); ond = 2.0 * np.sin(u * 8 + 0.6) + 1.2 * np.sin(u * 17)
    ms = ((np.abs(u) < 1) & (yy > cint - 6) & (yy < barra + ond)).astype(np.float32) * 255; saia.putalpha(Image.fromarray(ms.astype("uint8")).filter(ImageFilter.GaussianBlur(0.7 * E)))
    sb = Image.new("L", (W, H), 0); ImageDraw.Draw(sb).ellipse([(XS - 52) * E, (barra - 8) * E, (XS + 84) * E, (barra + 13) * E], fill=205); g.paste(Image.new("RGB", (W, H), (10, 8, 6)), (0, 0), sb.filter(ImageFilter.GaussianBlur(5 * E)))
    d = ImageDraw.Draw(g)
    for s in (-1, 1): d.ellipse([(XS + s * 14 - 9) * E, (barra - 2) * E, (XS + s * 14 + 9) * E, (barra + 8) * E], fill=(58, 34, 24, 255))      # a ponta dos chinelos
    g.alpha_composite(saia); co = im.resize((int(640 * k * E), int(448 * k * E)), Image.LANCZOS); cam = Image.new("RGB", (W, H)); cam.paste(co, (int((px - px * k + dx) * E), int((py - py * k + dy) * E))); mc = pol([p for p in CORPO if p[1] >= 146] + [(262, 146)], 0.7, dx, dy, k, px, py); g.paste(cam, (0, 0), mc)
    arq = J("build", "rostos", rosto + ".png"); cabeca(arq, g, XS + 3, ombro(84), 66, 0.98)
    c = J("build", "fotos", "cadeira.png")
    if os.path.isfile(c):                                                                # a madeira preta do render vira a madeira escura e avermelhada da foto
        c = np.asarray(Image.open(c).convert("RGBA").resize((W, H), Image.LANCZOS), np.float32); l = c[..., :3].mean(2, keepdims=True); cor = np.clip(4 + l * 2.0 + (l / 46) ** 2.2 * 26, 0, 235) * np.array([1.10, 0.80, 0.58]); r = np.random.default_rng(8); cor += r.normal(0, 3.0, l.shape)
        c = Image.fromarray(np.dstack([np.clip(cor, 0, 255), c[..., 3]]).astype("uint8"), "RGBA"); g.alpha_composite(c); mud = Image.fromarray(np.maximum(np.asarray(mud), np.asarray(c.split()[3])))
    mud = Image.fromarray(np.maximum.reduce([np.asarray(mud), np.asarray(saia.split()[3]), np.asarray(mc), np.asarray(sb)])); mud = mud.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(4 * E)); g = g.convert("RGB")
    f = g.filter(ImageFilter.GaussianBlur(0.55 * E)); g.paste(f, (0, 0), mud); g.save(os.path.join(FOTOS, "final_monta.png")); g.save(os.path.join(FOTOS, "final.png")); mud.save(os.path.join(FOTOS, "final_mascara.png")); return g, mud


if __name__ == "__main__":
    monta(sys.argv[1] if len(sys.argv) > 1 else None); print("final.png")
