#!/usr/bin/env bash
# Exporta a versão Web do jogo para build/web (a prévia servida por tools/serve_web.py).
# - importa os recursos e exporta com o preset "Web" (sem threads: dispensa cabeçalhos COOP/COEP)
# - renomeia o .pck com o hash do conteúdo (o navegador nunca usa um .pck velho)
# - gera .gz do motor (.wasm/.js) para o servidor mandar comprimido
# - troca a pasta no final (quem está jogando não pega arquivos pela metade)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
GODOT="$ROOT/engine/godot"
[ -x "$GODOT" ] || "$ROOT/tools/setup_godot.sh"
OUT="${OUT_DIR:-$ROOT/build/web}"
TMP="$ROOT/build/web.tmp"
rm -rf "$TMP"; mkdir -p "$TMP"

echo ">> Importando recursos"
nice -n 5 "$GODOT" --headless --path "$ROOT/project" --import >/dev/null 2>&1 || true
echo ">> Exportando (Web)"
nice -n 5 "$GODOT" --headless --path "$ROOT/project" --export-release "Web" "$TMP/index.html" 2>&1 \
  | grep -vE "^\s*$|\[ *[0-9]+% \]|DONE|build-tools|^.\[0m" || true
[ -f "$TMP/index.pck" ] || { echo "Falhou: index.pck não foi gerado" >&2; exit 1; }

HASH="$(sha1sum "$TMP/index.pck" | cut -c1-10)"
mv "$TMP/index.pck" "$TMP/index-$HASH.pck"
python3 - "$TMP/index.html" "$HASH" "$ROOT/deploy/web/head.html" <<'PY'
import sys
path, h, head = sys.argv[1:4]
html = open(path, encoding="utf-8").read()
new = html.replace('"fileSizes":{"index.pck":', '"mainPack":"index-%s.pck","fileSizes":{"index-%s.pck":' % (h, h), 1)
assert new != html, "formato do GODOT_CONFIG mudou: ajuste tools/export_web.sh"
new = new.replace('<html lang="en">', '<html lang="pt-BR">', 1)
assert "</head>" in new
import glob, hashlib, json, os, shutil
raiz = os.path.dirname(os.path.dirname(os.path.dirname(head)))
idx = json.load(open(f"{raiz}/project/assets/audio/indice.json", encoding="utf-8")); hs = hashlib.sha1()
for k in sorted(idx): hs.update(open(f"{raiz}/build/som_web/{k}.mp3", "rb").read())
pasta = "som-" + hs.hexdigest()[:10]; fora = os.path.join(os.path.dirname(path), pasta); os.makedirs(fora)
for k in idx: shutil.copy(f"{raiz}/build/som_web/{k}.mp3", fora)
som = open(f"{raiz}/deploy/web/audio.html", encoding="utf-8").read().replace('"__SOM_DIR__/"', f'"{pasta}/"')
som = som.replace("IDX=__SOM_IDX__", "IDX=" + json.dumps({k: [v["dur"], v["laco"]] for k, v in idx.items()}, separators=(",", ":")))
new = new.replace("</head>", open(head, encoding="utf-8").read() + som + "\n</head>", 1)
open(path, "w", encoding="utf-8").write(new)
PY
for f in "$ROOT"/deploy/web/*; do
  case "$f" in *.html) ;; *) cp -r "$f" "$TMP/" ;; esac
done
# estúdio de gravação (/estudio/): as falas de hoje, e a pasta de sons desta versão para "Ouvir a de hoje"
[ -d "$TMP/estudio" ] && (cd "$ROOT" && PYTHONPATH=tools/audio python3 tools/audio/roteiro.py "$TMP/estudio" "../$(basename "$TMP"/som-*)/")
gzip -9 -k -n "$TMP/index.wasm" "$TMP/index.js"
echo "$HASH" > "$TMP/version.txt"

rm -rf "$OUT.old"
[ -d "$OUT" ] && mv "$OUT" "$OUT.old"
mv "$TMP" "$OUT"
rm -rf "$OUT.old"
echo ">> Pronto: ${OUT#"$ROOT"/} (pck $HASH, $(du -sh "$OUT" | cut -f1), pck $(du -h "$OUT/index-$HASH.pck" | cut -f1))"
