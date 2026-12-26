"""A beira dos objetos. O limpador de ruído (tom.limpa) não acha vizinho igual no ponto em que um objeto acaba e outro começa, e ali sobra um pontilhado preto.
Com a câmera em 1280 × 720 ele aparece. Aqui cada beira é alisada ao longo dela mesma, nunca atravessando: o objeto continua nítido. Só numpy: vale dentro e fora do Blender."""
import numpy as np
GRUPOS = ("amb", "lamp", "out", "ir"); PESO = dict(amb=1.2, lamp=1.0, out=1.0, ir=0.5)
FIO = ((-3, .06), (-2, .13), (-1, .19), (0, .24), (1, .19), (2, .13), (3, .06))          # quanto vale cada ponto, andando ao longo da beira


def _caixa(a, r):
    p = np.pad(a, ((r + 1, r), (r + 1, r)), mode="edge").astype(np.float64).cumsum(0).cumsum(1); n = 2 * r + 1
    return ((p[n:, n:] - p[:-n, n:] - p[n:, :-n] + p[:-n, :-n]) / (n * n)).astype(np.float32)


def _pega(a, y, x):
    h, w = a.shape; y = np.clip(y, 0, h - 1.001); x = np.clip(x, 0, w - 1.001); j = y.astype(np.int32); i = x.astype(np.int32); ty = (y - j).astype(np.float32); tx = (x - i).astype(np.float32); f = a.ravel(); k = j * w + i
    return (f[k] * (1 - tx) + f[k + 1] * tx) * (1 - ty) + (f[k + w] * (1 - tx) + f[k + w + 1] * tx) * ty


def dobra(z, nrm):
    """Onde um objeto acaba e outro começa: a distância ou a direção da superfície muda de um ponto para o outro."""
    z = np.where(np.isfinite(z), np.minimum(z, 60.0), 60.0); m = np.zeros(z.shape, bool)
    for e in (0, 1):
        a, b = (z[1:], z[:-1]) if e == 0 else (z[:, 1:], z[:, :-1]); na, nb = (nrm[1:], nrm[:-1]) if e == 0 else (nrm[:, 1:], nrm[:, :-1])
        q = (np.abs(a - b) / np.maximum(np.minimum(a, b), 0.3) > 0.02) | ((na * nb).sum(-1) < 0.90)
        if e == 0: m[1:] |= q; m[:-1] |= q
        else: m[:, 1:] |= q; m[:, :-1] |= q
    m[1:] |= m[:-1].copy(); m[:, 1:] |= m[:, :-1].copy(); return m


def _solto(a, k=0.86):
    """Ponto mais escuro (ou mais claro) do que os dois vizinhos em todas as direções: vira a média da direção mais lisa."""
    p = np.pad(a, 1, "edge"); h, w = a.shape; ps = [(p[1 + dy:1 + dy + h, 1 + dx:1 + dx + w], p[1 - dy:1 - dy + h, 1 - dx:1 - dx + w]) for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1))]
    lo = np.min([np.minimum(x, y) for x, y in ps], 0); hi = np.max([np.maximum(x, y) for x, y in ps], 0); dif = np.stack([np.abs(x - y) for x, y in ps]); med = np.stack([(x + y) / 2 for x, y in ps])
    return np.where((a < lo * k - 0.002) | (a * k > hi + 0.002), np.take_along_axis(med, dif.argmin(0)[None], 0)[0], a)


def alisa(d, m, muda=None, passes=2, so=GRUPOS):
    """d = as quatro luzes de um pedaço; m = dobra() dele; muda = onde o pedaço difere da placa (ali a dobra é outra e vale a beira que se vê)."""
    out = {k: v for k, v in d.items()}; r = {g: _solto(np.sqrt(np.maximum(d[g], 0)).astype(np.float32)) for g in so}
    guia = _caixa(_caixa(sum(r[g] * PESO[g] for g in so), 1), 1); gy = np.zeros_like(guia); gx = np.zeros_like(guia); gy[1:-1] = guia[2:] - guia[:-2]; gx[:, 1:-1] = guia[:, 2:] - guia[:, :-2]
    a, b, c = (_caixa(_caixa(q, 1), 1) for q in (gx * gx, gx * gy, gy * gy)); coe = np.sqrt((a - c) ** 2 + 4 * b * b) / (a + c + 1e-7); fo = np.sqrt(np.maximum(a + c, 0)); ang = 0.5 * np.arctan2(2 * b, a - c)
    alvo = m & (coe > 0.42) & (fo > 0.003)
    if muda is not None: alvo = np.where(muda, (coe > 0.55) & (fo > 0.010), alvo)
    y, x = np.where(alvo)
    if len(y):
        tx, ty = -np.sin(ang[y, x]), np.cos(ang[y, x]); w = np.clip((coe[y, x] - 0.42) / 0.25, 0, 1)
        for _ in range(passes):
            for g in so: s = sum(k * _pega(r[g], y + t * ty, x + t * tx) for t, k in FIO); v = r[g][y, x]; r[g][y, x] = v + (s - v) * w
    for g in so: out[g] = r[g] * r[g]
    return out
