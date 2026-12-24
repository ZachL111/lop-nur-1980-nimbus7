#!/bin/sh
# One command: rebuilds every number, every figure and the paper from the files in data/, then checks the paper against the results.
#   ./rebuild.sh
# Needs Python 3.12 or newer and, the first time, the internet for five packages. Set PYTHON to use a particular one.
set -e
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  found=""
  for p in "$PYTHON" python3.12 python3.13 python3.14 python3 "$HOME"/.local/opt/python-3.12*/bin/python3.12; do
    [ -n "$p" ] || continue
    if "$p" -c 'import sys; sys.exit(sys.version_info < (3, 12))' >/dev/null 2>&1; then found="$p"; break; fi
  done
  if [ -z "$found" ]; then echo "Python 3.12 or newer is needed. Set PYTHON=/path/to/python3.12 and run again."; exit 2; fi
  "$found" -m venv .venv
  .venv/bin/python -m pip install --quiet --disable-pip-version-check -r requirements.txt
fi
exec .venv/bin/python code/rebuild.py "$@"
