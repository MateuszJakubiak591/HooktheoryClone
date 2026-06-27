$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$frontend = Join-Path $root "frontend"
$bundledNodeDir = Join-Path $env:USERPROFILE ".cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin"
$bundledNode = Join-Path $bundledNodeDir "node.exe"

Set-Location $frontend

if (Test-Path $bundledNode) {
  $env:Path = "$bundledNodeDir;$env:Path"
  & $bundledNode "node_modules\vite\bin\vite.js" --host 127.0.0.1 --port 5173
} else {
  npm run dev
}
