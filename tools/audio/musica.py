"""Músicas: o tema "Ciprestes" (caixinha, menu, fim) e a programação do rádio AM (valsa, moda e bolero originais)."""
from pathlib import Path
from som import *

MEL = [(81, 2), (77, 1), (76, 1), (77, 1), (74, 1), (81, 2), (82, 1), (81, 3), (79, 2), (76, 1), (77, 1), (76, 1), (74, 1), (76, 1), (77, 1), (76, 1), (73, 3)]
ACO = [(62, 69, 65), (62, 69, 65), (62, 69, 67), (62, 69, 65), (57, 64, 67), (62, 69, 65), (57, 64, 61), (57,)]


def lamina(m, dur=2.8, v=1.0): f = nota(m); q = tempo(dur); x = np.sin(PI2 * f * q) * np.exp(-q * 1.9) + 0.35 * np.sin(PI2 * f * 2.003 * q) * np.exp(-q * 3.4) + 0.16 * np.sin(PI2 * f * 6.27 * q) * np.exp(-q * 16); x[:60] *= np.linspace(0, 1, 60); return x * v


def caixinha(y, t0, bpm, circ=False, freia=0.55, sem=5, catraca=0.0):
    """Toca o tema uma vez; a corda acaba e o fim arrasta. Devolve o instante em que o ré deveria vir."""
    r = dado(sem); tot = 24.0; q = lambda p: t0 + p * 60 / bpm * (1 + freia * max(0, (p / tot - 0.62) / 0.38) ** 2); p = 0
    for m, d in MEL: poe(y, lamina(m, 2.8, 0.9), q(p) + r.normal(0, 0.006), 1, circ); p += d
    for c, a in enumerate(ACO):
        for k, m in enumerate(a): poe(y, lamina(m, 2.4, 0.36 if k else 0.5), q(c * 3 + k) + r.normal(0, 0.006), 1, circ)
    if catraca:
        for k in range(int(tot * 4)): poe(y, modos(0.03, [2600, 4100], [0.003, 0.002]), q(k / 4), catraca * r.uniform(0.5, 1), circ)
    return q(tot)


def mic_caixinha(): y = zero(30.0); caixinha(y, 0.4, 76, True, 0.55, 5, 0.05); return sala(y, 0.9, 0.22, 200, 6000, circ=True)


def tema_menu():
    from lacos import cordas, lento, seno
    t = 48.0; y = zero(t); caixinha(y, 1.0, 50, True, 0.35, 8); y = sala(y, 2.6, 0.5, 150, 4200, circ=True); p = sum(cordas(t, m, 8, 1.2, 40 + k) * v for k, (m, v) in enumerate(((26, 1), (33, 0.6), (38, 0.5), (45, 0.22)))); return y + banda(p, 30, 700, 2) * lento(t, 44, 0.12, 0.45) * 0.55


def tema_fim():
    """A única vez em que a música termina."""
    y = zero(46.0); f = caixinha(y, 0.3, 66, False, 0.45, 9) - 5.2; poe(y, lamina(74, 6, 1.0), f + 0.9); poe(y, lamina(62, 6, 0.6), f + 0.9); poe(y, lamina(69, 5, 0.35), f + 1.5); poe(y, lamina(66, 5, 0.30), f + 2.1); return sala(y[: n(f + 8)], 2.4, 0.4, 150, 5200)


def assobio():
    """O tema assobiado por alguém dentro da casa. Para antes do fim."""
    y = zero(17.0); p = 0.2; r = dado(6)
    for m, d in MEL[:11]:
        t = d * 0.80; q = tempo(t); f = nota(m) * (1 + 0.012 * np.sin(PI2 * 5.3 * q) * np.clip(q * 3 - 0.5, 0, 1)) * np.interp(q, [0, 0.07], [0.955, 1.0]); s = np.sin(PI2 * np.cumsum(f) / SR) + 0.06 * banda(ruido(t, m), 900, 4000); poe(y, env(s, [(0, 0), (0.05, 1), (t * 0.8, 0.8), (t, 0)]), p, r.uniform(0.8, 1)); p += t
    return longe(y, 2600, 1.8, 0.5)


