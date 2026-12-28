"""Sons curtos do jogo. Cada função devolve a onda; SONS diz o volume (pico) e o grupo de cada id."""
from som import *


# ── interface: videocassete, papel, carimbo ───────────────────────
def clique(): y = zero(0.12); poe(y, modos(0.05, [1750, 3200, 5100], [0.005, 0.003, 0.002], [1, 0.6, 0.3]), 0.0, 0.7); poe(y, modos(0.08, [170, 330, 610], [0.016, 0.010, 0.006], [1, 0.6, 0.3], 3), 0.004, 0.9); poe(y, modos(0.05, [1500, 2900], [0.004, 0.003], [1, 0.5], 5), 0.052, 0.35); return y


def _papel(t, sem, dens=60, lo=1400, hi=9500):
    r = dado(sem); y = zero(t)
    for _ in range(int(dens * t)): d = r.uniform(0.008, 0.045); poe(y, banda(ruido(d + 0.02, int(r.integers(1e6))), r.uniform(lo, lo * 2), r.uniform(hi * 0.5, hi)) * ad(d + 0.02, d * 0.3, d * 0.4), r.uniform(0, t - d - 0.02), r.uniform(0.15, 1) ** 2)
    return y


def papel(): return env(_papel(0.42, 3, 80), [(0, 0.2), (0.08, 1), (0.30, 0.6), (0.42, 0)])
def papel_vira(): y = env(_papel(0.62, 7, 70), [(0, 0.1), (0.22, 1), (0.42, 0.7), (0.62, 0)]); poe(y, banda(ruido(0.3, 9), 500, 5000) * ad(0.3, 0.10, 0.05), 0.12, 0.35); poe(y, modos(0.1, [210, 420, 900], [0.02, 0.012, 0.006]), 0.47, 0.35); return y


def carimbo():
    y = zero(0.6); poe(y, modos(0.4, [62, 95, 150, 260, 480], [0.09, 0.07, 0.045, 0.025, 0.012], [1, 0.9, 0.6, 0.4, 0.2]), 0.02, 1.0); poe(y, banda(ruido(0.08, 4), 500, 5200) * ad(0.08, 0.001, 0.010), 0.02, 0.8); poe(y, modos(0.2, [390, 720, 1500, 2600], [0.03, 0.02, 0.012, 0.008], [0.5, 0.4, 0.3, 0.2], 2), 0.024, 0.35); poe(y, _papel(0.16, 8, 70), 0.20, 0.10); return sala(y, 0.5, 0.18)


def segura(): y = np.sin(varre(0.30, [(0, 520), (0.30, 640)])) * 0.25 + banda(ruido(0.30, 2), 1800, 5200) * 0.10; y = env(y, [(0, 0), (0.05, 1), (0.30, 0.0)]); poe(y, clique(), 0, 0.5); return y


def foto():
    y = zero(0.75); poe(y, modos(0.08, [900, 1700, 3100, 4600], [0.010, 0.007, 0.005, 0.003], [0.6, 1, 0.7, 0.4]), 0, 0.9); poe(y, banda(ruido(0.05, 3), 1500, 9000) * ad(0.05, 0.001, 0.007), 0, 0.8); poe(y, modos(0.08, [620, 1300, 2700], [0.012, 0.008, 0.004], [0.8, 1, 0.5], 4), 0.085, 0.8)
    q = varre(0.55, [(0, 60), (0.55, 90)]); poe(y, env(banda(serra(q, 30, 0.6), 700, 5200), [(0, 0.7), (0.4, 0.5), (0.55, 0)]), 0.16, 0.22); return y


def registra(): y = zero(1.5); poe(y, foto(), 0, 0.9); poe(y, modos(1.2, [440, 1108, 2230, 3710], [0.55, 0.36, 0.2, 0.1], [1, 0.5, 0.24, 0.1]), 0.30, 0.30); return sala(y, 0.9, 0.25)
def erro(): t = tempo(0.34); y = np.sign(np.sin(PI2 * 98 * t)) * 0.4 + np.sin(PI2 * 103.7 * t) * 0.6; return env(banda(y, 70, 1500), [(0, 0), (0.01, 1), (0.15, 0.9), (0.17, 0.1), (0.19, 0.9), (0.32, 0.8), (0.34, 0)])


def troca_cam():
    y = zero(0.34); e = banda(ruido(0.26, 11), 900, 8500); e *= 0.6 + 0.4 * np.sign(np.sin(PI2 * 57 * tempo(0.26))); poe(y, env(e, [(0, 1), (0.05, 0.7), (0.16, 0.35), (0.26, 0)]), 0.012, 0.55); poe(y, modos(0.07, [340, 820, 1900], [0.012, 0.008, 0.004], [1, 0.7, 0.4]), 0, 0.9); poe(y, np.sin(varre(0.2, [(0, 190), (0.2, 110)])) * ad(0.2, 0.004, 0.05), 0.01, 0.5); return y


def ferramenta(): y = zero(1.5); poe(y, clique(), 0, 0.8); e = banda(ruido(1.35, 13), 700, 7000) * (0.55 + 0.45 * banda(ruido(1.35, 14), 0, 12) * 6); poe(y, env(e, [(0, 0), (0.05, 1), (0.9, 0.5), (1.35, 0)]), 0.05, 0.28); poe(y, env(banda(serra(varre(1.35, [(0, 60), (1.35, 60)]), 14), 100, 1600), [(0, 0), (0.1, 1), (1.35, 0)]), 0.05, 0.25); poe(y, clique(), 1.36, 0.5); return y
def chiado(): return env(banda(ruido(0.9, 21), 600, 8200), [(0, 1), (0.6, 0.7), (0.9, 0)])


