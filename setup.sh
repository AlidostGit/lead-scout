#!/bin/bash
# One-time setup for Mac, Linux and Windows. On Windows, run it in Git Bash.
# Run from anywhere: bash path/to/lead-scout-workflow/setup.sh
set -euo pipefail
cd "$(dirname "$0")"

# "py -3" is the Windows launcher. Each candidate is run, because Windows can
# have a "python3" that only opens the Microsoft Store.
python=()
for candidate in "python3" "python" "py -3"; do
  read -r -a try <<< "$candidate"
  if "${try[@]}" -c 'import sys; sys.exit(sys.version_info < (3, 9))' >/dev/null 2>&1; then
    python=("${try[@]}")
    break
  fi
done
if [ ${#python[@]} -eq 0 ]; then
  echo "Python 3.9 or later is needed. Install it from python.org, then run this again."
  exit 1
fi

"${python[@]}" -m venv .venv
if [ -f .venv/Scripts/python.exe ]; then
  venv_python=.venv/Scripts/python.exe
else
  venv_python=.venv/bin/python
fi
"$venv_python" -m pip install --quiet --disable-pip-version-check "openpyxl>=3.1,<4" certifi
mkdir -p data runs

echo "Ready. Now run:"
echo "  cd \"$PWD\" && claude"
echo "Then type /find-leads"
