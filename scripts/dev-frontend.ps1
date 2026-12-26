$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $PSScriptRoot
$FrontendDir = Join-Path $RepoRoot "frontend"

Push-Location $FrontendDir
try {
    Write-Host "Starting BharatDocs AI frontend dev server..." -ForegroundColor Cyan
    npm run dev
}
finally {
    Pop-Location
}

