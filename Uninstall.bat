@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "%~dp0scripts\setup.ps1" Uninstall
set "result=%errorlevel%"
pause
exit /b %result%
