"""Roda dentro do venv de um sintetizador: lê {arquivo: {texto, voz, veloc, …}} e grava os WAV crus que faltam.
  build/vozes/piper/bin/python  tools/audio/voz_motor.py piper  pedidos.json
  build/vozes/kokoro/bin/python tools/audio/voz_motor.py kokoro pedidos.json"""
import json, sys, time, wave
from pathlib import Path
import numpy as np

M = Path("build/vozes/modelos")
motor, ped = sys.argv[1], json.load(open(sys.argv[2]))


def grava(p, x, sr):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True); t = p.with_suffix(".parcial")
    w = wave.open(str(t), "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()); w.close(); t.rename(p)


if motor == "piper":
    from piper_tts import PiperVoice, SynthesisConfig
    vozes = {}
    for arq, d in ped.items():
        if Path(arq).exists(): continue
        t0 = time.time(); v = vozes.setdefault(d["voz"], None) or PiperVoice.load(str(M / f"pt_BR-{d['voz']}-medium.onnx")); vozes[d["voz"]] = v
        t = Path(arq + ".tmp"); t.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(t), "wb") as w: v.synthesize_wav(d["texto"], w, SynthesisConfig(length_scale=1 / d.get("veloc", 1.0), noise_scale=d.get("ruido", 0.70), noise_w_scale=d.get("ritmo", 0.85), sentence_silence=d.get("pausa", 0.32)))
        t.rename(arq); print(f"{Path(arq).name} {time.time() - t0:.1f}s", flush=True)
else:
    from kokoro_onnx import Kokoro
    k = Kokoro(str(M / "kokoro-v1.0.int8.onnx"), str(M / "voices-v1.0.bin"))
    for arq, d in ped.items():
        if Path(arq).exists(): continue
        t0 = time.time(); v = d["voz"]; v = sum(w * k.get_voice_style(q) for q, w in v.items()).astype(np.float32) if isinstance(v, dict) else v; x, sr = k.create(d["texto"], voice=v, speed=d.get("veloc", 1.0), lang="pt-br", sentence_pause=d.get("pausa", 0.3)); grava(arq, x, sr); print(f"{Path(arq).name} {time.time() - t0:.1f}s", flush=True)
