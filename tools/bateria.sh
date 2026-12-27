#!/usr/bin/env bash
# Os testes longos, um por vez, com imagem de verdade e perfil salvo separado. Demora: rode em segundo plano.
#   tools/bateria.sh                      tudo
#   tools/bateria.sh noite3 abertura      só estes: noite1 noite2 noite3 abertura jogada final_<nome> vis_<comodo>. Cada um é independente: dá para rodar dois ao mesmo tempo
# Cada parte grava build/bateria/<nome>.log; as noites deixam as fotos dos eventos em build/bateria/<nome>/.
set -u; cd "$(dirname "$0")/.."; B="$PWD/build/bateria"; mkdir -p "$B"
vis() { python3 -c "import json, os; print(*['vis_' + c for c in json.load(open('project/data/rooms.json'))['ordem'] if c != 'guarita' and os.path.isfile('project/assets/placas/' + c + '.vg')])"; }      # todo cômodo com imagem pronta
[ $# -gt 0 ] || set -- noite1 noite2 noite3 abertura jogada final_contaminado final_transferencia final_lavado final_olhos $(vis)
ruim=0
roda() { # nome, cena, argumentos
  local n="$1" c="$2" r t=1280x720; shift 2; [ "$c" = jogo_real_test ] && t="${TAM:-640x360}"      # este só confere o jogo, não a imagem: janela menor, bem mais rápido sem placa de vídeo
  export XDG_DATA_HOME="$B/perfil_$n"; rm -rf "$XDG_DATA_HOME"; mkdir -p "$XDG_DATA_HOME"
  timeout 3600 nice -n 5 xvfb-run -a -s "-screen 0 1280x720x24" engine/godot --path project --rendering-driver opengl3 --audio-driver Dummy --resolution $t "res://tests/$c.tscn" -- "$@" > "$B/$n.log" 2>&1; r=$?
  if [ $r -ne 0 ] || grep -qE 'FALHA|SCRIPT ERROR|Parse Error' "$B/$n.log"; then ruim=1; echo "✗ $n (código $r)"; else echo "✓ $n"; fi
  grep -hE 'resultado|FALHA' "$B/$n.log" | tail -5
}
for x in "$@"; do case "$x" in
  noite?) mkdir -p "$B/$x"; roda "$x" noites_test "noites=${x#noite}" veloc=6 "saida=$B/$x";;
  abertura) roda abertura jogo_real_test inicio;;
  jogada) roda jogada jogo_real_test jogada;;
  final_*) roda "$x" jogo_real_test "${x#final_}";;
  vis_*) roda "$x" visibilidade_test "comodo=${x#vis_}";;
  *) echo "não conheço: $x"; ruim=1;;
esac; done
exit $ruim
