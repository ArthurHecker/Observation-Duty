#!/usr/bin/env python3
"""Referências v2: câmeras em P&B no alto do canto + telas do jogo (maquetes de celular).
Uso: python3 telas.py <pasta_bruto2> <pasta_saida>
"""
import io, sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANSR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
TYPE = "/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Regular.otf"
TYPEB = "/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Bold.otf"
RED = (200, 32, 43)
CUT = 0.47                  # onde o controle da fita corta (em cima dela)
FW, FH = 1280, 720          # quadro da câmera
PW, PH = 2340, 1080         # celular deitado (19,5:9)


def font(p, s): return ImageFont.truetype(p, s)


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.BICUBIC)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def jpeg(im, q):
    b = io.BytesIO(); im.save(b, "JPEG", quality=q); b.seek(0)
    return Image.open(b).convert("RGB")


def barrel(a, k):
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx, ny = (xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)
    f = 1 + k * (nx * nx + ny * ny)
    sx = np.clip((nx / f * 0.95 + 1) * w / 2, 0, w - 1).astype(np.int32)
    sy = np.clip((ny / f * 0.95 + 1) * h / 2, 0, h - 1).astype(np.int32)
    return a[sy, sx]


def radial(h, w):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx, ny = (xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)
    return np.sqrt(nx * nx * 0.8 + ny * ny)


