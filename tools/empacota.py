#!/usr/bin/env python3
"""Junta as placas de um cômodo num arquivo só do jogo: build/placas/<comodo>/*.npz → project/assets/placas/<comodo>.vg

Formato: "VG13", tamanho do cabeçalho (uint32 LE), cabeçalho JSON, blocos. Cada imagem guarda as 4 luzes num ladrilho 2 × 2
(amb | lamp / out | ir) em cinza, raiz quadrada do valor ÷ escala, WebP. A profundidade vai em 8 bits sem perda.
    python3 tools/empacota.py vo sala …            só refaz o que mudou desde a última vez (tudo=1 refaz o arquivo inteiro)"""
import ast, glob, hashlib, io, json, os, struct, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "blender"))
import beira, importlib, tom
from tom import GRUPOS
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PL = os.path.join(RAIZ, "build", "placas"); SAI = os.path.join(RAIZ, "project", "assets", "placas"); os.makedirs(SAI, exist_ok=True)


def breu(v):
    """Onde a luz de fora não chega só sobra ruído, e de dia, com ela multiplicada, ele vira chuvisco: ali a imagem fica lisa."""
    b = tom._caixa(tom._caixa(v.astype(np.float32), 4), 4); w = np.clip((0.0008 - b) / 0.0003, 0, 1); return v + w * (b - v)


def ladrilho(d, q=88, fixa=None, gente=None):
    esc = list(fixa) if fixa else [float(max(np.quantile(d[g], 0.9995), 0.02)) for g in GRUPOS]; t = [np.clip(np.sqrt(np.clip((breu(d[g]) if g == "out" else d[g]) / e, 0, 1)), 0, 1) for g, e in zip(GRUPOS, esc)]
    a = np.concatenate([np.concatenate(t[:2], 1), np.concatenate(t[2:], 1)], 0); b = io.BytesIO(); im = Image.fromarray((a * 255 + 0.5).astype(np.uint8))
    if gente is None: im.convert("RGB").save(b, "WEBP", quality=q, method=5); return esc, b.getvalue()
    m = np.full(a.shape, 255, np.uint8); m[:gente.shape[0], :gente.shape[1]] = (np.clip(gente, 0, 1) * 255 + 0.5).astype(np.uint8); Image.merge("RGBA", (im, im, im, Image.fromarray(m))).save(b, "WEBP", quality=q, method=5, exact=True, alpha_quality=80); return esc, b.getvalue()      # a silhueta de quem está ali vai na transparência do primeiro quarto


def escala(d, b, eb, ex, pesos):
    """Escala de cada luz num recorte. A lâmpada acesa que aparece nele sem ter mudado conta como na placa; senão ela sozinha estoura a escala e o resto perde
    detalhe. Acima de 3 ÷ exposição a câmera já mostra branco: guardar mais do que isso também só tira precisão."""
    out = []
    for g, e in zip(GRUPOS, eb):
        v = np.where(np.abs(d[g] - b[g]) > 0.05 * b[g] + 1e-4, d[g], np.minimum(d[g], e)); teto = max(e, 3.0 / (ex * (pesos[g] or 1.0)))
        out.append(float(np.clip(np.quantile(v, 0.9995), 0.02, teto)))
    return out


_FR = None                                                                                 # frestas da placa aberta: (máscara, placa, placa tapada)


def frestas(b, areas):
    """Vãos por onde o céu aparece onde devia haver chão ou parede: de noite somem, de dia viram riscos brancos. Preenche com a vizinhança."""
    m = np.zeros(b["z"].shape, bool)
    for x0, y0, x1, y1 in areas: m[y0:y1, x0:x1] = (~np.isfinite(b["z"]) | (b["z"] > 200))[y0:y1, x0:x1]
    for _ in range(3): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)                    # a borda do vão já vem misturada com o céu
    t = {k: v.copy() for k, v in b.items() if k != "rect"}; falta = m.copy()
    for _ in range(40):
        if not falta.any(): break
        ok = (~falta).astype(np.float32); viz = lambda a: sum(np.roll(a, s, e) for e in (0, 1) for s in (1, -1)); n = viz(ok); pega = falta & (n > 0)
        for k, v in t.items(): a = np.where(np.isfinite(v), v, 0) * (ok[..., None] if v.ndim == 3 else ok); s = viz(a); v[pega] = (s / np.maximum(n, 1)[..., None] if v.ndim == 3 else s / np.maximum(n, 1))[pega]
        falta &= ~pega
    return m, b, t


def tapa(d):
    x0, y0, x1, y1 = [int(v) for v in d["rect"]]; m, b, t = _FR; k = m[y0:y1, x0:x1] & (np.abs(d["amb"] - b["amb"][y0:y1, x0:x1]) < 0.25 * b["amb"][y0:y1, x0:x1] + 1e-4)      # só onde o vão continua à vista
    for g, v in d.items():
        if g != "rect" and g in t: v[k] = t[g][y0:y1, x0:x1][k]
    return d


