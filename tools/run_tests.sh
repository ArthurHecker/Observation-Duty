#!/usr/bin/env bash
# Roda os testes automáticos do jogo.
#   tools/run_tests.sh          -> tudo
#   tools/run_tests.sh rapido   -> só os testes sem janela
#   tools/run_tests.sh nome [so=…] -> só os testes com esse nome no arquivo; so= escolhe a parte (nucleo_test: grupos; telas_test: formatos 0, 1, 2)
# Um teste falha se o Godot sair com erro OU se aparecer "SCRIPT ERROR" na saída.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
G="$ROOT/engine/godot"; P="$ROOT/project"; FAIL=0; RODOU=0; QUAL="${1:-tudo}"; shift || true
run() { # nome, comando...
  local name="$1"; shift
  local out code; RODOU=1
  out="$(timeout 1800 "$@" 2>&1)"; code=$?
  echo "$out" | grep -E "^ok |^  ok |FALHA|FALHOU|resultado|Scripts verificados|texturas por|medida:|SCRIPT ERROR|Parse Error|ERROR:" | sed 's/^/    /'
  if [ $code -ne 0 ] || echo "$out" | grep -qE "SCRIPT ERROR|Parse Error"; then echo "  ✗ $name"; FAIL=1; else echo "  ✓ $name"; fi
}
quer() { [ "$QUAL" = tudo ] || [ "$QUAL" = rapido ] || [[ "$1" == *"$QUAL"* ]]; }
[ "${SEM_IMPORT:-0}" = 1 ] || "$G" --headless --path "$P" --import >/dev/null 2>&1
quer textos && run textos python3 "$ROOT/tools/dados/confere_textos.py"
for t in parse_check shader_check nucleo_test rodada8_test rodada9_test rodada10_test virada_test mira_test regras_test portas_test perfil_test sustos_test telas_test; do
  [ -f "$P/tests/$t.tscn" ] || continue
  quer "$t" && run "$t" "$G" --headless --audio-driver Dummy --path "$P" "res://tests/$t.tscn" -- "$@"
done
if [ "$QUAL" != rapido ]; then
  quer macaco_test && run macaco_test "$G" --headless --audio-driver Dummy --path "$P" res://tests/macaco_test.tscn -- "seg=${SEG:-120}" "semente=${SEMENTE:-1}"      # toques ao acaso: outra semente, outro caminho
  for t in video_test jogo_real_test noites_test visibilidade_test; do
    [ -f "$P/tests/$t.tscn" ] || continue
    quer "$t" && run "$t" xvfb-run -a -s "-screen 0 1280x720x24" "$G" --path "$P" --rendering-driver opengl3 --audio-driver Dummy --resolution 1280x720 "res://tests/$t.tscn"
  done
fi
[ $RODOU -eq 1 ] || { echo "NENHUM TESTE COM ESSE NOME: $QUAL"; exit 1; }
[ $FAIL -eq 0 ] && echo "TUDO OK" || { echo "HÁ FALHAS"; exit 1; }
