#!/usr/bin/env bash
cd "$(dirname "$0")/../.."
nice -n 8 blender -b --factory-startup -P tools/blender/folha.py -- "$@" 2>&1 | grep --line-buffered -E "^FOLHA|Error|error|File \"|line " | grep --line-buffered -v -E "libEGL|Not freed"
