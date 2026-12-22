<#
Runs one game. Used by start_all.ps1 for every window/pane.

    .\run_game.ps1 snake.py
#>
param(
    [Parameter(Mandatory = $true)][string]$Game
)

Set-Location $PSScriptRoot
# wait until the window/pane has its final size - the games measure it only at start
Start-Sleep -Milliseconds 1500
python $Game

Write-Host ''
Write-Host "Game stopped. To start it again:  python $Game" -ForegroundColor Yellow