def fractal(h, w, rng, octaves=5):
    acc = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        g = 4 * 2 ** o
        n = Image.fromarray((rng.random((g, g * w // h + 1)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        acc += np.asarray(n, np.float32) / 255 * amp; tot += amp; amp *= 0.55
    return acc / tot


def osd(im, label, hora, data="21-12-1998", rec=True, size=30):
    d = ImageDraw.Draw(im); f = font(MONO, size); w, h = im.size
    def t(xy, s, anchor="la"):
        d.text((xy[0] + 2, xy[1] + 2), s, font=f, fill=(0, 0, 0), anchor=anchor)
        d.text(xy, s, font=f, fill=(238, 238, 238), anchor=anchor)
    if label: t((34, 28), label)
    if rec:
        d.ellipse((w - 152, 34, w - 128, 58), fill=(235, 235, 235)); t((w - 116, 28), "REC")
    if data: t((34, h - 34), data, "ls")
    if hora: t((w - 34, h - 34), hora, "rs")
    return im


def feed(src, label, hora, seed=1, k=0.14, dark=1.0, rot=0.0, osd_on=True):
    """Câmera de vigilância P&B: baixa resolução, compressão, lente, ruído, letreiro. rot = contaminação 0..1"""
    rng = np.random.default_rng(seed)
    im = src if isinstance(src, Image.Image) else Image.open(src).convert("RGB")
    lo = jpeg(cover(im, 480, 270), 24).resize((FW, FH), Image.BILINEAR)
    a = np.asarray(lo).astype(np.float32) / 255
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    lum = 0.09 + 0.80 * np.clip(lum, 0, 1) ** (1.05 * dark)            # cinza suave, pretos levantados (câmera barata de noite)
    hi = np.asarray(Image.fromarray((np.clip(lum - 0.62, 0, 1) / 0.38 * 255).astype(np.uint8))
                    .filter(ImageFilter.GaussianBlur(16))).astype(np.float32) / 255
    lum = np.clip(lum + hi * 0.18, 0, 1)
    h, w = lum.shape
    if rot > 0:                                                         # a Mancha
        n = fractal(h, w, rng)
        veins = 1 - np.abs(n * 2 - 1)                                   # cristas = veias
        veins = np.clip((veins - (0.9 - 0.14 * rot)) / 0.06, 0, 1)
        edge = np.clip((radial(h, w) - (1.15 - 0.95 * rot)) / 0.35, 0, 1)
        dark_m = np.clip(edge * 0.85 + veins * edge * 1.2 + veins * rot * 0.35, 0, 1)
        lum = lum * (1 - dark_m) * (1 - 0.3 * rot)
        ghost = np.roll(lum, int(10 + 20 * rot), axis=1)
        lum = lum * (1 - 0.25 * rot) + ghost * 0.25 * rot
    lum = barrel(lum[..., None], k)[..., 0]
    vig = np.clip(1 - 0.38 * radial(h, w) ** 2.2, 0, 1)
    lum = lum * vig
    lum = lum + rng.normal(0, 0.04 + 0.06 * rot, (h, w))
    lum *= 1 - 0.07 * (np.arange(h) % 3 == 0)[:, None]
    for _ in range(3 + int(10 * rot)):
        y = rng.integers(0, h - 8); lum[y:y + 5] = np.roll(lum[y:y + 5], int(rng.integers(-14, 14) * (1 + 3 * rot)), axis=1)
    out = Image.fromarray((np.clip(lum, 0, 1) * 255).astype(np.uint8)).convert("RGB")
    out = out.filter(ImageFilter.GaussianBlur(0.8))
    if osd_on: osd(out, label, hora)
    return out


def feed_od(src, label, hora, seed=1, k=0.05, gain=1.0, gamma=0.85, rot=0.0, osd_on=True, data="21-12-1998"):
    """Câmera no estilo do gênero (rodada 3): P&B LIMPO e legível, cinza suave, grão leve.
    O 3D simples visto de longe é que dá a impressão de real; o filtro só envelhece um pouco."""
    rng = np.random.default_rng(seed)
    im = src if isinstance(src, Image.Image) else Image.open(src).convert("RGB")
    lo = jpeg(cover(im, 960, 540), 62).resize((FW, FH), Image.BICUBIC)
    a = np.asarray(lo).astype(np.float32) / 255
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    lum = np.clip(lum * gain, 0, 1) ** gamma
    lum = 0.07 + 0.86 * lum                                             # pretos levantados, sem branco estourado
    hi = np.asarray(Image.fromarray((np.clip(lum - 0.7, 0, 1) / 0.3 * 255).astype(np.uint8))
                    .filter(ImageFilter.GaussianBlur(10))).astype(np.float32) / 255
    lum = np.clip(lum + hi * 0.10, 0, 1)
    h, w = lum.shape
    if rot > 0:
        n = fractal(h, w, rng)
        veins = np.clip(((1 - np.abs(n * 2 - 1)) - (0.9 - 0.14 * rot)) / 0.06, 0, 1)
        edge = np.clip((radial(h, w) - (1.15 - 0.95 * rot)) / 0.35, 0, 1)
        dark_m = np.clip(edge * 0.85 + veins * edge * 1.2 + veins * rot * 0.35, 0, 1)
        lum = lum * (1 - dark_m) * (1 - 0.3 * rot)
    lum = barrel(lum[..., None], k)[..., 0]
    lum = lum * np.clip(1 - 0.26 * radial(h, w) ** 2.4, 0, 1)
    lum = lum + rng.normal(0, 0.028 + 0.05 * rot, (h, w))
    lum *= 1 - 0.035 * (np.arange(h) % 3 == 0)[:, None]
    for _ in range(1 + int(8 * rot)):
        y = rng.integers(0, h - 4); lum[y:y + 3] = np.roll(lum[y:y + 3], int(rng.integers(-6, 6) * (1 + 3 * rot)), axis=1)
    out = Image.fromarray((np.clip(lum, 0, 1) * 255).astype(np.uint8)).convert("RGB")
    out = out.filter(ImageFilter.GaussianBlur(0.45))
    if osd_on: osd(out, label, hora, data=data)
    return out


def sinal_perdido(label, hora, seed=3):
    rng = np.random.default_rng(seed)
    n = rng.random((FH // 3, FW // 3)).astype(np.float32)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((FW, FH), Image.NEAREST)).astype(np.float32) / 255
    n = n * 0.55 + 0.1
    n *= 1 - 0.25 * (np.arange(FH) % 4 < 2)[:, None]
    im = Image.fromarray((np.clip(n, 0, 1) * 255).astype(np.uint8)).convert("RGB")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((FW // 2 - 300, FH // 2 - 70, FW // 2 + 300, FH // 2 + 70), 14, fill=(0, 0, 0))
    d.text((FW // 2, FH // 2 - 18), "SINAL PERDIDO", font=font(MONO, 54), fill=(238, 238, 238), anchor="mm")
    d.text((FW // 2, FH // 2 + 36), "lavadores em atendimento", font=font(MONO, 24), fill=(170, 170, 170), anchor="mm")
    return osd(im, label, hora)


# ── HUD de celular ───────────────────────────────────────────────────
def phone(frame, side=210):
    """Celular deitado: câmera 16:9 no meio, faixas pretas nas laterais para os botões."""
    ph = Image.new("RGB", (PW, PH), (6, 6, 7))
    fw = PW - 2 * side
    f = cover(frame, fw, PH)
    ph.paste(f, (side, 0))
    return ph


def pill(d, box, text, fnt, fill=(20, 20, 22, 230), stroke=(90, 90, 92), col=(235, 235, 235), r=None):
    x0, y0, x1, y1 = box; r = r or (y1 - y0) // 2
    d.rounded_rectangle(box, r, fill=fill, outline=stroke, width=3)
    d.text(((x0 + x1) / 2, (y0 + y1) / 2), text, font=fnt, fill=col, anchor="mm")


def hud(ph, fita=4, fila=1, extra=None, report=True):
    ov = Image.new("RGBA", ph.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    fb, fs = font(SANS, 34), font(SANS, 28)
    # esquerda: mapa e setas
    pill(d, (24, 40, 186, 140), "MAPA", fb, r=26)
    pill(d, (24, 200, 186, 340), "◀", font(SANS, 52), r=26)
    # direita: seta e REPORTAR
    pill(d, (PW - 186, 200, PW - 24, 340), "▶", font(SANS, 52), r=26)
    if report:
        d.rounded_rectangle((PW - 200, PH - 250, PW - 16, PH - 40), 34, fill=(*RED, 245))
        d.text((PW - 108, PH - 170), "!", font=font(SANS, 70), fill=(255, 255, 255), anchor="mm")
        d.text((PW - 108, PH - 92), "REPORTAR", font=font(SANS, 30), fill=(255, 255, 255), anchor="mm")
    # ferramentas embaixo à esquerda
    y = PH - 150
    for i, t in enumerate(["IR", "TÉRM", "MIC", f"FITA {fita}"]):
        pill(d, (24, y - i * 120, 186, y - i * 120 + 96), t, fs, r=24)
    # topo: Lavadores
    d.rounded_rectangle((PW // 2 - 250, 18, PW // 2 + 250, 78), 30, fill=(0, 0, 0, 170))
    marks = "".join("▮" if i < fila else "▯" for i in range(3))
    d.text((PW // 2, 48), f"LAVADORES  {marks}", font=font(MONO, 30), fill=(225, 225, 225), anchor="mm")
    if extra: extra(d)
    out = ph.convert("RGBA"); out.alpha_composite(ov)
    return out.convert("RGB")


def report_panel(d):
    x0, y0, x1, y1 = 420, 150, PW - 420, PH - 110
    d.rounded_rectangle((x0, y0, x1, y1), 40, fill=(12, 12, 14, 238), outline=(80, 80, 84), width=3)
    d.text(((x0 + x1) / 2, y0 + 56), "O QUE MUDOU?", font=font(SANS, 44), fill=(240, 240, 240), anchor="mm")
    pill(d, ((x0 + x1) / 2 - 190, y0 + 96, (x0 + x1) / 2 + 190, y0 + 156), "CÔMODO: SALA  ▾", font(SANS, 28), r=30)
    tipos = [("↔", "MOVIMENTO"), ("∅", "SUMIÇO"), ("+", "APARIÇÃO"), ("⊓", "ABERTURA"), ("☀", "LUZ"),
             ("☻", "PRESENÇA"), ("▣", "IMAGEM"), ("♪", "SOM"), ("⚠", "INVASOR"), ("≋", "INTERFER.")]
    cw, chh = 270, 190; gx = (x0 + x1) / 2 - cw * 2.5; gy = y0 + 190
    for i, (ic, nm) in enumerate(tipos):
        cx, cy = gx + (i % 5) * cw, gy + (i // 5) * (chh + 16)
        sel = nm == "IMAGEM"
        d.rounded_rectangle((cx + 10, cy, cx + cw - 10, cy + chh), 28,
                            fill=(*RED, 230) if sel else (30, 30, 33, 240), outline=(110, 110, 114), width=2)
        d.text((cx + cw / 2, cy + 74), ic, font=font(SANSR, 70), fill=(240, 240, 240), anchor="mm")
        d.text((cx + cw / 2, cy + 150), nm, font=font(SANS, 24), fill=(235, 235, 235), anchor="mm")
    bx = (x0 + x1) / 2
    d.rounded_rectangle((bx - 360, y1 - 120, bx + 360, y1 - 34), 43, fill=(36, 36, 40, 250), outline=(120, 120, 124), width=3)
    d.rounded_rectangle((bx - 360, y1 - 120, bx - 360 + 430, y1 - 34), 43, fill=(*RED, 255))
    d.text((bx, y1 - 77), "SEGURE PARA ENVIAR OS LAVADORES", font=font(SANS, 28), fill=(255, 255, 255), anchor="mm")


def lavadores_tag(d):
    d.rounded_rectangle((PW // 2 - 330, 96, PW // 2 + 330, 156), 30, fill=(*RED, 230))
    d.text((PW // 2, 126), "LAVADORES NA SALA · 00:08", font=font(MONO, 30), fill=(255, 255, 255), anchor="mm")


def compare(before, after, cut=0.5):
    w, h = before.size; x = int(w * cut)
    out = after.copy(); out.paste(before.crop((0, 0, x, h)), (0, 0))
    d = ImageDraw.Draw(out)
    d.rectangle((x - 3, 0, x + 3, h), fill=(240, 240, 240))
    ky = int(h * 0.82)
    d.ellipse((x - 34, ky - 34, x + 34, ky + 34), fill=(240, 240, 240))
    d.text((x, ky), "⇔", font=font(SANSR, 40), fill=(10, 10, 10), anchor="mm")
    f = font(MONO, 26)
    for (xx, s) in [(x - 20, "00:00 · INÍCIO"), (x + 20, "AGORA · 03:14")]:
        d.rounded_rectangle((xx - 230 if s.startswith("00") else xx, 70, xx if s.startswith("00") else xx + 230, 116), 22, fill=(0, 0, 0))
        d.text((xx - 115 if s.startswith("00") else xx + 115, 93), s, font=f, fill=(235, 235, 235), anchor="mm")
    return out


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    maq = Path(sys.argv[3]) if len(sys.argv) > 3 else src
    cam_dir = out / "cameras"; tel_dir = out / "telas"
    cam_dir.mkdir(parents=True, exist_ok=True); tel_dir.mkdir(parents=True, exist_ok=True)
    CAMS = [  # fonte, rótulo, hora, arquivo de saída, data
        (src / "c1_frente.png", "CAM 1  FRENTE", "00:04:31", "cam1_frente", None),
        (maq / "sala.png", "CAM 2  SALA", "01:47:12", "cam2_sala", None),
        (maq / "cozinha.png", "CAM 3  COZINHA", "02:10:05", "cam3_cozinha", None),
        (maq / "corredor.png", "CAM 4  CORREDOR", "02:31:55", "cam4_corredor", None),
        (maq / "davi.png", "CAM 5  QUARTO DO DAVI", "02:58:40", "cam5_quarto_davi", None),
        (maq / "vo.png", "CAM 6  QUARTO DA VÓ", "00:00:00", "cam6_quarto_vo", None),
        (maq / "vo_ela.png", "CAM 6  QUARTO DA VÓ", "03:33:03", "cam6_quarto_vo_ELA", None),
        (maq / "vo_empe.png", "CAM 6  QUARTO DA VÓ", "04:12:40", "cam6_quarto_vo_em_pe", None),
        (maq / "vo_1979.png", "CAM 6  QUARTO DA VÓ", "03:33:03", "cam6_quarto_vo_1979", "24-12-1979"),
        (src / "c6b_quarto_vo_ela.png", "CAM 6  QUARTO DA VÓ", "03:41:17", "cam6_ela_ia", None),
        (maq / "porao.png", "CAM 7  PORÃO", "05:12:44", "cam7_porao", None),
        (src / "c0_guarita_ext.png", "CAM 0  GUARITA", "03:14:09", "cam0_guarita", None),
        (src / "c8_lavadores.png", "CAM 2  SALA", "02:22:30", "lavadores_sala", None),
        (src / "c10_bandidos.png", "CAM 1  FRENTE", "02:30:16", "bandidos_muro", None),
    ]
    GAIN = {"vo": 1.3, "vo_ela": 1.3, "vo_empe": 1.3, "vo_1979": 1.15, "porao": 1.6, "corredor": 1.25}
    frames = {}
    for i, (p, lab, hora, name, data) in enumerate(CAMS):
        if not p.exists(): continue
        is_maq = p.parent == maq
        fr = feed_od(p, lab, hora, seed=i + 1, k=0.05 if is_maq else 0.1,
                     gain=GAIN.get(p.stem, 1.2) if is_maq else 1.0, data=data or "21-12-1998")
        fr.save(cam_dir / f"{name}.jpg", quality=88); frames[name] = (p, lab, hora, fr)
    # guarita por dentro: cor apagada (a sua realidade; a casa só existe em P&B)
    gi = src / "c11_guarita_int.png"
    if gi.exists():
        g = cover(Image.open(gi).convert("RGB"), FW, FH)
        a = np.asarray(g).astype(np.float32) / 255
        lum = (a @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
        a = (lum + (a - lum) * 0.55) ** 1.15 * np.clip(1 - 0.45 * radial(FH, FW)[..., None] ** 2, 0, 1)
        a += np.random.default_rng(9).normal(0, 0.03, a.shape[:2])[..., None]
        frames["guarita_int"] = (gi, "", "", Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)))
        frames["guarita_int"][3].save(cam_dir / "guarita_dentro.jpg", quality=88)

    def has(*k): return all(x in frames for x in k)
    # 1) jogo normal
    if has("cam2_sala"):
        hud(phone(frames["cam2_sala"][3])).save(tel_dir / "01_jogo.jpg", quality=86)
    # 2) relatório aberto
    if has("cam2_sala"):
        ph = phone(frames["cam2_sala"][3]).filter(ImageFilter.GaussianBlur(3))
        hud(ph, report=False, extra=report_panel).save(tel_dir / "02_reportar.jpg", quality=86)
    # 3) Lavadores trabalhando
    if has("cam2_sala"):
        hud(phone(sinal_perdido("CAM 2  SALA", "03:15:02")), fila=2, extra=lavadores_tag).save(tel_dir / "03_sinal_perdido.jpg", quality=86)
    # 4) fita de comparação: o controle passa por cima dela (início da noite × agora)
    if has("cam6_quarto_vo", "cam6_quarto_vo_ELA"):
        b = feed_od(frames["cam6_quarto_vo"][0], "", "", seed=5, gain=1.3, osd_on=False)
        a = feed_od(frames["cam6_quarto_vo_ELA"][0], "", "", seed=5, gain=1.3, osd_on=False)
        cmp_ = osd(compare(b, a, CUT), "CAM 6 · FITA", "", rec=False)
        hud(phone(cmp_), fita=3).save(tel_dir / "04_fita_comparar.jpg", quality=86)
    # 5) a Mancha: limpo / 50 / 90
    if has("cam2_sala"):
        p = frames["cam2_sala"][0]
        strip = Image.new("RGB", (FW * 3 + 40, FH + 80), (8, 8, 8)); dd = ImageDraw.Draw(strip)
        for j, (lv, nm) in enumerate([(0.0, "LIMPA"), (0.5, "CONTAMINADA (50)"), (0.95, "TRANSBORDANDO (90)")]):
            strip.paste(feed_od(p, "CAM 2  SALA", "03:20:00", seed=7, gain=1.2, rot=lv), (j * (FW + 20), 0))
            dd.text((j * (FW + 20) + FW / 2, FH + 40), nm, font=font(SANS, 34), fill=(220, 220, 220) if lv < 0.9 else RED, anchor="mm")
        strip.save(tel_dir / "05_mancha_estagios.jpg", quality=84)
    # 6) mapa com a Mancha (sobre a planta)
    pl = out / "planta_casa.png"
    if pl.exists() and has("cam2_sala"):
        ph = phone(frames["cam6_quarto_vo"][3] if has("cam6_quarto_vo") else frames["cam2_sala"][3]).filter(ImageFilter.GaussianBlur(4))
        plan = Image.open(pl).convert("RGB")
        plan = cover(plan.crop((60, 160, 1660, 1190)), 1500, 940)
        pa = np.asarray(plan).astype(np.float32)
        # escurece cômodos contaminados (vó, corredor) em vermelho-escuro
        m = np.zeros(pa.shape[:2], np.float32)
        def roomrect(x0, y0, x1, y1, v):
            sx, sy = 1500 / 1600, 940 / 1030
            m[int((y0 - 160) * sy):int((y1 - 160) * sy), int((x0 - 60) * sx):int((x1 - 60) * sx)] = v
        roomrect(920, 720, 1360, 1110, 0.85); roomrect(760, 720, 920, 1110, 0.55); roomrect(360, 470, 860, 720, 0.2)
        pa = pa * (1 - m[..., None] * 0.6) + np.array([90, 8, 12], np.float32) * m[..., None] * 0.6
        plan = Image.fromarray(np.clip(pa, 0, 255).astype(np.uint8))
        ov = Image.new("RGBA", ph.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.rounded_rectangle((400, 96, 1940, 1072), 36, fill=(10, 10, 12, 245), outline=(80, 80, 84), width=3)
        ph = ph.convert("RGBA"); ph.alpha_composite(ov); ph = ph.convert("RGB")
        ph.paste(plan, (420, 114))
        hud(ph, report=False).save(tel_dir / "06_mapa_mancha.jpg", quality=86)
    # 7) a guarita (olhar em volta)
    if "guarita_int" in frames:
        ph = phone(frames["guarita_int"][3], side=0)
        def hot(d):
            for (x, y, t) in [(560, 620, "RÁDIO"), (1170, 460, "MONITOR"), (1700, 640, "TELEFONE"), (330, 300, "QUADRO DE LUZ"),
                              (1980, 300, "INTERFONE"), (1100, 900, "MANUAL")]:
                d.ellipse((x - 16, y - 16, x + 16, y + 16), outline=(240, 240, 240), width=4)
                pill(d, (x + 26, y - 26, x + 26 + 30 + 20 * len(t), y + 26), t, font(SANS, 24), r=26)
            pill(d, (PW // 2 - 260, PH - 110, PW // 2 + 260, PH - 30), "▼  VOLTAR AO MONITOR", font(SANS, 28), r=40)
        o = ph.convert("RGBA"); ov = Image.new("RGBA", ph.size, (0, 0, 0, 0)); hot(ImageDraw.Draw(ov)); o.alpha_composite(ov)
        o.convert("RGB").save(tel_dir / "07_guarita.jpg", quality=86)
    # 8) interfone
    itf = out / "rodada1" / "bruto" / "05_interfone.png"
    if itf.exists():
        im = Image.open(itf).convert("RGB")
        fr = feed(im, "", "", seed=11, k=0.45, osd_on=False)
        sq = osd(cover(fr, 1000, 760), "INTERFONE · PORTÃO", "03:02:40", data="", rec=False, size=28)
        ph = Image.new("RGB", (PW, PH), (8, 8, 9))
        ph.paste(sq, (120, 160))
        d = ImageDraw.Draw(ph)
        d.multiline_text((1240, 180), "\"Boa noite. Sou da Véu.\nO Seu Ademar me mandou.\"", font=font(TYPE, 40), fill=(230, 230, 230), spacing=18)
        for i, t in enumerate(["Quem é você?", "Mostra o crachá.", "O que veio fazer?"]):
            pill(d, (1240, 360 + i * 110, 2200, 450 + i * 110), t, font(SANS, 32), fill=(26, 26, 28), r=45)
        pill(d, (1240, 760, 1700, 880), "ABRIR PORTÃO", font(SANS, 34), fill=(*RED,), stroke=RED, r=60)
        pill(d, (1740, 760, 2200, 880), "NÃO ABRIR", font(SANS, 34), fill=(40, 40, 44), r=60)
        ph.save(tel_dir / "08_interfone.jpg", quality=86)
    # 9) laudo da noite
    lau = Image.new("RGB", (PW, PH), (8, 8, 9)); d = ImageDraw.Draw(lau)
    d.rounded_rectangle((700, 40, 1640, 1040), 22, fill=(236, 230, 216))
    t = font(TYPE, 30); tb = font(TYPEB, 40)
    d.text((1170, 110), "VÉU – SANEAMENTO ESPIRITUAL", font=tb, fill=(20, 18, 16), anchor="mm")
    d.text((1170, 160), "LAUDO DA NOITE 1  ·  O.S. 0413/98  ·  VIGIA 13", font=t, fill=(40, 36, 32), anchor="mm")
    linhas = ["Anomalias reportadas ......... 8 / 9", "Erros ........................ 1",
              "Tempo médio de resposta ...... 41 s", "Pico da Mancha (guarita) ..... 32",
              "Evidências registradas ....... 2 / 4", "", "LAUDO DOS LAVADORES:",
              "02:14 Cozinha: geladeira fechada.", "      Encontrado: dente de leite", "      no congelador.",
              "03:00 Sala: quadro desvirado.", "04:47 Quarto da Vó: nada", "      encontrado. A cadeira estava quente."]
    for i, s in enumerate(linhas):
        d.text((780, 230 + i * 50), s, font=t, fill=(30, 28, 24))
    d.ellipse((1400, 250, 1600, 450), outline=RED, width=8)
    d.text((1500, 350), "B", font=font(TYPEB, 120), fill=RED, anchor="mm")
    d.text((1500, 480), "conceito", font=t, fill=RED, anchor="mm")
    lau.save(tel_dir / "09_laudo.jpg", quality=86)
    # 10) game over
    go = out / "rodada1" / "bruto" / "06_retrato_dona.png"
    if go.exists():
        fr = feed(go, "CAM 0  GUARITA", "04:13:13", seed=13, rot=0.45, k=0.3)
        ph = phone(fr, side=0); d = ImageDraw.Draw(ph)
        d.text((PW // 2, PH - 150), "A MANCHA ENTROU NA GUARITA.", font=font(MONO, 54), fill=(240, 240, 240), anchor="mm")
        ph.save(tel_dir / "10_game_over.jpg", quality=86)
    # 11) menu
    if has("cam0_guarita"):
        ph = phone(frames["cam0_guarita"][3], side=0).filter(ImageFilter.GaussianBlur(1.5))
        ov = Image.new("RGBA", ph.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.rectangle((0, 0, 900, PH), fill=(0, 0, 0, 200))
        d.text((90, 200), "[NOME DO JOGO]", font=font(TYPEB, 76), fill=(240, 240, 240))
        d.text((92, 300), "Quem vigia, é vigiado.", font=font(TYPE, 40), fill=(200, 200, 200))
        for i, t_ in enumerate(["CONTINUAR · NOITE 2", "NOITES", "ARQUIVO DA VÉU", "OPÇÕES"]):
            pill(d, (90, 470 + i * 130, 760, 570 + i * 130), t_, font(SANS, 34),
                 fill=(*RED, 240) if i == 0 else (20, 20, 22, 230), stroke=RED if i == 0 else (90, 90, 92), r=50)
        o = ph.convert("RGBA"); o.alpha_composite(ov); o.convert("RGB").save(tel_dir / "00_menu.jpg", quality=86)
    # 12) prólogo: a foto de 1979 na mesa da guarita, com a fala do Ademar
    hist = out / "historia"
    if (hist / "foto_1979_frente.webp").exists():
        bg = Image.open(hist / "prologo_mesa.jpg").convert("RGB").resize((PW, PH)).filter(ImageFilter.GaussianBlur(6))
        bg = Image.eval(bg, lambda v: int(v * 0.45))
        ph = bg.convert("RGBA")
        fo = Image.open(hist / "foto_1979_frente.webp").convert("RGBA")
        sc = 820 / fo.height; fo = fo.resize((int(fo.width * sc), 820), Image.LANCZOS).rotate(-2, expand=True, resample=Image.BICUBIC)
        ph.alpha_composite(fo, ((PW - fo.width) // 2, 14))
        ov = Image.new("RGBA", ph.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.rounded_rectangle((330, PH - 210, PW - 330, PH - 40), 26, fill=(0, 0, 0, 215))
        d.text((380, PH - 182), "ADEMAR (RÁDIO)", font=font(MONO, 26), fill=(*RED, 255))
        d.text((380, PH - 140), "Grava bem essa foto, Treze. Tudo naquele quarto tem que", font=font(TYPE, 38), fill=(238, 238, 238))
        d.text((380, PH - 92), "continuar como está...  Menos ela, claro.", font=font(TYPE, 38), fill=(238, 238, 238))
        pill(d, (60, PH - 200, 300, PH - 110), "↻ VIRAR", font(SANS, 30), r=45)
        pill(d, (PW - 300, PH - 200, PW - 60, PH - 110), "SEGUIR ▸", font(SANS, 30), fill=(*RED, 240), stroke=RED, r=45)
        pill(d, (60, 40, 300, 120), "+ ZOOM", font(SANS, 28), r=40)
        ph.alpha_composite(ov); ph.convert("RGB").save(tel_dir / "11_prologo_foto.jpg", quality=86)
        # a foto (1979) x a câmera (1998): o mesmo quarto
        if has("cam6_quarto_vo"):
            f2 = Image.open(hist / "foto_1979_frente.webp").convert("RGBA")
            f2 = f2.resize((int(f2.width * 720 / f2.height), 720), Image.LANCZOS)
            sheet = Image.new("RGB", (f2.width + FW + 90, 820), (16, 16, 17)); sheet.paste(f2, (30, 30), f2)
            sheet.paste(frames["cam6_quarto_vo"][3], (f2.width + 60, 30))
            dd = ImageDraw.Draw(sheet)
            dd.text((30 + f2.width / 2, 785), "A FOTO · NATAL DE 1979", font=font(SANS, 30), fill=(225, 220, 210), anchor="mm")
            dd.text((f2.width + 60 + FW / 2, 785), "CAM 6 · 21-12-1998 · O MESMO QUARTO, 19 ANOS DEPOIS", font=font(SANS, 30), fill=(225, 220, 210), anchor="mm")
            sheet.save(hist / "foto_x_camera.jpg", quality=86)
    print("ok:", sorted(p.name for p in tel_dir.iterdir()), sorted(p.name for p in cam_dir.iterdir()))


if __name__ == "__main__":
    main()
