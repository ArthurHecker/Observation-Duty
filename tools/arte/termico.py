#!/usr/bin/env python3
"""O calor de cada cômodo, para a câmera térmica (project/assets/termico/<comodo>.webp, 320 × 180).
  R: a temperatura do que nunca sai do lugar (parede, chão, teto, vidro, porta, cano dentro da parede), de FRIO a QUENTE graus. O lugar de cada móvel fica liso, como se ele não estivesse ali:
     o contorno dos móveis vem da imagem de agora, no shader, e por isso a térmica nunca mostra como o cômodo era antes.
  G: quanto a lâmpada acesa esquenta ali (soma só com a luz ligada).
Lê os mapas de build/mapa/<comodo>.npz (objeto, normal, posição e material de cada ponto da imagem).   python3 tools/arte/termico.py [comodo …]"""
import json, re, sys
from pathlib import Path
import numpy as np
from PIL import Image
R = Path(__file__).resolve().parents[2]; M = R / "build/mapa"; S = R / "project/assets/termico"; S.mkdir(exist_ok=True); FRIO, QUENTE = 4.0, 40.0
FIXOS = "casca janela vidraca porta porta_vo porta_davi despensa folhas breu_fundo noite viga caibros empena ceu lua laje mureta calcada cerca arvore barbas mato capim gua laje_gua porta_gua vidro_gua poste globo lampada bulbo banheira pia poco altar tanque interior lamp_porta corredor_atras".split()
SOLTOS = re.compile(r"WoodenTable|^cruz|^quadro|^cad|cabideiro|lavador|van")
AR = dict(porao=15.5, sotao=18.0, banheiro=22.5, cozinha=22.0, frente=17.5, jardim=17.0, guarita=18.0)
FORA = ("frente", "jardim", "guarita")
# canos de água quente e outros calores dentro da parede: (ponto, ponto, graus, largura)
CANOS = dict(
    banheiro=[((0.0, 0.55, 0.0), (0.0, 0.55, 1.05), 7, 0.045), ((0.0, 0.55, 1.05), (0.0, 2.15, 1.05), 7, 0.045), ((0.0, 2.15, 1.05), (0.0, 3.2, 1.05), 5, 0.05), ((0.9, 3.5, 0.0), (0.9, 3.5, 2.4), 6, 0.05)],
    cozinha=[((3.55, 4.2, 0.0), (3.55, 4.2, 1.3), 6, 0.045), ((1.7, 3.8, 1.0), (1.7, 3.8, 2.6), 9, 0.10), ((0.0, 2.45, 0.2), (0.0, 2.75, 1.1), 4, 0.22)],
    sala=[((0.55, 4.2, 0.35), (0.55, 4.2, 0.75), 4, 0.20), ((3.6, 4.2, 0.75), (3.6, 4.2, 1.05), 2.5, 0.14), ((0.0, 3.1, 0.0), (0.0, 3.1, 2.6), 1.6, 0.05)],
    corredor=[((0.0, 4.2, 0.35), (0.0, 0.5, 0.35), 3.2, 0.05), ((1.5, 0.4, 2.4), (1.5, 6.0, 2.4), 2.0, 0.035)],
    davi=[((0.0, 2.9, 0.4), (3.5, 3.4, 0.4), 2.6, 0.05), ((1.8, 3.4, 0.4), (1.8, 3.4, 2.6), 2.2, 0.04)],
    vo=[((2.6, 5.0, 0.0), (2.6, 5.0, 3.0), 2.2, 0.05), ((4.6, 2.9, 0.4), (4.6, 0.4, 0.4), 2.6, 0.05)],
    porao=[((0.2, 3.7, 1.75), (4.2, 3.7, 1.75), 4.5, 0.05), ((4.2, 0.2, 1.3), (4.2, 3.7, 1.3), 3.0, 0.045)],
    sotao=[((1.45, 5.0, 0.0), (1.45, 5.0, 2.0), 7, 0.16)], frente=[((-4.0, 1.6, 0.8), (-4.0, 1.6, 0.8), 0.1, 0.1)], jardim=[], guarita=[])