def le(p):
    d = {k: v.astype(np.float32) for k, v in np.load(p).items()}
    if "rect" in d:                                                                    # recorte com uma linha ou coluna a menos (arredondamento do Blender): repete a da borda
        r = d["rect"]; h, w = int(r[3] - r[1]), int(r[2] - r[0])
        for k, v in d.items():
            if k != "rect" and v.shape[:2] != (h, w) and h - v.shape[0] in (0, 1) and w - v.shape[1] in (0, 1): d[k] = np.pad(v, ((h - v.shape[0], 0), (0, w - v.shape[1])) + ((0, 0),) * (v.ndim - 2), "edge")
    return tapa(d) if _FR is not None and "rect" in d else d


def lampadas(cena, d):
    """Mede, no chão, quanto cada luz rende: serve para iluminar as figuras em tempo real."""
    P, N = posicoes(cena, d); alb = d["alb"]; ch = (N[..., 2] > 0.95) & (alb > 0.03) & (np.abs(P[..., 2]) < 0.06); out = {}
    for g in ("lamp", "out"):
        E = d[g] / np.maximum(alb, 1e-3); ls = [l for l in cena["luzes"] if l["g"] == g and l["t"] == "POINT" and l["w"] > 0] or [l for l in cena["luzes"] if l["g"] == g and l["t"] == "AREA"][:3]      # sem lâmpada lá fora, vale a claridade da janela
        if ls and ch.sum() > 500:
            f = np.zeros(E.shape, np.float32)
            for l in ls: v = np.array(l["p"], np.float32) - P; r2 = (v ** 2).sum(-1); f += l["w"] * np.clip(v[..., 2] / np.sqrt(r2), 0, 1) / np.maximum(r2, 0.05)
            x, y = f[ch], E[ch]; ok = x > np.quantile(x, 0.4); k = float(np.median(y[ok] / np.maximum(x[ok], 1e-6))) * 0.85; out[g] = {"luz": [[*map(lambda c: round(c, 3), l["p"]), round(l["w"] * k, 4)] for l in ls], "base": round(float(np.quantile(y, 0.15)) * 0.6, 4)}
        else: out[g] = {"luz": [], "base": round(float(np.median(E[ch])) if ch.any() else 0.02, 4)}
    out["amb"] = {"luz": [], "base": round(float(np.median((d["amb"] / np.maximum(alb, 1e-3))[ch])) if ch.any() else 0.05, 4)}; e = d["ir"] / np.maximum(alb, 1e-3); q = (e > 0) & (alb > 0.05)
    out["ir"] = {"luz": [], "base": round(float(np.median(e[q] * np.clip(d["z"][q], 0.3, 30) ** 2)), 4)}; return out


def posicoes(cena, d):
    h, w = d["z"].shape; R = np.array(cena["rot"], np.float32); f = cena["lente"] / cena["sensor"]; xx, yy = np.meshgrid((np.arange(w) + 0.5) / w - 0.5, (0.5 - (np.arange(h) + 0.5) / h) * h / w)
    v = np.stack([xx / f, yy / f, -np.ones_like(xx)], -1) @ R.T; return np.array(cena["pos"], np.float32) + v * np.clip(d["z"], 0, 200)[..., None], d["nrm"]


# o que só a térmica mostra: (ponto no cômodo, meia largura e meia altura em metros, −1 gelado a 1 quente)
CALOR = {"vo": {"vo_calor": [((2.25, 3.72, 1.22), 0.13, 0.16, 1.0), ((2.25, 3.74, 0.86), 0.25, 0.32, 0.95), ((2.25, 3.40, 0.46), 0.20, 0.28, 0.8)]}}


def na_tela(cena, p):
    R = np.array(cena["rot"]); v = (np.array(p) - np.array(cena["pos"])) @ R; f = cena["lente"] / cena["sensor"]; return 0.5 + f * v[0] / -v[2], 0.5 - f * v[1] / -v[2] * 16 / 9, f / -v[2]


