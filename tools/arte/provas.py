#!/usr/bin/env python3
"""Documentos das evidências, ampliados, para o Arquivo da Véu: project/assets/provas/<id>.webp. Usa as mesmas texturas que estão nos cômodos (tools/arte/texturas.py)."""
import os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import texturas as T

RAIZ = T.RAIZ; TEX = T.SAI; SAI = os.path.join(RAIZ, "project", "assets", "provas"); os.makedirs(SAI, exist_ok=True)
abre = lambda *p: Image.open(os.path.join(*p)).convert("RGB")


def velho(im, sem=1, sat=0.62, grao=5.0):
    """Papel fotografado: cor apagada, bordas gastas e um pouco de grão."""
    im = Image.blend(ImageOps.grayscale(im).convert("RGB"), im, sat); a = np.asarray(im).astype(np.float32); h, w = a.shape[:2]; rng = np.random.default_rng(sem)
    a *= (0.90 + 0.16 * T.ruido(w, h, 5, sem, 4))[..., None]; a += rng.normal(0, grao, (h, w, 1)); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def grava(im, nome, lado=(760, 540)):
    im = im.copy(); f = min(lado[0] / im.width, lado[1] / im.height); im = im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS); im.save(os.path.join(SAI, nome + ".webp"), quality=84, method=6); print(nome, im.size, os.path.getsize(os.path.join(SAI, nome + ".webp")) // 1024, "KB")


def cracha():
    """O crachá do Doze: a foto 3x4 foi comida pela umidade."""
    im = abre(TEX, "cracha12.png"); w, h = 160, 200; rng = random.Random(12); f = Image.new("L", (w, h), 126); d = ImageDraw.Draw(f); d.ellipse((46, 34, 114, 122), fill=66); d.polygon([(14, 200), (30, 146), (62, 126), (98, 126), (130, 146), (146, 200)], fill=48); f = f.filter(ImageFilter.GaussianBlur(5))
    a = np.asarray(f).astype(np.float32); n = T.ruido(w, h, 4, 31, 5); m = np.clip((n - 0.52) * 9, 0, 1); a = a * (1 - m) + 196 * m; im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGB"), (80, 110)); d = ImageDraw.Draw(im)
    for _ in range(26): x, y = rng.uniform(0, 320), rng.uniform(80, 460); r = rng.uniform(1, 5); d.ellipse((x - r, y - r, x + r, y + r), fill=(150, 138, 118))
    g = Image.new("RGB", (380, 540), (58, 56, 60)); g.paste(im, (30, 56)); d = ImageDraw.Draw(g); d.rounded_rectangle((150, 16, 230, 40), 10, fill=(18, 18, 20)); d.rounded_rectangle((6, 6, 373, 533), 22, outline=(120, 118, 122), width=4); return g


def riscos():
    """Os doze riscos, de perto, no papel de parede do corredor."""
    p = os.path.join(RAIZ, "build", "tex", "riscos12.png"); r = Image.open(p).convert("RGBA").resize((1180, 310), Image.LANCZOS); w, h = 1240, 560; n = T.ruido(w, h, 9, 5, 6); y = np.arange(w)[None] / w
    a = (np.array((150, 138, 116), np.float32)[None, None] * (0.62 + 0.6 * n[..., None])) * (1.0 - 0.45 * np.abs(y - 0.4))[..., None]; a[:, ::62] *= 0.86; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); m = r.getchannel("A"); fundo = Image.new("RGB", r.size, (26, 20, 16)); im.paste(fundo, (34, 128), m); im.paste(r.convert("RGB"), (30, 124), m); return im


if __name__ == "__main__":
    grava(velho(abre(TEX, "retrato_riscado.png"), 1), "e1"); lv = abre(TEX, "livro_visitas.png"); w, h = lv.size; grava(velho(ImageOps.autocontrast(lv.crop((w // 2 - 40, int(h * 0.36), w, h)), 1), 2), "e2")
    grava(velho(riscos(), 3), "e3"); grava(velho(abre(TEX, "bilhete12.png"), 4), "e4"); grava(velho(abre(TEX, "desenho_4.png"), 5, 0.8), "e5"); grava(velho(abre(TEX, "diario.png"), 6), "e6")
    grava(velho(abre(TEX, "vigia_4.png"), 9), "e9"); grava(velho(cracha(), 11), "e11")
    f = Image.open(os.path.join(RAIZ, "project", "assets", "foto", "noite3.webp")).convert("RGB"); f = f.crop((50, 128, 292, 500)); f = ImageOps.autocontrast(f.resize((f.width * 3, f.height * 3), Image.BICUBIC), 0.5); grava(velho(f, 12, 0.7, 7), "e12")
