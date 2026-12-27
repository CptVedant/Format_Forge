@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "%~dp0scripts\setup.ps1" Install
set "result=%errorlevel%"
pause
exit /b %result%
