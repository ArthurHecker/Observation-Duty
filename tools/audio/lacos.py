"""Sons contínuos. Tudo dá a volta: filtros circulares, ondas com número inteiro de ciclos e eventos que passam do fim para o começo.
LACOS = {id: (função, volume médio em dB, abafa com o microfone?)}"""
from som import *
from efeitos import _bando, _tique


def lento(t, sem, hz=0.4, piso=0.0):
    """Curva lenta e periódica entre piso e 1 (vento, sopro)."""
    x = banda(ruido(t, sem), 0, hz, 2); x = (x - x.min()) / (x.max() - x.min() + 1e-9); return piso + (1 - piso) * x


def seno(t, hz, fase=0.0): return np.sin(PI2 * round(hz * t) / t * tempo(t) + fase)
def cordas(t, m, h=10, q=1.0, sem=1):
    r = dado(sem); return sum(sum(seno(t, nota(m) * k * (1 + d), r.uniform(0, 6)) / k ** q for k in range(1, h + 1)) for d in (-0.0035, 0.0, 0.0042)) / 3


def grilos(y, sem, f=4200, v=0.05, cada=0.9):
    r = dado(sem); T = len(y) / SR; p = 0.0
    while p < T:
        for j in range(3): d = 0.028; q = tempo(d); poe(y, np.sin(PI2 * f * q) * np.sin(np.pi * q / d), p + j * 0.046, v * r.uniform(0.6, 1), True)
        p += cada * r.uniform(0.75, 1.4)
    return y


def vento(t, sem, lo=110, hi=620): return banda(ruido(t, sem), lo, hi) * lento(t, sem + 1, 0.25, 0.25) + banda(ruido(t, sem + 2), hi, hi * 2.4) * lento(t, sem + 3, 0.3) ** 2 * 0.5


def amb_guarita():
    t = 22.0; y = vento(t, 3) * 1.6; y += 0.05 * seno(t, 60) + 0.045 * seno(t, 120) + 0.018 * seno(t, 180) + 0.010 * seno(t, 240) + banda(ruido(t, 8), 900, 5200) * 0.018
    grilos(y, 4, 4150, 0.035, 1.1); poe(y, norma(rangido(0.5, 14, 30, 31), 0.05), 13.2, 1, True); return y


def mic_casa():
    t = 24.0; y = banda(ruido(t, 11), 30, 240) * lento(t, 12, 0.2, 0.5) * 1.2 + banda(ruido(t, 13), 300, 2600) * 0.05 + 0.02 * seno(t, 60) + 0.012 * seno(t, 120)
    for p, s, v in ((3.1, 41, 0.20), (9.4, 42, 0.13), (17.7, 43, 0.24)): poe(y, sala(norma(rangido(0.8, 9, 34, s)), 1.2, 0.5, 120, 2600), p, v, True)
    for p, v in ((6.3, 0.16), (14.9, 0.10), (21.0, 0.13)): poe(y, longe(modos(0.5, [58, 92, 150], [0.12, 0.09, 0.05], None, int(p)), 900, 1.4, 0.6), p, v, True)
    return y


def mic_fora():
    t = 20.0; y = vento(t, 21, 90, 700) * 2.4 + banda(ruido(t, 24), 1800, 7500) * lento(t, 25, 0.6) ** 3 * 0.45; grilos(y, 5, 4300, 0.13, 0.75); grilos(y, 6, 3650, 0.07, 1.2)
    r = dado(9)
    for k in range(7): poe(y, longe(env(np.sin(varre(0.16, [(0, 420), (0.16, 640)])) * (0.6 + 0.4 * np.sin(PI2 * 34 * tempo(0.16))), [(0, 0), (0.03, 1), (0.16, 0)]), 1800, 1.0, 0.5), r.uniform(0, t), 0.07, True)
    return y


def mic_limpeza():
    t = 14.0; y = banda(ruido(t, 30), 40, 300) * 0.25
    for k, f in enumerate((79, 88, 94, 101)): y += banda(reza(t, f, 60 + k, 3.0 + 0.25 * k, 0.8), 70, 1900) * (0.16 if k else 0.24)
    y = sala(y, 1.6, 0.6, 80, 2600, circ=True); r = dado(31)
    for k in range(15): d = r.uniform(0.35, 0.55); poe(y, banda(ruido(d, 70 + k), 900, 5200) * np.sin(np.pi * tempo(d) / d) ** 1.5, k * t / 15 + r.uniform(-0.05, 0.05), 0.11, True)
    for p in (1.7, 2.4, 6.6, 7.3, 8.0, 12.1): poe(y, passo(int(p * 10), 0.6), p, 0.35, True)
    return y


