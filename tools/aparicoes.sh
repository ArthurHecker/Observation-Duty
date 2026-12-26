#!/usr/bin/env bash
# Gera a pasta Aparicoes: uma página por aparição (foto da câmera, a mudança marcada e como reportar), folhas por câmera e o índice.
#   tools/aparicoes.sh [comodo=sala] [so=id,id] [saida=/pasta]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
python3 "$ROOT/tools/aparicoes/junta.py" > /dev/null
timeout "${LIMITE:-3000}" xvfb-run -a -s "-screen 0 1600x900x24" "$ROOT/engine/godot" --path "$ROOT/project" --rendering-driver opengl3 --audio-driver Dummy --resolution 1600x900 \
  res://tests/aparicoes.tscn -- "$@" 2>&1 | grep -E "^PAGINA|^SEM ARTE|SCRIPT ERROR|Parse Error|at: .*aparicoes" || true
