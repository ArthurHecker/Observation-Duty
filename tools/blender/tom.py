"""Contas de imagem sem Blender: limpeza de ruído, revelação e filtro de câmera (iguais aos shaders do jogo)."""
import numpy as np

GRUPOS = ("amb", "lamp", "out", "ir")


def _des(a, dy, dx):
    """Desloca com repetição da borda."""
    h, w = a.shape[:2]
    iy = np.clip(np.arange(h) + dy, 0, h - 1); ix = np.clip(np.arange(w) + dx, 0, w - 1)
    return a[iy][:, ix]


def _caixa(a, r):
    """Média numa janela (2r+1)²."""
    p = np.pad(a, ((r + 1, r), (r + 1, r)), mode="edge").cumsum(0).cumsum(1); n = 2 * r + 1
    return (p[n:, n:] - p[:-n, n:] - p[n:, :-n] + p[:-n, :-n]) / (n * n)


def limpa(L, alb, nrm, z, passos=(1, 2, 4), sl=3.2, borda=True):
    """Tira o granulado da LUZ (imagem ÷ cor do material), guiado por normal e distância: a textura fica intacta.
    borda: o pixel vizinho de uma superfície que brilha (céu, janela acesa) mistura as duas coisas e também não é filtrado."""
    ab = np.maximum(alb, 0.02); luz_direta = alb < 0.004                               # superfície que brilha: não filtra
    if borda: luz_direta = luz_direta | _des(luz_direta, 0, 1) | _des(luz_direta, 0, -1) | _des(luz_direta, 1, 0) | _des(luz_direta, -1, 0)
    E = np.minimum(L / ab, 60.0); vale = np.where(luz_direta, 0.0, 1.0).astype(np.float32) if borda else np.ones_like(E); so = lambda q, r: _caixa(q * vale, r) / np.maximum(_caixa(vale, r), 1e-3)
    z = np.minimum(z, 60.0); gz = np.maximum(np.maximum(np.abs(_des(z, 0, 1) - z), np.abs(_des(z, 1, 0) - z)), 0.0015)
    gz = np.minimum(gz, 0.12)
    # pontos isolados muito claros (vaga-lumes)
    med = so(E, 1); E = np.where(E > 3.0 * med + 0.02, med, E)
    m = so(E, 3); var = np.maximum(so(E * E, 3) - m * m, 1e-8)
    K = np.array([1, 4, 6, 4, 1], np.float32) / 16
    for p in passos:
        sig = sl * np.sqrt(np.maximum(so(var, 1), 1e-9)) + 1e-4; g = so(E, 1)
        num = np.zeros_like(E); den = np.full_like(E, 1e-9); nv = np.zeros_like(E)
        for j in range(-2, 3):
            for i in range(-2, 3):
                k = K[j + 2] * K[i + 2]; dy, dx = j * p, i * p
                if i == 0 and j == 0: w = np.full_like(E, k); Eq, vq = E, var
                else:
                    Eq = _des(E, dy, dx); vq = _des(var, dy, dx)
                    wn = np.clip((nrm * _des(nrm, dy, dx)).sum(-1), 0, 1) ** 48
                    wz = np.exp(-np.abs(z - _des(z, dy, dx)) / (gz * 1.6 * p * max(abs(i), abs(j)) + 0.004))
                    wl = np.exp(-np.abs(g - _des(g, dy, dx)) / sig)
                    w = k * wn * wz * wl
                    if borda: w = w * _des(vale, dy, dx)                                # o que brilha não vaza para o caixilho ao lado
                num += w * Eq; den += w; nv += w * w * vq
        E = num / den; var = nv / (den * den)
    return np.where(luz_direta, L, E * ab)


# ── do render para a imagem final (o mesmo cálculo dos shaders do jogo) ──
PESOS = {"amb": 1.0, "lamp": 1.0, "out": 1.0, "ir": 0.0}


def revela(d, pesos=PESOS, exposicao=1.0):
    """Soma as camadas e aplica a curva da câmera: devolve cinza 0–1, antes do filtro."""
    e = sum(d[g] * pesos[g] for g in GRUPOS) * exposicao
    return 1.0 - np.exp(-e)


# ── ganho local: a câmera de vigilância levanta os cantos escuros sem perder o contraste dos objetos. É um mapa fixo por cômodo
# (calculado uma vez, na placa da primeira noite) e multiplica todas as camadas e recortes: a soma continua exata.
LOCAL = dict(amb=2.1, k=0.46, kir=0.3, suave=0.88)