def suave(v): v = np.clip(v, 0, 1); return v * v * (3 - 2 * v)
_K = {}
def _nucleo(n, k):
    if (n, k) not in _K: x = np.arange(n); g = np.exp(-((x[:, None] - x[None]) ** 2) / (2 * k * k)); _K[n, k] = (g / g.sum(1, keepdims=True)).astype(np.float32)
    return _K[n, k]
def borra(a, k): return _nucleo(a.shape[0], k) @ a @ _nucleo(a.shape[1], k).T
def reta(P, a, b): a, b = np.array(a, np.float32), np.array(b, np.float32); d = b - a; t = np.clip(((P - a) @ d) / max(float(d @ d), 1e-6), 0, 1); return np.linalg.norm(P - a - t[..., None] * d, axis=-1)
def faz(c):
    z = np.load(M / f"{c}.npz"); d = json.loads((M / f"{c}.json").read_text()); idx = z["idx"]; N = z["nor"].astype(np.float32); P = z["pos"].astype(np.float32); mt = z["mt"]; nomes = d["mats"]; ar = AR.get(c, 21.5); fora = c in FORA
    fixo = np.zeros(len(d["obj"]) + 1, bool); chave = [""] * len(fixo)
    for k, o in enumerate(d["obj"]): fixo[k] = (o["chave"] in FIXOS) or (not o["chave"] and not SOLTOS.search(o["raiz"])); chave[k] = o["chave"] or ""
    F = fixo[idx] & (idx >= 0); ch = lambda *ks: np.isin(idx, [k for k, q in enumerate(chave) if q in ks]) & (idx >= 0); mat = lambda pad: np.isin(mt, [k for k, n in enumerate(nomes) if re.search(pad, n)]) & (idx >= 0)
    zc = P[..., 2]; chao = (N[..., 2] > 0.75) & (zc < 0.35); teto = N[..., 2] < -0.7; T = np.full(idx.shape, ar, np.float32); rnd = np.random.default_rng(sum(map(ord, c)))
    mancha = lambda s, q: (lambda a: (a - a.mean()) / (a.std() + 1e-6) * q)(borra(rnd.random(idx.shape).astype(np.float32), s))
    if not fora:
        T += 1.7 * (np.clip(zc, 0, 3) / 2.8 - 0.5); T[chao] -= 1.2; T[teto] += 0.9
        X = P[F & ~chao & ~teto]; lados = [float(np.quantile(X[:, k], q)) for k in (0, 1) for q in (0.02, 0.98)] if len(X) else [0, 5, 0, 5]                # canto de parede, rodapé e beira do teto são mais frios
        canto = np.minimum(np.where(np.abs(N[..., 0]) > 0.6, 9, np.minimum(np.abs(P[..., 0] - lados[0]), np.abs(P[..., 0] - lados[1]))), np.where(np.abs(N[..., 1]) > 0.6, 9, np.minimum(np.abs(P[..., 1] - lados[2]), np.abs(P[..., 1] - lados[3]))))
        T -= 1.7 * np.exp(-canto / 0.22) + 1.2 * np.exp(-np.where(chao, 9, np.clip(zc, 0, 9)) / 0.14)
        parede = F & ~chao & ~teto & (np.abs(N[..., 2]) < 0.3); u = np.where(np.abs(N[..., 0]) > 0.6, P[..., 1], P[..., 0]); g = np.abs((u / 0.62) % 1 - 0.5) * 0.62; T += np.where(parede, 0.42 * np.exp(-(g / 0.035) ** 2) + 0.35 * np.exp(-((zc - 1.32) / 0.035) ** 2), 0)      # os esteios por dentro da parede
        T[ch("porta", "porta_vo", "porta_davi", "despensa")] -= 0.8; T -= np.where(ch("porta", "despensa"), 2.4 * np.exp(-np.clip(zc, 0, 9) / 0.10), 0)
    else:
        T += np.where(chao, -1.0, 0.6); T[ch("casca") | mat(r"parede|reboco|tijolo|cal_|casa")] += 3.0; T[ch("calcada", "mureta", "tanque", "laje")] += 1.8; T[ch("mato", "capim", "barbas")] -= 2.0; T[ch("arvore")] += 0.8; T[idx < 0] = 3.0; T[ch("ceu", "lua", "noite")] = 3.5
        T += np.where(chao, 0, 0.7 * np.clip(1 - zc / 3, 0, 1)); longe = np.linalg.norm(P - np.array(d["cam"][0], np.float32), axis=-1); T = np.where(idx >= 0, T + (ar - 3.5 - T) * suave((longe - 9) / 26), T)
    T += mancha(9, 0.35) + mancha(3, 0.12)
    if c == "sotao": T -= np.where(ch("caibros", "empena", "viga"), 1.5, 0)
    j = ch("janela", "vidraca", "noite") if not fora else ch("vidraca", "vidro_gua"); vid = mat(r"^fora|^noite|_fora$|vidraca") | ch("noite")
    if not fora: T[j] = np.minimum(T[j], ar - 3.0); T[vid] = ar - 7.5 + 1.4 * (np.clip(zc[vid], 0.8, 2.4) - 1.6)
    else: T[j] = ar + 5.5
    T[ch("banheira", "vaso")] = ar - 1.8
    for a, b, q, w in CANOS.get(c, []): T += np.where(F & (idx >= 0), q * np.exp(-(reta(P, a, b) / w) ** 2), 0)
    G = np.zeros_like(T); quem = mat(r"bulbo|ban_globo|cupula") | ch("globo", "bulbo")
    for k in {int(v) for v in np.unique(idx[quem])}:                                                                # cada lâmpada: ela e o que está perto
        q = idx == k; mesa = nomes[int(np.bincount(mt[q & quem]).argmax())].startswith("cupula") if (q & quem).any() else False; o = P[q & quem].mean(0) if (q & quem).any() else P[q].mean(0); G += 0 if mesa else np.where(idx >= 0, 7.5 * np.exp(-(np.linalg.norm(P - o, axis=-1) / 0.42) ** 2), 0); ys, xs = np.nonzero(q & quem); yy, xx = np.mgrid[:180, :320]; r = max(3.0, (xs.max() - xs.min() + 1) * (0.28 if mesa else 0.5))
        G = np.maximum(G, 30 * np.exp(-(((yy - ys.mean()) ** 2 + (xx - xs.mean()) ** 2) ** 0.5 / r) ** 2))
    A, B = T.copy(), F.astype(np.float32)                                                                            # onde há um móvel, o valor da parede e do chão em volta, alisado
    if fora: B = np.where(idx < 0, 1.0, np.maximum(B, 0.03))
    num, den = np.zeros_like(A), np.zeros_like(A)
    for k in (2, 5, 12, 30, 60): w = borra(B, k) if B.min() < B.max() else B; v = borra(A * B, k) / np.maximum(w, 1e-3); p = np.clip(w * 3, 0, 1) * (1 - np.clip(den, 0, 1)); num += v * p; den += p
    A = np.where(F | (idx < 0), A, num / np.maximum(den, 1e-3)); A = borra(np.clip(A, FRIO, QUENTE), 0.9); G = borra(G, 0.8)
    o = np.zeros((180, 320, 3), np.uint8); o[..., 0] = np.clip((A - FRIO) / (QUENTE - FRIO) * 255, 0, 255); o[..., 1] = np.clip(G / (QUENTE - FRIO) * 255, 0, 255); Image.fromarray(o).save(S / f"{c}.webp", lossless=True, method=6)
    return f"{c}: {A.min():.1f} a {A.max():.1f} graus, fixo {F.mean():.0%}, {(S / f'{c}.webp').stat().st_size / 1e3:.0f} KB"
if __name__ == "__main__":
    for c in sys.argv[1:] or sorted(f.stem for f in M.glob("*.npz")): print(faz(c), flush=True)