# ── instrumentos do rádio ─────────────────────────────────────────
def _vib(f, t, prof=0.006, hz=5.4): q = tempo(t); return PI2 * np.cumsum(f * (1 + prof * np.sin(PI2 * hz * q) * np.clip(q * 3 - 0.4, 0, 1))) / SR
def sanfona(m, t): x = serra(_vib(nota(m), t, 0.003), 14, 0.9) + serra(_vib(nota(m) * 1.004, t, 0.003), 14, 0.9); return env(banda(x, 200, 3600), [(0, 0), (0.06, 1), (t * 0.85, 0.85), (t, 0)]) * 0.22
def trompete(m, t): x = serra(_vib(nota(m), t, 0.008), 16, 0.55); x = banda(x, 700, 2900); return env(x, [(0, 0), (0.05, 1), (t * 0.85, 0.8), (t, 0)]) * 0.30
def violao(m, t=1.6): return norma(corda(nota(m), t, 0.45, 0.9, m), 0.5)
def baixo(m, t=0.9): return env(np.sin(varre(t, [(0, nota(m)), (t, nota(m))])) + 0.4 * np.sin(2 * varre(t, [(0, nota(m)), (t, nota(m))])), [(0, 0), (0.01, 1), (t, 0)]) * 0.42
def viola(m, t=1.8): return norma(corda(nota(m), t, 0.8, 1.1, m) + 0.6 * corda(nota(m + 12) * 1.003, t, 0.8, 0.8, m + 1), 0.5)
def toca(y, mel, t0, b, inst, v=1.0, tr=0):
    p = 0.0
    for m, d in mel:
        if m: poe(y, inst(m + tr, max(0.2, d * b * 0.96)) if inst in (sanfona, trompete) else inst(m + tr), t0 + p * b, v)
        p += d
    return t0 + p * b


def valsa():
    """O tema num disco velho. No último compasso a agulha pula, e a música volta sem ter acabado."""
    b = 60 / 100; y = zero(48); BX = [38, 45, 43, 38, 45, 38, 45, 45]; AC = [(65, 69), (65, 69), (62, 67), (65, 69), (61, 67), (65, 69), (61, 64), (61, 64)]
    for v in range(2):
        t0 = v * 24 * b; toca(y, MEL, t0, b, sanfona, 0.9, -12 if v == 0 else 0)
        for c in range(8): poe(y, baixo(BX[c]), t0 + c * 3 * b, 0.9); [poe(y, violao(m, 0.8), t0 + (c * 3 + k) * b, 0.35) for k in (1, 2) for m in AC[c]]
    fim_ = 48 * b; pulo = y[n(fim_ - 1.02): n(fim_ - 0.42)].copy(); y = y[: n(fim_ - 0.42)]; est = banda(ruido(0.03, 1), 500, 7000) * ad(0.03, 0.0005, 0.006) * 0.9
    for _ in range(4): y = np.concatenate([y, pulo]); poe(y, est, len(y) / SR - 0.60)
    return y


def moda():
    b = 60 / 72; y = zero(29); M = [(74, 1), (74, .5), (76, .5), (74, 1), (71, 1), (72, 1), (76, 1), (74, 2), (69, 1), (71, .5), (72, .5), (74, 1), (72, 1), (71, 3), (0, 1), (76, 1), (76, .5), (78, .5), (79, 1), (76, 1), (74, 1.5), (72, .5), (71, 2), (72, 1), (71, 1), (69, 1), (66, 1), (67, 3), (0, 1)]
    ter = {74: 71, 76: 72, 71: 67, 72: 69, 69: 66, 78: 74, 79: 76, 66: 62, 67: 62, 0: 0}; toca(y, M, 0, b, viola, 0.8, -12); toca(y, [(ter[m], d) for m, d in M], 0.012, b, viola, 0.6, -12)
    for c, (bx, ac) in enumerate(((43, (59, 62)), (48, (60, 64)), (50, (60, 66)), (43, (59, 62)), (48, (60, 64)), (43, (59, 62)), (50, (60, 66)), (43, (59, 62)))): poe(y, baixo(bx), c * 4 * b, 0.6); poe(y, baixo(bx + 7 if bx < 50 else bx - 5), (c * 4 + 2) * b, 0.45); [poe(y, violao(m), (c * 4 + k) * b, 0.25) for k in (1, 3) for m in ac]
    return y[: n(32 * b)]