def mic_mastiga():
    t = 7.4; y = banda(ruido(t, 40), 60, 500) * 0.10; r = dado(41); p = 0.0; k = 0
    while p < t - 0.35:
        d = r.uniform(0.16, 0.26); f = varre(d, [(0, r.uniform(500, 900)), (d * 0.5, r.uniform(1300, 2300)), (d, 700)]); m = banda(ruido(d, 80 + k), 350, 4200) * (0.6 + 0.4 * np.sin(f)); poe(y, m * np.sin(np.pi * tempo(d) / d), p, 0.55, True)
        for _ in range(int(r.integers(4, 11))): poe(y, modos(0.03, [r.uniform(700, 1500), r.uniform(1800, 3600)], [0.006, 0.004]), p + r.uniform(0, d), 0.30 * r.random(), True)
        if k % 6 == 5: g = garganta(0.5, [(0, 88), (0.5, 72)], 0.8, 0.1, VOGAIS["u"], 0.05, k); poe(y, env(norma(g), [(0, 0), (0.1, 1), (0.5, 0)]), p + 0.2, 0.28, True)
        p += r.uniform(0.46, 0.68); k += 1
    return sala(y, 0.8, 0.3, 150, 3600, circ=True)


def mic_passos():
    t = 12.5; y = banda(ruido(t, 50), 40, 260) * 0.12; r = dado(51); p = 0.3
    for bloco, qt in ((0, 7), (1, 5)):
        for k in range(qt): poe(y, passo(400 + bloco * 20 + k, 0.55 + 0.09 * k, "madeira", 0.9), p, 1.0, True); p += r.uniform(0.62, 0.78)
        p += 2.3
    poe(y, norma(rangido(1.0, 7, 22, 52), 0.35), 5.6, 1, True); return sala(y, 1.3, 0.4, 80, 2400, circ=True)


def mic_poco():
    t = 16.0; y = banda(ruido(t, 55), 25, 130) * 0.5
    for p in (0.0, 8.0): poe(y, env(banda(ruido(3.0, int(p) + 56), 160, 780), [(0, 0), (1.9, 1), (3.0, 0)]), p, 1.0, True); poe(y, env(banda(ruido(4.2, int(p) + 57), 90, 460) + norma(garganta(4.2, [(0, 47), (4.2, 38)], 0.8, 0.2, VOGAIS["o"], 0.05, 5)) * 0.16, [(0, 0), (0.8, 1), (4.2, 0)]), p + 3.4, 1.2, True)
    r = dado(58)
    for k in range(5): f = r.uniform(700, 1150); poe(y, np.sin(varre(0.10, [(0, f), (0.1, f * 1.7)])) * ad(0.10, 0.002, 0.025), r.uniform(0, t), 0.30, True)
    return sala(y, 2.8, 0.7, 40, 1900, circ=True)


def mic_range():
    t = 6.4; y = banda(ruido(t, 60), 40, 280) * 0.10
    for p, s, a, b, v in ((0.1, 61, 14, 46, 0.8), (1.7, 62, 20, 58, 0.55), (3.3, 63, 13, 44, 0.85), (4.9, 64, 19, 60, 0.5)): poe(y, norma(rangido(1.0, a, b, s)), p, v, True); poe(y, modos(0.3, [64, 105, 180], [0.08, 0.05, 0.03]), p + 0.95, 0.30, True)
    return sala(y, 0.9, 0.35, 100, 3200, circ=True)


def mic_corda():
    """O balanço do jardim: a corda seca roçando o galho, para lá e para cá, no peso de uma criança."""
    t = 5.6; y = banda(ruido(t, 150), 60, 500) * 0.08 * (0.6 + 0.4 * seno(t, 2 / 5.6)); r = dado(151)
    for k, p in enumerate((0.05, 1.45, 2.85, 4.25)):
        poe(y, norma(rangido(1.05, 11 + 3 * (k % 2), 40 + 9 * (k % 2), 152 + k)), p, 0.70 if k % 2 else 0.88, True); f = banda(ruido(1.1, 156 + k), 500, 2600) * np.sin(np.pi * tempo(1.1) / 1.1) ** 2; poe(y, f, p, 0.16, True)
    return sala(y, 0.6, 0.16, 120, 3600, circ=True)


