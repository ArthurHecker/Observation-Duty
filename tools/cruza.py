#!/usr/bin/env python3
"""Pares de acontecimentos que não podem estar no mesmo cômodo ao mesmo tempo, medidos na própria arte.
Onde dois mexem no mesmo ponto da imagem, o jogo mostra a mudança mais forte (gente vale 3 vezes coisa): é a conta de project/shaders/placa.gdshaderinc, refeita aqui.
Dois acontecimentos não cabem juntos quando um deles some atrás do outro, ou quando a região em comum vira um remendo dos dois.
    python3 tools/cruza.py [cômodo …]        mostra os pares
    python3 tools/cruza.py grava [soma] [cômodo …]   (soma: guarda também os pares da medida anterior)  também grava em tools/dados/cruza.json (gera_dados.py dá um lugar em comum a cada par)"""
import io, json, os, struct, sys
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PL = os.path.join(R, "project", "assets", "placas"); SAI = os.path.join(R, "tools", "dados", "cruza.json"); G = ("amb", "lamp", "out", "ir"); F = 2
LIMIAR = 14.0                                                                          # nível (0–255) que o olho nota
SOME, REMENDO, SUJO = 0.34, 150, 110                                                    # parte de um que some; pontos (em 640 × 360) disputados pelos dois; pontos que não são nem um nem outro
GENTE = ("presenca", "fantasma", "invasor", "corpo")
VIVOS = ("frente_bandidos", "sala_bandidos", "sala_ladrao_tv", "coz_ladrao", "cor_ladrao", "vo_ladrao")      # o ladrão anda (Ladroes): não está mais na imagem


def abre(c, F=F):
    """Placas e recortes do cômodo, em luz linear e na metade do tamanho."""
    b = open(os.path.join(PL, c + ".vg"), "rb").read(); n = struct.unpack("<I", b[4:8])[0]; h = json.loads(b[8:8 + n]); d0 = 8 + n; out = []
    for i in h["imgs"]:
        if i["id"] in ("prof", "ganho"): out.append((i, None)); continue
        a = np.asarray(Image.open(io.BytesIO(b[d0 + i["o"]:d0 + i["o"] + i["t"]])).convert("L"), np.float32) / 255; hh, ww = a.shape[0] // 2, a.shape[1] // 2; x0, y0, x1, y1 = (int(v) // F for v in i["r"]); w, z = max(1, x1 - x0), max(1, y1 - y0)
        out.append((i, np.stack([np.asarray(Image.fromarray(p ** 2 * e).resize((w, z), Image.BOX)) for p, e in zip((a[:hh, :ww], a[:hh, ww:], a[hh:, :ww], a[hh:, ww:]), i["e"])])))
    return h, out


def media(a):
    p = np.pad(a, 1, mode="edge"); return sum(p[1 + j:p.shape[0] - 1 + j, 1 + i:p.shape[1] - 1 + i] for j in (-1, 0, 1) for i in (-1, 0, 1)) / 9


