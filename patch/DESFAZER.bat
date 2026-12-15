@echo off
setlocal
set "J=%~1"
if defined J if "%J:~-1%"=="\" set "J=%J:~0,-1%"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0aplicar.ps1" -Jogo "%J%" -Desfazer
echo.
pause
