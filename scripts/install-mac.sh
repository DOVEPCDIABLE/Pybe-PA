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
if ! command -v ollama >/dev/null; then
  echo 'Install Ollama from https://ollama.com/download/mac, then run this app again.'
  open https://ollama.com/download/mac
else
  echo 'Preparing the local model. This may download several hundred MB.'
  open -a Ollama || true
  READY=0
  for attempt in {1..30}; do
    if curl -fsS http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then READY=1; break; fi
    sleep 1
  done
  if [ "$READY" = 1 ]; then ollama pull qwen3:0.6b || echo 'Model download failed. Retry: ollama pull qwen3:0.6b'; fi
fi
printf '\nInstalled to %s\nLaunch again: %s/scripts/launch-mac.command\n' "$DEST" "$DEST"
exec "$DEST/scripts/launch-mac.command"
