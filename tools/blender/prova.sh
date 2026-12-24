#!/usr/bin/env bash
# Atalho do render de prova, com a saída limpa: tools/blender/prova.sh <comodo> <saida.png> [larg] [amostras] [chave=valor ...]
cd "$(dirname "$0")/../.."
nice -n 5 blender -b --factory-startup -P tools/blender/prova.py -- "$@" 2>&1 | grep --line-buffered -E "MONTA|RENDER|TOM|Error|error|File \"|^  File|assert|Exception|line " | grep -v libEGL
