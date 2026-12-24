#!/usr/bin/env bash
# Tira um print do jogo sem monitor (Xvfb + OpenGL por software).
#   tools/foto.sh <saida.png> chave=valor ...        (as chaves estão em project/tests/foto.gd)
#   W=1280 H=720 tools/foto.sh /tmp/a.png tela=jogo camera=vo
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SAIDA="${1:?uso: tools/foto.sh saida.png chave=valor ...}"; shift
W="${W:-1920}"; H="${H:-1080}"
timeout "${LIMITE:-50}" xvfb-run -a -s "-screen 0 ${W}x${H}x24" \
  "$ROOT/engine/godot" --path "$ROOT/project" --rendering-driver opengl3 --audio-driver Dummy --resolution "${W}x${H}" \
  res://tests/foto.tscn -- "saida=$SAIDA" "$@" 2>&1 | grep -vE "^\s*$|Godot Engine|OpenGL API|vulkan" || true
