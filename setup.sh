#!/bin/bash
# One-time setup. Run from anywhere: bash path/to/lead-scout-workflow/setup.sh
set -euo pipefail
cd "$(dirname "$0")"

if ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>/dev/null; then
  echo "Python 3.9 or later is needed. Install it from python.org, then run this again."
  exit 1
fi

python3 -m venv .venv
.venv/bin/python -m pip install --quiet --disable-pip-version-check "openpyxl>=3.1,<4" certifi
mkdir -p data runs

echo "Ready. Now run:"
echo "  cd \"$PWD\" && claude"
echo "Then type /find-leads"