def sol(d, pesos_expo, pivo, suave, fora=None):
    """Pesos do "dia": o ambiente sobe um pouco e a luz de fora (a lua) cresce até a câmera ficar clara. Ao ar livre (fora) quem cresce é o céu."""
    if fora:
        a, b = 1.0, 160.0
        for _ in range(14): m = (a * b) ** 0.5; x = tom.mede(tom.filtro(tom.revela(d, dict(amb=m, lamp=0, out=fora["out"], ir=0), pesos_expo), pivo=pivo, suave=suave, grao=0))[0]; a, b = (m, b) if x < fora["media"] else (a, m)
        return [round(m, 2), 0.0, fora["out"], 0.0]
    a, b = 1.0, 60.0; amb = 1.9
    for _ in range(12):
        m = (a * b) ** 0.5; x = tom.mede(tom.filtro(tom.revela(d, dict(amb=amb, lamp=0, out=m, ir=0), pesos_expo), pivo=pivo, suave=suave, grao=0))[0]
        if x < 150: a = m
        else: b = m
    return [round(amb if m < 55 else 3.4, 2), 0.0, round(m, 2), 0.0]


def gente_de(D, a, n, ds):
    """O recorte exato de quem está nesta aparição (tools/blender/recorte.py): {quadro: (silhueta de 0 a 1 no retângulo dela, ficha)}."""
    j = os.path.join(D, f"{a}_n{n}.gente.json")
    if not os.path.isfile(j): return {}
    if os.path.getmtime(j) < max(os.path.getmtime(os.path.join(D, f"{a}_n{n}_{i}.npz")) for i in range(len(ds))): print("  recorte velho, refaça:", a, n); return {}
    out = {}
    for i, f in json.load(open(j)).items():
        m = np.asarray(Image.open(os.path.join(D, f"{a}_n{n}_{i}.gente.png")).convert("L"), np.float32) / 255; h, w = ds[int(i)]["amb"].shape
        if m.shape != (h, w): m = np.pad(m, ((0, max(0, h - m.shape[0])), (0, max(0, w - m.shape[1]))), "edge")[:h, :w]
        out[int(i)] = (m, f)
    return out


def chega(cena, f, m, rc):
    """O que o jogo precisa para fazer esta pessoa entortar o pescoço, se inclinar e vir até a lente (project/scripts/view/chega.gd):
    cabeça [x, y, raio], pescoço, olhos, a cabeça e os pés no cômodo, a outra ponta do corpo na imagem, e até onde ela pode andar (0 a 1 do caminho até a câmera)."""
    ys, xs = np.where(m > 0.5)
    if len(ys) < 40: return None
    X, Y = (xs + rc[0]) / 1280, (ys + rc[1]) / 1280; g = {}
    if "cab" in f: g = {k: f[k] for k in ("cab", "pesc", "c3")}; g["olhos"] = [o[:2] for o in f.get("olhos", []) if o[2] > 0.25]; cx, cy = f["cab"][0], f["cab"][1] * 0.5625
    else: cx, cy = float(X.mean()), float(np.quantile(Y, 0.25)); r = float(np.sqrt(len(ys)) / 1280 / 4); g = dict(cab=[round(cx, 4), round(cy / 0.5625, 4), round(r, 4)], c3=f["meio"], olhos=[])      # não é gente: vem inteira, sem pescoço
    d = np.hypot(X - cx, Y - cy); k = int(d.argmax()); perto = np.hypot(X - X[k], Y - Y[k]) < 0.22 * d.max(); g["fim"] = [round(float(X[perto].mean()), 4), round(float(Y[perto].mean()) / 0.5625, 4)]; g["pe"] = f["pe"]
    c, pe, cam = np.array(g["c3"]), np.array(f["pe"]), np.array(cena["pos"]); g["ate"] = 0.0; k = float(np.clip((f.get("alto", f["livre"]) - 0.72) / 0.24, 0, 1)); g["vem"] = round(0.28 + 0.44 * k * k * (3 - 2 * k), 3)      # com um móvel na frente do peito, só se inclina: esticada, mostraria o buraco que ele deixa
    pes = na_tela(cena, pe); inteira = f["livre"] > 0.72 and "cab" in f and c[2] - pe[2] > 0.85 and np.hypot(*(c - pe)[:2]) < 0.30 and np.hypot(pes[0] - g["fim"][0], (pes[1] - g["fim"][1]) * 0.5625) < 0.06      # em pé, à vista da cabeça aos pés: pode vir andando
    if inteira:
        ida = cam - c; ida[2] = 0; L = float(np.hypot(*ida[:2]))
        for q in np.linspace(0, 0.85, 52):
            v = c + ida * q; x, y = na_tela(cena, v)[:2]
            if L * (1 - q) < 1.05 or y > 0.64 or not 0.14 < x < 0.86: break
            g["ate"] = round(float(q), 3)
    return g


def do_modulo(nome):
    """LOCAL e PIVO do módulo do cômodo, lidos do texto (o módulo só importa dentro do Blender): mudar o tom não pede assar de novo."""
    out = {}
    for no in ast.parse(open(os.path.join(RAIZ, "tools", "blender", f"comodo_{nome}.py"), encoding="utf-8").read()).body:
        if isinstance(no, ast.Assign) and isinstance(no.targets[0], ast.Name) and no.targets[0].id in ("LOCAL", "PIVO", "DIA", "FRESTA"):
            v = no.value; out[no.targets[0].id] = {k.arg: ast.literal_eval(k.value) for k in v.keywords} if isinstance(v, ast.Call) else ast.literal_eval(v)
    return out


