#!/usr/bin/env bash
# Mede o balanceamento com os robôs: tools/balance.sh [noites por combinação] [robos] [noites]
cd "$(dirname "$0")/.."
Q="${1:-40}"; R="${2:-passivo,novato,medio,bom}"; N="${3:-1,2,3}"
engine/godot --headless --audio-driver Dummy --path project res://tests/balanco.tscn -- q=$Q robos=$R noites=$N ini=${INI:-0} 2>/dev/null | grep "^BAL" | sed 's/^BAL //'
