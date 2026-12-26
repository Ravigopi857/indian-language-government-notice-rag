$ErrorActionPreference = "Stop"

param(
    [string]$BaseUrl = "http://127.0.0.1:8000"
)

$LivenessUrl = "$BaseUrl/api/v1/health"
$ReadinessUrl = "$BaseUrl/api/v1/health/ready"

Write-Host "Checking liveness: $LivenessUrl" -ForegroundColor Cyan
$Liveness = Invoke-RestMethod -Uri $LivenessUrl -Method Get -TimeoutSec 5
$Liveness | ConvertTo-Json -Depth 5

Write-Host "`nChecking readiness: $ReadinessUrl" -ForegroundColor Cyan
$Readiness = Invoke-RestMethod -Uri $ReadinessUrl -Method Get -TimeoutSec 5
$Readiness | ConvertTo-Json -Depth 5