def _muda(a, b, tons, ex, lim):
    """Onde a diferença entre duas imagens se vê (em níveis de cinza da câmera), sem contar grão solto."""
    m = np.zeros(a["amb"].shape, bool)

    def nivel(q, p): return np.clip(1 - np.exp(-sum(q[g] * p[g] for g in GRUPOS if p[g]) * ex), 0, 1) ** (1 / 2.4) * 235
    for ps in tons: m |= np.abs(tom._caixa(nivel(a, ps) - nivel(b, ps), 3)) > lim
    return tom._caixa(m.astype(np.float32), 5) > 0.3


def _onde(a, b, tons, ex):
    """Quanto de cada ponto é mudança de verdade (0 a 1, com a beira macia): fora dali o recorte é a própria placa. Sem isto, o grão de uma folhagem ou de uma renda
    contava como mudança e reaparecia pontilhado por cima de outra anomalia (o ramo da porta fechada, no escuro da porta aberta)."""
    m = np.zeros(a["amb"].shape, bool)
    for ps in tons:
        d = _nivel(a, ps, ex) - _nivel(b, ps, ex); m |= np.abs(tom._caixa(d, 4)) > 1.1; m |= np.abs(tom._caixa(d, 1)) > 16      # a segunda conta guarda o que é fino: um fio, uma agulha
    m = tom._caixa(m.astype(np.float32), 9) > 0.004; return np.clip(tom._caixa(m.astype(np.float32), 5), 0, 1)


def _nivel(q, p, ex): return np.clip(1 - np.exp(-sum(q[g] * p[g] for g in GRUPOS if p[g]) * ex), 0, 1) ** (1 / 2.4) * 235


def _caixa_de(m, folga):
    """Retângulo (em múltiplos de 4) em volta do que mudou, ou None."""
    li, co = np.where(m.any(1))[0], np.where(m.any(0))[0]
    if not len(li): return None
    h, w = m.shape; return max(0, co[0] - folga) // 4 * 4, max(0, li[0] - folga) // 4 * 4, min(w, -(-(co[-1] + folga) // 4) * 4), min(h, -(-(li[-1] + folga) // 4) * 4)


# Onde o recorte não entra (em pontos da imagem): a bagunça dos ladrões vem sempre com a porta da frente aberta, e a sobra da compressão do ramo pendurado nela
# aparecia pontilhada no escuro do vão.
LIVRE = {"sala_bandidos": (0, 0, 372, 720)}


def aperta(ds, b, rect, pesos, ex, lim=2.6, folga=20, pena=16, livre=None):
    """Os quadros de uma anomalia, cortados onde ninguém vê mudança e emendados aos poucos com a placa da noite.
    Devolve o retângulo comum e, por quadro, (imagem, retângulo, quadro de onde partir ou None): o que se repete não é guardado de novo."""
    x0, y0, x1, y1 = [int(v) for v in rect]; B = {g: b[g][y0:y1, x0:x1] for g in GRUPOS}; tons = (pesos, dict(amb=0.35, lamp=0.0, out=0.35, ir=1.0), dict(amb=pesos["amb"], lamp=0.0, out=pesos["out"], ir=0.0))
    m = np.zeros(B["amb"].shape, bool)
    for d in ds: m |= _muda(d, B, tons, ex, lim)
    if livre: m[max(0, livre[1] - y0):max(0, livre[3] - y0), max(0, livre[0] - x0):max(0, livre[2] - x0)] = False
    c = _caixa_de(m, folga) or (0, 0, x1 - x0, y1 - y0); c0, a0, c1, a1 = c; yy, xx = np.arange(a1 - a0), np.arange(c1 - c0); r = lambda t: np.clip(t / pena, 0, 1)
    fy = np.minimum(r(yy) if y0 + a0 > 0 else 1.0, r((a1 - a0 - 1) - yy) if y0 + a1 < 720 else 1.0); fx = np.minimum(r(xx) if x0 + c0 > 0 else 1.0, r((c1 - c0 - 1) - xx) if x0 + c1 < 1280 else 1.0)
    f = (np.broadcast_to(fy, yy.shape)[:, None] * np.broadcast_to(fx, xx.shape)[None]).astype(np.float32); f = f * f * (3 - 2 * f); R = (x0 + c0, y0 + a0, x0 + c1, y0 + a1)
    fs = [f * _onde({g: d[g][a0:a1, c0:c1] for g in GRUPOS}, {g: B[g][a0:a1, c0:c1] for g in GRUPOS}, tons, ex) for d in ds]
    F = [{g: B[g][a0:a1, c0:c1] + f_ * (d[g][a0:a1, c0:c1] - B[g][a0:a1, c0:c1]) for g in GRUPOS} for f_, d in zip(fs, ds)]; out = []; cheios = []
    for k, q in enumerate(F):
        melhor = None
        for j in cheios:
            t = _caixa_de(_muda(q, F[j], tons, ex, lim * 0.7), 10)
            if t is None: t = (0, 0, 16, 16)
            ar = (t[2] - t[0]) * (t[3] - t[1])
            if melhor is None or ar < melhor[0]: melhor = (ar, j, t)
        if melhor and melhor[0] < 0.7 * f.size: _, j, t = melhor; out.append(({g: q[g][t[1]:t[3], t[0]:t[2]] for g in GRUPOS}, (R[0] + t[0], R[1] + t[1], R[0] + t[2], R[1] + t[3]), j))
        else: out.append((q, R, None)); cheios.append(k)
    return R, out


