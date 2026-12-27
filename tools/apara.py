#!/usr/bin/env python3
"""Apara os recortes de um cômodo: quando o granulado (folhagem, luz de fresta) fez a cena guardar a imagem inteira, fica só o pedaço que mudou de verdade.
    python3 tools/apara.py <cômodo> [ver=1] [so=id,…] [de=0.45]      ver=1: só mostra. de: só mexe em recorte que cobre mais do que essa parte da imagem
Muda build/placas/<cômodo>/<id>_n<noite>_<quadro>.npz e o rect do .json. Rode depois do render e antes de recortes, empacota e regioes."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "blender"))
from tom import GRUPOS, _caixa
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H = 1280, 720; FOLGA = 28


def le(p): z = np.load(p); return [int(v) for v in z["rect"]], {g: z[g].astype(np.float32) for g in GRUPOS}


def bases(P):
    """A casa parada de cada noite, na imagem cheia."""
    n0 = next(n for n in (1, 2, 3) if os.path.isfile(os.path.join(P, f"n{n}.npz"))); B = {n0: le(os.path.join(P, f"n{n0}.npz"))[1]}
    for n in range(n0 + 1, 4):
        b = {g: v.copy() for g, v in B[n - 1].items()}; j = os.path.join(P, f"n{n}.json")
        for i, _ in enumerate(json.load(open(j)) if os.path.isfile(j) else []):
            r, e = le(os.path.join(P, f"n{n}_{i}.npz"))
            for g in GRUPOS: b[g][r[1]:r[3], r[0]:r[2]] = e[g]
        B[n] = b
    return B


def mapa(b, e, r, ex):
    """Quanto mudou em cada quadradinho de 8 × 8 da imagem cheia (−1 = fora do recorte): médias largas anulam o granulado."""
    tom = lambda v: np.clip(1 - np.exp(-v * ex), 0, 1) ** (1 / 2.2); m = np.zeros((r[3] - r[1], r[2] - r[0]), np.float32)
    for g in GRUPOS: d = tom(e[g]) - tom(b[g][r[1]:r[3], r[0]:r[2]]); m = np.maximum(m, np.maximum(np.abs(_caixa(d, 10)), np.abs(_caixa(d, 4)) / 2.2))
    o = np.full((H, W), -1.0, np.float32); o[r[1]:r[3], r[0]:r[2]] = m; return o.reshape(H // 8, 8, W // 8, 8).max((1, 3))


def muda_em(m, r, chao, lim=0.020):
    """A caixa do que mudou. chao = quanto aquele quadradinho costuma variar sem nada acontecer ali; sobra solta e fraca não conta."""
    q = m > np.maximum(lim, 2.5 * chao + 0.008); vis = np.zeros_like(q); cs = []
    for y, x in zip(*np.where(q)):
        if vis[y, x]: continue
        st = [(y, x)]; vis[y, x] = True; c = [x, y, x + 1, y + 1]; n = 0
        while st:
            cy, cx = st.pop(); n += 1; c = [min(c[0], cx), min(c[1], cy), max(c[2], cx + 1), max(c[3], cy + 1)]
            for i in range(max(0, cy - 2), min(q.shape[0], cy + 3)):
                for j in range(max(0, cx - 2), min(q.shape[1], cx + 3)):
                    if q[i, j] and not vis[i, j]: vis[i, j] = True; st.append((i, j))
        if n >= 6: cs.append((n, c))
    if not cs: return None
    t = [min(c[0] for _, c in cs), min(c[1] for _, c in cs), max(c[2] for _, c in cs), max(c[3] for _, c in cs)]
    a = [t[0] * 8 - FOLGA, t[1] * 8 - FOLGA, t[2] * 8 + FOLGA, t[3] * 8 + FOLGA]; return [max(r[0], a[0] // 4 * 4), max(r[1], a[1] // 4 * 4), min(r[2], -(-a[2] // 4) * 4), min(r[3], -(-a[3] // 4) * 4)]


def main():
    kv = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); area = lambda c: (c[2] - c[0]) * (c[3] - c[1])
    for c in [a for a in sys.argv[1:] if "=" not in a]:
        P = os.path.join(R, "build", "placas", c); B = bases(P); ex = json.load(open(os.path.join(P, "cena.json")))["expo"]; antes = depois = 0; TODOS = []
        for f in sorted(os.listdir(P)):
            if not f.endswith(".json") or "_n" not in f or ".gente" in f: continue
            a, n = f[:-5].rsplit("_n", 1); n = int(n); j = json.load(open(os.path.join(P, f)))
            if "rect" not in j or area(j["rect"]) < float(kv.get("de", 0.45)) * W * H: continue
            arqs = [os.path.join(P, f"{a}_n{n}_{i}.npz") for i in range(len(j["quadros"]))]; TODOS.append((f, a, n, j, arqs, [(r, mapa(B[n], e, r, ex)) for r, e in map(le, arqs)]))
        M = np.stack([m for t in TODOS for r, m in t[5][:1]] or [np.zeros((H // 8, W // 8), np.float32)]); M = np.where(M < 0, np.nan, M); chao = np.nan_to_num(np.nanquantile(np.where(np.isnan(M).all(0), 0, M), 0.4, axis=0)) if len(M) >= 5 else np.zeros(M.shape[1:])      # o granulado de sempre, medido nas próprias cenas
        for f, a, n, j, arqs, L in TODOS:
            if "so" in kv and a not in kv["so"].split(","): continue
            cs = [muda_em(m, r, chao) for r, m in L]
            if not any(cs): continue
            novo = []
            for (r, e), k in zip(L, cs): novo.append(k or [r[0], r[1], r[0] + 32, r[1] + 32])
            u = [min(k[0] for k in novo), min(k[1] for k in novo), max(k[2] for k in novo), max(k[3] for k in novo)]; t0 = sum(area(r) for r, _ in L); novo[0] = u if area(u) <= area(L[0][0]) else novo[0]      # o primeiro quadro cobre a união: os outros se apoiam nele
            novo = [[max(k[0], r[0]), max(k[1], r[1]), min(k[2], r[2]), min(k[3], r[3])] for (r, _), k in zip(L, novo)]; t1 = sum(map(area, novo)); antes += t0; depois += t1
            if t1 > 0.8 * t0: continue
            print(f"APARA {a} n{n}: {[round(100 * area(r) / W / H) for r, _ in L]} -> {[round(100 * area(k) / W / H) for k in novo]} % da imagem, {novo[0]}", flush=True)
            if "ver" in kv: continue
            for p, k in zip(arqs, novo):
                r, e = le(p); s = os.stat(p); np.savez_compressed(p + ".tmp.npz", rect=np.array(k), **{g: e[g][k[1] - r[1]:k[3] - r[1], k[0] - r[0]:k[2] - r[0]].astype(np.float16) for g in GRUPOS}); os.replace(p + ".tmp.npz", p); os.utime(p, ns=(s.st_atime_ns, s.st_mtime_ns))
            j["rect"] = [int(v) for v in u]; json.dump(j, open(os.path.join(P, f + ".n"), "w")); os.replace(os.path.join(P, f + ".n"), os.path.join(P, f))
        print("APARADO", c, f"{antes / W / H:.1f} -> {depois / W / H:.1f} placas")


if __name__ == "__main__": main()
