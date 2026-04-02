$ErrorActionPreference = 'SilentlyContinue'

$ports = @(8000, 5173)
$stopped = $false

Write-Host 'Stopping services on ports 8000 and 5173...'
foreach ($port in $ports) {
    $connections = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if ($connections) {
        $connections | Select-Object -ExpandProperty OwningProcess -Unique | ForEach-Object {
            Stop-Process -Id $_ -Force
            $stopped = $true
        }
    }
}

Get-CimInstance Win32_Process | Where-Object {
    $_.Name -eq 'python.exe' -and $_.CommandLine -like '*uvicorn app.main:app*'
} | ForEach-Object {
    Stop-Process -Id $_.ProcessId -Force
    $stopped = $true
}

Get-CimInstance Win32_Process | Where-Object {
    $_.Name -eq 'node.exe' -and $_.CommandLine -like '*vite*'
} | ForEach-Object {
    Stop-Process -Id $_.ProcessId -Force
    $stopped = $true
}

if ($stopped) {
    Write-Host 'Done.'
} else {
    Write-Host 'No running backend/frontend process found.'
}