def completa(ds):
    """Quadros assados só no pedaço que muda: cola cada um sobre o primeiro, com a borda macia."""
    r0 = [int(v) for v in ds[0]["rect"]]; out = [ds[0]]
    for d in ds[1:]:
        r = [int(v) for v in d["rect"]]
        if r == r0: out.append(d); continue
        q = {g: ds[0][g].copy() for g in GRUPOS}; y0, y1, x0, x1 = r[1] - r0[1], r[3] - r0[1], r[0] - r0[0], r[2] - r0[0]; yy, xx = np.arange(y1 - y0), np.arange(x1 - x0); t = lambda v: np.clip((v + 1) / 9, 0, 1)
        fy = np.minimum(t(yy) if y0 > 0 else 1.0, t(yy[::-1]) if y1 < r0[3] - r0[1] else 1.0); fx = np.minimum(t(xx) if x0 > 0 else 1.0, t(xx[::-1]) if x1 < r0[2] - r0[0] else 1.0); f = (np.broadcast_to(fy, yy.shape)[:, None] * np.broadcast_to(fx, xx.shape)[None]).astype(np.float32)
        for g in GRUPOS: v = q[g][y0:y1, x0:x1]; q[g][y0:y1, x0:x1] = v + f * (d[g] - v)
        q["rect"] = ds[0]["rect"]; out.append(q)
    return out


# mudanças certas mas discretas demais na medição de visibilidade: a diferença para a placa cresce este tanto (sem assar de novo)
REFORCO = {"por_olhos_potes": 2.4, "vo_alcapao_aberto": 1.55, "frente_pegadas": 1.7, "frente_banco_alguem": 1.2, "por_pegadas": 1.45}


def reforca(d, b, rect, k):
    x0, y0, x1, y1 = [int(v) for v in rect]
    for g in GRUPOS: q = b[g][y0:y1, x0:x1]; d[g] = np.maximum(q + k * (d[g] - q), 0)
    return d


# lâmpada que balança: o bulbo sai dos quadros e o jogo o desenha no ponto exato. Misturar dois quadros vizinhos mostraria dois bulbos
BULBO = {"cor_lampada": "lamp", "vo_lampada": "out"}                                       # em que luz o bulbo está


def sem_bulbo(d, x0=0, y0=0, luz="lamp", antes=None):
    """Apaga o bulbo aceso (de longe o ponto mais claro) e devolve onde ele estava: centro e raios, de 0 a 1 na tela inteira.
    antes = a mesma luz na placa: onde há outra lâmpada acesa na parede, o bulbo é o que clareou, e não o mais claro."""
    t = d[luz] if antes is None else np.clip(d[luz] - antes, 0, None); y, x = np.unravel_index(int(t.argmax()), t.shape); Y, X = np.ogrid[:t.shape[0], :t.shape[1]]; m = (t > 0.25 * t.max()) & (np.hypot(X - x, Y - y) < 28); y, x = np.where(m); onde = [(x0 + x.mean() + 0.5) / 1280, (y0 + y.mean() + 0.5) / 720, (np.ptp(x) + 1) / 2560, (np.ptp(y) + 1) / 1440]
    for _ in range(5): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    viz = lambda a: sum(np.roll(a, s, e) for e in (0, 1) for s in (1, -1))
    while m.any():
        ok = (~m).astype(np.float32); n = viz(ok); pega = m & (n > 0)
        for g in GRUPOS: d[g][pega] = (viz(d[g] * ok) / np.maximum(n, 1))[pega]
        m &= ~pega
    return [round(float(v), 5) for v in onde]


HALO = {"cor_vulto": 0.22}                                                             # quem chega perto da câmera pede um halo menor: com o normal, os olhos viravam faróis


