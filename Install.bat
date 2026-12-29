@echo off
setlocal
echo Starting FormatForge setup for FFmpeg and FFprobe...
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "%~dp0scripts\setup.ps1" Install
set "result=%errorlevel%"
pause
exit /b %result%
