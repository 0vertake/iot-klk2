<#
Starts the MQTT broker (Mosquitto in Docker)

    .\start.bat          broker only
    .\start.bat 2        broker + task 2 script in a new window
    .\start.bat 1 2 3    broker + all task scripts
    .\start.bat -Stop    stop the broker
#>
param(
    [switch]$Stop,
    [Parameter(ValueFromRemainingArguments = $true)][string[]]$Tasks
)

$root      = $PSScriptRoot
$brokerDir = Join-Path $root 'broker'
$scriptDir = Join-Path $root 'skripte'
$scripts   = @{ '1' = 'zadatak1_boja.py'; '2' = 'zadatak2_rastojanje.py'; '3' = 'zadatak3_matematika.py' }

function Test-Docker {
    docker info *> $null
    return $LASTEXITCODE -eq 0
}

function Test-Port([int]$port) {
    $tcp = New-Object System.Net.Sockets.TcpClient
    try { $tcp.Connect('127.0.0.1', $port); return $true } catch { return $false } finally { $tcp.Close() }
}

if ($Stop) {
    Push-Location $brokerDir
    docker compose -p mqtt-kolokvijum down
    Pop-Location
    exit
}

# docker
if (-not (Test-Docker)) {
    $dockerDesktop = Join-Path $env:ProgramFiles 'Docker\Docker\Docker Desktop.exe'
    if (-not (Test-Path $dockerDesktop)) {
        Write-Host 'Docker is not running and Docker Desktop was not found.' -ForegroundColor Red
        exit 1
    }
    Write-Host 'Starting Docker Desktop...' -NoNewline
    Start-Process $dockerDesktop
    $deadline = (Get-Date).AddSeconds(180)
    while (-not (Test-Docker)) {
        if ((Get-Date) -gt $deadline) {
            Write-Host ' timed out. Start Docker Desktop manually and try again.' -ForegroundColor Red
            exit 1
        }
        Write-Host '.' -NoNewline
        Start-Sleep -Seconds 3
    }
    Write-Host ' OK'
}

# broker
Write-Host 'Starting MQTT broker...'
Push-Location $brokerDir
docker compose -p mqtt-kolokvijum up -d
$ok = $LASTEXITCODE -eq 0
Pop-Location
if (-not $ok) {
    Write-Host 'docker compose failed.' -ForegroundColor Red
    exit 1
}

$deadline = (Get-Date).AddSeconds(30)
while (-not (Test-Port 1883)) {
    if ((Get-Date) -gt $deadline) {
        Write-Host 'Broker is not responding on port 1883.' -ForegroundColor Red
        exit 1
    }
    Start-Sleep -Milliseconds 500
}
Write-Host 'Broker is running on port 1883.' -ForegroundColor Green

# python packages
python -c "import paho.mqtt" *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host 'Installing paho-mqtt...'
    python -m pip install -r (Join-Path $root 'requirements.txt')
}

# firewall
$rule = Get-NetFirewallRule -DisplayName 'MQTT 1883' -ErrorAction SilentlyContinue
if (-not $rule) {
    Write-Host ''
    Write-Host 'If devices can not connect, allow port 1883 (PowerShell as administrator):' -ForegroundColor Yellow
    Write-Host '    New-NetFirewallRule -DisplayName "MQTT 1883" -Direction Inbound -Protocol TCP -LocalPort 1883 -Action Allow'
}

# task scripts
foreach ($t in $Tasks) {
    if (-not $scripts.ContainsKey($t)) {
        Write-Host "Unknown task '$t' (use 1, 2 or 3)." -ForegroundColor Red
        continue
    }
    $file = $scripts[$t]
    $cmd = "`$host.UI.RawUI.WindowTitle = 'Task $t'; Set-Location '$scriptDir'; python $file"
    Start-Process powershell -ArgumentList '-NoExit', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', $cmd
}

# broker address
$ips = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
    Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' -and $_.InterfaceAlias -notmatch 'vEthernet|WSL|Loopback' } |
    Select-Object -ExpandProperty IPAddress

Write-Host ''
Write-Host 'Broker address:' -ForegroundColor Green
foreach ($ip in $ips) { Write-Host "    $ip : 1883" -ForegroundColor Yellow }
Write-Host ''
Write-Host 'Task scripts (folder skripte):'
Write-Host '    python zadatak1_boja.py'
Write-Host '    python zadatak2_rastojanje.py'
Write-Host '    python zadatak3_matematika.py'
Write-Host '    python monitor.py'
Write-Host 'Stop the broker:  .\start.bat -Stop'
