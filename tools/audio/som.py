"""Bancada de síntese: ruído, ressonâncias, rangidos, passos, salas. Tudo em numpy, mono, 32 kHz.
Laços nascem periódicos (filtros por FFT na volta inteira e eventos que dão a volta), então emendam sem degrau."""
import wave
import numpy as np

SR = 32000
PI2 = 2 * np.pi


def n(t): return max(1, int(round(t * SR)))
def dado(sem): return np.random.default_rng(sem)
def ruido(t, sem=1): return dado(sem).normal(0, 1, n(t))
def tempo(t): return np.arange(n(t)) / SR
def zero(t): return np.zeros(n(t))


def banda(x, lo=0.0, hi=16000.0, o=3):
    """Passa-banda suave por FFT (circular: serve para laço)."""
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); g = np.ones_like(q)
    if lo > 0: g = g / (1 + (lo / np.maximum(q, 0.5)) ** (2 * o))
    if hi < 15900: g = g / (1 + (q / hi) ** (2 * o))
    return np.fft.irfft(f * np.sqrt(g), len(x))


def conv(a, b, circ=False):
    m = len(a) if circ else len(a) + len(b) - 1
    if circ and len(b) > m: k = -(-len(b) // m) * m; b = np.pad(b, (0, k - len(b))).reshape(-1, m).sum(0)
    return np.fft.irfft(np.fft.rfft(a, m) * np.fft.rfft(b, m), m)


def modos(t, fs, ds, amps=None, sem=0):
    """Soma de modos amortecidos: vidro, sino, madeira, lata. ds = tempo de queda de cada um."""
    q = tempo(t); r = dado(sem); amps = np.ones(len(fs)) if amps is None else amps
    return sum(a * np.sin(PI2 * f * q + r.uniform(0, 0.4)) * np.exp(-q / d) for f, d, a in zip(fs, ds, amps))


def env(x, pts):
    """Envelope por pontos [(tempo, valor)]."""
    q = np.arange(len(x)) / SR; return x * np.interp(q, [p[0] for p in pts], [p[1] for p in pts])


def ad(t, a=0.004, d=0.1, c=1.0): q = tempo(t); return np.minimum(1, q / max(a, 1e-4)) * np.exp(-np.maximum(0, q - a) / d) ** c


def poe(base, x, t, v=1.0, circ=False):
    i = int(round(t * SR))
    if circ: k = (np.arange(len(x)) + i) % len(base); np.add.at(base, k, x * v); return base
    if i < 0: x = x[-i:]; i = 0
    m = min(len(x), len(base) - i)
    if m > 0:
        c = x[:m] * v; f = min(200, m // 4)          # peça cortada no meio não estala
        if f and abs(c[-1]) > 1e-4: c[-f:] *= np.linspace(1, 0, f)
        base[i:i + m] += c
    return base


def ir(t=1.2, lo=150, hi=4500, sem=9, pre=0.012, d=None):
    """Resposta de uma sala: primeiras batidas nas paredes e a cauda."""
    r = dado(sem); c = r.normal(0, 1, n(t)) * np.exp(-tempo(t) / (d or t / 4.6)); k = np.zeros(n(t)); k[n(pre):] = c[: n(t) - n(pre)]
    for _ in range(7): k[int(r.uniform(0.004, 0.05) * SR)] += r.uniform(-1, 1) * 6
    k = banda(np.concatenate([k, np.zeros(1024)]), lo, hi); return k / np.sqrt((k ** 2).sum())


def sala(x, t=1.2, mix=0.3, lo=150, hi=4500, sem=9, circ=False, pre=0.012):
    y = conv(x, ir(t, lo, hi, sem, pre), circ); return y * mix + (x if circ else np.pad(x, (0, len(y) - len(x)))) * (1 - 0.5 * mix)


def longe(x, hi=2200, t=1.8, mix=0.75, sem=12, circ=False): return sala(banda(x, 120, hi), t, mix, 200, hi, sem, circ)
def satura(x, k=2.0): return np.tanh(x * k) / np.tanh(k)
def norma(x, pico=0.9): return x * (pico / max(1e-9, np.abs(x).max()))
def fim(x, a=0.002, b=0.02): x = x.copy(); i, j = n(a), min(n(b), len(x)); x[:i] *= np.linspace(0, 1, i); x[-j:] *= np.linspace(1, 0, j); return x


def tom(x, k):
    """Altura e velocidade juntas, como fita."""
    return np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x)


def varre(t, pts):
    """Fase de um tom cuja frequência passa pelos pontos [(tempo, Hz)]."""
    q = tempo(t); return PI2 * np.cumsum(np.interp(q, [p[0] for p in pts], [p[1] for p in pts])) / SR


def serra(fase, h=18, q=1.0): return sum(np.sin(k * fase) / k ** q for k in range(1, h + 1)) * 0.6


def corpo(x, fs, ds, amps=None, t=0.25, circ=False):
    """Excita um corpo com ressonâncias (tábua, lata, garganta)."""
    q = tempo(t); amps = np.ones(len(fs)) if amps is None else amps; h = sum(a * np.sin(PI2 * f * q) * np.exp(-q / d) for f, d, a in zip(fs, ds, amps)); return conv(x, h, circ)[: len(x) + (0 if circ else n(t))]


MADEIRA = ([170, 320, 545, 890, 1340, 2150], [0.030, 0.024, 0.018, 0.012, 0.008, 0.005], [0.5, 1, 0.9, 0.6, 0.4, 0.2])
METAL = ([410, 730, 1130, 1720, 2610, 3900, 5300], [0.20, 0.24, 0.20, 0.15, 0.11, 0.08, 0.05], [0.5, 1, 0.8, 0.7, 0.5, 0.3, 0.2])


def rangido(t, f0=26, f1=70, sem=1, mat=MADEIRA, jit=0.18, curva=None, corpo_t=0.25):
    """Prende e solta: um trem irregular de estalos que acelera e freia, batendo no corpo da peça."""
    r = dado(sem); x = zero(t); p = 0.0; fas = r.uniform(0, 6)
    while p < t:
        u = p / t; f = f0 + (f1 - f0) * (np.sin(np.pi * u) ** 1.4 if curva is None else curva(u)); f *= 1 + 0.25 * np.sin(u * 9 + fas); i = int(p * SR)
        if i < len(x): x[i] += r.uniform(0.5, 1.0) * (1 if r.random() < 0.9 else 1.8)
        p += (1 / max(4, f)) * (1 + r.normal(0, jit))
    y = corpo(x, *mat, corpo_t); q = np.arange(len(y)) / SR; return y * np.interp(q, [0, 0.04, t * 0.8, t, t + corpo_t], [0, 1, 0.9, 0.25, 0])


def passo(sem=1, peso=1.0, chao="madeira", mole=0.0):
    """Um passo: calcanhar, planta e, às vezes, a tábua reclama."""
    r = dado(sem); y = zero(0.5)
    if chao == "madeira":
        for t0, v in ((0.0, 1.0), (0.085 + r.uniform(-0.01, 0.02), 0.42)): k = modos(0.3, np.array([68, 104, 168, 290, 470, 820]) * r.uniform(0.94, 1.07), [0.07, 0.055, 0.035, 0.022, 0.014, 0.007], np.array([1.0, 0.9, 0.55, 0.35, 0.22, 0.15]) * (1 - 0.4 * mole), sem); poe(y, k + banda(ruido(0.3, sem + 5), 300, 2400) * ad(0.3, 0.001, 0.012) * 0.25 * (1 - mole), t0, v * peso)
        if r.random() < 0.35: poe(y, norma(rangido(0.22, 30, 60, sem + 3), 0.10), 0.05)
    elif chao == "pedra":
        for t0, v in ((0.0, 1.0), (0.09, 0.5)): poe(y, modos(0.2, [120, 240, 900, 1900], [0.03, 0.018, 0.006, 0.004], [1, 0.7, 0.35, 0.2], sem) + banda(ruido(0.2, sem + 5), 900, 6000) * ad(0.2, 0.001, 0.016) * 0.35, t0, v * peso)
        for _ in range(9): poe(y, banda(ruido(0.02, int(r.integers(1e6))), 2000, 9000) * ad(0.02, 0.0005, 0.004), r.uniform(0.0, 0.16), 0.12 * r.random())
    elif chao == "molhado":
        poe(y, modos(0.2, [74, 118, 190], [0.05, 0.035, 0.02], [1, 0.7, 0.3], sem), 0, 0.55 * peso); poe(y, banda(ruido(0.12, sem + 2), 700, 5200) * ad(0.12, 0.001, 0.022), 0, 0.55 * peso); e = varre(0.10, [(0, 900), (0.1, 2300)]); poe(y, (np.sin(e) * 0.35 + banda(ruido(0.10, sem + 4), 1200, 4200)) * ad(0.10, 0.02, 0.03), 0.10 + r.uniform(0, 0.03), 0.22 * peso)
    elif chao == "mato":
        poe(y, modos(0.2, [70, 110], [0.05, 0.03], [1, 0.6], sem), 0, 0.4 * peso)
        for _ in range(26): poe(y, banda(ruido(0.03, int(r.integers(1e6))), 1500, 8000) * ad(0.03, 0.002, 0.006), abs(r.normal(0.06, 0.05)), 0.16 * r.random())
    return y


def garganta(t, pts, voz=1.0, sopro=0.25, formantes=((700, 90), (1220, 110), (2600, 160)), jit=0.012, sem=1, h=30, treme=0.0):
    """Voz sem palavra: pulsos de corda vocal passando por formantes. pts = altura [(tempo, Hz)]."""
    r = dado(sem); q = tempo(t); jt = np.interp(q, np.arange(0, t + 0.02, 0.012), r.normal(0, jit, len(np.arange(0, t + 0.02, 0.012)))); f = np.interp(q, [p[0] for p in pts], [p[1] for p in pts]) * (1 + jt + treme * np.sin(PI2 * 6.2 * q)); fase = PI2 * np.cumsum(f) / SR; x = serra(fase, h, 0.75) * voz + banda(r.normal(0, 1, n(t)), 400, 9000) * sopro
    Y = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); g = sum(1.0 / (1 + ((fr - c) / b) ** 2) * (1.0 / (1 + 0.25 * i)) for i, (c, b) in enumerate(formantes)); return np.fft.irfft(Y * (g + 0.015), len(x))