def pares(c, limiar=LIMIAR, F=4):
    h, I = abre(c, F); area = (2.0 / F) ** 2; A = json.load(open(os.path.join(R, "project", "data", "anomalies.json"), encoding="utf-8")); A = {a["id"]: a for a in A}
    for d in list(A.values()):                                                          # a mesma porta, vista da câmera do outro lado: a imagem dela também disputa lugar
        for _c, lug, img in d.get("viz", []):
            v = A.setdefault(img, {"id": img, "tipo": "abertura", "noites": [], "lugar": lug, "porta": True})
            if v.get("porta") is True: v["noites"] = sorted(set(v["noites"]) | set(d["noites"]))
    w = np.array([h["pesos"][g] for g in G], np.float32)[:, None, None] * h["expo"]; nivel = lambda q: np.clip(1 - np.exp(-np.maximum(q * w, 0).sum(0)), 0, 1) ** (1 / 2.4) * 235
    ret = lambda i: tuple(int(v) // F for v in i["r"]); cola = lambda b, i, im: (lambda o, r: (o.__setitem__((slice(None), slice(r[1], r[1] + im.shape[1]), slice(r[0], r[0] + im.shape[2])), im), o)[1])(b.copy(), ret(i))
    base = {1: next(im for i, im in I if i["id"] == "base")}
    for n in (2, 3):
        base[n] = base[n - 1]
        for i, im in I:
            if i["id"] == "estado" and i["noite"] == n: base[n] = cola(base[n], i, im)
    lum = {n: nivel(base[n]) for n in base}; ig = h.get("iguais", {}); achei = {}
    grosso = lambda m: np.add.reduceat(np.add.reduceat(m.astype(np.int32), np.arange(0, m.shape[0], 8), 0), np.arange(0, m.shape[1], 8), 1) > 0      # em que quadradinhos (8 × 8) alguma coisa muda
    for n in (1, 2, 3):
        b, D, todo = base[n], {}, {}
        for k, (i, im) in enumerate(I):
            a = i["id"]
            if im is None or a in ("base", "estado"): continue
            m = i.get("noite")
            if m != n and ig.get(a, {}).get(str(n)) != m: continue                      # a imagem de outra noite serve a esta
            if a in A and n not in A[a]["noites"]: continue
            if a not in A and not a.startswith("ela_"): continue
            if "pai" in i: q = cola(todo[i["pai"]], i, im) if i["pai"] in todo else cola(base[m], i, im)
            else: q = cola(base[m], i, im)
            todo[k] = q; d = q - base[m]; mu = np.abs(nivel(b + d) - lum[n]); t = mu > 5; ys, xs = np.where(t)
            if len(ys): r = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1); D.setdefault(a, []).append((r, d[:, r[1]:r[3], r[0]:r[2]].copy(), int((mu > limiar).sum()), grosso(t)))
        for a, L in D.items():                                                          # de quem se mexe bastam três quadros: o primeiro, o último e o que mais muda
            if len(L) > 3: D[a] = [L[0], max(L[1:-1], key=lambda x: x[2]), L[-1]]
        ids = sorted(D); pw = np.array([h["pesos"][g] for g in G], np.float32)[:, None, None] + 0.1; pr = {i: 3.0 if (A[i]["tipo"] if i in A else "presenca") in GENTE else 1.0 for i in ids}; sob = lambda x: (lambda k: k * k * (3 - 2 * k))(np.clip((x - 0.10) / 0.30, 0, 1))

        def forca(d, z, i): k = (np.abs(d) * pw).sum(0); return (np.minimum(k * pr[i] * 256.0 * max(h["expo"], 1.0), 4000.0) * (0.15 + 0.85 * sob(k / ((z * pw).sum(0) + 0.01)))).astype(np.float64) ** 8
        for x in range(len(ids)):
            for y in range(x + 1, len(ids)):
                p, q = ids[x], ids[y]
                if p.startswith("ela_") and q.startswith("ela_") or any(s in A and str(A[s]["lugar"][0]).startswith("tudo") for s in (p, q)) or junto(A, p, q): continue      # quem já divide um lugar nunca sai junto
                for rp, dp, mp, cp in D[p]:
                    for rq, dq, mq, cq in D[q]:
                        if not (cp & cq).any(): continue
                        r = (max(rp[0], rq[0]), max(rp[1], rq[1]), min(rp[2], rq[2]), min(rp[3], rq[3]))
                        if r[2] - r[0] < 2 or r[3] - r[1] < 2: continue
                        z = b[:, r[1]:r[3], r[0]:r[2]]; u = dp[:, r[1] - rp[1]:r[3] - rp[1], r[0] - rp[0]:r[2] - rp[0]]; v = dq[:, r[1] - rq[1]:r[3] - rq[1], r[0] - rq[0]:r[2] - rq[0]]
                        fu, fv = forca(u, z, p), forca(v, z, q); s = nivel(z + (u * fu + v * fv) / np.maximum(fu + fv, 1e-12)); l0, lu, lv = lum[n][r[1]:r[3], r[0]:r[2]], nivel(z + u), nivel(z + v)
                        mu, mv = media(np.abs(lu - l0)) > limiar, media(np.abs(lv - l0)) > limiar; eu, ev = media(np.abs(s - lu)) > limiar, media(np.abs(s - lv)) > limiar; di = media(np.abs(lu - lv)) > limiar
                        som = max((mu & eu).sum() / max(60 * area, mp), (mv & ev).sum() / max(60 * area, mq)); o = mu & mv & di; ga = int((o & (fu > fv)).sum() / area); gb = int(o.sum() / area) - ga; sujo = int((eu & ev).sum() / area)
                        nota = max(som / SOME, min(ga, gb) / REMENDO, sujo / SUJO)
                        if nota > (1 if F == 2 else 0.9) and nota > achei.get((p, q), (0, 0))[1]: achei[(p, q)] = (n, nota, "some %.0f%% remendo %d sujo %d" % (som * 100, min(ga, gb), sujo))
    return achei, A


def junto(A, p, q): return p in A and q in A and bool(set(x for x in A[p]["lugar"] if not x.startswith("#")) & set(x for x in A[q]["lugar"] if not x.startswith("#")))


if __name__ == "__main__":
    a = sys.argv[1:]; grava, soma = "grava" in a, "soma" in a; cs = [x for x in a if x not in ("grava", "soma")] or sorted(json.load(open(os.path.join(PL, "indice.json"))))
    tudo = json.load(open(SAI, encoding="utf-8")) if os.path.isfile(SAI) else {}
    for c in cs:
        P, A = pares(c); novos = {k: v for k, v in P.items() if not junto(A, *k)}; antes = {tuple(x) for x in tudo.get(c, [])} if soma else set(); tudo[c] = sorted([p, q] for p, q in set(P) | {k for k in antes if (k[1], k[0]) not in P and not any(x in VIVOS for x in k)})
        print(f"{c}: {len(P)} pares se misturam; {len(novos)} ainda podiam sair juntos")
        if not grava:
            for (p, q), (n, ar, f) in sorted(novos.items(), key=lambda t: -t[1][1]): print(f"  N{n} {p} × {q}: {ar:.1f}  {f}")
    if grava: open(SAI + ".novo", "w", encoding="utf-8").write("{\n" + ",\n".join(' "%s": [%s]' % (c, ", ".join(json.dumps(x) for x in v)) for c, v in sorted(tudo.items())) + "\n}\n"); os.replace(SAI + ".novo", SAI); print("gravado", os.path.relpath(SAI, R))