def halo(d, lim=0.35, k=1.5):
    """Olho que reflete o infravermelho: um halo em volta do ponto, como em câmera noturna de verdade."""
    p = np.clip(d["ir"] - lim, 0, 1.0)
    if p.max() <= 0: return d
    f = p
    for _ in range(3): f = tom._caixa(f, 1)
    g = p
    for _ in range(3): g = tom._caixa(g, 4)
    d["ir"] = d["ir"] + k * f + k * g; return d


def encolhe(d, s):
    """Menos pontos por recorte: só onde são muitos quadros grandes (o jogo mostra a câmera em 1280 × 720, a placa inteira)."""
    if s == 1: return d
    h, w = d["amb"].shape; return {g: np.maximum(np.asarray(Image.fromarray(d[g].astype(np.float32)).resize((round(w * s), round(h * s)), Image.BOX if s == 0.5 else Image.BICUBIC)), 0) for g in GRUPOS}


def estados(D, n):
    """Os pedaços que mudam da noite n − 1 para a n. A lista manda: na pasta pode haver sobra de uma placa anterior."""
    j = os.path.join(D, f"n{n}.json"); return [os.path.join(D, f"n{n}_{i}.npz") for i in range(len(json.load(open(j))))] if os.path.isfile(j) else []


def selo(*arqs): return hashlib.sha1("|".join("%s %d %d" % (os.path.basename(a), os.path.getmtime(a), os.path.getsize(a)) for a in sorted(arqs) if os.path.isfile(a)).encode()).hexdigest()[:16]


def pacote_antigo(nome, cod):
    """O arquivo da última vez, se a placa e o código são os mesmos: {"id_n2": [selo, [(ficha da imagem, bytes)…], bulbo]}."""
    j, v = os.path.join(RAIZ, "build", "pacotes", nome + ".json"), os.path.join(SAI, nome + ".vg")
    if not (os.path.isfile(j) and os.path.isfile(v)): return {}
    q = json.load(open(j))
    if q["cod"] != cod or q["vg"] != selo(v): return {}
    b = open(v, "rb").read(); n = struct.unpack("<I", b[4:8])[0]; h = json.loads(b[8:8 + n]); d0 = 8 + n; out = {k: [s, [], q["bulbos"].get(k)] for k, s in q["selos"].items()}
    for i, m in enumerate(h["imgs"]):
        k = "%s_n%s" % (m["id"], m.get("noite", 0))
        if k in out: out[k][1].append((i, m, b[d0 + m["o"]:d0 + m["o"] + m["t"]]))
    return out


