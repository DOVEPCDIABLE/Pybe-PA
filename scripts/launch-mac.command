#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -x .venv/bin/python ]; then
  exec .venv/bin/python -m pybe --desktop
fi
exec python3 -m pybe --desktop
