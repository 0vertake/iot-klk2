@echo off
rem Double-click to start the broker and all games. Options: -Separate, -Stop
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start_all.ps1" %*
if "%~1"=="" pause