def impressora():
    y = zero(1.7); r = dado(5); p = 0.05
    for linha in range(3):
        d = r.uniform(0.34, 0.46); e = banda(ruido(d, 30 + linha), 1500, 6500) * (np.sin(PI2 * 62 * tempo(d)) > -0.1) * (r.random(n(d) // 260 + 1).repeat(260)[: n(d)] > 0.25); poe(y, e, p, 0.8); poe(y, banda(serra(varre(d, [(0, 210), (d, 240)]), 8), 200, 1800), p, 0.12); p += d; poe(y, modos(0.06, [240, 700, 1500], [0.015, 0.008, 0.004]), p, 0.6); p += 0.09
    return y


# ── guarita ───────────────────────────────────────────────────────
def cadeira(): y = norma(rangido(0.55, 18, 46, 4, ([240, 610, 1050, 1780, 2900], [0.05, 0.04, 0.03, 0.018, 0.01], [0.7, 1, 0.8, 0.5, 0.3])), 0.8); poe(y, modos(0.2, [70, 130], [0.05, 0.03]), 0.05, 0.3); return sala(y, 0.35, 0.2)
def madeira_range(): return sala(norma(rangido(1.1, 12, 42, 8)), 1.0, 0.45, 150, 3200)
def gaveta():
    """A gaveta da pia abrindo sozinha, devagar: madeira inchada, os talheres se mexendo, e o fim do curso."""
    y = zero(4.4); r = dado(190); a = banda(ruido(3.0, 191), 160, 1500) * (0.5 + 0.5 * np.clip(banda(ruido(3.0, 192), 0, 7) * 12, -1, 1)); poe(y, env(corpo(a, *MADEIRA, 0.2)[: len(a)], [(0, 0), (0.3, 0.7), (2.4, 1), (3.0, 0)]), 0.1, 0.22); poe(y, norma(rangido(2.6, 9, 30, 193)), 0.2, 0.40)
    for k in range(16): poe(y, modos(0.3, np.array([2300, 3900, 5600, 7800]) * r.uniform(0.8, 1.25), [0.05, 0.04, 0.025, 0.015], [1, 0.8, 0.5, 0.3], k), 0.5 + r.uniform(0, 2.5), 0.05 + 0.07 * r.random())
    poe(y, modos(0.4, [92, 170, 300, 560], [0.07, 0.05, 0.03, 0.02], [1, 0.8, 0.5, 0.3], 9), 3.0, 0.55); return sala(y, 0.9, 0.35, 150, 5200)


def radio_bip(): y = zero(0.42); poe(y, env(banda(ruido(0.40, 6), 500, 3400), [(0, 1), (0.03, 0.4), (0.33, 0.35), (0.40, 0)]), 0, 0.35); t = tempo(0.13); poe(y, env(np.sin(PI2 * 1180 * t) + 0.3 * np.sin(PI2 * 2360 * t), [(0, 0), (0.01, 1), (0.12, 1), (0.13, 0)]), 0.10, 0.5); return y
def radio_clique(): y = zero(0.25); poe(y, clique(), 0); poe(y, env(banda(ruido(0.2, 8), 300, 3200), [(0, 0), (0.02, 1), (0.2, 0)]), 0.02, 0.30); return y


def telefone_toque():
    """Campainha de telefone antigo: dois gongos e o martelo a 22 batidas por segundo."""
    y = zero(2.2); a = ([1190, 2385, 3410, 4735, 6100], [0.55, 0.38, 0.25, 0.16, 0.1], [1, 0.7, 0.5, 0.3, 0.15]); b = ([1415, 2840, 4050, 5470], [0.5, 0.34, 0.22, 0.14], [0.9, 0.6, 0.4, 0.25])
    for k in range(24): poe(y, modos(0.9, *(a if k % 2 == 0 else b), sem=k), k / 22.0, 0.30 + 0.05 * (k % 2))
    poe(y, modos(0.4, [160, 340], [0.03, 0.02]), 0, 0.3); return sala(y, 0.6, 0.18)


def telefone_gancho(): y = zero(0.5); [poe(y, modos(0.15, np.array([190, 420, 860, 1750, 3100]) * k, [0.03, 0.022, 0.014, 0.008, 0.004], [1, 0.8, 0.6, 0.4, 0.2], i), t0, v) for i, (t0, v, k) in enumerate(((0.0, 0.8, 1), (0.07, 0.45, 1.25), (0.20, 0.5, 0.9)))]; return sala(y, 0.35, 0.15)
def telefone_fim(): y = zero(1.5); [poe(y, env(np.sin(PI2 * 425 * tempo(0.24)) + 0.12 * np.sin(PI2 * 850 * tempo(0.24)), [(0, 0), (0.01, 1), (0.23, 1), (0.24, 0)]), 0.02 + 0.5 * k, 0.6) for k in range(3)]; return banda(y, 300, 3300)


def _ar(t, sem, dentro=True, perto=False):
    x = ruido(t, sem); y = banda(x, 420 if dentro else 260, 3600 if dentro else 2300, 2) + (banda(x, 1100, 1900, 2) if dentro else banda(x, 500, 950, 2)) * 0.9; y = env(y, [(0, 0), (t * (0.55 if dentro else 0.18), 1), (t * 0.8, 0.45), (t, 0)]); return y + (banda(ruido(t, sem + 9), 3000, 9000) * 0.2 * np.interp(tempo(t), [0, t * 0.5, t], [0, 1, 0]) if perto else 0)


def respiracao():
    y = zero(5.2); [poe(y, _ar(d, 40 + i, i % 2 == 0), t0, v) for i, (t0, d, v) in enumerate(((0.0, 1.0, 0.8), (1.15, 1.5, 1.0), (2.75, 0.9, 0.7), (3.75, 1.4, 0.9)))]; return banda(y, 300, 3400)


def respiracao_perto(): y = zero(3.4); poe(y, _ar(1.2, 61, True, True), 0, 0.9); poe(y, _ar(1.7, 62, False, True), 1.45, 1.0); g = garganta(1.4, [(0, 74), (1.4, 58)], 0.5, 0.2, VOGAIS["o"], 0.05, 6); poe(y, env(g / 4, [(0, 0), (0.4, 1), (1.4, 0)]), 1.55, 0.5); return y
def interfone_toque(): y = zero(1.3); [poe(y, env(satura(banda(serra(varre(0.42, [(0, 118), (0.42, 116)]), 40, 0.45), 380, 5200), 1.6), [(0, 0), (0.01, 1), (0.40, 0.95), (0.42, 0)]), t0, 0.7) for t0 in (0.0, 0.60)]; return sala(y, 0.35, 0.2)
def interfone_clique(): y = zero(0.6); poe(y, clique(), 0); poe(y, env(banda(ruido(0.5, 23), 500, 3000), [(0, 0), (0.03, 1), (0.35, 0.6), (0.5, 0)]), 0.03, 0.22); return y


def portao():
    """Portão de ferro: a dobradiça seca, o batente e a corrente."""
    y = zero(3.2); poe(y, norma(rangido(1.5, 16, 60, 21, METAL, 0.13, None, 0.5)), 0.05, 0.75); poe(y, modos(1.6, [165, 262, 431, 702, 1090, 1630, 2480, 3700], [0.5, 0.6, 0.5, 0.42, 0.3, 0.22, 0.14, 0.09], [0.7, 1, 0.9, 0.7, 0.5, 0.4, 0.25, 0.15], 3), 1.72, 0.55); poe(y, banda(ruido(0.2, 7), 600, 6000) * ad(0.2, 0.001, 0.02), 1.72, 0.6); r = dado(4)
    for k in range(12): poe(y, modos(0.25, np.array([1900, 3150, 4700, 6400]) * r.uniform(0.85, 1.2), [0.06, 0.05, 0.03, 0.02], [1, 0.8, 0.5, 0.3], k), 1.85 + 0.07 * k + r.uniform(0, 0.04), 0.13 * 0.86 ** k)
    return sala(y, 1.4, 0.35, 150, 5000)


def porta_van(): y = zero(2.3); m = banda(ruido(1.0, 31), 90, 900) * (0.6 + 0.4 * np.sin(PI2 * 19 * tempo(1.0))); poe(y, env(m, [(0, 0), (0.1, 0.7), (0.85, 1), (1.0, 0)]), 0.0, 0.5); poe(y, modos(0.8, [58, 92, 145, 238, 395, 720, 1450], [0.16, 0.14, 0.10, 0.08, 0.05, 0.03, 0.015], [1, 1, 0.8, 0.6, 0.45, 0.3, 0.2], 6), 0.98, 1.0); poe(y, banda(ruido(0.15, 32), 400, 5000) * ad(0.15, 0.001, 0.014), 0.98, 0.6); return longe(y, 3400, 1.2, 0.4)


def porta_guarita():
    y = zero(2.4); poe(y, _maca(0.45, 71), 0, 0.6); poe(y, norma(rangido(1.05, 10, 40, 33, MADEIRA, 0.15)), 0.42, 0.65); poe(y, modos(0.5, [72, 118, 190, 330, 610], [0.09, 0.07, 0.05, 0.03, 0.015], [1, 0.9, 0.6, 0.4, 0.2], 5), 1.60, 0.9); poe(y, banda(ruido(0.08, 6), 700, 5000) * ad(0.08, 0.001, 0.009), 1.60, 0.4); return sala(y, 0.5, 0.25)


def _maca(t, sem):
    r = dado(sem); y = norma(rangido(t, 14, 34, sem, ([620, 1240, 2050, 3300, 4800], [0.05, 0.045, 0.03, 0.02, 0.012], [0.8, 1, 0.8, 0.5, 0.3]), 0.3)); [poe(y, modos(0.12, np.array([880, 1710, 2950, 4700]) * r.uniform(0.9, 1.1), [0.02, 0.016, 0.010, 0.006], [1, 0.8, 0.6, 0.3], k), r.uniform(0, t), 0.35) for k in range(4)]; return y


def macaneta(): y = zero(3.2); poe(y, _maca(1.3, 72), 0.1, 0.7); poe(y, modos(0.2, [310, 680, 1450, 2900], [0.03, 0.02, 0.012, 0.006], [1, 0.9, 0.6, 0.3]), 1.45, 0.7); poe(y, _maca(0.8, 74), 2.1, 0.55); return sala(y, 0.5, 0.25)


def batida_vidro():
    """Três batidas de nó de dedo no vidro solto do caixilho."""
    y = zero(1.5); r = dado(9)
    for k, (t0, v) in enumerate(((0.0, 0.85), (0.27, 0.95), (0.52, 1.0))):
        poe(y, modos(0.5, np.array([118, 205, 412, 866, 1390, 2110, 3260, 4680]) * r.uniform(0.98, 1.02), [0.05, 0.06, 0.09, 0.07, 0.055, 0.04, 0.025, 0.015], [1, 0.9, 0.8, 0.6, 0.45, 0.35, 0.2, 0.12], k), t0, v)
        for j in range(5): poe(y, modos(0.06, [1700, 3500, 5200], [0.007, 0.005, 0.003], [1, 0.7, 0.4], j), t0 + 0.018 + 0.017 * j + r.uniform(0, 0.006), 0.22 * v * 0.7 ** j)
    return sala(y, 0.45, 0.3)


def luz_cai(): y = zero(2.4); poe(y, modos(0.4, [66, 120, 240, 610, 1500], [0.09, 0.06, 0.04, 0.02, 0.008], [1, 0.9, 0.6, 0.5, 0.3]), 0, 1.0); poe(y, banda(ruido(0.1, 2), 1000, 9000) * ad(0.1, 0.001, 0.012), 0, 0.5); poe(y, env(banda(serra(varre(1.8, [(0, 120), (0.5, 90), (1.8, 26)]), 12), 30, 900), [(0, 1), (0.7, 0.5), (1.8, 0)]), 0.02, 0.6); return sala(y, 0.8, 0.25)


def energia_volta():
    y = zero(2.4); poe(y, modos(0.3, [80, 150, 420, 1300], [0.07, 0.05, 0.02, 0.01], [1, 0.8, 0.5, 0.3]), 0, 0.9); r = dado(3)
    for t0 in (0.10, 0.24, 0.31, 0.52, 0.60, 0.88): poe(y, banda(ruido(0.05, int(t0 * 999)), 1500, 9000) * ad(0.05, 0.001, 0.008) + 0, t0, r.uniform(0.2, 0.5)); poe(y, env(serra(varre(0.07, [(0, 120), (0.07, 120)]), 20, 0.5), [(0, 0), (0.01, 1), (0.06, 1), (0.07, 0)]), t0, 0.25)
    poe(y, env(banda(serra(varre(1.4, [(0, 60), (0.3, 120), (1.4, 120)]), 14), 80, 2400), [(0, 0), (0.2, 0.7), (1.0, 0.4), (1.4, 0)]), 0.95, 0.35); return y


def parafuso():
    """A chave apertando o suporte da câmera: três voltas curtas de catraca, a última mais presa, e o rangido do metal."""
    y = zero(2.5); t = 0.05
    for v, (voltas, passo_) in enumerate(((9, 0.042), (8, 0.050), (6, 0.078))):
        for k in range(voltas): poe(y, modos(0.05, [2350 - 160 * v, 3900, 6100], [0.005, 0.003, 0.002], [1, 0.6, 0.3], 7 * v + k), t, 0.30 + 0.10 * (k % 2)); poe(y, modos(0.06, [310, 640], [0.010, 0.007], [1, 0.5], k), t + 0.002, 0.28); t += passo_ * (1 + 0.10 * np.sin(k * 1.7))
        t += 0.26
    poe(y, env(banda(serra(varre(0.42, [(0, 520), (0.42, 640)]), 5, 0.5), 700, 5200), [(0, 0), (0.06, 1), (0.30, 0.7), (0.42, 0)]), max(0.0, t - 0.62), 0.05); return sala(y, 0.35, 0.22)


def disjuntor_ok(): y = zero(0.35); poe(y, modos(0.2, [140, 290, 730, 1600, 3000], [0.04, 0.028, 0.016, 0.008, 0.004], [1, 0.9, 0.7, 0.4, 0.2]), 0, 1.0); poe(y, banda(ruido(0.04, 4), 1500, 9000) * ad(0.04, 0.0005, 0.005), 0, 0.5); return sala(y, 0.3, 0.2)


def disjuntor_erro():
    y = zero(1.0); poe(y, disjuntor_ok(), 0, 0.8); z = satura(serra(varre(0.55, [(0, 120), (0.55, 118)]), 34, 0.35), 2.5) * (0.5 + 0.5 * (np.repeat(dado(6).random(n(0.55) // 200 + 1), 200)[: n(0.55)] > 0.35)); poe(y, env(banda(z, 200, 8000), [(0, 1), (0.35, 0.7), (0.55, 0)]), 0.03, 0.6); [poe(y, banda(ruido(0.02, 90 + k), 3000, 12000) * ad(0.02, 0.0004, 0.003), 0.05 + 0.06 * k, 0.7 * 0.8 ** k) for k in range(8)]; return y


def quadro_abre(): y = zero(1.1); poe(y, modos(0.15, [520, 1150, 2300], [0.02, 0.014, 0.008]), 0, 0.5); poe(y, norma(rangido(0.65, 24, 80, 41, METAL, 0.12, None, 0.3)), 0.08, 0.5); poe(y, modos(0.5, [130, 215, 390, 760, 1400], [0.12, 0.12, 0.09, 0.06, 0.03], [1, 0.9, 0.7, 0.4, 0.2]), 0.75, 0.5); return sala(y, 0.5, 0.2)
def secretaria(): y = zero(1.6); poe(y, clique(), 0); poe(y, env(np.sin(PI2 * 1000 * tempo(0.5)), [(0, 0), (0.01, 1), (0.48, 1), (0.5, 0)]), 0.25, 0.35); m = banda(serra(varre(1.3, [(0, 50), (0.15, 95), (1.3, 95)]), 9), 100, 1500) * 0.3 + banda(ruido(1.3, 5), 1500, 6000) * 0.10; poe(y, env(m, [(0, 0), (0.1, 1), (1.0, 0.7), (1.3, 0)]), 0.05, 0.4); return y
def monitor_liga(): y = zero(2.2); poe(y, modos(0.2, [220, 600, 1500], [0.02, 0.014, 0.006]), 0, 0.8); poe(y, env(np.sin(varre(1.2, [(0, 118), (0.1, 60), (1.2, 60)])) + 0.5 * serra(varre(1.2, [(0, 120), (1.2, 120)]), 6), [(0, 0), (0.03, 1), (0.3, 0.35), (1.2, 0)]), 0.05, 0.8); e = banda(ruido(1.6, 12), 1200, 9000) * (0.4 + (np.repeat(dado(8).random(n(1.6) // 90 + 1), 90)[: n(1.6)] > 0.7)); poe(y, env(e, [(0, 0), (0.05, 1), (0.5, 0.3), (1.6, 0)]), 0.12, 0.25); return y
def lampada(): y = zero(0.9); poe(y, env(satura(serra(varre(0.5, [(0, 120), (0.5, 121)]), 30, 0.4), 2) * (np.repeat(dado(2).random(n(0.5) // 700 + 1), 700)[: n(0.5)] > 0.3), [(0, 0.6), (0.4, 1), (0.5, 0.8)]), 0, 0.3); poe(y, modos(0.3, [1900, 3300, 5200, 7600], [0.05, 0.035, 0.02, 0.012], [1, 0.8, 0.5, 0.3]), 0.5, 0.6); poe(y, banda(ruido(0.05, 6), 1500, 11000) * ad(0.05, 0.0005, 0.006), 0.5, 0.8); return y
def chave_cai(): y = zero(0.8); r = dado(12); [poe(y, modos(0.2, np.array([2300, 3650, 5200, 7400]) * r.uniform(0.85, 1.15), [0.05, 0.04, 0.025, 0.015], [1, 0.8, 0.5, 0.3], k), t0, v) for k, (t0, v) in enumerate(((0, 0.8), (0.09, 0.6), (0.15, 0.7), (0.24, 0.4), (0.29, 0.3), (0.36, 0.2)))]; return sala(y, 0.5, 0.2)


# ── casa e rua ────────────────────────────────────────────────────
def porta_casa(): y = zero(2.6); poe(y, norma(rangido(1.5, 8, 34, 52, MADEIRA, 0.14)), 0, 0.7); poe(y, modos(0.5, [58, 96, 160, 290, 520], [0.12, 0.09, 0.06, 0.035, 0.018], [1, 1, 0.7, 0.4, 0.2]), 1.6, 1.0); return longe(y, 2800, 1.6, 0.6)
def passos_rua(): y = zero(3.6); [poe(y, passo(200 + k, 0.7 + 0.1 * k, "pedra"), 0.1 + 0.62 * k, 0.55 + 0.12 * k) for k in range(5)]; return sala(y, 0.9, 0.3, 150, 4200)
def passo_molhado(): y = zero(1.7); poe(y, passo(301, 1, "molhado"), 0.0, 0.8); poe(y, passo(302, 1, "molhado"), 0.85, 1.0); return sala(y, 1.1, 0.4, 150, 5000)
def passos_mato(): y = zero(2.8); [poe(y, passo(320 + k, 0.8, "mato"), 0.05 + 0.55 * k + 0.05 * (k % 2), 0.7 + 0.08 * k) for k in range(4)]; return y
def passos_criancas(): y = zero(2.2); r = dado(33); [poe(y, tom(passo(340 + k, 0.7, "madeira", 0.5), 1.5), 0.02 + 0.158 * k + r.uniform(-0.012, 0.012), 0.8 - 0.05 * k) for k in range(10)]; return longe(y, 3000, 1.3, 0.5)
def correm(): y = zero(2.4); r = dado(34); [poe(y, passo(360 + k, 1.0), 0.02 + 0.235 * k + r.uniform(-0.02, 0.02), 1.0 - 0.07 * k) for k in range(9)]; return longe(y, 2600, 1.5, 0.5)


def crianca():
    """Uma risadinha, longe demais."""
    y = zero(1.9)
    for k in range(6): f = 430 - 14 * k; s = garganta(0.13, [(0, f * 1.12), (0.13, f * 0.9)], 0.8, 0.35, VOGAIS["i" if k % 3 else "e"], 0.01, k); poe(y, env(s, [(0, 0), (0.03, 1), (0.13, 0)]), 0.05 + 0.165 * k, 1 - 0.1 * k)
    return longe(y, 3600, 1.3, 0.34)


def cachorro():
    """Late longe e para de repente."""
    y = zero(4.4); r = dado(8)
    for k, t0 in enumerate((0.05, 0.42, 1.05, 1.40, 1.78, 2.45, 2.78)): f = r.uniform(0.94, 1.06); s = garganta(0.19, [(0, 330 * f), (0.035, 560 * f), (0.10, 430 * f), (0.19, 250 * f)], 1.0, 0.35, ((820, 160), (1500, 220), (2700, 300)), 0.04, 100 + k, 22); poe(y, env(satura(norma(s), 2.2), [(0, 0), (0.012, 1), (0.09, 0.7), (0.19, 0)]), t0, r.uniform(0.75, 1.0))
    return longe(y, 2200, 1.3, 0.30)


def grito_longe():
    """Homem gritando lá dentro da casa; corta no meio."""
    s = garganta(1.55, [(0, 190), (0.12, 420), (0.7, 470), (1.2, 400), (1.55, 330)], 1.0, 0.5, VOGAIS["a"], 0.035, 77, 34, 0.02); s = env(satura(norma(s), 3.0), [(0, 0), (0.05, 1), (1.40, 0.9), (1.46, 0.0), (1.55, 0)]); y = zero(4.0); poe(y, s, 0.05); poe(y, modos(0.5, [52, 84, 140], [0.12, 0.09, 0.05]), 1.50, 0.8); return longe(y, 2300, 2.2, 0.42)


def arrasta(): y = zero(3.0); r = dado(6); b = banda(ruido(2.7, 44), 60, 620) * (0.55 + 0.45 * np.clip(banda(ruido(2.7, 45), 0, 5) * 14, -1, 1)); poe(y, env(b, [(0, 0), (0.25, 1), (2.2, 0.8), (2.7, 0)]), 0, 0.8); poe(y, norma(rangido(2.5, 9, 26, 46)), 0.1, 0.45); poe(y, modos(0.4, [60, 100, 170], [0.1, 0.07, 0.04]), 2.55, 0.8); return longe(y, 2400, 1.5, 0.5)
def porta_arromba(): y = zero(2.2); [poe(y, modos(0.6, np.array([48, 78, 130, 230, 430, 900]) * k, [0.16, 0.13, 0.08, 0.05, 0.028, 0.014], [1, 1, 0.8, 0.6, 0.4, 0.3], i), t0, v) for i, (t0, v, k) in enumerate(((0.0, 0.7, 1.05), (0.62, 1.0, 1.0)))]; poe(y, banda(ruido(0.6, 47), 400, 6500) * ad(0.6, 0.001, 0.07), 0.62, 0.8); r = dado(7); [poe(y, modos(0.12, np.array([700, 1500, 2700]) * r.uniform(0.7, 1.4), [0.02, 0.012, 0.007], None, k), 0.70 + r.exponential(0.16), 0.3 * r.random()) for k in range(18)]; return longe(y, 3600, 1.4, 0.45)
def casa_acorda(): y = zero(5.0); [poe(y, norma(rangido(d, a, b, 80 + k)), t0, v) for k, (t0, d, a, b, v) in enumerate(((0.0, 1.2, 8, 30, 0.6), (1.1, 0.7, 14, 44, 0.45), (1.9, 1.6, 6, 22, 0.8), (3.3, 0.9, 12, 50, 0.5)))]; [poe(y, modos(0.6, [44, 70, 118, 200], [0.18, 0.12, 0.07, 0.04], None, k), t0, v) for k, (t0, v) in enumerate(((0.6, 0.6), (2.4, 0.9), (4.1, 0.5)))]; poe(y, env(banda(ruido(4.8, 5), 25, 95), [(0, 0), (2.4, 1), (4.8, 0)]), 0, 0.5); return sala(y, 2.2, 0.5, 60, 3000)


def onibus():
    """O ônibus que te deixa ali e vai embora."""
    t = 6.4; f = varre(t, [(0, 27), (1.2, 25), (2.3, 24), (3.0, 40), (3.8, 33), (4.6, 47), (6.4, 40)]); m = serra(f, 40, 0.55) * (1 + 0.25 * np.sin(f * 0.5)) + banda(ruido(t, 3), 60, 900) * 0.5; y = env(banda(m, 30, 1500), [(0, 0.2), (0.9, 0.8), (2.2, 0.75), (3.2, 1), (4.6, 0.5), (6.4, 0)]); poe(y, env(banda(ruido(0.9, 4), 1200, 7000), [(0, 0), (0.05, 1), (0.9, 0)]), 1.15, 0.6); poe(y, modos(0.4, [130, 260, 520], [0.06, 0.04, 0.02]), 2.35, 0.7); return sala(y, 1.0, 0.25, 60, 4000)


def van_chega():
    """A van branca da Véu encosta: pneu no paralelepípedo, freio, a catraca do freio de mão, e o motor morre com um tranco."""
    t = 6.0; f = varre(t, [(0, 58), (1.2, 50), (2.2, 34), (2.8, 26), (4.2, 26), (4.7, 17), (5.0, 7), (6.0, 6)]); m = serra(f, 36, 0.6) * (1 + 0.35 * np.sin(f * 0.5)) + banda(ruido(t, 61), 80, 1400) * 0.35; r = dado(62)
    y = env(banda(m, 35, 1900), [(0, 0.02), (1.2, 0.35), (2.2, 0.80), (2.9, 0.75), (4.3, 0.70), (4.75, 0.35), (5.0, 0), (6.0, 0)]); q = 0.3
    while q < 2.75: poe(y, modos(0.12, np.array([84, 160, 310, 640]) * r.uniform(0.85, 1.2), [0.035, 0.022, 0.012, 0.006], None, int(q * 100)), q, 0.55 * min(1, q / 2) * r.uniform(0.5, 1)); q += 0.05 + 0.035 * q
    poe(y, env(np.sin(varre(0.7, [(0, 1650), (0.7, 1480)])) + 0.4 * np.sin(varre(0.7, [(0, 2480), (0.7, 2230)])), [(0, 0), (0.25, 1), (0.6, 0.8), (0.7, 0)]), 2.05, 0.09); [poe(y, modos(0.05, [900, 1900, 3300], [0.008, 0.005, 0.003], None, k), 3.45 + 0.062 * k, 0.45) for k in range(5)]
    poe(y, modos(0.5, [42, 70, 120], [0.14, 0.10, 0.06]), 4.92, 0.9); return longe(y, 2600, 1.4, 0.45)


def sirene(): t = 5.0; q = varre(t, [(k * 0.625, 640 if k % 2 == 0 else 1180) for k in range(9)]); y = env(np.sin(q) + 0.35 * np.sin(2 * q) + 0.2 * np.sin(3 * q), [(0, 0), (0.8, 0.8), (3.4, 1), (5.0, 0)]); return longe(satura(y, 1.4), 2600, 1.8, 0.65)
def sino(): return longe(modos(6.5, np.array([0.5, 1.0, 1.19, 1.5, 2.0, 2.51, 3.02, 4.1]) * 288, [3.2, 2.6, 1.9, 1.5, 1.2, 0.8, 0.55, 0.35], [0.6, 1, 0.5, 0.45, 0.6, 0.3, 0.2, 0.12]), 2400, 2.6, 0.55)
def relogio_para(): y = zero(4.2); [poe(y, _tique(k % 2), 0.05 + 0.52 * k + 0.05 * max(0, k - 3) ** 1.7, 0.9) for k in range(6)]; return sala(y, 0.9, 0.35)
def _tique(alto=True): k = 1.0 if alto else 0.84; return modos(0.12, np.array([620, 1240, 2150, 3900]) * k, [0.022, 0.016, 0.009, 0.005], [0.8, 1, 0.6, 0.3]) + 0.4 * modos(0.12, [150, 260], [0.03, 0.02])


def _piu(t, f0, f1, sem=0, vib=0): q = varre(t, [(0, f0), (t * 0.4, f1), (t, f0 * 0.9)]) + (0.9 * np.sin(PI2 * vib * tempo(t)) if vib else 0); return env(np.sin(q) + 0.12 * np.sin(2 * q), [(0, 0), (t * 0.2, 1), (t * 0.7, 0.8), (t, 0)])


def _bando(y, sem, quantos, circ=False):
    r = dado(sem); T = len(y) / SR
    for k in range(quantos):
        t0 = r.uniform(0, T - (0 if circ else 1.0)); f = r.uniform(2400, 4900); v = r.uniform(0.15, 1) ** 1.6; m = r.integers(2, 6); d = r.uniform(0.05, 0.13)
        for j in range(m): poe(y, _piu(d, f * r.uniform(0.9, 1.1), f * r.uniform(1.05, 1.5), 0, r.choice([0, 28, 45])), t0 + j * d * r.uniform(1.25, 1.9), v, circ)
    return y


def passarinhos(): return longe(_bando(zero(4.2), 5, 13), 7000, 1.2, 0.35)


def sol_nasce():
    """O alívio: um acorde aberto que clareia devagar, e os primeiros passarinhos."""
    t = 7.0; y = zero(t); q = tempo(t)
    for i, m in enumerate((38, 50, 57, 62, 66, 69, 74)): f = nota(m); s = sum(np.sin(PI2 * f * k * (1 + 0.0009 * d) * q + d) / k ** 1.7 for k in (1, 2, 3, 4) for d in (-1, 0, 1)); y += env(s, [(0, 0), (1.2 + 0.35 * i, 0.12), (3.6, 0.10), (t, 0)])
    return sala(poe(y, _bando(zero(4.5), 8, 9), 2.2, 0.10), 2.6, 0.45, 100, 6500)


# ── cenas ────────────────────────────────────────────────────────
def _cacho(t, ms, sem=1, treme=9.0, h=22, abre=0.012):
    """Cordas em cacho: notas vizinhas, arco nervoso."""
    r = dado(sem); q = tempo(t); y = zero(t)
    for m in ms:
        for _ in range(2): f = nota(m) * (1 + r.normal(0, abre)); y += serra(PI2 * f * q + 2.2 * np.sin(PI2 * r.uniform(4.6, 6.4) * q + r.uniform(0, 6)) * 0.6 + r.uniform(0, 6), h, 0.8)
    return banda(y * (0.75 + 0.25 * np.sin(PI2 * treme * q)) + banda(r.normal(0, 1, n(t)), 1500, 7000) * 0.4, 160, 7500)


def _grave(t=1.8, f0=88, f1=27): return np.sin(varre(t, [(0, f0), (t * 0.35, f1 * 1.3), (t, f1)])) * ad(t, 0.004, t * 0.32)
def _chupa(t, sem=3, lo=600, hi=8000): return env(banda(ruido(t, sem), lo, hi), [(0, 0), (t * 0.7, 0.18), (t * 0.985, 1), (t, 0)])
def relance():
    """Ela aparece por um instante: um sopro grave que cresce e passa, sem batida nenhuma."""
    t = 2.6; q = tempo(t); y = env(banda(ruido(t, 5), 120, 900), [(0, 0), (0.9, 0.7), (1.3, 1), (t, 0)]) * 0.35
    for f, d in ((55.0, 0.0), (58.3, 1.1), (110.4, 2.0)): y += env(np.sin(PI2 * f * q + d), [(0, 0), (1.1, 1), (t, 0)]) * 0.22
    return sala(y, 1.6, 0.4, 40, 2400)
def tensao_baixa(): y = zero(5.0); q = tempo(5.0); [poe(y, env(np.sin(PI2 * f * q + 0.7 * np.sin(PI2 * 0.6 * q)), [(0, 0), (2.0, 1), (5.0, 0)]), 0, v) for f, v in ((41.2, 1), (43.65, 0.9), (61.7, 0.5), (123.5, 0.18), (130.8, 0.16))]; poe(y, env(banda(ruido(5.0, 5), 60, 380), [(0, 0), (2.2, 1), (5, 0)]), 0, 0.35); return sala(y, 1.6, 0.35, 30, 1600)
def hora_morta(): y = zero(4.2); poe(y, _chupa(1.5, 17, 80, 2400), 0, 0.6); poe(y, _grave(2.4, 74, 24), 1.5, 1.0); poe(y, modos(2.4, np.array([1, 1.19, 1.5, 2.0, 2.74]) * 98, [1.4, 1.0, 0.8, 0.6, 0.3], [1, 0.6, 0.5, 0.5, 0.2]), 1.5, 0.35); return sala(y, 1.6, 0.35, 30, 2600)


# ── a derrota e a câmera fantasma ────────────────────────────────
def cai_mesa():
    """O rosto batendo na mesa: osso na madeira, a mesa inteira responde, a caneca pula e assenta."""
    y = zero(2.6); poe(y, modos(0.7, [46, 71, 108, 164, 262, 430], [0.13, 0.11, 0.08, 0.05, 0.03, 0.016], [1, 1, 0.8, 0.5, 0.3, 0.16], 3), 0.02, 1.0); poe(y, banda(ruido(0.12, 40), 250, 3000) * ad(0.12, 0.001, 0.016), 0.02, 0.45); poe(y, modos(0.4, [58, 96, 150], [0.09, 0.06, 0.04], [1, 0.7, 0.4], 4), 0.15, 0.30); r = dado(41); p = 0.10; v = 0.34
    for k in range(9): poe(y, modos(0.25, np.array([1820, 2960, 4410, 6100]) * r.uniform(0.97, 1.03), [0.050, 0.036, 0.022, 0.012], [1, 0.7, 0.4, 0.2], k) + modos(0.25, [240, 520], [0.012, 0.008], [0.5, 0.4], k), p, v); p += 0.16 * 0.78 ** k; v *= 0.80
    poe(y, banda(ruido(0.9, 42), 300, 2600) * ad(0.9, 0.05, 0.22), 0.06, 0.10); return sala(y, 0.6, 0.20)


def porta_devagar():
    """A porta da guarita abrindo devagar, atrás de você: a dobradiça estala, geme e para."""
    y = zero(4.6); poe(y, norma(rangido(3.4, 5, 24, 44, MADEIRA, 0.24, lambda u: 0.15 + 0.85 * np.sin(np.pi * u) ** 0.8)), 0.30, 0.62); poe(y, norma(rangido(1.3, 30, 74, 45, METAL, 0.10, None, 0.4)), 1.7, 0.22); poe(y, _maca(0.35, 46), 0.0, 0.35); poe(y, modos(0.4, [66, 110, 190], [0.09, 0.06, 0.03], [1, 0.7, 0.4], 6), 3.75, 0.45); poe(y, env(banda(ruido(3.6, 47), 120, 700), [(0, 0), (1.6, 1), (3.6, 0.2)]), 0.8, 0.16); return sala(y, 0.6, 0.28)


def desmaia():
    """O ouvido apitando depois da pancada, e o coração, cada vez mais devagar."""
    t = 11.0; q = tempo(t); y = np.sin(PI2 * 3140 * q + 0.5 * np.sin(PI2 * 0.7 * q)) * np.exp(-q / 2.6) * 0.16 + np.sin(PI2 * 4710 * q) * np.exp(-q / 1.4) * 0.05; y += env(banda(ruido(t, 48), 60, 420), [(0, 1), (2.5, 0.5), (t, 0.2)]) * 0.30; p = 0.5; d = 0.86
    for k in range(9):
        for a, v, f in ((0.0, 1.0, 1.0), (0.24, 0.66, 1.25)): poe(y, modos(0.4, np.array([38, 55, 82, 124, 178]) * f, [0.09, 0.07, 0.05, 0.036, 0.024], [1, 0.8, 0.55, 0.50, 0.32], k), p + a, 0.85 * v * 0.95 ** k)
        p += d; d *= 1.055
    return env(y, [(0, 0), (0.02, 1), (t - 2.0, 0.9), (t, 0)])


def fant_liga():
    """A lente fantasma acordando: o circuito sobe, a imagem suga o ar, e alguém solta a respiração do outro lado."""
    y = zero(2.4); poe(y, clique(), 0, 0.7); f = varre(1.5, [(0, 46), (0.9, 190), (1.5, 214)]); poe(y, env(banda(serra(f, 22, 0.9), 90, 2600), [(0, 0), (0.7, 0.8), (1.1, 1), (1.5, 0)]), 0.04, 0.30); a = banda(ruido(1.2, 50), 700, 5200) * ad(1.2, 0.004, 0.32); poe(y, a[::-1], 0.05, 0.26); poe(y, _ar(1.1, 51, False, True), 1.15, 0.30); poe(y, modos(0.9, [1480, 2217, 3322], [0.4, 0.26, 0.16], [0.5, 0.3, 0.2], 7), 1.1, 0.10); return sala(y, 1.6, 0.35)


def caixa_voz(i):
    """Alguém começa a dizer uma coisa na Escuta, e a estação passa."""
    r = dado(500 + i); d = r.uniform(0.7, 1.2); y = zero(d + 0.25); q = 0.05; f = (118, 205, 96, 260)[i]
    while q < d:
        s = r.uniform(0.07, 0.16); g = norma(garganta(s, [(0, f * r.uniform(0.9, 1.1)), (s, f * r.uniform(0.8, 1.15))], 1, 0.25, VOGAIS["aeiou"[int(r.integers(0, 5))]], 0.03, 510 + int(q * 99))); poe(y, g * np.sin(np.pi * np.arange(len(g)) / len(g)) ** 0.5, q, 0.8); q += s * r.uniform(0.7, 1.1)
    y = banda(y, 430, 2600) + banda(ruido(len(y) / SR, 520 + i), 700, 5000)[:len(y)] * 0.05; poe(y, banda(ruido(0.06, 530 + i), 900, 6000) * ad(0.06, 0.001, 0.02), d, 1.2); return y


SONS = {
    "clique": (clique, 0.42), "papel": (papel, 0.45), "papel_vira": (papel_vira, 0.5), "carimbo": (carimbo, 0.85), "parafuso": (parafuso, 0.5), "segura": (segura, 0.25), "registra": (registra, 0.7), "erro": (erro, 0.5), "foto": (foto, 0.6), "troca_cam": (troca_cam, 0.45), "ferramenta": (ferramenta, 0.5), "chiado": (chiado, 0.4), "impressora": (impressora, 0.4),
    "cadeira": (cadeira, 0.5), "madeira_range": (madeira_range, 0.6), "gaveta": (gaveta, 0.6), "radio_bip": (radio_bip, 0.45), "radio_clique": (radio_clique, 0.5), "telefone_toque": (telefone_toque, 0.75), "telefone_gancho": (telefone_gancho, 0.6), "telefone_fim": (telefone_fim, 0.35), "respiracao": (respiracao, 0.7), "respiracao_perto": (respiracao_perto, 0.85), "interfone_toque": (interfone_toque, 0.7), "interfone_clique": (interfone_clique, 0.5),
    "portao": (portao, 0.75), "porta_van": (porta_van, 0.8), "van_chega": (van_chega, 0.75), "porta_guarita": (porta_guarita, 0.85), "macaneta": (macaneta, 0.75), "batida_vidro": (batida_vidro, 0.9), "luz_cai": (luz_cai, 0.9), "energia_volta": (energia_volta, 0.7), "disjuntor_ok": (disjuntor_ok, 0.75), "disjuntor_erro": (disjuntor_erro, 0.75), "quadro_abre": (quadro_abre, 0.6), "secretaria": (secretaria, 0.5), "monitor_liga": (monitor_liga, 0.65), "lampada": (lampada, 0.7), "chave_cai": (chave_cai, 0.5),
    "porta_casa": (porta_casa, 0.75), "passos_rua": (passos_rua, 0.6), "passo_molhado": (passo_molhado, 0.75), "passos_mato": (passos_mato, 0.6), "passos_criancas": (passos_criancas, 0.6), "correm": (correm, 0.75), "crianca": (crianca, 0.5), "cachorro": (cachorro, 0.5), "grito_longe": (grito_longe, 0.7), "arrasta": (arrasta, 0.8), "porta_arromba": (porta_arromba, 0.9), "casa_acorda": (casa_acorda, 0.8), "onibus": (onibus, 0.7), "sirene": (sirene, 0.6), "sino": (sino, 0.55), "relogio_para": (relogio_para, 0.6), "passarinhos": (passarinhos, 0.35), "sol_nasce": (sol_nasce, 0.6),
    **{"caixa_voz_%d" % i: ((lambda i=i: caixa_voz(i)), 0.55) for i in range(4)},
    "relance": (relance, 0.5), "tensao_baixa": (tensao_baixa, 0.7), "hora_morta": (hora_morta, 0.85),
    "cai_mesa": (cai_mesa, 0.9), "porta_devagar": (porta_devagar, 0.7), "desmaia": (desmaia, 0.6), "fant_liga": (fant_liga, 0.5),
}