def mic_corrente():
    """A lâmpada do Corredor balançando no gancho de ferro seco, um rangido para cada lado."""
    t = 5.6; y = banda(ruido(t, 160), 40, 300) * 0.06
    for k, p in enumerate((0.05, 1.45, 2.85, 4.25)): poe(y, norma(rangido(0.95, 22 + 5 * (k % 2), 88 + 16 * (k % 2), 161 + k, METAL, 0.10, None, 0.5)), p, 0.62 if k % 2 else 0.80, True); poe(y, modos(0.5, np.array([610, 1240, 2130, 3350]) * (1.0 if k % 2 else 1.09), [0.12, 0.09, 0.05, 0.03], [0.8, 1, 0.5, 0.3], k), p + 1.02, 0.16, True)
    return sala(y, 0.8, 0.30, 200, 4600, circ=True)


def mic_unhas():
    """Unhas no assoalho, embaixo da cama: puxam devagar, param, e batem uma por uma."""
    t = 9.0; y = banda(ruido(t, 170), 40, 260) * 0.07; r = dado(171)
    for p, d in ((0.4, 1.5), (4.1, 2.0)):
        for f in range(4): q = tempo(d); a = banda(ruido(d, 172 + f + int(p)), 1300 + 260 * f, 5200) * (0.45 + 0.55 * np.abs(np.sin(PI2 * (17 + 2.3 * f) * q + f))); poe(y, env(corpo(a, *MADEIRA, 0.12)[: len(a)] * 0.5 + a * 0.6, [(0, 0), (0.12, 1), (d * 0.8, 0.7), (d, 0)]), p + 0.05 * f, 0.34, True)
    for k in range(5): poe(y, modos(0.12, [520, 1180, 2350, 3900], [0.018, 0.012, 0.007, 0.004], [1, 0.8, 0.5, 0.3], k), 7.0 + 0.17 * k + r.uniform(0, 0.02), 0.55 - 0.05 * k, True)
    return sala(y, 0.7, 0.35, 150, 5200, circ=True)


def mic_cavalinho():
    """O cavalinho de pau: dois arcos no assoalho, leves e rápidos demais."""
    t = 6.8; y = banda(ruido(t, 180), 40, 260) * 0.07
    for k in range(8): poe(y, norma(rangido(0.55, 26, 74 + 8 * (k % 2), 181 + k)), 0.05 + 0.85 * k, 0.60 if k % 2 else 0.42, True); poe(y, modos(0.2, [118, 205, 390], [0.05, 0.03, 0.018], [1, 0.7, 0.4], k), 0.62 + 0.85 * k, 0.42, True)
    return sala(y, 0.8, 0.35, 90, 3400, circ=True)


def mic_relogio():
    """Um relógio parado há quarenta dias. Tique-taque certo, depois com pressa, e um buraco."""
    t = 12.0; y = banda(ruido(t, 65), 40, 260) * 0.05; p = 0.0; k = 0
    while p < 9.6: poe(y, _tique(k % 2), p, 0.8, True); p += 0.5 if p < 4 else max(0.17, 0.5 - (p - 4) * 0.09); k += 1
    poe(y, _tique(False), 11.2, 0.5, True); return sala(y, 1.0, 0.35, 120, 4000, circ=True)


def passos_equipe():
    t = 8.0; y = banda(ruido(t, 70), 1800, 6500) * lento(t, 71, 3.0) ** 2 * 0.06
    for q in range(4):
        for k in range(14): poe(y, passo(500 + q * 20 + k, 0.7, "madeira", 0.3), k * t / 14 + 0.13 * q + dado(q * 50 + k).normal(0, 0.02), 0.6 - 0.08 * q, True)
    return sala(y, 1.0, 0.4, 70, 2600, circ=True)


def chuva():
    t = 10.0; y = banda(ruido(t, 75), 1200, 9500) * lento(t, 76, 0.4, 0.75) * 0.35 + banda(ruido(t, 77), 200, 1200) * 0.12; r = dado(78)
    for k in range(420): poe(y, modos(0.05, [r.uniform(600, 1500), r.uniform(1800, 4200)], [0.007, 0.004]), r.uniform(0, t), 0.34 * r.random() ** 3, True)
    return y


