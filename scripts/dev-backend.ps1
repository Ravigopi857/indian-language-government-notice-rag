$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $PSScriptRoot
$BackendDir = Join-Path $RepoRoot "backend"
$VenvPython = Join-Path $BackendDir ".venv\Scripts\python.exe"

$PythonExe = if (Test-Path $VenvPython) { $VenvPython } else { "python" }
$ApiHost = if ($env:API_HOST) { $env:API_HOST } else { "127.0.0.1" }
$ApiPort = if ($env:API_PORT) { $env:API_PORT } else { "8000" }

Push-Location $BackendDir
try {
    Write-Host "Starting BharatDocs AI backend on http://${ApiHost}:${ApiPort}..." -ForegroundColor Cyan
    & $PythonExe -m uvicorn app.main:app --reload --host $ApiHost --port $ApiPort
}
finally {
    Pop-Location
}