def _reduz(a, f): h, w = a.shape; return a[: h // f * f, : w // f * f].reshape(h // f, f, w // f, f).mean((1, 3))


def _guiado(L, r, eps): m = _caixa(L, r); v = _caixa(L * L, r) - m * m; a = v / (v + eps); return _caixa(a, r) * L + _caixa((1 - a) * m, r)


def _amplia(a, h, w):
    y = np.clip((np.arange(h) + 0.5) * a.shape[0] / h - 0.5, 0, a.shape[0] - 1.001); x = np.clip((np.arange(w) + 0.5) * a.shape[1] / w - 0.5, 0, a.shape[1] - 1.001); j, i = y.astype(int), x.astype(int); ty, tx = (y - j)[:, None], x - i
    return (a[j][:, i] * (1 - tx) + a[j][:, i + 1] * tx) * (1 - ty) + (a[j + 1][:, i] * (1 - tx) + a[j + 1][:, i + 1] * tx) * ty


def mapa_ganho(d, pesos=PESOS, cfg=None):
    """Devolve (mapa das luzes, mapa do infravermelho), pequenos (1/4 da imagem). Use com aplica_ganho."""
    c = dict(LOCAL, **(cfg or {})); h, w = d["amb"].shape; f = 4 if w >= 1100 else (2 if w >= 560 else 1); r = max(6, round(22 * (w / f) / 320))

    def um(s, k, menor=0.35): q = np.log(np.maximum(_reduz(s, f), 2e-3)); B = _caixa(_guiado(q, r, 0.25), 3 if f > 1 else 2); return np.clip(np.exp(-k * (B - np.quantile(B, 0.55))), menor, 3.2)
    return um(sum(d[g] * pesos[g] * (c["amb"] if g == "amb" else 1) for g in ("amb", "lamp", "out")), c["k"]).astype(np.float32), um(d["ir"], c["kir"], c.get("irmin", 0.35)).astype(np.float32), c


def aplica_ganho(d, mapa, rect=None, cheio=(720, 1280)):
    """Multiplica as camadas pelo mapa. rect = pedaço da imagem cheia, para os recortes."""
    G, I, c = mapa; h, w = d["amb"].shape; H, W = (h, w) if rect is None else cheio; G, I = _amplia(G, H, W), _amplia(I, H, W)
    if rect is not None: x0, y0, x1, y1 = [int(v) for v in rect]; G, I = G[y0:y1, x0:x1], I[y0:y1, x0:x1]
    return {**d, "amb": d["amb"] * G * c["amb"], "lamp": d["lamp"] * G, "out": d["out"] * G, "ir": d["ir"] * I * c.get("irg", 1.0)}


# tom de cada câmera (0–255: média, 5% mais escuros, 5% mais claros), medido no miolo da imagem
ALVO = {"sala": (88, 50, 136), "cozinha": (100, 51, 186), "corredor": (103, 51, 166), "davi": (82, 48, 120), "vo": (76, 38, 120), "porao": (66, 28, 112), "frente": (70, 28, 140), "guarita": (66, 28, 140), "fim": (66, 26, 140), "fim_perto": (62, 20, 140), "casa13": (74, 36, 130), "banheiro": (98, 48, 176), "jardim": (70, 28, 140), "sotao": (68, 28, 124)}


def mede(f): h, w = f.shape; c = f[h // 8:-h // 8, w // 8:-w // 8] * 255; return float(c.mean()), float(np.percentile(c, 5)), float(np.percentile(c, 95))


def calibra(d, nome, pesos=PESOS, pivo=0.33, suave=None):
    """Exposição que põe a média da câmera no alvo (porão: 66; mais escuro que isso, ninguém reconhecia os objetos no celular)."""
    a, b = 0.05, 12.0; alvo = ALVO[nome][0]; met = d["amb"].shape[1] >= 1100
    for _ in range(14):
        m = (a * b) ** 0.5
        if mede(filtro(revela(d, pesos, m), metade=met, pivo=pivo, suave=suave or LOCAL["suave"], grao=0))[0] < alvo: a = m
        else: b = m
    return round(m, 3)


def filtro(l, semente=1, grao=0.028, ganho=1.2, suave=LOCAL["suave"], metade=True, pivo=0.33):
    """Filtro de câmera aprovado (o mesmo de shaders/cctv.gdshader), sobre 640 × 360 ampliado."""
    h, w = l.shape; q = l[: h // 2 * 2, : w // 2 * 2].reshape(h // 2, 2, w // 2, 2).mean((1, 3)) if metade else l
    q = np.clip(np.where(q <= 0.0031308, q * 12.92, 1.055 * q ** (1 / 2.4) - 0.055), 0, 1)
    q = np.clip(q * ganho, 0, 1) ** 0.85; q = pivo + (q - pivo) * suave; q = 0.07 + 0.86 * q
    hh, ww = q.shape; yy, xx = np.mgrid[0:hh, 0:ww]; cx = (xx + 0.5) / ww * 2 - 1; cy = (yy + 0.5) / hh * 2 - 1; r2 = cx * cx + cy * cy
    s = 0.0
    fx = ((cx * (1 + 0.05 * r2) / 1.05) * 0.5 + 0.5) * ww - 0.5; fy = ((cy * (1 + 0.05 * r2) / 1.05) * 0.5 + 0.5) * hh - 0.5
    x0 = np.clip(np.floor(fx).astype(int), 0, ww - 2); y0 = np.clip(np.floor(fy).astype(int), 0, hh - 2); tx = np.clip(fx - x0, 0, 1); ty = np.clip(fy - y0, 0, 1)
    q = (q[y0, x0] * (1 - tx) + q[y0, x0 + 1] * tx) * (1 - ty) + (q[y0 + 1, x0] * (1 - tx) + q[y0 + 1, x0 + 1] * tx) * ty
    t = np.clip((r2 - 0.35) / 1.55, 0, 1); q = q * (1 - 0.26 * t * t * (3 - 2 * t))
    return np.clip(q + np.random.default_rng(semente).normal(0, grao, q.shape), 0, 1)