def dia():
    t = 18.0; y = banda(ruido(t, 80), 150, 1400) * lento(t, 81, 0.3, 0.3) * 0.20; y += banda(ruido(t, 82), 4600, 5600) * lento(t, 83, 0.2) ** 2 * (0.7 + 0.3 * seno(t, 46)) * 0.16
    return sala(_bando(y, 84, 26, True), 1.0, 0.25, 300, 7000, circ=True)


def fita_acelerada():
    t = 4.0; y = banda(ruido(t, 90), 900, 6000) * (0.6 + 0.4 * seno(t, 27)) * 0.35; r = dado(91)
    for k in range(34): d = r.uniform(0.05, 0.12); f = r.uniform(420, 900); poe(y, norma(garganta(d, [(0, f), (d, f * r.uniform(0.7, 1.4))], 1, 0.2, VOGAIS["aeiou"[k % 5]], 0.02, k)) * np.sin(np.pi * tempo(d) / d), r.uniform(0, t), 0.6, True)
    return banda(y + 0.10 * seno(t, 190), 200, 6500)


def chiado_radio():
    t = 6.0; y = banda(ruido(t, 95), 300, 3500) * (0.6 + 0.4 * lento(t, 96, 2.0)); f = 1350 + 260 * np.sin(PI2 * tempo(t) / t); fase = PI2 * np.cumsum(f) / SR; y += 0.05 * np.sin(fase * round(fase[-1] / PI2) * PI2 / fase[-1]); r = dado(97)
    for k in range(40): poe(y, banda(ruido(0.012, k), 800, 6000) * ad(0.012, 0.0004, 0.002), r.uniform(0, t), 3.0 * r.random() ** 2, True)
    return y


def caixa_varre():
    """A Escuta sem ninguém: um pedaço de estação atrás do outro. Chiado, um apito, meia nota de música, meia sílaba."""
    t = 9.0; r = dado(131); y = banda(ruido(t, 130), 350, 5200) * 0.16; q = 0.0; k = 0
    while q < t - 0.05:
        d = min(r.uniform(0.10, 0.19), t - q); e = np.minimum(1, np.minimum(tempo(d), d - tempo(d)) / 0.006); tipo = r.integers(0, 6)
        if tipo <= 1: x = banda(ruido(d, 200 + k), 500, r.uniform(1800, 5000)) * r.uniform(0.3, 0.7)
        elif tipo == 2: f = r.uniform(500, 2300); x = np.sin(PI2 * (f + r.uniform(-500, 500) * tempo(d)) * tempo(d)) * 0.22
        elif tipo == 3: x = sum(np.sin(PI2 * 220 * 2 ** (m / 12) * tempo(d)) * 0.16 for m in (r.integers(0, 12), r.integers(7, 19), r.integers(12, 24)))
        else: f = r.uniform(110, 230); x = banda(norma(garganta(d, [(0, f), (d, f * r.uniform(0.85, 1.2))], 1, 0.25, VOGAIS["aeiou"[int(r.integers(0, 5))]], 0.03, 300 + k)), 420, 2700) * r.uniform(0.35, 0.6)
        m = min(len(x), len(e)); poe(y, x[:m] * np.clip(e[:m], 0, 1), q, 1.0, True); poe(y, banda(ruido(0.022, 400 + k), 900, 6000) * ad(0.022, 0.0005, 0.005), q, 0.8, True); q += d; k += 1
    return banda(y, 260, 5600)


def tensao():
    t = 16.0; y = sum(cordas(t, m, 9, 1.1, k) * v for k, (m, v) in enumerate(((26, 1.0), (38, 0.8), (39, 0.55), (45, 0.4)))); return sala(banda(y, 30, 800, 2) * lento(t, 5, 0.25, 0.55) + banda(ruido(t, 6), 40, 240) * 0.3, 1.6, 0.3, 40, 1500, circ=True)


def tensao_alta():
    t = 12.0; y = zero(t)
    for k in range(15):
        for d, v in ((0.0, 1.0), (0.23, 0.7)): poe(y, np.sin(varre(0.28, [(0, 74), (0.28, 40)])) * ad(0.28, 0.006, 0.06), k * 0.8 + d, v * 1.6, True)
    a = sum(cordas(t, m, 7, 0.9, 20 + k) for k, m in enumerate((76, 77, 82, 83))) * (0.6 + 0.4 * seno(t, 9.5)); return y + sala(banda(a, 400, 5000) * lento(t, 27, 0.3, 0.4), 1.8, 0.5, 300, 5000, circ=True) * 0.16


