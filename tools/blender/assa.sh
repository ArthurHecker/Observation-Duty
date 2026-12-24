#!/usr/bin/env bash
# Assa um cômodo com baixa prioridade e saída limpa: tools/blender/assa.sh <comodo> [am=32] [so=...] [noites=...]
cd "$(dirname "$0")/../.."
case "${1:-}" in py:*) f="${1#py:}"; shift; exec nice -n 12 python3 -u "$f" "$@" ;; esac      # um script de arte no meio da fila
nice -n 12 blender -b --factory-startup -P tools/blender/assa.py -- "$@" 2>&1 | grep --line-buffered -E "^ASSA|Error|error|File \"|assert|Exception|line " | grep --line-buffered -v -E "libEGL|Not freed"; s=${PIPESTATUS[0]}
[ "$s" = 0 ] || { echo "ASSA Error: $1 parou no meio (código $s; 137 = faltou memória). O que já saiu está guardado: rode de novo sem refaz=1"; exit "$s"; }
