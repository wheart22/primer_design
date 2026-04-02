$ErrorActionPreference = 'Stop'

try {
    $root = Split-Path -Parent $MyInvocation.MyCommand.Path
    $backendDir = Join-Path $root 'backend'
    $frontendDir = Join-Path $root 'frontend'
    $backendVenv = Join-Path $backendDir '.venv'
    $backendPython = Join-Path $backendVenv 'Scripts\python.exe'
    $backendHealthUrl = 'http://127.0.0.1:8000/health'
    $frontendUrl = 'http://127.0.0.1:5173'

    function Wait-Url {
        param(
            [Parameter(Mandatory = $true)][string]$Url,
            [int]$TimeoutSeconds = 90
        )

        $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
        while ((Get-Date) -lt $deadline) {
            try {
                $response = Invoke-WebRequest -UseBasicParsing $Url -TimeoutSec 5
                if ($response.StatusCode -ge 200 -and $response.StatusCode -lt 500) {
                    return $true
                }
            }
            catch {
            }
            Start-Sleep -Seconds 1
        }

        return $false
    }

    Write-Host 'Preparing backend...'
    if (-not (Test-Path -LiteralPath $backendPython)) {
        & python -m venv $backendVenv
    }

    Write-Host 'Installing backend dependencies...'
    & $backendPython -m pip install -r (Join-Path $backendDir 'requirements.txt')
    if ($LASTEXITCODE -ne 0) {
        throw 'Backend dependency installation failed.'
    }

    Write-Host 'Stopping any old services first...'
    & (Join-Path $root 'stop_primer_design.ps1') | Out-Null

    Write-Host 'Starting backend...'
    $backendCommand = "Set-Location -LiteralPath '$backendDir'; `$Host.UI.RawUI.WindowTitle = 'Primer Design Backend'; & '$backendPython' -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
    $powershellExe = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
    Start-Process -FilePath $powershellExe -WorkingDirectory $backendDir -ArgumentList @('-NoExit', '-ExecutionPolicy', 'Bypass', '-Command', $backendCommand) | Out-Null

    if (-not (Wait-Url -Url $backendHealthUrl)) {
        throw 'Backend did not become ready. Check the backend window.'
    }

    Write-Host 'Starting frontend...'
    $frontendCommand = "Set-Location -LiteralPath '$frontendDir'; `$Host.UI.RawUI.WindowTitle = 'Primer Design Frontend'; if (-not (Test-Path -LiteralPath 'node_modules')) { & npm.cmd install }; & npm.cmd run dev -- --host 127.0.0.1 --port 5173"
    Start-Process -FilePath $powershellExe -WorkingDirectory $frontendDir -ArgumentList @('-NoExit', '-ExecutionPolicy', 'Bypass', '-Command', $frontendCommand) | Out-Null

    if (-not (Wait-Url -Url $frontendUrl -TimeoutSeconds 90)) {
        Write-Warning 'Frontend did not become ready in time. The browser will still be opened.'
    }

    Write-Host 'Opening browser...'
    Start-Process $frontendUrl | Out-Null
    Write-Host 'Done.'
    exit 0
}
catch {
    Write-Host ''
    Write-Host 'Startup failed:' -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}
