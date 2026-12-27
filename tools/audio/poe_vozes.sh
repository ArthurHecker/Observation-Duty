#!/usr/bin/env bash
# Põe no jogo as vozes gravadas no estúdio (página /estudio/ da prévia).
#   1. ponha vozes_vigia13.zip (ou os .wav soltos) em docs/vozes_gravadas
#   2. tools/audio/poe_vozes.sh        → refaz só essas falas, com o chiado do rádio e do interfone por cima
#   3. tools/export_web.sh             → a prévia fica com as vozes novas
# Fala sem gravação continua com a voz de computador. As gravações ficam fora do git: no repositório só entra o som já tratado.
set -euo pipefail
cd "$(dirname "$0")/../.."; D=docs/vozes_gravadas; mkdir -p "$D"
python3 - "$D" <<'PY'
import sys, zipfile, os, glob
sys.path.insert(0, "tools/audio"); import vozes
d = sys.argv[1]; vale = {q[2:] for q in vozes.pedidos()}; n = 0
for z in glob.glob(d + "/*.zip"):
    with zipfile.ZipFile(z) as f:
        for i in f.infolist():                                   # só nomes conhecidos, sem pasta, e nada maior que um minuto de som
            q = os.path.basename(i.filename)
            if i.filename == q and q.endswith(".wav") and q[:-4] in vale and i.file_size < 12_000_000: open(os.path.join(d, q), "wb").write(f.read(i)); n += 1
print(n, "gravações tiradas do zip")
PY
ids=$(ls "$D"/*.wav 2>/dev/null | sed 's#.*/#v_#; s#\.wav$##' | tr '\n' ' ')
[ -n "$ids" ] || { echo "Nenhuma gravação em $D"; exit 1; }
nice -n 5 python3 tools/audio/gera.py $ids; echo "No jogo: $(wc -w <<< "$ids") falas gravadas."
