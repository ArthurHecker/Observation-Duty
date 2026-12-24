#!/usr/bin/env bash
# Baixa os dois sintetizadores de voz (só ferramenta: nada disso entra no jogo) para build/vozes. ~600 MB.
set -euo pipefail
cd "$(dirname "$0")/../.."; V=build/vozes; mkdir -p $V/modelos
[ -x $V/piper/bin/python ] || { python3 -m venv $V/piper; $V/piper/bin/pip -q install "piper-tts==1.9.2"; }
[ -x $V/kokoro/bin/python ] || { python3 -m venv $V/kokoro; $V/kokoro/bin/pip -q install "kokoro-onnx==0.6.1"; }
H=https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR
for n in faber cadu jeff; do for x in onnx onnx.json; do f=pt_BR-$n-medium.$x; [ -s "$V/modelos/$f" ] || { curl -fsSL -o "$V/modelos/$f.parcial" "$H/$n/medium/$f?download=true" && mv "$V/modelos/$f.parcial" "$V/modelos/$f"; }; done; done
K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.int8.onnx voices-v1.0.bin; do [ -s "$V/modelos/$f" ] || { curl -fsSL -o "$V/modelos/$f.parcial" "$K/$f" && mv "$V/modelos/$f.parcial" "$V/modelos/$f"; }; done
ls -la $V/modelos; echo VOZES PRONTAS
