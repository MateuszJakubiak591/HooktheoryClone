$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$backend = Join-Path $root "backend"
$python = Join-Path $backend ".venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
  throw "Backend venv not found. Run backend setup from README.md first."
}

Set-Location $backend
& $python manage.py runserver 127.0.0.1:8000
