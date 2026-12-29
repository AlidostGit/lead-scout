#!/bin/bash
# Runs a project script with the project's own Python, on Mac, Linux or Windows (Git Bash).
# Usage: bash scripts/run.sh check_site.py|workbook.py [arguments]
set -euo pipefail
cd "$(dirname "$0")/.."

case "${1:-}" in
  check_site.py|workbook.py) script="scripts/$1"; shift ;;
  *) echo "Usage: bash scripts/run.sh check_site.py|workbook.py [arguments]" >&2; exit 2 ;;
esac

if [ -f .venv/Scripts/python.exe ]; then
  python=.venv/Scripts/python.exe
elif [ -x .venv/bin/python ]; then
  python=.venv/bin/python
else
  echo "Setup is not done. Run: bash setup.sh (Mac or Linux) or setup.ps1 (Windows)" >&2
  exit 1
fi

# Without UTF-8 mode, Windows can fail on accented names and symbols.
export PYTHONUTF8=1
exec "$python" "$script" "$@"
