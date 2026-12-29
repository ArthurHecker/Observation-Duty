#!/usr/bin/env python3
"""Onde cada aparição aparece na imagem da câmera, medido na própria arte: é o que o alfinete do jogador precisa tocar (project/scripts/core/mira.gd).
Uma grade de 32 × 18 quadradinhos por imagem e por noite: marcado = ali a imagem mudou a ponto de se notar, com a luz normal ou no infravermelho.
Quem percebe o olhar tem uma segunda grade, a de quando já saiu do lugar e está perto da lente (a mesma conta de project/scripts/view/chega.gd).
    python3 tools/regioes.py [cômodo …]        grava project/data/regioes.json (só os cômodos pedidos mudam)
    python3 tools/regioes.py ver <comodo> <saida.png> [noite=1] [so=id,id]      desenha as grades por cima da câmera, para conferir com o olho"""
import json, math, os, sys
import numpy as np
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(RAIZ, "tools"))
import cruza
from cruza import PL, G
DADOS = os.path.join(RAIZ, "project", "data"); SAI = os.path.join(DADOS, "regioes.json"); COL, LIN, ASP = 32, 18, 0.5625
le = lambda n: json.load(open(os.path.join(DADOS, n + ".json"), encoding="utf-8"))
TUDO = 0.62                                                                              # mudou mais do que isto da imagem: vale a imagem inteira


