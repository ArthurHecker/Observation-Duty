#!/usr/bin/env python3
"""Amostras de som da pré-produção (não é o jogo): filtros de rádio/telefone nas vozes e o tema "Ciprestes".

As vozes cruas saem de TTS local:
  piper -m pt_BR-faber-medium.onnx -f ademar.wav -- "texto"          (Piper 1.9.2, vozes CC0)
  Kokoro(...).create("texto", voice="pf_dora", speed=0.95, lang="pt-br")   (kokoro-onnx, Apache 2.0)
python3 amostras_som.py <pasta das vozes cruas> <pasta de saída>
"""
import sys, wave
from pathlib import Path
import numpy as np

SR = 22050
rng = np.random.default_rng(13)


def ler(p):
    w = wave.open(str(p)); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768
    return x if sr == SR else np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)


def gravar(p, x, pico=0.85):
    x = x / max(1e-9, np.abs(x).max()) * pico
    w = wave.open(str(p), "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()


def banda(x, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (lo / np.maximum(q, 1)) ** 6) / (1 + (q / hi) ** 8)
    return np.fft.irfft(f * g, len(x))


def tom(x, k):
    """Muda altura e velocidade juntas (fita mais lenta: k < 1)."""
    return np.interp(np.arange(0, len(x), k), np.arange(len(x)), x)


def radio(x, ruido=0.035):
    x = np.concatenate([np.zeros(SR // 3), x, np.zeros(SR // 3)])
    x = np.tanh(banda(x, 380, 2700) * 6) * 0.6
    n = banda(rng.normal(0, 1, len(x)), 500, 3500) * ruido * 3
    x = x + n
    for t in (0, len(x) - SR // 12):                       # clique de abrir e fechar o canal
        x[t:t + SR // 12] += rng.normal(0, 0.25, SR // 12) * np.linspace(1, 0, SR // 12)
    return x


def secretaria(x):
    x = np.concatenate([np.zeros(SR // 2), x, np.zeros(SR // 2)])
    t = np.arange(len(x)); ond = t + 9 * np.sin(2 * np.pi * 0.7 * t / SR) + 3 * np.sin(2 * np.pi * 6.1 * t / SR)
    x = np.interp(ond, t, x)                               # fita cassete: leve flutuação
    return banda(x, 300, 3200) + banda(rng.normal(0, 1, len(x)), 1500, 6000) * 0.012


def comodo_grande(x, dur=1.6, mix=0.5):
    r = rng.normal(0, 1, int(SR * dur)) * np.exp(-np.arange(int(SR * dur)) / (SR * dur / 5))
    n = len(x) + len(r); y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(banda(r, 200, 3500), n), n)
    return np.concatenate([x, np.zeros(len(r))]) + y / np.abs(y).max() * mix


# ── tema "Ciprestes": caixinha de música, 3/4, ré menor. Lá=A, Fá=F... (nota MIDI, tempos)
MEL = [(81, 2), (77, 1), (76, 1), (77, 1), (74, 1), (81, 2), (82, 1), (81, 3),
       (79, 2), (76, 1), (77, 1), (76, 1), (74, 1), (76, 1), (77, 1), (76, 1), (73, 3)]
ACO = [(62, 69, 65), (62, 69, 65), (62, 69, 67), (62, 69, 65), (57, 64, 67), (62, 69, 65), (57, 64, 61), (57,)]
RESOLVE = [(74, 3), (62, 3)]


def lamina(m, dur=2.6, v=1.0):
    f = 440 * 2 ** ((m - 69) / 12); t = np.arange(int(SR * dur)) / SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 1.9) + 0.35 * np.sin(2 * np.pi * f * 2.003 * t) * np.exp(-t * 3.4)
    x += 0.16 * np.sin(2 * np.pi * f * 6.27 * t) * np.exp(-t * 16)
    x[:60] *= np.linspace(0, 1, 60)
    return x * v


def tema(bpm=76, resolve=False, voltas=1):
    out = np.zeros(SR * 90); t = 0.4; fim = 0
    for v in range(voltas):
        cordas = [(b, d) for b, d in MEL]; pos = 0.0; ini = t
        total = sum(d for _, d in cordas)
        def quando(p):                                     # a corda acaba: o fim vai ficando lento
            lento = 1 + 0.55 * max(0, (p / total - 0.62) / 0.38) ** 2 * (v == voltas - 1)
            return ini + p * 60 / bpm * lento
        for m, d in cordas:
            i = int((quando(pos) + rng.normal(0, 0.006)) * SR); n = lamina(m, 2.6, 0.9)
            out[i:i + len(n)] += n; pos += d
        for c, ac in enumerate(ACO):
            for k, m in enumerate(ac):
                i = int((quando(c * 3 + k) + rng.normal(0, 0.006)) * SR); n = lamina(m, 2.2, 0.38 if k else 0.5)
                out[i:i + len(n)] += n
        t = quando(total); fim = t
    if resolve:
        for m, _ in RESOLVE:
            n = lamina(m, 4.0, 0.9); i = int(fim * SR); out[i:i + len(n)] += n
        fim += 3.5
    out = out[:int((fim + 0.6) * SR)]
    return comodo_grande(out, 1.4, 0.18)


if __name__ == "__main__":
    ent, sai = Path(sys.argv[1]), Path(sys.argv[2]); sai.mkdir(parents=True, exist_ok=True)
    if (ent / "ademar.wav").exists():
        gravar(sai / "voz_ademar_radio.wav", radio(tom(ler(ent / "ademar.wav"), 0.93)))
        gravar(sai / "voz_doze_radio.wav", radio(tom(ler(ent / "doze.wav"), 0.97), 0.11))
        gravar(sai / "voz_celia_secretaria.wav", secretaria(ler(ent / "celia.wav")))
        gravar(sai / "voz_ela.wav", comodo_grande(tom(ler(ent / "ela.wav"), 0.78), 2.2, 0.55))
    gravar(sai / "tema_ciprestes_sem_resolver.wav", tema())
    gravar(sai / "tema_ciprestes_final_verdadeiro.wav", tema(resolve=True))