def mic_trem():
    """O trenzinho de corda dando voltas no trilho de lata: as rodas batem nas emendas, a corda faz tique-tique."""
    t = 6.6; y = banda(ruido(t, 200), 300, 2400) * 0.05 * (0.7 + 0.3 * seno(t, 3 / 6.6)); r = dado(201)
    for k in range(44): poe(y, modos(0.05, np.array([1900, 3300, 5100]) * r.uniform(0.97, 1.03), [0.007, 0.005, 0.003], [1, 0.7, 0.4], k), 0.15 * k, 0.26, True)
    for k in range(12):
        for a, v in ((0.0, 1.0), (0.09, 0.7)): poe(y, modos(0.25, np.array([380, 760, 1420, 2350]) * r.uniform(0.96, 1.04), [0.045, 0.035, 0.022, 0.012], [0.8, 1, 0.6, 0.3], k), 0.55 * k + a, 0.50 * v, True)
    poe(y, norma(rangido(0.8, 34, 92, 202, METAL, 0.12)), 4.1, 0.16, True); return sala(y, 0.8, 0.30, 180, 5200, circ=True)


def mic_roca():
    """A roca de fiar tocada por ninguém: o pedal sobe e desce, a roda grande geme a cada volta."""
    t = 5.6; y = banda(ruido(t, 210), 200, 1500) * 0.10 * (0.6 + 0.4 * seno(t, 4 / 5.6)); y += 0.05 * seno(t, 92) * (0.6 + 0.4 * seno(t, 4 / 5.6, 1.0))
    for k in range(4): poe(y, norma(rangido(0.75, 18, 58 + 7 * (k % 2), 211 + k)), 0.05 + 1.4 * k, 0.55, True); poe(y, modos(0.3, [96, 160, 280, 500], [0.06, 0.045, 0.03, 0.015], [1, 0.8, 0.5, 0.3], k), 0.78 + 1.4 * k, 0.62, True); poe(y, modos(0.2, [300, 640, 1100], [0.02, 0.015, 0.01], [1, 0.6, 0.3], k), 1.12 + 1.4 * k, 0.25, True)
    return sala(y, 0.9, 0.34, 100, 3800, circ=True)


def mic_chiado():
    """Televisão fora do ar. No meio do chiado, sílabas."""
    t = 8.0; y = banda(ruido(t, 220), 500, 8800) * (0.85 + 0.15 * seno(t, 2.5)) + 0.18 * seno(t, 60) + 0.10 * seno(t, 180); v = reza(3.2, 128, 221, 2.6, 0.9, False); poe(y, env(banda(v, 300, 2800), [(0, 0), (0.6, 1), (2.6, 0.8), (3.2, 0)]), 2.6, 0.9, True); return y


def mic_choro():
    """Uma mulher chorando no cômodo vazio, com a mão na boca."""
    t = 9.6; y = banda(ruido(t, 230), 40, 260) * 0.05; r = dado(231)
    for p, d, f in ((0.3, 1.5, 292), (2.0, 1.1, 268), (4.6, 1.9, 306), (6.8, 1.2, 250)):
        s = garganta(d, [(0, f * 0.92), (d * 0.25, f * 1.10), (d * 0.6, f), (d, f * 0.80)], 0.8, 0.30, VOGAIS["u"], 0.030, int(p * 10), 26, 0.045); tr = 0.62 + 0.38 * np.sin(PI2 * 5.1 * tempo(d) + p); poe(y, env(norma(s) * tr, [(0, 0), (d * 0.18, 1), (d * 0.7, 0.6), (d, 0)]), p, 0.62, True)
        for k in range(3): poe(y, env(banda(ruido(0.16, 232 + k + int(p * 7)), 900, 5200), [(0, 0), (0.05, 1), (0.16, 0)]), p + d + 0.10 + 0.21 * k, 0.16 - 0.03 * k, True)
    return sala(y, 1.3, 0.45, 160, 3600, circ=True)


def mic_reza():
    """A Vó benzendo alguém no quarto fechado: verso baixo, a voz raspando, e o sinal da cruz que não termina."""
    t = 11.0; y = banda(ruido(t, 240), 40, 240) * 0.05; v = reza(t, 172, 241, 3.1, 0.55); y += 0.75 * norma(banda(v, 160, 3400)); y += 0.10 * norma(banda(ruido(t, 242), 1800, 6200) * np.abs(banda(v, 160, 3400)) ** 0.5); return sala(y, 1.0, 0.40, 140, 3600, circ=True)