VOGAIS = {"a": ((760, 90), (1250, 110), (2550, 160), (3500, 220)), "e": ((480, 80), (1900, 120), (2600, 160), (3500, 220)), "i": ((310, 60), (2250, 130), (3000, 180), (3600, 220)), "o": ((480, 80), (860, 90), (2450, 160), (3400, 220)), "u": ((330, 60), (720, 80), (2300, 160), (3300, 220))}


def reza(t, f0=96, sem=1, veloc=3.6, voz=0.8, circ=True):
    """Alguém rezando baixo: sílabas sem palavra, com entonação que desce no fim de cada verso."""
    r = dado(sem); y = zero(t); p = 0.0; verso = r.integers(9, 15); k = 0
    while p < t - (0.0 if circ else 0.4):
        d = r.uniform(0.75, 1.3) / veloc; u = k / verso; f = f0 * (1.06 - 0.16 * u + r.normal(0, 0.015)); v = VOGAIS["aeioua"[r.integers(6)]]; s = garganta(d * 1.15, [(0, f * 1.02), (d * 0.5, f), (d * 1.15, f * 0.97)], voz, 0.10, v, 0.010, int(r.integers(1e6)), 24); s = env(s, [(0, 0), (d * 0.22, 1), (d * 0.7, 0.8), (d * 1.15, 0)]); poe(y, s, p, r.uniform(0.6, 1.0), circ)
        if r.random() < 0.5: poe(y, banda(ruido(0.05, int(r.integers(1e6))), 2500, 8000) * ad(0.05, 0.01, 0.014), p - 0.03, 0.05, circ)
        p += d; k += 1
        if k >= verso: k = 0; verso = r.integers(9, 15); p += r.uniform(0.35, 0.8)
    return y


