#!/usr/bin/env python3
"""Texturas das cenas da história (lore_corredor, lore_davi, lore_vo, lore_porao): o número pintado no uniforme, os dois pés de giz, os três desenhos em que a avó cresce e o jornal da Célia. Saída: build/tex/."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from texturas import SAI, fonte, folha, giz, ruido, salva


def numero(t, nome, w=600, h=460, cor=(232, 230, 222)):
    """Número de estêncil, tinta clara e gasta (uniforme do vigia, capa do Lavador). Fundo transparente."""
    a = Image.new("L", (w, h), 0); d = ImageDraw.Draw(a); f = fonte("DejaVuSansMono-Bold", 470); x0, y0, x1, y1 = d.textbbox((0, 0), t, font=f); g = Image.new("L", (x1 - x0, y1 - y0), 0); ImageDraw.Draw(g).text((-x0, -y0), t, font=f, fill=255); g = g.resize((w - 40, h - 40), Image.LANCZOS); a.paste(g, (20, 20)); d = ImageDraw.Draw(a)
    m = np.asarray(a.filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32) / 255; n = ruido(w, h, 9, 5, 6); fino = ruido(w, h, 60, 8, 3); m = m * np.clip(1.25 - 1.6 * np.clip(n - 0.60, 0, 1) / 0.10 * (fino > 0.42), 0.12, 1.0)
    q = np.zeros((h, w, 4), np.uint8); q[..., :3] = np.array(cor)[None, None] * (0.86 + 0.14 * n[..., None]); q[..., 3] = np.clip(m * 255, 0, 255); salva(Image.fromarray(q, "RGBA"), nome)


def pes_giz(nome="pes_giz.png", w=900, h=900):
    """Duas solas de sapato riscadas a giz, uma do lado da outra, a ponta para cima da imagem: cheias de giz, com a sola separada do salto, para se lerem de longe. 28 cm da ponta ao salto numa folha de 36 × 36 cm."""
    im = Image.new("L", (w, h), 0); r = random.Random(12); C = 0.28 / 0.36 * h
    for s in (-1, 1):
        cx, cy = w / 2 + s * w * 0.200, h / 2 + C / 2; pecas = [[(0.44, 0.100), (0.52, 0.128), (0.62, 0.160), (0.73, 0.182), (0.83, 0.180), (0.91, 0.150), (0.965, 0.100), (1.0, 0.035)], [(0.0, 0.070), (0.04, 0.115), (0.12, 0.132), (0.22, 0.128), (0.33, 0.112)]]      # (do salto à ponta, meia largura / comprimento)
        for pc in pecas:
            lado = lambda t, l, d: (cx + (d * l + s * 0.075 * max(0.0, t - 0.4) - s * 0.012) * C, cy - t * C); P = [lado(t, l, 1) for t, l in pc] + [lado(t, l * (0.94 if t > 0.5 else 1), -1) for t, l in pc[::-1]]; Q = Image.new("L", (w, h), 0); ImageDraw.Draw(Q).polygon(P, fill=255); R_ = Image.new("L", (w, h), 176); e = ImageDraw.Draw(R_)
            for k in range(-w, w * 2, 19): a, b = k + r.gauss(0, 4), r.gauss(0, 6); e.line([(a, h + 10), (a + h * 0.62, -10 + b)], fill=236, width=r.randint(10, 15))
            im = Image.fromarray(np.maximum(np.asarray(im), np.asarray(Image.composite(R_, Image.new("L", (w, h), 0), Q)))); d = ImageDraw.Draw(im)
            for k in range(3): d.line([(x + r.gauss(0, 2.6), y + r.gauss(0, 2.6)) for x, y in P + P[:1]], fill=255, width=20 - 4 * k, joint="curve")
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.4))).astype(np.float32) / 255; g = ruido(w, h, 110, 3, 3); a = a * np.clip((g - 0.30) / 0.14, 0.55, 1.0); q = np.zeros((h, w, 4), np.uint8); q[..., :3] = (236, 234, 226); q[..., 3] = np.clip(a * 255, 0, 255); salva(Image.fromarray(q, "RGBA"), nome)


def vo_cresce(k, w=800, h=1146):
    """Os três desenhos do Davi, em cartolina de pé (0,60 × 0,86 m): a mesma casa e o mesmo menino; a avó, riscada de preto, cresce até não caber na folha."""
    im = folha(w, h, (236, 231, 216), 50 + k); d = ImageDraw.Draw(im); r = random.Random(70 + k); pr, vm, az, mr, vd = (22, 20, 22), (150, 44, 40), (44, 66, 134), (104, 70, 44), (70, 116, 64); chao = int(h * 0.90)
    def g(pts, cor, larg): [d.line([(x + r.gauss(0, 2.4), y + r.gauss(0, 2.4)) for x, y in pts], fill=cor, width=max(3, larg - 4 * j), joint="curve") for j in range(3)]
    def cheio(pts, cor, passo=15, larg=17):                                               # pintado de criança: vai e vem de giz dentro do contorno
        Q = Image.new("L", (w, h), 0); ImageDraw.Draw(Q).polygon(pts, fill=255); T = Image.new("RGBA", (w, h), (0, 0, 0, 0)); e = ImageDraw.Draw(T); y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts); x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts); y = y0 - 20; z = []
        while y < y1 + 30: z += [(x0 - 12 + r.gauss(0, 7), y), (x1 + 12 + r.gauss(0, 7), y - passo * 0.9)]; y += passo
        e.line(z, fill=(*cor, 255), width=larg, joint="curve"); im.paste(T.convert("RGB"), (0, 0), Image.fromarray(np.minimum(np.asarray(Q), np.asarray(T)[..., 3])))
    # a casa, sempre no mesmo lugar
    cx, cw, ct = int(w * 0.70), 250, chao - 210; cheio([(cx - cw // 2 - 34, ct), (cx, ct - 150), (cx + cw // 2 + 34, ct)], vm, 17, 15); g([(cx - cw // 2, ct), (cx - cw // 2, chao), (cx + cw // 2, chao), (cx + cw // 2, ct), (cx - cw // 2, ct)], pr, 17); g([(cx - cw // 2 - 36, ct), (cx, ct - 154), (cx + cw // 2 + 36, ct)], pr, 17); cheio([(cx - 34, chao - 112), (cx + 34, chao - 112), (cx + 34, chao), (cx - 34, chao)], mr, 13, 12); g([(cx + 62, ct + 46), (cx + 104, ct + 46), (cx + 104, ct + 92), (cx + 62, ct + 92), (cx + 62, ct + 46)], pr, 10)
    g([(20, chao + 6), (w - 20, chao + 2)], vd, 20); [g([(40 + i * 62 + r.randint(-8, 8), chao + 6), (46 + i * 62, chao - 28)], vd, 11) for i in range(12)]
    # o menino, sempre do mesmo tamanho, à esquerda
    mx, mt = int(w * 0.17), chao - 176; d.ellipse((mx - 36, mt - 36, mx + 36, mt + 36), fill=(236, 222, 200)); g([(mx + math.cos(t / 14 * 6.283) * 36, mt + math.sin(t / 14 * 6.283) * 36) for t in range(15)], pr, 13); [d.ellipse((mx + q * 13 - 6, mt - 9, mx + q * 13 + 6, mt + 5), fill=pr) for q in (-1, 1)]; g([(mx - 14, mt + 15), (mx, mt + 20), (mx + 14, mt + 15)], pr, 7)
    [g([(mx + q * 9, mt - 34), (mx + q * 14, mt - 52)], mr, 10) for q in (-2, -1, 0, 1, 2)]; cheio([(mx - 32, mt + 40), (mx + 32, mt + 40), (mx + 38, mt + 112), (mx - 38, mt + 112)], az, 13, 13); [g([(mx + q * 18, mt + 110), (mx + q * 20, chao)], pr, 15) for q in (-1, 1)]; g([(mx - 32, mt + 52), (mx - 66, mt + 98)], pr, 13); g([(mx + 32, mt + 52), (mx + 68, mt + 88)], pr, 13)
    # a avó: riscada de preto, o cabelo comprido; a mão dela sempre chega na do menino
    H_ = (262, 640, 1500)[k]; vx = int(w * (0.385, 0.40, 0.42)[k]); topo = chao - H_; e = (1.0, 1.55, 2.5)[k]; rr = int(40 * (1.0, 1.35, 2.2)[k]); ombro = topo + rr * 2 + int(12 * e); quadril = chao - int(H_ * (0.30, 0.46, 0.58)[k])
    if ombro > -200: cheio([(vx - 34 * e, ombro), (vx + 34 * e, ombro), (vx + 54 * e, quadril), (vx - 54 * e, quadril)], pr, int(13 * e ** 0.5), int(15 * e ** 0.5))
    else: cheio([(vx - 34 * e, 0), (vx + 34 * e, 0), (vx + 54 * e, quadril), (vx - 54 * e, quadril)], pr, 18, 22)
    [g([(vx + q * 24 * e, quadril - 8), (vx + q * (24 * e + 4), chao)], pr, int(21 * e ** 0.6)) for q in (-1, 1)]; [g([(vx + q * (24 * e + 4), chao - 2), (vx + q * (24 * e + 4) - 30 * e ** 0.5, chao)], pr, int(18 * e ** 0.5)) for q in (-1, 1)]
    def braco(q, alvo):
        a = (vx + q * 32 * e, max(-60, ombro + 14 * e)); g([a, ((a[0] + alvo[0]) / 2 + q * 34 * e, (a[1] + alvo[1]) / 2), alvo], pr, int(19 * e ** 0.6))
        for j in range(5): t = math.radians(90 + (j - 2) * 24); c = (34, 62, 104)[k]; g([alvo, (alvo[0] + math.cos(t) * c, alvo[1] + math.sin(t) * c)], pr, (9, 11, 15)[k])
    braco(-1, (mx + (78, 74, 66)[k], mt + (66, 30, -118)[k])); braco(1, (vx + (92, 128, 215)[k], chao - (92, 170, 330)[k]))
    if ombro > 0:
        cy = topo + rr; d.ellipse((vx - rr, cy - rr, vx + rr, cy + rr), fill=(236, 228, 212)); g([(vx + math.cos(t / 16 * 6.283) * rr, cy + math.sin(t / 16 * 6.283) * rr) for t in range(17)], pr, int(13 * e ** 0.5)); q0 = int(7 * e)
        [d.ellipse((vx + q * rr * 0.40 - q0, cy - q0 * 1.2, vx + q * rr * 0.40 + q0, cy + q0), fill=pr) for q in (-1, 1)]; g([(vx - rr * 0.45, cy + rr * 0.48), (vx + rr * 0.45, cy + rr * 0.48)], pr, int(9 * e ** 0.5))
        for j in range(11): u = -1 + 2 * j / 10; ab = 1.0 + 0.32 * abs(u); (abs(u) > 0.52) and g([(vx + u * rr * 0.9, cy - rr * math.sqrt(max(0.05, 1 - u * u * 0.8))), (vx + u * rr * ab * 1.05, cy + rr * 0.5), (vx + u * rr * ab * 1.12, cy + rr * 2.3)], (74, 72, 74), int(11 * e ** 0.5))
    salva(im, f"vo_cresce_{k + 1}.png")


def jornal(nome="jornal_veu.png", w=700, h=900):
    """Página de classificados dobrada: colunas de letra miúda e um anúncio cercado de preto."""
    im = folha(w, h, (206, 200, 182), 31); d = ImageDraw.Draw(im); r = random.Random(3); d.rectangle((30, 30, w - 30, 96), fill=(40, 38, 36)); d.text((w / 2, 63), "CLASSIFICADOS", font=fonte("CourierPrime-Bold", 50), fill=(214, 208, 190), anchor="mm")
    for c in range(4):
        x = 34 + c * 162; y = 118
        while y < h - 40:
            if not (c in (1, 2) and 330 < y < 640): d.line((x, y, x + r.randint(96, 146), y), fill=(84, 80, 74), width=5)
            y += 13
    d.rectangle((190, 336, 512, 636), fill=(224, 219, 202), outline=(20, 18, 18), width=12); [d.text((351, y), t, font=fonte("CourierPrime-Bold", s), fill=(20, 18, 18), anchor="mm") for y, t, s in ((410, "VÉU", 110), (500, "SANEAMENTO", 44), (548, "ESPIRITUAL", 44), (600, "desde 1961", 34))]; salva(im, nome)


if __name__ == "__main__":
    numero("12", "numero_12.png"); numero("13", "numero_13.png"); numero("VÉU", "veu_costas.png", 1080, 460); pes_giz(); [vo_cresce(k) for k in range(3)]; jornal()
