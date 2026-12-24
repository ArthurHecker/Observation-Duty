#!/usr/bin/env bash
# Baixa o Godot (editor + templates de exportação Web/Android) para engine/.
# A pasta engine/ fica fora do git (ver .gitignore). Rode de novo quando trocar de versão.
#
#   tools/setup_godot.sh            -> versão padrão abaixo
#   GODOT_VERSION=4.7.2 tools/setup_godot.sh
set -euo pipefail

VERSION="${GODOT_VERSION:-4.7.2}"
FLAVOR="${GODOT_FLAVOR:-stable}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ENGINE="$ROOT/engine"

case "$(uname -m)" in
  x86_64) PLATFORM="linux.x86_64" ;;
  aarch64|arm64) PLATFORM="linux.arm64" ;;
  *) echo "Arquitetura não suportada: $(uname -m)" >&2; exit 1 ;;
esac

BASE="https://github.com/godotengine/godot/releases/download/${VERSION}-${FLAVOR}"
BIN="Godot_v${VERSION}-${FLAVOR}_${PLATFORM}"
mkdir -p "$ENGINE"
cd "$ENGINE"

if [ ! -x "$BIN" ]; then
  echo ">> Baixando editor $BIN"
  curl -fL --retry 3 -o editor.zip "$BASE/${BIN}.zip"
  unzip -o -q editor.zip && rm editor.zip
  chmod +x "$BIN"
fi
ln -sf "$BIN" godot
# Modo autocontido: configurações do editor e templates ficam em engine/editor_data.
touch _sc_

TPL_DIR="$ENGINE/editor_data/export_templates/${VERSION}.${FLAVOR}"
if [ ! -f "$TPL_DIR/version.txt" ]; then
  echo ">> Baixando templates de exportação (~1,2 GB, só Web e Android são mantidos)"
  curl -fL --retry 3 -o templates.tpz "$BASE/Godot_v${VERSION}-${FLAVOR}_export_templates.tpz"
  mkdir -p "$TPL_DIR"
  unzip -j -o -q templates.tpz 'templates/version.txt' 'templates/web_*' 'templates/android_*' -d "$TPL_DIR"
  rm templates.tpz
fi

echo ">> Pronto: $("$ENGINE/godot" --headless --version 2>/dev/null | tail -1)"
