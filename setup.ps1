# One-time setup for Windows. Run: powershell -ExecutionPolicy Bypass -File setup.ps1
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$python = if (Get-Command py -ErrorAction SilentlyContinue) { "py" } else { "python" }
& $python -c "import sys; sys.exit(sys.version_info < (3, 9))"
if ($LASTEXITCODE -ne 0) { Write-Host "Python 3.9 or later is needed. Install it from python.org, then run this again."; exit 1 }

& $python -m venv .venv
if ($LASTEXITCODE -ne 0) { Write-Host "Could not create .venv."; exit 1 }
& .venv\Scripts\python.exe -m pip install --quiet --disable-pip-version-check "openpyxl>=3.1,<4" certifi
if ($LASTEXITCODE -ne 0) { Write-Host "Could not install the packages."; exit 1 }
New-Item -ItemType Directory -Force data, runs | Out-Null

Write-Host "Ready. Now run: claude"
Write-Host "Then type /find-leads"
