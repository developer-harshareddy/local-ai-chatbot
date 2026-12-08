param(
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^sha-[0-9a-f]{7,40}$')]
    [string]$ImageTag,

    [ValidateRange(30, 600)]
    [int]$ReadyTimeoutSeconds = 180
)

$ErrorActionPreference = "Stop"

$DeployScript = Join-Path $PSScriptRoot "deploy.ps1"

if (-not (Test-Path $DeployScript -PathType Leaf)) {
    throw "Deployment script not found: $DeployScript"
}

Write-Host "`nStarting rollback to image: $ImageTag" -ForegroundColor Yellow

try {
    & $DeployScript -ImageTag $ImageTag -ReadyTimeoutSeconds $ReadyTimeoutSeconds

    Write-Host "`nRollback completed successfully." -ForegroundColor Green
}
catch {
    Write-Host "`nRollback failed: $($_.Exception.Message)" -ForegroundColor Red
    throw
}