def junta(nome, tudo=False):
    D = os.path.join(PL, nome); cena = json.load(open(os.path.join(D, "cena.json"))); arqs = sorted(glob.glob(os.path.join(D, "n[123].npz"))); blocos, imgs = [], []

    def poe(tag, esc, dados, rect, **k): imgs.append(dict(id=tag, r=[int(v) for v in rect], e=[round(e, 5) for e in esc], o=sum(map(len, blocos)), t=len(dados), **k)); blocos.append(dados)
    global _FR
    _FR = None; b = le(arqs[0]); base_n = int(os.path.basename(arqs[0])[1]); mo = do_modulo(nome)
    if "FRESTA" in mo: _FR = frestas(b, mo["FRESTA"]); b = dict(_FR[2], rect=b["rect"]); print(nome, "frestas tapadas:", int(_FR[0].sum()), "pontos")
    dob = beira.dobra(b["z"], b["nrm"]); crua = {g: b[g] for g in GRUPOS}; b = beira.alisa(b, dob); CR = {base_n: crua}
    for n in range(base_n + 1, 4):                                                     # a placa de cada noite como saiu do render, para saber onde um recorte muda alguma coisa
        CR[n] = {g: CR[n - 1][g].copy() for g in GRUPOS}
        for d_ in map(le, estados(D, n)):
            x0, y0, x1, y1 = [int(v) for v in d_["rect"]]
            for g in GRUPOS: CR[n][g][y0:y1, x0:x1] = d_[g]

    def lisa(d, n):
        x0, y0, x1, y1 = [int(v) for v in d["rect"]]; k = lambda q: sum(np.sqrt(np.maximum(q[g], 0)) for g in GRUPOS); v = {g: CR[n][g][y0:y1, x0:x1] for g in GRUPOS}; return beira.alisa(d, dob[y0:y1, x0:x1], tom._caixa(np.abs(k(d) - k(v)), 2) > 0.03)
    cfg = mo.get("LOCAL"); cena["pivo"] = mo.get("PIVO", cena["pivo"]); mapa = tom.mapa_ganho(b, cfg=cfg); luz = lampadas(cena, b); luz["amb"]["base"] = round(luz["amb"]["base"] * mapa[2]["amb"], 4); g2 = lambda d, r=None: tom.aplica_ganho(d, mapa, r); bg = g2(b); ex = tom.calibra(bg, nome, cena["pesos"], cena["pivo"], mapa[2]["suave"]); print(nome, "tom: expo %.2f" % ex, "média %.0f p5 %.0f p95 %.0f" % tom.mede(tom.filtro(tom.revela(bg, cena["pesos"], ex), pivo=cena["pivo"], suave=mapa[2]["suave"], grao=0)), "alvo", tom.ALVO[nome]); esc, dd = ladrilho(bg, 90); poe("base", esc, dd, (0, 0, 1280, 720), noite=base_n)
    q = io.BytesIO(); Image.fromarray((np.clip(np.concatenate(mapa[:2], 1) / 3.2, 0, 1) * 255 + 0.5).astype(np.uint8)).convert("RGB").save(q, "WEBP", quality=90, method=6); poe("ganho", [3.2], q.getvalue(), (0, 0, 1280, 720))
    zmax = float(min(60.0, np.quantile(b["z"][b["z"] < 1000], 0.999) * 1.05)); z = Image.fromarray((np.clip(b["z"], 0, zmax) / zmax * 255 + 0.5).astype(np.uint8)).resize((640, 360), Image.NEAREST); q = io.BytesIO(); z.convert("RGB").save(q, "WEBP", lossless=True, method=6); poe("prof", [zmax], q.getvalue(), (0, 0, 1280, 720))
    B = {base_n: {g: bg[g] for g in GRUPOS}}
    for n in range(base_n + 1, 4): B[n] = {g: B[n - 1][g].copy() for g in GRUPOS}; [B[n][g].__setitem__((slice(int(q["rect"][1]), int(q["rect"][3])), slice(int(q["rect"][0]), int(q["rect"][2]))), q[g]) for q in [g2(d_, d_["rect"]) for d_ in [lisa(q_, n - 1) for q_ in map(le, estados(D, n))]] for g in GRUPOS]
    for n, p in [(n, p) for n in range(base_n + 1, 4) for p in estados(D, n)]:
        d = lisa(le(p), n - 1); _, dd = ladrilho(g2(d, d["rect"]), fixa=imgs[0]["e"]); poe("estado", imgs[0]["e"], dd, d["rect"], noite=int(n))
    iguais = {}; bulbos = {}; velho = os.path.getmtime(arqs[0]) - 5; aqui = os.path.dirname(os.path.abspath(__file__)); selos = {}; reuso = 0
    cod = hashlib.sha1((selo(*arqs, *[e for n in (1, 2, 3) for e in estados(D, n)], os.path.join(D, "cena.json")) + repr(sorted(mo.items())) + "".join(open(os.path.join(aqui, f), encoding="utf-8").read() for f in ("empacota.py", "blender/beira.py", "blender/tom.py"))).encode()).hexdigest()[:16]; antes = {} if tudo else pacote_antigo(nome, cod)
    for p in sorted(glob.glob(os.path.join(D, "*_n[123].json"))):
        a, n = os.path.basename(p)[:-5].rsplit("_n", 1); j = json.load(open(p))
        if os.path.getmtime(p) < velho: print("  de fora, mais velho que a placa:", a, n); continue
        if "igual" in j: iguais.setdefault(a, {})[n] = j["igual"]; continue
        ch = f"{a}_n{n}"; selos[ch] = selo(p, *glob.glob(os.path.join(D, ch + "_*.npz")), *glob.glob(os.path.join(D, ch + "*.gente.*")))
        if ch in antes and antes[ch][0] == selos[ch] and antes[ch][1]:                 # nada mudou nela: vão os mesmos bytes
            de = {i: len(imgs) + k for k, (i, _, _) in enumerate(antes[ch][1])}; reuso += 1
            for _, m, by in antes[ch][1]: m = dict(m, o=sum(map(len, blocos)), **({"pai": de[m["pai"]]} if "pai" in m else {})); imgs.append(m); blocos.append(by)
            if antes[ch][2]: bulbos[a] = antes[ch][2]
            continue
        ds = [le(os.path.join(D, f"{a}_n{n}_{i}.npz")) for i in range(len(j["quadros"]))]; ds = [halo(d, k=HALO.get(a, 1.5)) for d in [lisa(d, int(n)) for d in completa(ds)]]; rc = ds[0]["rect"]; ds = [g2(d, rc) for d in ds]; ds = [reforca(d, B[int(n)], rc, REFORCO[a]) for d in ds] if a in REFORCO else ds
        if a in BULBO: bulbos[a] = [[v, *sem_bulbo(d, int(rc[0]), int(rc[1]), BULBO[a], B[int(n)]["out"][int(rc[1]):int(rc[3]), int(rc[0]):int(rc[2])] if a == "vo_lampada" else None)] for v, d in zip(j["quadros"], ds)]
        G = gente_de(D, a, n, ds)
        R, fs = aperta(ds, B[int(n)], rc, cena["pesos"], ex, livre=LIVRE.get(a)) if a != "vo_1979" else (rc, [(d, rc, None) for d in ds]); ar = (R[2] - R[0]) * (R[3] - R[1]) / 921600; s = 1 if len(ds) * ar < 0.9 or len(ds) < 3 else 0.75; pos = {}
        for i, ((q_, r_, pai), qv) in enumerate(zip(fs, j["quadros"])):
            x0, y0, x1, y1 = [int(v) for v in r_]; qs = encolhe(q_, s); bs = encolhe({g: B[int(n)][g][y0:y1, x0:x1] for g in GRUPOS}, s)
            sil, g = None, {}
            if G:                                                                      # um quadro com silhueta pede todos no mesmo formato
                m, f = G.get(i, (np.zeros(ds[i]["amb"].shape, np.float32), None)); v = chega(cena, f, m, rc) if f else None; g = dict(al=1, **({"g": v} if v else {})); sil = m[y0 - int(rc[1]):y1 - int(rc[1]), x0 - int(rc[0]):x1 - int(rc[0])]
                if s != 1: sil = np.asarray(Image.fromarray(sil).resize(qs["amb"].shape[::-1], Image.BOX))
            esc, dd = ladrilho(qs, 86 if s < 1 else 84, fixa=imgs[pos[pai]]["e"] if pai is not None else escala(qs, bs, imgs[0]["e"], ex, cena["pesos"]), gente=sil); pos[i] = len(imgs); poe(a, esc, dd, r_, noite=int(n), q=i, v=qv, **({"pai": pos[pai]} if pai is not None else {}), **g)
        if a in BULBO and 0 not in j["quadros"]:                                       # o quadro do meio é a própria placa, sem o bulbo dela
            t = B[int(n)]["lamp"]; y, x = np.unravel_index(int(t.argmax()), t.shape); x0, y0 = max(0, int(x) - 30), max(0, int(y) - 32); q0 = {g: B[int(n)][g][y0:y0 + 64, x0:x0 + 60].copy() for g in GRUPOS}
            bulbos[a] = sorted(bulbos[a] + [[0.0, *sem_bulbo(q0, x0, y0)]]); esc, dd = ladrilho(q0, 90, fixa=imgs[0]["e"]); poe(a, esc, dd, (x0, y0, x0 + 60, y0 + 64), noite=int(n), q=len(ds), v=0.0)
    cab = dict(comodo=nome, cam=dict(pos=cena["pos"], rot=cena["rot"], lente=cena["lente"], sensor=cena["sensor"]), luz=luz, sol=sol(bg, ex, cena["pivo"], mapa[2]["suave"], mo.get("DIA")), calor={k: [[round(c, 4) for c in (lambda u, v, e: (u, v, w * e, h * e * 16 / 9, g))(*na_tela(cena, p))] for p, w, h, g in l] for k, l in CALOR.get(nome, {}).items()}, suave=mapa[2]["suave"], expo=ex, pivo=cena["pivo"], pesos=cena["pesos"], fora="DIA" in mo, bulbo=bulbos, iguais=iguais, imgs=imgs); j = json.dumps(cab, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()
    arq = os.path.join(SAI, nome + ".vg")
    with open(arq, "wb") as f: f.write(b"VG13" + struct.pack("<I", len(j)) + j); [f.write(x) for x in blocos]
    j = os.path.join(RAIZ, "build", "pacotes", nome + ".json"); os.makedirs(os.path.dirname(j), exist_ok=True); json.dump(dict(cod=cod, vg=selo(arq), selos=selos, bulbos={k: bulbos[k.rsplit("_n", 1)[0]] for k in selos if k.rsplit("_n", 1)[0] in bulbos}), open(j, "w"))
    r = os.path.join(SAI, "indice.json"); ind = json.load(open(r)) if os.path.isfile(r) else {}; ind[nome] = sorted({i["id"] for i in imgs} - {"base", "prof", "ganho", "estado"}); json.dump(ind, open(r, "w"), indent=0, sort_keys=True)
    print(nome, "%.2f MB" % (os.path.getsize(arq) / 1e6), len(imgs), "imagens", "(%d cenas aproveitadas)" % reuso, {k: v["base"] for k, v in cab["luz"].items()})


if __name__ == "__main__":
    for n in [a for a in sys.argv[1:] if "=" not in a] or sorted(os.listdir(PL)):
        if glob.glob(os.path.join(PL, n, "n[123].npz")): junta(n, "tudo=1" in sys.argv)
