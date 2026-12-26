#!/usr/bin/env python3
"""Alguém atravessa móvel? Confere cada pessoa posta nos cômodos: a cena da manhã (Manha.GENTE), as cenas do dia (TelaDia.CENAS) e as rotas da equipe (paths.json).
Precisa dos mapas do chão:  blender -b --factory-startup -P tools/blender/chao.py -- <comodo>
    python3 tools/confere_gente.py [comodo …] [min=2]        uma linha por encontrão, com o lugar livre mais perto"""
import ast, json, math, os, re, sys
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); so = [a for a in sys.argv[1:] if "=" not in a]; kv = dict(a.split("=") for a in sys.argv[1:] if "=" in a); MIN = float(kv.get("min", 2)) / 100
TAM = {"sala": (5.2, 4.2), "corredor": (1.5, 7.0), "davi": (3.6, 3.4), "vo": (4.6, 5.0), "porao": (4.2, 3.8), "cozinha": (4.6, 3.8)}; ABERTO = (99, 99)      # sem paredes para conferir: a rua, o jardim, e o cômodo novo que ainda não tem a medida aqui
DADOS = lambda n: json.load(open(os.path.join(R, "project", "data", n + ".json"), encoding="utf-8")); COMODOS = [c for c in DADOS("rooms")["ordem"] if c != "guarita"]; CAMERAS = {n: DADOS("nights")[str(n)]["cameras"] for n in (1, 2, 3)}
RAIO = {"escada": 0.30, "zefa": 0.25, "lavador": 0.26, "espelho": 0.05}; IGNORA = ("piso", "parede", "tapete", "passadeira", "porta", "franja", "graos", "sal", "circulo", "chao", "caminho", "grama", "marca", "mancha", "teto", "lampada")
M = {}


def mapa(c, n):
    f = os.path.join(R, "build", "chao", f"{c}_n{n}.npz")
    if (c, n) not in M: d = np.load(f) if os.path.isfile(f) else None; M[(c, n)] = d and (list(d["nomes"]), np.unpackbits(d["grade"], axis=2)[:, :, :int(d["larg"])].astype(bool), float(d["x0"]), float(d["y0"]), float(d["cel"]))
    return M[(c, n)]


def gd(arq, nome):
    s = open(os.path.join(R, "project", "scripts", "ui", arq), encoding="utf-8").read(); i = s.index("const %s := {" % nome) + len("const %s := " % nome); p = 0
    for j in range(i, len(s)):
        p += {"{": 1, "}": -1}.get(s[j], 0)
        if p == 0: return ast.literal_eval(re.sub(r"\s#[^\n]*", "", s[i:j + 1]))


def bate(c, n, x, y, r):
    """[(móvel, quantos metros entra)] no círculo de raio r."""
    q = mapa(c, n)
    if not q: return None
    nomes, g, x0, y0, cel = q; i0, i1, j0, j1 = (max(0, int((v - r - o) / cel)) for v, o in ((x, x0), (x + 2 * r + cel, x0), (y, y0), (y + 2 * r + cel, y0))); sub = g[:, j0:j1, i0:i1]
    if sub.size == 0: return []
    jj, ii = np.mgrid[j0:j0 + sub.shape[1], i0:i0 + sub.shape[2]]; d = np.hypot(ii * cel + x0 + cel / 2 - x, jj * cel + y0 + cel / 2 - y); out = []
    for k, nm in enumerate(nomes):
        if nm.split(".")[0].startswith(IGNORA) or not sub[k].any(): continue
        m = r - d[sub[k]].min()
        if m > 0: out.append((nm, m))
    return sorted(out, key=lambda t: -t[1])


def livre(c, n, x, y, r):
    L, P = TAM.get(c, ABERTO); cand = sorted(((math.hypot(dx, dy), x + dx, y + dy) for dx in np.arange(-0.9, 0.91, 0.05) for dy in np.arange(-0.9, 0.91, 0.05)))
    for d, a, b in cand:
        if (c not in TAM or (r + 0.05 < a < L - r - 0.05 and r + 0.05 < b < P - r - 0.05)) and not bate(c, n, a, b, r + 0.03): return "livre em (%.2f, %.2f)" % (a, b)
    return "nada livre a menos de 0,9 m"


ruins = 0
def ve(rot, c, noites, fig, x, y):
    global ruins; r = next(v for k, v in RAIO.items() if fig.startswith(k))
    for n in noites:
        b = [t for t in (bate(c, n, x, y, r) or []) if t[1] > MIN]
        if b: ruins += 1; print("%-34s %-9s (%.2f, %.2f) noite %d entra em %s   %s" % (rot, fig, x, y, n, ", ".join("%s %.0f cm" % (k, 100 * m) for k, m in b[:3]), livre(c, n, x, y, r) if fig != "espelho" else ""))


def quer(c): return not so or c in so


for c, cenas in gd("manha.gd", "GENTE").items():
    if quer(c):
        for k, q in enumerate(cenas): [ve(f"manhã {c} {('antes', 'depois')[k]}", c, [1], a[0], a[1], a[2]) for a in q]
for dia, cs in gd("tela_dia.gd", "CENAS").items():
    for c, qs in cs.items():
        if not quer(c): continue
        for k, q in enumerate(qs):
            n = dia if k < 3 else dia + 1
            for a in q:
                if a[0] == "leva":
                    d = math.radians(a[3]); [ve(f"dia {dia} {c} quadro {k} (leva)", c, [n], f"lavador{i}", a[1] + math.cos(d) * s, a[2] + math.sin(d) * s) for i, s in enumerate((0.68, -0.68))]
                    for t in np.linspace(-0.5, 0.5, 9): ve(f"dia {dia} {c} quadro {k} (espelho)", c, [n], "espelho", a[1] + math.cos(d) * t, a[2] + math.sin(d) * t)
                else: ve(f"dia {dia} {c} quadro {k}", c, [n], a[0], a[1], a[2])
for c, d in DADOS("paths").items():
    if not quer(c): continue
    ns = [n for n in CAMERAS if c in CAMERAS[n]]
    if "canto" in d: ve(f"canto {c}", c, ns, "lavador4", *d["canto"][:2])
    L, P = TAM.get(c, ABERTO)
    for para, pts in d.get("rota", {}).items():
        pior = {}
        for (x1, y1, *_), (x2, y2, *_) in zip(pts, pts[1:]):
            m = max(1, int(math.hypot(x2 - x1, y2 - y1) / 0.05))
            for i in range(m + 1):
                x, y = x1 + (x2 - x1) * i / m, y1 + (y2 - y1) * i / m
                if c in TAM and not (0.3 < x < L - 0.3 and 0.3 < y < P - 0.3): continue                    # no vão da porta
                for n in ns:
                    for nm, f in bate(c, n, x, y, 0.24) or []:
                        if f > MIN and f > pior.get(nm, (0,))[0]: pior[nm] = (f, x, y, n)
        for nm, (f, x, y, n) in sorted(pior.items(), key=lambda t: -t[1][0]): ruins += 1; print("%-34s %-9s (%.2f, %.2f) noite %d entra em %s %.0f cm" % (f"rota {c} → {para}", "equipe", x, y, n, nm, 100 * f))
sem = [c for c in COMODOS if quer(c) and not any(os.path.isfile(os.path.join(R, "build", "chao", f"{c}_n{n}.npz")) for n in (1, 2, 3))]
if sem: print("SEM MAPA:", *sem)
print("resultado: %d encontrão(ões)" % ruins); sys.exit(1 if ruins else 0)
