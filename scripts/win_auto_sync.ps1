param(
    [int]$IntervalSeconds = 10,
    [switch]$RunOnce
)

$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $PSScriptRoot
$CsprojPath = Join-Path $RepoRoot "src\AtasIndicators.csproj"
$BuiltDll = Join-Path $RepoRoot "src\bin\Release\net10.0\AtasCustomIndicators.dll"
$BuiltPdb = Join-Path $RepoRoot "src\bin\Release\net10.0\AtasCustomIndicators.pdb"
$AtasIndicatorsDir = Join-Path $env:APPDATA "ATAS X\Indicators"
$DotnetExe = "C:\Program Files\dotnet\dotnet.exe"

if (-not (Test-Path $DotnetExe)) {
    $DotnetExe = "dotnet"
}

if (-not (Test-Path $AtasIndicatorsDir)) {
    throw "ATAS X Indicators directory not found: $AtasIndicatorsDir"
}

function Invoke-BuildAndDeploy {
    Write-Host "[$(Get-Date -Format 'HH:mm:ss')] Building $CsprojPath ..." -ForegroundColor Cyan
    & $DotnetExe build $CsprojPath -c Release
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[$(Get-Date -Format 'HH:mm:ss')] Build failed (exit $LASTEXITCODE)." -ForegroundColor Red
        return
    }

    if (Test-Path $BuiltDll) {
        Copy-Item $BuiltDll $AtasIndicatorsDir -Force
        if (Test-Path $BuiltPdb) {
            Copy-Item $BuiltPdb $AtasIndicatorsDir -Force
        }
        Write-Host "[$(Get-Date -Format 'HH:mm:ss')] Deployed AtasCustomIndicators.dll -> $AtasIndicatorsDir" -ForegroundColor Green
        Write-Host ">>> Please refresh indicators in ATAS X chart. <<<" -ForegroundColor Yellow
    } else {
        Write-Host "[$(Get-Date -Format 'HH:mm:ss')] Built DLL not found at $BuiltDll" -ForegroundColor Red
    }
}

Set-Location $RepoRoot

if ($RunOnce) {
    git pull --ff-only
    Invoke-BuildAndDeploy
    exit 0
}

Write-Host "Watching GitHub remote every ${IntervalSeconds}s in $RepoRoot ..." -ForegroundColor Green
Write-Host "Target ATAS directory: $AtasIndicatorsDir"
Write-Host "Press Ctrl+C to stop.`n"

while ($true) {
    try {
        git fetch origin --quiet
        if ($LASTEXITCODE -eq 0) {
            $local = (git rev-parse HEAD).Trim()
            $remote = (git rev-parse "@{u}" 2>$null)
            if ($remote) {
                $remote = $remote.Trim()
                if ($local -ne $remote) {
                    Write-Host "[$(Get-Date -Format 'HH:mm:ss')] New commit detected ($remote). Pulling..." -ForegroundColor Yellow
                    git pull --ff-only
                    if ($LASTEXITCODE -eq 0) {
                        Invoke-BuildAndDeploy
                    }
                }
            }
        }
    } catch {
        Write-Host "[$(Get-Date -Format 'HH:mm:ss')] Sync error: $_" -ForegroundColor Red
    }

    Start-Sleep -Seconds $IntervalSeconds
}
