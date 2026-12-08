param(
    [ValidatePattern('^(latest|sha-[0-9a-f]{7,40})$')]
    [string]$ImageTag = "latest",

    [ValidateRange(30, 600)]
    [int]$ReadyTimeoutSeconds = 180
)

$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$ComposeFiles = @(
    "-f", (Join-Path $ProjectRoot "compose.yaml"),
    "-f", (Join-Path $ProjectRoot "compose.ghcr.yaml")
)

$PreviousTag = [Environment]::GetEnvironmentVariable("GHCR_TAG", "Process")
$DeploymentStarted = $false

function Wait-ForApiReady {
    param([int]$TimeoutSeconds)

    $ReadyUrl = "http://localhost:8001/api/v1/ready"
    $Deadline = (Get-Date).AddSeconds($TimeoutSeconds)

    while ((Get-Date) -lt $Deadline) {
        try {
            $Health = Invoke-RestMethod -Uri $ReadyUrl -TimeoutSec 5

            if ($Health.status -eq "READY") {
                return $true
            }
        }
        catch {
            # Retry while the API starts.
        }

        Start-Sleep -Seconds 5
    }

    return $false
}

try {
    Push-Location $ProjectRoot

    # Identify the currently running version for automatic recovery.
    Write-Host "`nInspecting currently deployed image..."

    $CurrentContainer = & docker inspect localai-chatbot-api

    if ($LASTEXITCODE -ne 0) {
        throw "Unable to inspect the existing API container."
    }

    $CurrentContainer = $CurrentContainer | ConvertFrom-Json
    $CurrentRevision = $CurrentContainer[0].Config.Labels.'org.opencontainers.image.revision'

    if ($CurrentRevision -notmatch '^[0-9a-f]{40}$') {
        throw "Current container does not have a valid Git revision label. Cannot safely determine rollback image."
    }

    $RollbackTag = "sha-$($CurrentRevision.Substring(0, 7))"

    Write-Host "Current revision: $CurrentRevision"
    Write-Host "Automatic rollback tag: $RollbackTag"

    $env:GHCR_TAG = $ImageTag

    Write-Host "`nStep 1: Pulling requested image: $ImageTag"
    & docker compose @ComposeFiles pull api

    if ($LASTEXITCODE -ne 0) {
        throw "Image pull failed. Existing API container was not intentionally replaced."
    }

    Write-Host "`nStep 2: Deploying API image..."
    $DeploymentStarted = $true

    & docker compose @ComposeFiles up -d --no-deps --force-recreate api

    if ($LASTEXITCODE -ne 0) {
        throw "API container deployment command failed."
    }

    Write-Host "`nStep 3: Checking API readiness..."

    if (-not (Wait-ForApiReady -TimeoutSeconds $ReadyTimeoutSeconds)) {
        throw "API did not become READY within $ReadyTimeoutSeconds seconds."
    }

    Write-Host "`nDeployment successful!" -ForegroundColor Green
    Write-Host "Image tag: $ImageTag"
    Write-Host "API: http://localhost:8001"
    Write-Host "Readiness: READY" -ForegroundColor Green
}
catch {
    $DeploymentError = $_.Exception.Message

    Write-Host "`nDeployment failed: $DeploymentError" -ForegroundColor Red

    if ($DeploymentStarted) {
        Write-Host "`nAttempting automatic rollback to $RollbackTag..." -ForegroundColor Yellow

        try {
            $env:GHCR_TAG = $RollbackTag

            & docker compose @ComposeFiles pull api

            if ($LASTEXITCODE -ne 0) {
                throw "Could not pull rollback image."
            }

            & docker compose @ComposeFiles up -d --no-deps --force-recreate api

            if ($LASTEXITCODE -ne 0) {
                throw "Could not recreate API with rollback image."
            }

            if (-not (Wait-ForApiReady -TimeoutSeconds $ReadyTimeoutSeconds)) {
                throw "Restored API did not become READY."
            }

            Write-Host "`nAutomatic rollback successful. API is READY." -ForegroundColor Green
        }
        catch {
            Write-Host "`nAUTOMATIC ROLLBACK FAILED: $($_.Exception.Message)" -ForegroundColor Red
            Write-Host "Inspect API logs before attempting further changes."
        }
    }

    throw "Deployment operation failed: $DeploymentError"
}
finally {
    if ($null -eq $PreviousTag) {
        Remove-Item Env:GHCR_TAG -ErrorAction SilentlyContinue
    }
    else {
        $env:GHCR_TAG = $PreviousTag
    }

    if ((Get-Location).Path -eq $ProjectRoot) {
        Pop-Location
    }
}
