@echo off
pwsh.exe -NoProfile -File "%~dp0start_app.ps1"
if errorlevel 1 (
    echo.
    pause
    exit /b 1
)