def mic_canta():
    """Uma criança cantarolando a música da caixinha, de boca fechada. Para sempre na mesma nota."""
    from musica import MEL
    t = 13.0; y = banda(ruido(t, 250), 40, 260) * 0.05; p = 0.4; r = dado(251)
    for m, d in MEL[:9]: s = d * 0.68; f = nota(m - 12); x = garganta(s * 0.94, [(0, f * 0.97), (s * 0.2, f), (s * 0.94, f * 0.995)], 0.7, 0.10, ((290, 70), (980, 160), (2500, 240)), 0.008, m, 18, 0.006); poe(y, env(norma(x), [(0, 0), (0.07, 1), (s * 0.7, 0.8), (s * 0.94, 0)]), p, 0.55 * r.uniform(0.85, 1), True); p += s
    return sala(y, 1.2, 0.42, 170, 3400, circ=True)


def fant_ar():
    """Com a lente fantasma ligada: ar gelado, um zumbido fino e bocas falando longe demais para se entender."""
    t = 12.0; y = vento(t, 260, 220, 900) * 0.9 + 0.05 * seno(t, 214) + 0.03 * seno(t, 428) + 0.02 * seno(t, 1284) * (0.5 + 0.5 * seno(t, 3 / 12.0))
    for k, (f, v) in enumerate(((96, 0.20), (188, 0.15), (240, 0.10))): y += v * norma(banda(np.roll(reza(t, f, 261 + k, 2.4 + 0.5 * k, 0.12), int(k * 3.1 * SR)), 700, 4200)) * lento(t, 264 + k, 0.3)
    return sala(y, 1.8, 0.5, 200, 4200, circ=True)


def sonho():
    """O sonho da avó: a cadeira de balanço rangendo devagar, um sopro que vai e volta e duas notas graves que batem uma na outra."""
    t = 11.6; q = tempo(t); y = 0.20 * np.sin(PI2 * 55 * q) * (1 + 0.35 * np.sin(PI2 * q * 2 / t)) + 0.13 * np.sin(PI2 * round(82.6 * t) / t * q) + 0.05 * np.sin(PI2 * round(165.2 * t) / t * q) * (0.5 + 0.5 * np.sin(PI2 * q * 3 / t))
    y = y + banda(ruido(t, 611), 180, 900) * 0.30 * (0.5 - 0.5 * np.cos(PI2 * q * 4 / t)) ** 2
    for k in range(4):
        for a, f in ((0.35, 410), (1.75, 335)):
            d = 0.42; u = tempo(d); r = np.cumsum(f * (1 + 0.22 * np.sin(np.pi * u / d)) * (1 + 0.02 * dado(620 + k).normal(0, 1, len(u))) / SR); poe(y, banda(np.sign(np.sin(PI2 * r)) * np.sin(np.pi * u / d) ** 2 * (0.6 + 0.4 * np.sin(PI2 * 31 * u)), 250, 2600) * 0.085, k * 2.9 + a, 1.0, True)
    return sala(y, 1.8, 0.35, 60, 3800, 9, True)


LACOS = {"caixa_varre": (caixa_varre, -27, 1), "sonho": (sonho, -26, 0), "amb_guarita": (amb_guarita, -33, 1), "chiado_radio": (chiado_radio, -27, 1), "tensao": (tensao, -25, 0), "tensao_alta": (tensao_alta, -23, 0), "mic_casa": (mic_casa, -30, 0), "mic_fora": (mic_fora, -29, 0), "mic_limpeza": (mic_limpeza, -24, 0), "mic_mastiga": (mic_mastiga, -23, 0), "mic_passos": (mic_passos, -24, 0), "mic_poco": (mic_poco, -22, 0), "mic_range": (mic_range, -24, 0), "mic_corrente": (mic_corrente, -26, 0), "mic_corda": (mic_corda, -24, 0), "mic_unhas": (mic_unhas, -26, 0), "mic_cavalinho": (mic_cavalinho, -25, 0), "mic_relogio": (mic_relogio, -25, 0), "passos_equipe": (passos_equipe, -24, 1), "chuva": (chuva, -28, 0), "dia": (dia, -29, 0), "mic_trem": (mic_trem, -25, 0), "mic_roca": (mic_roca, -25, 0), "mic_chiado": (mic_chiado, -27, 0),
         "mic_choro": (mic_choro, -24, 0), "mic_reza": (mic_reza, -25, 0), "mic_canta": (mic_canta, -25, 0), "fant_ar": (fant_ar, -29, 0)}