def corda(f, t, brilho=0.55, cai=1.6, sem=0):
    """Corda dedilhada (violão, viola): Karplus-Strong."""
    r = dado(sem + int(f * 10)); N = max(2, int(SR / f)); m = n(t); b = banda(r.uniform(-1, 1, max(N, 64)), 0, 1200 + 8000 * brilho)[:N]; y = np.empty(m); g = 0.5 ** (1 / (f * cai)) if cai else 0.996; atual = b - b.mean()
    for i in range(0, m, N): k = min(N, m - i); y[i:i + k] = atual[:k]; atual = g * ((1 - 0.5 * (1 - brilho)) * atual + 0.5 * (1 - brilho) * np.roll(atual, 1))
    y = tom(y, f * N / SR); return np.pad(y, (0, max(0, m - len(y))))[:m]


def nota(m): return 440 * 2 ** ((m - 69) / 12)


def grava(p, x):
    w = wave.open(str(p), "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()); w.close()


def le(p):
    w = wave.open(str(p)); sr = w.getframerate(); c = w.getnchannels(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768; x = x.reshape(-1, c).mean(1)
    if sr == SR: return x
    if sr > SR: f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / sr); f[q > SR * 0.48] = 0; x = np.fft.irfft(f, len(x))
    return np.interp(np.arange(0, len(x) - 1, sr / SR), np.arange(len(x)), x)
