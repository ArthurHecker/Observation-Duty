#!/usr/bin/env bash
# Fila de render: um trabalho por vez, na ordem de build/fila_render.txt (dá para acrescentar ou trocar as linhas ainda não lidas).
#   <comodo> [am=24] [so=…]   assa as placas de um cômodo (retoma: só faz o que falta)
#   previa <nome> <comodo> <noite> <id[:q],id…> [larg=448 am=3 col=3]   folha rápida em build/previas/<nome>.png
#   figura <nome>             monta uma figura do elenco
#   guarita_cor [mesa|janela] vistas coloridas da guarita
#   davi_lente [z=… punho=…]  o menino visto pela lente do interfone
#   foto_final | icone [k=v]  a foto do final verdadeiro; o Lavador do ícone
#   lavadores [0 1 2 3 4 zefa0 zefa1 zefa2 espelho arrastado]   exporta as figuras leves (tempo real) para o jogo
#   py:tools/arte/<script>.py args   um script de arte no meio da fila
#   rostos [id …]             rostos por imagem (precisa de SD_CLI, SD_MODELO e SD_TAESD no ambiente)
#   FIM                       encerra (linha vazia ou fim do arquivo: espera a próxima)
# Demora horas: rode fora da sessão do editor. A trava impede duas filas ao mesmo tempo.
cd "$(dirname "$0")/../.." || exit 1; F="${1:-build/fila_render.txt}"; n=0
exec 9> build/fila.trava; flock -n 9 || { echo "já existe uma fila rodando: nada a fazer"; exit 1; }
while true; do
  linha=$(sed -n "$((n+1))p" "$F" 2>/dev/null)
  if [ -z "$linha" ]; then sleep 10; continue; fi
  n=$((n+1)); [ "$linha" = "FIM" ] && break
  echo "== $linha $(date +%H:%M)"; case "$linha" in
    previa*) set -- $linha; mkdir -p build/previas; tools/blender/folha.sh "$3" "$PWD/build/previas/$2.png" "$4" "$5" ${6:-larg=448} ${7:-am=3} ${8:-col=3} ;;
    figura*) nice -n 11 blender -b --factory-startup -P tools/blender/elenco.py -- ${linha#figura } 2>&1 | grep --line-buffered -E "^FIGURA|Error|line " | grep --line-buffered -v "EGL\|Not freed" ;;
    davi_lente*) nice -n 11 blender -b --factory-startup -P tools/blender/interfone_davi.py -- ${linha#davi_lente} 2>&1 | grep --line-buffered -E "^FOTO|Error|line " | grep --line-buffered -v "EGL\|Not freed" ;;
    foto_final*|icone*) nice -n 11 blender -b --factory-startup -P "tools/blender/${linha%% *}.py" -- $(echo "$linha" | cut -s -d' ' -f2-) 2>&1 | grep --line-buffered -E "^FOTO|Error|line " | grep --line-buffered -v "EGL\|Not freed" ;;
    guarita_cor*) tools/blender/guarita_cor.sh ${linha#guarita_cor} ;;
    lavadores*) q=${linha#lavadores}; for v in ${q:-0 1 2 3 4}; do nice -n 11 blender -b --factory-startup -P tools/blender/exporta_lavadores.py -- $v 2>&1 | grep --line-buffered -E "^GLB|^DENTRO|Error|line " | grep --line-buffered -v "EGL\|Not freed"; done ;;
    py:*) nice -n 11 python3 -u ${linha#py:} ;;
    rostos*) python3 -u tools/arte/rostos.py ${linha#rostos} ;;
    *) tools/blender/assa.sh $linha ;;
  esac
done; echo "FILA PRONTA $(date +%H:%M)"
