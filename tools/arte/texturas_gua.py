#!/usr/bin/env python3
"""Papéis, placas e cortinas do lado de fora e da guarita. Saída: build/tex/."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from texturas import *


def gasto(im, f=0.35, sem=1):
    a = np.asarray(im.convert("RGB"), np.float32); n = ruido(im.width, im.height, 5, sem); n2 = ruido(im.width, im.height, 40, sem + 3); return Image.fromarray(np.clip(a * (1 - f * np.clip((n - 0.45) * 3, 0, 1))[..., None] * (0.94 + 0.12 * n2)[..., None], 0, 255).astype(np.uint8))


def cortina_acesa():
    w, h = 620, 790; yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w], np.float32)[:, None, None]; u, v = xx, yy
    dob = 0.62 + 0.38 * (0.5 + 0.5 * np.sin(u * 64 + 1.6 * np.sin(u * 9) + 0.5 * v)) * (0.75 + 0.25 * np.sin(u * 23 + 2)); luz = np.exp(-(((u - 0.62) / 0.55) ** 2 + ((v - 0.42) / 0.5) ** 2)); a = dob * (0.28 + 0.9 * luz)
    fresta = np.exp(-(((u - 0.47 - 0.03 * v) / (0.016 + 0.02 * v)) ** 2)); a = a * (1 - 0.75 * fresta) + 0.10 * fresta; a *= 1 - 0.55 * np.clip((0.07 - v) / 0.07, 0, 1); n = ruido(w, h, 60, 3); a *= 0.9 + 0.2 * n
    renda = (np.sin(u * w * 0.55) * np.sin(v * h * 0.55) > 0.1) & (v > 0.62); a = np.where(renda, a * 0.90, a); salva(Image.fromarray(np.clip(np.stack([a * 255, a * 226, a * 178], -1), 0, 255).astype(np.uint8)), "janela_sala.png")


def silhueta():
    """Sombra de alguém alto demais, cabeça tombada, atrás da cortina."""
    w, h = 500, 900; m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); d.polygon([(120, 900), (135, 470), (165, 392), (222, 360), (278, 360), (338, 395), (368, 475), (385, 900)], fill=255); d.polygon([(226, 372), (236, 250), (276, 236), (282, 372)], fill=255)
    c = Image.new("L", (w, h), 0); ImageDraw.Draw(c).ellipse((206, 90, 326, 262), fill=255); ImageDraw.Draw(c).polygon([(204, 170), (328, 170), (340, 330), (300, 350), (190, 330)], fill=235); c = c.rotate(-24, center=(262, 262), resample=Image.BICUBIC); m = ImageChops.lighter(m, c); d = ImageDraw.Draw(m); d.line([(138, 480), (112, 640), (108, 800), (100, 890)], fill=255, width=34); d.line([(366, 480), (392, 640), (398, 800), (404, 890)], fill=255, width=34)
    m = m.filter(ImageFilter.GaussianBlur(9)); im = np.zeros((h, w, 4), np.uint8); im[..., 3] = (np.asarray(m, np.float32) * 0.93).astype(np.uint8); salva(Image.fromarray(im), "silhueta.png")


def alfa_texto(nome, w, h, partes, sem=1, falha=0.5):
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    for t, f, tam, x, y, anc in partes: d.text((x, y), t, font=fonte(f, tam), fill=255, anchor=anc)
    a = np.asarray(m, np.float32) / 255 * np.clip(1.4 - falha * 2.2 * np.clip(ruido(w, h, 18, sem) - 0.48, 0, 1) * 3, 0.15, 1); im = np.zeros((h, w, 4), np.uint8); im[..., :3] = partes_cor[nome]; im[..., 3] = (np.clip(a, 0, 1) * 235).astype(np.uint8); salva(Image.fromarray(im), nome)


partes_cor = {"veu_van.png": (44, 48, 58), "numero14.png": (236, 234, 226)}


def planta():
    w, h = 680, 720; im = folha(w, h, (206, 214, 214), 4); d = ImageDraw.Draw(im); c = (44, 62, 104); f = fonte("ReenieBeanie", 46); fc = fonte("CourierPrime-Bold", 24)
    for (x0, y0, x1, y1, t, n) in ((30, 40, 160, 150, "guarita", "0"), (180, 40, 640, 150, "frente", "1"), (70, 190, 310, 370, "sala", "2"), (330, 190, 520, 370, "cozinha", "3"), (300, 390, 390, 640, "corredor", "4"), (70, 390, 280, 540, "menino", "5"), (410, 390, 640, 640, "quarto dela", "6"), (70, 560, 280, 640, "banheiro", "8"), (540, 190, 654, 370, "jardim", "9")):
        if n == "9": [d.line([(xa + (xb - xa) * q / 10, ya + (yb - ya) * q / 10), (xa + (xb - xa) * (q + 0.55) / 10, ya + (yb - ya) * (q + 0.55) / 10)], fill=c, width=5) for xa, ya, xb, yb in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)) for q in range(10)]
        else: d.rectangle((x0, y0, x1, y1), outline=c, width=5)
        d.text(((x0 + x1) / 2, (y0 + y1) / 2 - 12 + (14 if n == "8" else 0)), t, font=f, fill=c, anchor="mm"); d.text((x0 + 12, y0 + 8), n, font=fc, fill=(150, 30, 26))
    d.ellipse((430, 470, 625, 600), outline=(176, 32, 28), width=6); d.text((60, 660), "Rua dos Ciprestes, 14", font=fonte("CourierPrime-Bold", 30), fill=c); salva(gasto(im, 0.3, 3), "planta_mesa.png")


def avisos():
    im = folha(400, 540, (228, 222, 204), 5); d = ImageDraw.Draw(im); d.text((200, 44), "VÉU", font=fonte("SpecialElite", 46), fill=(30, 28, 26), anchor="mm"); d.text((200, 88), "NORMAS DO POSTO", font=fonte("CourierPrime-Bold", 28), fill=(30, 28, 26), anchor="mm"); rnd = random.Random(2)
    for k in range(17): d.rectangle((40, 128 + k * 22, 40 + rnd.randint(180, 320), 131 + k * 22), fill=(80, 76, 70))
    salva(gasto(im, 0.3, 5), "aviso_1.png"); im = folha(380, 500, (212, 206, 190), 6); d = ImageDraw.Draw(im); [d.rectangle((22 + 118 * (k % 3), 20 + 26 * (k // 3), 22 + 118 * (k % 3) + rnd.randint(60, 104), 24 + 26 * (k // 3)), fill=(120, 116, 108)) for k in range(54) if not 21 <= k < 39]
    d.rectangle((16, 196, 364, 344), outline=(26, 24, 22), width=4); d.text((190, 228), "VÉU", font=fonte("SpecialElite", 46), fill=(22, 20, 18), anchor="mm"); [d.text((190, 266 + 26 * i), t, font=fonte("CourierPrime-Bold", 21), fill=(22, 20, 18), anchor="mm") for i, t in enumerate(("Saneamento Espiritual", "Discrição.", "Desde 1961."))]; salva(gasto(im, 0.35, 7), "aviso_2.png")
    im = folha(420, 290, (236, 222, 130), 8); escrito_mao(ImageDraw.Draw(im), 30, 30, 0, ["café na garrafa.", "não dorme.", "        Ademar"], fonte("ReenieBeanie", 58), (24, 34, 90), 66, random.Random(3)); salva(im, "aviso_3.png")


def calendario():
    w, h = 600, 840; im = folha(w, h, (230, 226, 214), 9); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 330), fill=(58, 74, 62)); a = np.asarray(im, np.float32); yy, xx = np.mgrid[0:330, 0:w]; mor = 150 + 60 * np.sin(xx / 70) * np.cos(xx / 31) + 26 * np.sin(xx / 13); g = np.where(yy > mor, 0.45, 1.0) * (1.15 - yy / 500); a[:330] *= g[..., None]; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.text((w / 2, 376), "DEZEMBRO 1998", font=fonte("Inter", 46), fill=(150, 30, 28), anchor="mm"); f = fonte("Inter", 34); [d.text((52 + i * 83, 430), t, font=fonte("Inter", 26), fill=(110, 104, 96), anchor="mm") for i, t in enumerate("DSTQQSS")]
    for dia in range(1, 32):                                                            # 1º de dezembro de 1998 foi uma terça
        k = dia + 1; x, y = 52 + (k % 7) * 83, 484 + (k // 7) * 66; d.text((x, y), str(dia), font=f, fill=(176, 40, 36) if k % 7 == 0 or dia == 25 else (40, 38, 36), anchor="mm")
        if 14 <= dia <= 16: d.line([(x - 26, y - 22), (x + 26, y + 22)], fill=(30, 40, 110), width=5); d.line([(x + 24, y - 22), (x - 26, y + 24)], fill=(30, 40, 110), width=5)
        if 21 <= dia <= 23: d.ellipse((x - 34, y - 30, x + 34, y + 30), outline=(176, 32, 28), width=5)
    salva(gasto(im, 0.25, 11), "calendario.png")


def perigo():
    im = Image.new("RGB", (300, 300), (196, 170, 52)); d = ImageDraw.Draw(im); d.polygon([(150, 24), (280, 262), (20, 262)], outline=(18, 18, 18), width=16); d.polygon([(166, 84), (118, 176), (150, 172), (132, 240), (190, 140), (156, 146)], fill=(18, 18, 18)); salva(gasto(im, 0.5, 4), "perigo.png")


def capas():
    w, h = 690, 900; im = Image.new("RGB", (w, h), (46, 66, 50)); d = ImageDraw.Draw(im); d.rectangle((90, 150, 600, 520), fill=(222, 214, 192)); d.text((345, 220), "VÉU", font=fonte("SpecialElite", 96), fill=(28, 26, 24), anchor="mm"); d.text((345, 312), "SANEAMENTO ESPIRITUAL", font=fonte("CourierPrime-Bold", 34), fill=(28, 26, 24), anchor="mm"); d.line((130, 350, 560, 350), fill=(60, 56, 50), width=3); d.text((345, 400), "MANUAL DO VIGIA", font=fonte("CourierPrime-Bold", 46), fill=(28, 26, 24), anchor="mm"); d.text((345, 468), "13", font=fonte("SpecialElite", 66), fill=(160, 32, 28), anchor="mm"); [d.ellipse((26, y, 56, y + 30), fill=(18, 20, 18)) for y in (140, 440, 740)]; salva(gasto(im, 0.4, 13), "capa_manual.png")
    im = folha(690, 900, (196, 158, 100), 14); d = ImageDraw.Draw(im); f = fonte("SpecialElite", 40); d.text((56, 96), "VÉU – SANEAMENTO ESPIRITUAL", font=fonte("SpecialElite", 38), fill=(34, 28, 20)); [d.text((56, 160 + 56 * i), t, font=f, fill=(48, 40, 30)) for i, t in enumerate(("ORDEM DE SERVIÇO 0413/98", "RUA DOS CIPRESTES, 14", "3 NOITES", "VIGIA: 13"))]
    s = Image.new("L", (460, 130), 0); q = ImageDraw.Draw(s); q.rectangle((8, 8, 452, 122), outline=255, width=8); q.text((230, 66), "CONFIDENCIAL", font=fonte("SpecialElite", 50), fill=255, anchor="mm"); s = s.rotate(-9, expand=True, resample=Image.BICUBIC); im.paste((168, 40, 34), (190, 690), s.point(lambda v: int(v * 0.8))); salva(gasto(im, 0.35, 15), "capa_pasta.png")


if __name__ == "__main__":
    cortina_acesa(); silhueta(); planta(); avisos(); calendario(); perigo(); capas()
    alfa_texto("veu_van.png", 1020, 300, [("VÉU", "SpecialElite", 170, 510, 105, "mm"), ("SANEAMENTO ESPIRITUAL", "Inter", 62, 510, 232, "mm")], 4); alfa_texto("numero14.png", 360, 240, [("14", "Inter", 210, 180, 116, "mm")], 5, 0.2)
