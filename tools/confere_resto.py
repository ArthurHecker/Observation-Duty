#!/usr/bin/env python3
"""Resto de uma aparição que ficou nas outras: a MESMA mudança, no mesmo lugar, em três ou mais aparições de um cômodo (algo que não foi desfeito
no render). Coisa diferente no mesmo lugar não conta.   uso: python3 tools/confere_resto.py <comodo> …   (lê build/placas; rode depois do render)"""
import json, os, sys
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G = ("amb", "lamp", "out"); B, W, H = 40, 1280, 720


def tom(p):
    z = np.load(p); return [int(v) for v in z["rect"]], np.clip(1 - np.exp(-sum(z[g].astype(np.float32) for g in G)), 0, 1) ** (1 / 2.2)


def confere(c):
    P = os.path.join(R, "build", "placas", c); J = lambda n: json.load(open(os.path.join(P, n))); ruim = 0
    n0 = next(n for n in (1, 2, 3) if os.path.isfile(os.path.join(P, f"n{n}.npz"))); base = tom(os.path.join(P, f"n{n0}.npz"))[1].copy()
    ids = sorted({f.rsplit("_n", 1)[0] for f in os.listdir(P) if f.endswith(".json") and "_n" in f})
    for n in range(n0, 4):
        if n > n0:
            if not os.path.isfile(os.path.join(P, f"n{n}.json")): continue
            for i, _ in enumerate(J(f"n{n}.json")): r, e = tom(os.path.join(P, f"n{n}_{i}.npz")); base[r[1]:r[3], r[0]:r[2]] = e[:r[3] - r[1], :r[2] - r[0]]
        muda = {}                                                                         # bloco → [(aparição, a diferença dentro dele)]
        for a in ids:
            if not os.path.isfile(os.path.join(P, f"{a}_n{n}.json")) or "igual" in J(f"{a}_n{n}.json"): continue
            r, e = tom(os.path.join(P, f"{a}_n{n}_0.npz")); d = np.zeros((H, W), np.float32); d[r[1]:r[1] + e.shape[0], r[0]:r[0] + e.shape[1]] = e - base[r[1]:r[1] + e.shape[0], r[0]:r[0] + e.shape[1]]
            q = d.reshape(H // 8, 8, W // 8, 8).mean((1, 3)).reshape(H // B, B // 8, W // B, B // 8).transpose(0, 2, 1, 3).reshape(H // B, W // B, -1); f = np.abs(q).mean(-1); cheio = (f > 0.02).mean() > 0.5
            if not cheio: [muda.setdefault((x, y), []).append((a, q[y, x])) for y, x in zip(*np.where(f > 0.02))]
        achou = {}
        for (x, y), l in muda.items():
            for a, v in l:
                g = tuple(sorted(b for b, w in l if np.abs(v - w).sum() < 0.25 * max(np.abs(v).sum(), np.abs(w).sum())))
                if len(g) >= 3: achou.setdefault(g, set()).add((x * B, y * B))
        for g, bl in sorted(achou.items(), key=lambda k: -len(k[1])):
            if len(bl) >= 2: ruim += 1; xs, ys = zip(*bl); print(f"REPETE {c} noite {n}: x {min(xs)}-{max(xs) + B} y {min(ys)}-{max(ys) + B} ({len(bl)} blocos) igual em {len(g)}: {', '.join(g)}")
    print(f"{c}: {'nada repetido' if not ruim else str(ruim) + ' grupo(s) para olhar'}"); return ruim


if __name__ == "__main__": sys.exit(1 if sum(confere(c) for c in sys.argv[1:]) else 0)