def bolero():
    b = 60 / 88; y = zero(48); A = [(76, 1.5), (74, .5), (72, 1), (71, 1), (69, 1), (77, 2), (76, 1), (74, 1.5), (72, .5), (71, 1), (68, 1), (69, 3), (0, 1), (72, 1), (81, 2), (79, 1), (77, 1.5), (76, .5), (74, 2)]; F1 = [(74, 1), (77, 1), (83, 1), (81, 1), (80, 3), (0, 1)]; F2 = [(76, 1), (74, 1), (72, 1), (71, 1), (69, 4)]
    AC = [(45, (57, 60, 64)), (50, (57, 62, 65)), (40, (56, 59, 62)), (45, (57, 60, 64)), (41, (57, 60, 65)), (50, (57, 62, 65)), (47, (57, 62, 65)), (40, (56, 59, 62))]
    for v in range(2):
        t0 = v * 32 * b; toca(y, A + (F2 if v else F1), t0, b, trompete, 0.8, -12)
        for c, (bx, ac) in enumerate(AC):
            if v and c == 7: bx, ac = AC[0]
            p = t0 + c * 4 * b; [poe(y, baixo(m), p + q * b, g) for m, q, g in ((bx, 0, 0.8), (bx + 7, 2, 0.6), (bx, 3, 0.6))]; arp = (ac[0], ac[1], ac[2], ac[1], ac[2], ac[1], ac[2], ac[1]); [poe(y, violao(m, 1.0), p + k * b / 2, 0.42) for k, m in enumerate(arp)]
            for k in (0, 1, 1.33, 1.67, 2, 3): poe(y, banda(ruido(0.05, int(k * 9)), 4000, 11000) * ad(0.05, 0.008, 0.012), p + k * b, 0.16)
            for k, f in ((0, 330), (1.5, 420), (3, 330), (3.5, 420)): poe(y, modos(0.12, [f, f * 1.6], [0.04, 0.02]), p + k * b, 0.12)
    return y[: n(64 * b)]


def musica_radio():
    """Programação de uns dois minutos, com vinheta, chiado de AM e sinal que oscila."""
    vin = Path(__file__).resolve().parents[2] / "build/som/v_vinheta.wav"; P = [(norma(valsa()), 1.0), (norma(moda()), 1.5), (norma(bolero()), 1.5)]
    if vin.exists(): v = norma(le(vin)); P.insert(1, (sala(v, 1.0, 0.4), 0.6)); P[1] = (P[1][0], 1.0)
    T = sum(len(x) / SR + g for x, g in P); T = np.ceil(T); y = zero(T); p = 0.3
    for x, g in P: x = x * (0.16 / np.sqrt((x ** 2).mean())); poe(y, fim(x, 0.02, 0.05), p, 1, True); p += len(x) / SR + g
    from lacos import lento
    r = dado(3); y = satura(banda(y, 240, 3300, 4) * lento(T, 7, 0.3, 0.7), 1.8); y += banda(ruido(T, 9), 300, 3500) * 0.012 * (0.5 + lento(T, 10, 0.8))
    for k in range(int(T * 5)): poe(y, banda(ruido(0.01, k), 900, 6000) * ad(0.01, 0.0004, 0.0016), r.uniform(0, T), 0.5 * r.random() ** 3, True)
    return y


MUSICAS = {"mic_caixinha": (mic_caixinha, -24, 1, 0), "tema_menu": (tema_menu, -23, 1, 0), "musica_radio": (musica_radio, -22, 1, 1), "tema_fim": (tema_fim, -22, 0, 0), "assobio": (assobio, -25, 0, 0)}   # função, dB, laço?, abafa?
