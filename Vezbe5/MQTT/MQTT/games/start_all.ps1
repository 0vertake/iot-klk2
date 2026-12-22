<#
Starts the MQTT broker (Docker) and all four games, each in its own window.

    .\start_all.bat              broker + snake, invaders, tennis, cycles
                                 (one full-screen window, each game in 1/4 of the screen)
    .\start_all.bat -Separate    every game in its own maximized window instead
    .\start_all.bat -Stop        stop the broker

(start_all.bat runs this script with -ExecutionPolicy Bypass, so it also works
 when running .ps1 scripts is disabled on the computer.)
#>
param(
    [switch]$Separate,
    [switch]$Stop
)

$gamesDir  = $PSScriptRoot
$brokerDir = (Resolve-Path (Join-Path $PSScriptRoot '..\broker')).Path

function Test-Docker {
    docker info *> $null
    return $LASTEXITCODE -eq 0
}

function Test-Port([int]$port) {
    $tcp = New-Object System.Net.Sockets.TcpClient
    try {
        $tcp.Connect('127.0.0.1', $port)
        return $true
    } catch {
        return $false
    } finally {
        $tcp.Close()
    }
}

function Get-GameCommand([string]$game) {
    # no ";" in here - Windows Terminal uses ";" to separate its own commands
    return "powershell -NoExit -NoProfile -ExecutionPolicy Bypass -File `"$gamesDir\run_game.ps1`" $game"
}

function Start-GamesInQuadrants {
    # One maximized Windows Terminal window split into 4 panes:
    #   SNAKE          | ALIEN INVASION
    #   TABLE TENNIS   | LIGHT CYCLES
    $pane = "--suppressApplicationTitle -d `"$gamesDir`""
    $wtArgs = @(
        "-w new -M new-tab --title SNAKE $pane $(Get-GameCommand 'snake.py')",
        "split-pane -V --title `"ALIEN INVASION`" $pane $(Get-GameCommand 'invaders.py')",
        "split-pane -H --title `"LIGHT CYCLES`" $pane $(Get-GameCommand 'cycles.py')",
        "move-focus left",
        "split-pane -H --title `"TABLE TENNIS`" $pane $(Get-GameCommand 'tennis.py')"
    ) -join ' ; '
    Start-Process wt -ArgumentList $wtArgs
}

function Start-GameWindow([string]$title, [string]$game) {
    # fallback without Windows Terminal: one maximized window per game
    $script = "`$host.UI.RawUI.WindowTitle = '$title'; & '$gamesDir\run_game.ps1' $game"
    Start-Process powershell -ArgumentList '-NoExit', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', $script -WindowStyle Maximized
}

# ---------------------------------------------------------------- stop

if ($Stop) {
    Push-Location $brokerDir
    docker compose -p mqtt5 down
    Pop-Location
    exit
}

# ---------------------------------------------------------------- docker

if (-not (Test-Docker)) {
    $dockerDesktop = Join-Path $env:ProgramFiles 'Docker\Docker\Docker Desktop.exe'
    if (-not (Test-Path $dockerDesktop)) {
        Write-Host 'Docker is not running and Docker Desktop was not found. Start Docker and try again.' -ForegroundColor Red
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

# ---------------------------------------------------------------- broker

Write-Host 'Starting the MQTT broker (Mosquitto)...'
Push-Location $brokerDir
docker compose -p mqtt5 up -d
$composeOk = $LASTEXITCODE -eq 0
Pop-Location
if (-not $composeOk) {
    Write-Host 'docker compose failed, see the message above.' -ForegroundColor Red
    exit 1
}

$deadline = (Get-Date).AddSeconds(30)
while (-not (Test-Port 1883)) {
    if ((Get-Date) -gt $deadline) {
        Write-Host 'The broker is not answering on port 1883.' -ForegroundColor Red
        exit 1
    }
    Start-Sleep -Milliseconds 500
}
Write-Host 'Broker is running on port 1883.' -ForegroundColor Green

# ---------------------------------------------------------------- python packages

python -c "import paho.mqtt, curses" *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host 'Installing Python packages...'
    python -m pip install -r (Join-Path $gamesDir 'requirements.txt')
}

# ---------------------------------------------------------------- games

if ((Get-Command wt -ErrorAction SilentlyContinue) -and -not $Separate) {
    Start-GamesInQuadrants
} else {
    if (-not $Separate) {
        Write-Host 'Windows Terminal (wt) not found - opening every game in its own window.' -ForegroundColor Yellow
    }
    Start-GameWindow 'SNAKE'          'snake.py'
    Start-GameWindow 'ALIEN INVASION' 'invaders.py'
    Start-GameWindow 'TABLE TENNIS'   'tennis.py'
    Start-GameWindow 'LIGHT CYCLES'   'cycles.py'
}

# ---------------------------------------------------------------- broker address

$ips = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
    Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' -and $_.InterfaceAlias -notmatch 'vEthernet|WSL|Loopback' } |
    Select-Object -ExpandProperty IPAddress

Write-Host ''
Write-Host 'All games started. Broker address:' -ForegroundColor Green
foreach ($ip in $ips) { Write-Host "    $ip : 1883" -ForegroundColor Yellow }
Write-Host ''
Write-Host 'Topics:  snake  |  invaders/<name>  |  tennis/<name>  |  cycles/<name>'
Write-Host 'In a game window: q = quit, r = reset.  If a game says the window is too small,'
Write-Host 'maximize the window and run the same command again (Up arrow + Enter).'
Write-Host 'Stop the broker at the end:  .\start_all.bat -Stop'
