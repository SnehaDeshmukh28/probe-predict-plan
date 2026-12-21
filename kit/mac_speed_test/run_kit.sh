#!/bin/bash
# One-command runner for the device kit. Everything stays inside this folder
# (plus the downloaded AI models in ~/.cache/huggingface, which can be deleted afterwards).
set -e
cd "$(dirname "$0")"

echo "== Device kit: checking Python =="
# MLX 0.32.3 ships wheels for Python 3.10-3.14 only; prefer one of those if installed.
PY=""
for v in 3.14 3.13 3.12 3.11 3.10; do
  if command -v python$v >/dev/null 2>&1; then PY=python$v; break; fi
done
if [ -z "$PY" ]; then
  if command -v python3 >/dev/null 2>&1 && python3 -c 'import sys; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,14) else 1)'; then
    PY=python3
  else
    echo "This kit needs Python 3.10 to 3.14 (newer versions are not supported yet)."
    echo "Install Python 3.14 from https://www.python.org/downloads/macos/ , close and reopen Terminal, then run this again."
    exit 1
  fi
fi
echo "Using $($PY --version)"
if [ "$(uname -m)" != "arm64" ]; then
  echo "This kit needs a Mac with an Apple chip (M1/M2/M3/M4/M5)."
  exit 1
fi

echo "== Setting up a private Python environment inside this folder (one time, ~2 min) =="
if [ -d .venv ] && ! .venv/bin/python -c 'import sys; sys.exit(0 if (3,10) <= sys.version_info < (3,15) else 1)' 2>/dev/null; then
  echo "(removing an old setup made with an unsupported Python)"
  rm -rf .venv
fi
if [ ! -d .venv ]; then
  $PY -m venv .venv
fi
source .venv/bin/activate
pip install --quiet --upgrade pip
pip install --quiet "mlx==0.32.3" "mlx-lm==0.32.0"

echo "== Running (keep the Mac plugged in and the lid open) =="
caffeinate -i python device_timing.py "$@"
