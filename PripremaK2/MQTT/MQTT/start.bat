@echo off
rem Starts the broker. Options: task numbers (start.bat 1 2 3) or -Stop
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start.ps1" %*
if "%~1"=="" pause
