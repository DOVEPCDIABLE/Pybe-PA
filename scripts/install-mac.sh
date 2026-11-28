#!/bin/bash
set -euo pipefail
DEST="${PYBE_INSTALL_DIR:-$HOME/Pybe-PA}"
command -v python3 >/dev/null || { echo 'Install Python 3.9+ from https://www.python.org/downloads/macos/ and rerun.'; exit 1; }
python3 -c 'import sys; assert sys.version_info >= (3,9), "Python 3.9+ required"'
if [ -d "$DEST" ]; then
  echo "Install folder already exists: $DEST. Use its launch script, or choose another PYBE_INSTALL_DIR."
  exit 1
fi
ARCHIVE="$(mktemp -d)"
trap 'rm -rf "$ARCHIVE"' EXIT
curl -fL https://github.com/DOVEPCDIABLE/Pybe-PA/archive/refs/heads/main.zip -o "$ARCHIVE/source.zip"
mkdir "$ARCHIVE/source"
unzip -q "$ARCHIVE/source.zip" -d "$ARCHIVE/source"
mv "$ARCHIVE/source/Pybe-PA-main" "$DEST"
chmod +x "$DEST/scripts/launch-mac.command"
python3 -m venv "$DEST/.venv"
"$DEST/.venv/bin/python" -m pip install "$DEST[desktop]"
echo 'Pybe will check Ollama, Yogurt and the local model in its setup window.'
printf '\nInstalled to %s\nLaunch again: %s/scripts/launch-mac.command\n' "$DEST" "$DEST"
exec "$DEST/scripts/launch-mac.command"