def celas(d, minimo=5.0, parte=0.18):
    """d = quanto cada ponto mudou (níveis de cinza, 360 × 640) → a grade de quadradinhos."""
    pico = float(np.quantile(d, 0.9985)); q = np.quantile(d.reshape(LIN, d.shape[0] // LIN, COL, d.shape[1] // COL).transpose(0, 2, 1, 3).reshape(LIN, COL, -1), 0.90, axis=2)
    return q > max(minimo, parte * pico)


def limpa(g):
    """Quadradinho solto, longe de tudo, é grão: sai (a não ser que a coisa toda seja pequena assim)."""
    if g.sum() < 4: return g
    v = np.pad(g, 1).astype(int); viz = sum(np.roll(np.roll(v, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1))[1:-1, 1:-1] - g; return g & (viz > 0)


def texto(g): return "".join("%08x" % int("".join("1" if v else "0" for v in l), 2) for l in g)


def centro(d, g):
    """O ponto certo para o alfinete: no meio do que mudou, e em cima de alguma coisa que mudou."""
    p = d * np.kron(g, np.ones((d.shape[0] // LIN, d.shape[1] // COL))) if d is not None else np.kron(g, np.ones((20, 20))).astype(float); p = p ** 2; Y, X = np.mgrid[:p.shape[0], :p.shape[1]]; s = max(p.sum(), 1e-9); x, y = float((p * X).sum() / s / p.shape[1]), float((p * Y).sum() / s / p.shape[0])
    cy, cx = np.where(g)
    if not len(cy): return 0.5, 0.5
    k = int(np.argmin(((cx + 0.5) / COL - x) ** 2 + (((cy + 0.5) / LIN - y) * ASP) ** 2)); u, v = (cx[k] + 0.5) / COL, (cy[k] + 0.5) / LIN
    return (x, y) if abs(u - x) < 0.6 / COL and abs(v - y) < 0.6 / LIN else (float(u), float(v))


# ── a conta de chega.gd, em Python ──
def trancos(x, n): x = min(max(x, 0.0), 1.0) * n; f = x - math.floor(x); return (math.floor(x) + suave(0.60, 1.0, f)) / n


def suave(a, b, x): t = min(max((x - a) / (b - a), 0.0), 1.0); return t * t * (3 - 2 * t)


def na_tela(cam, p):
    d = np.array(p, float) - np.array(cam["pos"]); R = np.array(cam["rot"]); x, y, z = d @ R[:, 0], d @ R[:, 1], -(d @ R[:, 2]); f = cam["lente"] / cam["sensor"]; return np.array([0.5 + f * x / z, 0.5 - f * y / z * 16 / 9]) if z > 0.05 else np.array([-1.0, -1.0])


def longe(cam, p): return -float((np.array(p, float) - np.array(cam["pos"])) @ np.array(cam["rot"])[:, 2])


def lugar(cam, g, vem):
    """Onde a cabeça e os pés estão quando ela já fez "vem" (0 a 1) do caminho: (cabeça antes, agora, pés antes, agora, vezes maior na cabeça, nos pés)."""
    h0, f0, c, C = np.array(g["cab"][:2]), np.array(g["fim"]), np.array(g["c3"], float), np.array(cam["pos"], float); ida = np.array([C[0] - c[0], C[1] - c[1], 0.0]) * g.get("ate", 0.0) * suave(0, 0.78, vem)
    z0, z1 = longe(cam, c), longe(cam, c + ida)
    if z0 / max(z1, 0.05) > 1.30: ida = ida * (z0 - z0 / 1.30) / max(z0 - z1, 0.001); z1 = z0 / 1.30
    anda = suave(0.02, 0.30, float(np.hypot(*ida[:2]))); s = max(z0 / max(z1, 0.05), 1.0); h1 = h0 + na_tela(cam, c + ida) - na_tela(cam, c); f1 = f0
    if anda > 0: a = np.array(g["pe"], float); f1 = f0 + na_tela(cam, a + ida) - na_tela(cam, a)
    k = np.array([1.0, ASP]); d = np.array([0.5, 0.42]) - h1; h1 = h1 + d / max(np.hypot(*d), 1e-6) * float(np.hypot(*((h0 - f0) * k))) * (0.07 + 0.09 * suave(0.2, 0.78, vem) * (1 - anda)) / k
    return h0, h1, f0, f1, s, s


def de_onde(uv, h0, h1, f0, f1, sh, sf):
    k = np.array([1.0, ASP]); q = (uv - h1) * k; e1, e0 = (h1 - f1) * k, (h0 - f0) * k; l1, l0 = max(np.hypot(*e1), 0.002), max(np.hypot(*e0), 0.002); n1, n0 = e1 / l1, e0 / l0; r = -(q @ n1); lado = q @ np.array([-n1[1], n1[0]]); x = np.clip(r / l1, 0, 1); v = 1 - x; m0, m1 = 1 / sh, 1 / sf
    la = l1 * m0 * x * v * v + l0 * x * x * (3 - 2 * x) - l1 * m1 * x * x * v + np.minimum(r, 0) * m0 + np.maximum(r - l1, 0) * m1; sp = m0 + (m1 - m0) * x * x * (3 - 2 * x); p = h0 * k - n0 * la[..., None] + np.array([-n0[1], n0[0]]) * (lado * sp)[..., None]; return p / k


Y4, X4 = np.mgrid[:72, :128]; PONTOS = np.stack([(X4 + 0.5) / 128, (Y4 + 0.5) / 72], -1)


def cobre(i, sil, p=PONTOS):
    """A grade do que a silhueta desta imagem cobre; p = de onde, na silhueta, vem cada ponto da tela."""
    r = np.array(i["r"], float) / np.array([1280, 720, 1280, 720]); k = (p - r[:2]) / np.maximum(r[2:] - r[:2], 1e-6); d = ((k >= 0) & (k < 1)).all(-1); m = np.zeros(d.shape, np.float32)
    m[d] = sil[np.minimum((k[d][:, 1] * sil.shape[0]).astype(int), sil.shape[0] - 1), np.minimum((k[d][:, 0] * sil.shape[1]).astype(int), sil.shape[1] - 1)]; return m.reshape(LIN, 4, COL, 4).mean((1, 3)) > 0.14


def perto(cam, i, sil):
    """A grade de quem já veio: a união de três momentos entre "chegou perto" e "está na lente"."""
    return np.any([cobre(i, sil, de_onde(PONTOS, *lugar(cam, i["g"], vem))) for vem in (0.30, 0.54, 0.78)], 0)


def paira(r, vem):
    v = suave(0, 0.9, vem); s = 1 + 0.20 * v; p = np.array([(r[0] + r[2]) / 2, r[3]]); q = p + np.array([(0.5 - p[0]) * 0.16, 0.03]) * v; return [q[0] + (r[0] - p[0]) * s, q[1] + (r[1] - p[1]) * s, q[0] + (r[2] - p[0]) * s, q[1] + (r[3] - p[1]) * s]


def caixa(r, folga=0.0):
    """A grade de um retângulo (0 a 1)."""
    g = np.zeros((LIN, COL), bool); x0, y0, x1, y1 = r[0] - folga, r[1] - folga, r[2] + folga, r[3] + folga
    g[max(0, int(y0 * LIN + 0.35)):max(0, min(LIN, int(math.ceil(y1 * LIN - 0.35)))), max(0, int(x0 * COL + 0.35)):max(0, min(COL, int(math.ceil(x1 * COL - 0.35))))] = True; return g


def pessoa(cam, x, y, z, alto=1.80, meia=0.27):
    """O retângulo de alguém em pé naquele ponto do chão."""
    a, b = na_tela(cam, [x, y, z]), na_tela(cam, [x, y, z + alto]); w = meia * cam["lente"] / cam["sensor"] / max(longe(cam, [x, y, z + alto * 0.7]), 0.3); return [min(a[0], b[0]) - w, min(a[1], b[1]), max(a[0], b[0]) + w, max(a[1], b[1])]


def silhueta(c, h):
    """As silhuetas guardadas na transparência de cada recorte: {nº da imagem: (a de quem reage, a de todos os que estão na cena), de 0 a 1}."""
    import io, struct
    from PIL import Image
    b = open(os.path.join(PL, c + ".vg"), "rb").read(); d0 = 8 + struct.unpack("<I", b[4:8])[0]; out = {}
    for k, i in enumerate(h["imgs"]):
        if "g" in i: a = np.asarray(Image.open(io.BytesIO(b[d0 + i["o"]:d0 + i["o"] + i["t"]])).convert("RGBA"))[..., 3].astype(np.float32) / 255; l, c2 = a.shape[0] // 2, a.shape[1] // 2; out[k] = (a[:l, :c2], a[:l, c2:] if i["al"] == 2 else a[:l, :c2])
    return out


def mede(c):
    """{imagem: {noite: [x, y, grade, grade de perto?] ou número da noite igual}} de um cômodo."""
    h, I = cruza.abre(c); cam = h["cam"]; V, F = le("visuais"), le("fantasmas"); A = [a for a in le("anomalies") if a["comodo"] in (c, "*")]; P = le("paths"); sil = silhueta(c, h); ig = h.get("iguais", {})
    ps = [np.array([h["pesos"][g] for g in G], np.float32), np.array([0.22, 0, 0, 1.0], np.float32)]; nivel = lambda q, w: np.clip(1 - np.exp(-np.maximum(q * (w * h["expo"])[:, None, None], 0).sum(0)), 0, 1) ** (1 / 2.4) * 235
    F2 = cruza.F; ret = lambda i: tuple(int(v) // F2 for v in i["r"]); base = {1: next(im for i, im in I if i["id"] == "base").copy()}
    for n in (2, 3):
        base[n] = base[n - 1].copy()
        for i, im in I:
            if i["id"] == "estado" and i["noite"] == n: r = ret(i); base[n][:, r[1]:r[1] + im.shape[1], r[0]:r[0] + im.shape[2]] = im
    soma, inteiro, viz, ali = {}, {}, {}, {}
    for k, (i, im) in enumerate(I):
        a, m = i["id"], i.get("noite")
        if im is None or a in ("base", "estado", "ganho", "prof"): continue
        q = (inteiro[i["pai"]] if "pai" in i else base[m]).copy(); r = ret(i); q[:, r[1]:r[1] + im.shape[1], r[0]:r[0] + im.shape[2]] = im
        if any(j.get("pai") == k for j, _ in I[k + 1:]): inteiro[k] = q
        d = np.zeros(q.shape[1:], np.float32)
        for w in ps: d = np.maximum(d, np.abs(cruza.media(nivel(q, w)) - cruza.media(nivel(base[m], w))))
        soma[(a, m)] = np.maximum(soma.get((a, m), 0), d)
        if k in sil: viz[(a, m)] = viz.get((a, m), False) | perto(cam, i, sil[k][0]); ali[(a, m)] = ali.get((a, m), False) | cobre(i, sil[k][1])
    out = {}
    for (a, m), d in soma.items():
        g = limpa(celas(d))
        if g.mean() > TUDO or not g.any(): continue                                      # a luz do cômodo, ou nada que se veja: vale a imagem inteira
        x, y = centro(d, g); g = g | ali.get((a, m), False)                              # de roupa escura num canto escuro, a pessoa quase não muda a imagem, mas na térmica está ali, inteira
        out.setdefault(a, {})[str(m)] = [round(x, 4), round(y, 4), texto(g)] + ([texto(g | viz[(a, m)])] if (a, m) in viz else [])
    for a, q in ig.items():
        for n, m in q.items():
            if a in out and str(m) in out[a]: out[a][str(n)] = int(m)

    def poe(a, n, g, gp=None):
        if g.any(): x, y = centro(None, g); out.setdefault(a, {})[n] = [round(x, 4), round(y, 4), texto(g)] + ([texto(g | gp)] if gp is not None else [])
    for a in A:                                                                          # o que não tem imagem própria: calor, quem já morreu, gente de verdade
        v = V.get(a["id"], {}); img = v.get("imagem", a["id"])
        if img != a["id"] and img in out: out[a["id"]] = out[img]
        if "calor" in v: poe(a["id"], "*", np.any([caixa([x - w, y - al, x + w, y + al]) for x, y, w, al, _ in v["calor"]], 0))
        if a["id"] in h.get("calor", {}): poe(a["id"], "*", np.any([caixa([x - w, y - al, x + w, y + al]) for x, y, w, al, _ in h["calor"][a["id"]]], 0))
        f = v.get("fantasma")
        if f and f["fig"] in F:
            for n, fig in [("*", f["fig"])] + list(f.get("noites", {}).items()):
                qs = F.get(fig, {}).get("q", []); g = np.any([caixa(r) for r in qs], 0) if qs else np.zeros((LIN, COL), bool); gp = np.any([caixa(paira(r, t)) for r in qs for t in (0.30, 0.54, 0.78)], 0) if qs else None
                if v.get("tipo") == "fantasma": poe(a["id"], n, g, gp)
                elif a["id"] in out:                                                     # a cadeira que balança, e quem está nela
                    for m, q in list(out[a["id"]].items()):
                        if isinstance(q, list): gi = np.array([[int(b) for b in format(int(q[2][l * 8:l * 8 + 8], 16), "032b")] for l in range(LIN)], bool); q[2] = texto(gi | g)
        if a["id"] in ("lav_quarto", "cor_frio"):
            p = [0.74, 3.2, 0.0] if a["id"] == "cor_frio" else (P.get(c, {}).get("canto") or [1.0, 1.0]); p = list(p) + [0.0] * (3 - len(p)); C = cam["pos"]; L = math.hypot(C[0] - p[0], C[1] - p[1]); vai = lambda t: (max(0.0, L - 1.15) * suave(0, 0.78, t)) / max(L, 0.01)
            poe(a["id"], "*", caixa(pessoa(cam, *p)), np.any([caixa(pessoa(cam, p[0] + (C[0] - p[0]) * vai(t), p[1] + (C[1] - p[1]) * vai(t), p[2])) for t in (0.30, 0.54, 0.78)], 0))
    return out


ESPELHO = {"corredor": (21, 11, 30, 18), "sotao": (19, 4, 22, 8)}                        # em quadradinhos: o espelho muda com razão, porque mostra quem está na frente dele (o mesmo de tests/regras_test.gd)


def partes(t):
    """Os pedaços separados de uma grade."""
    g = {(x, y) for y in range(LIN) for x in range(COL) if int(t[y * 8:y * 8 + 8], 16) >> (31 - x) & 1}; out = []
    while g:
        f = [g.pop()]; p = set(f)
        while f:
            x, y = f.pop()
            for q in ((x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                if q in g: g.remove(q); p.add(q); f.append(q)
        out.append(p)
    return out


def tira_repetidos(c, out, vezes=8):
    """O mesmo pedacinho solto, longe da aparição, "mudando" em muitas cenas é a compressão da imagem num metal cheio de brilhos (o lampião do sótão), e não mudança: sai de todas."""
    e = ESPELHO.get(c); S = []
    for a, q in out.items():
        for n, v in q.items():
            if not isinstance(v, list): continue
            for p in partes(v[2]):
                if (min(COL - 1, int(v[0] * COL)), min(LIN - 1, int(v[1] * LIN))) in p or (e and all(e[0] <= x < e[2] and e[1] <= y < e[3] for x, y in p)): continue
                S.append((a, n, p))
    fora = [(a, n, p) for a, n, p in S if len({b for b, _, r in S if len(p & r) > 0.5 * len(p | r)}) >= vezes]
    for a, n, p in fora:
        v = out[a][n]; g = np.zeros((LIN, COL), bool)
        for x, y in set().union(*partes(v[2])) - p: g[y, x] = True
        v[2] = texto(g)
    if fora: print(c, "pedaço que se repetia sem motivo, tirado de", len({a for a, _, _ in fora}), "cenas:", sorted({q for _, _, p in fora for q in p})[:12])
    return out


def letras(tudo):
    """A data e a hora escritas na imagem: o mesmo lugar em todas as câmeras (ui/jogo/letreiro.gd); na da frente a hora fica mais para dentro."""
    for c, q in tudo.items():
        dx = 0.075 if c == "frente" else 0.0
        for a, r in (("int_data", [0.04, 0.83, 0.33, 0.96]), ("int_hora", [0.74 - dx, 0.04, 0.96 - dx, 0.20])): g = caixa(r); x, y = centro(None, g); q[a] = {"*": [round(x, 4), round(y, 4), texto(g)]}


def ver(c, sai, noite, so):
    from PIL import Image, ImageDraw
    h, I = cruza.abre(c); b = next(im for i, im in I if i["id"] == "base"); w = np.array([h["pesos"][g] for g in G])[:, None, None] * h["expo"]; e = np.clip(1 - np.exp(-(b * w).sum(0)), 0, 1) ** (1 / 2.4) * 200; D = json.load(open(SAI))[c]; ids = [a for a in sorted(D) if not so or a in so]; F = []
    for a in ids:
        q = D[a].get(str(noite), D[a].get("*")); q = D[a].get(str(q)) if isinstance(q, int) else q
        if not q: continue
        im = np.stack([e] * 3, -1); g = [np.kron(np.array([[int(x) for x in format(int(t[l * 8:l * 8 + 8], 16), "032b")] for l in range(LIN)]), np.ones((20, 20))) for t in q[2:]]; im[..., 0] += 60 * g[0]
        if len(g) > 1: im[..., 2] += 55 * g[1]
        f = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(f); d.ellipse([q[0] * 640 - 51, q[1] * 360 - 51, q[0] * 640 + 51, q[1] * 360 + 51], outline=(120, 255, 120), width=2); d.text((6, 4), a, fill=(255, 255, 120)); F.append(f.resize((400, 225)))
    k = 4; S = Image.new("RGB", (k * 404, -(-len(F) // k) * 229)); [S.paste(f, (i % k * 404, i // k * 229)) for i, f in enumerate(F)]; S.save(sai); print(len(F), "grades em", sai)


if __name__ == "__main__":
    a = sys.argv[1:]; kv = dict(x.split("=", 1) for x in a if "=" in x); a = [x for x in a if "=" not in x]
    if a and a[0] == "ver": ver(a[1], a[2], int(kv.get("noite", 1)), kv.get("so", "").split(",") if "so" in kv else None); sys.exit()
    tudo = json.load(open(SAI)) if os.path.isfile(SAI) else {}
    if a == ["calor"]:                                                                   # só as manchas de calor que estão nos dados: não precisa abrir a arte
        V = json.load(open(os.path.join(os.path.dirname(SAI), "visuais.json"))); D = json.load(open(os.path.join(os.path.dirname(SAI), "anomalies.json"))); D = D if isinstance(D, list) else D["anomalias"]
        for d in D:
            if "calor" in V.get(d["id"], {}): g = np.any([caixa([x - w, y - al, x + w, y + al]) for x, y, w, al, _ in V[d["id"]]["calor"]], 0); x, y = centro(None, g); tudo.setdefault(d["comodo"], {})[d["id"]] = {"*": [round(x, 4), round(y, 4), texto(g)]}
        json.dump(tudo, open(SAI, "w"), separators=(",", ":")); print("calor gravado"); sys.exit()
    for c in [] if a == ["letras"] else a or sorted(json.load(open(os.path.join(PL, "indice.json")))):
        tudo[c] = tira_repetidos(c, mede(c)); print(c, len(tudo[c]), "aparições com lugar certo")
    letras(tudo)
    open(SAI + ".novo", "w", encoding="utf-8").write("{\n" + ",\n".join(' "%s": {\n%s}' % (c, ",\n".join("  %s: %s" % (json.dumps(k), json.dumps(v, separators=(",", ":"))) for k, v in sorted(q.items()))) for c, q in sorted(tudo.items())) + "\n}\n"); os.replace(SAI + ".novo", SAI)
