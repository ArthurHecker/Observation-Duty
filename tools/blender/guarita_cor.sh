#!/usr/bin/env bash
# As vistas coloridas da guarita em tamanho final (build/guarita/*.png); depois: python3 tools/arte/guarita.py
cd "$(dirname "$0")/../.."
for v in ${1:-monitor mesa janela}; do nice -n 11 blender -b --factory-startup -P tools/blender/guarita_cor.py -- "$v" larg=1920 am=32 "${@:2}" 2>&1 | grep --line-buffered -E "^COR|Error|line " | grep --line-buffered -v "Not freed"; done
