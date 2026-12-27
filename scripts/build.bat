@echo off
setlocal
pushd "%~dp0.." || exit /b 1
if not defined BUILD_PYTHON set "BUILD_PYTHON=python"
set "NUITKA_CACHE_DIR=%CD%\build\nuitka-cache"
if not exist "%NUITKA_CACHE_DIR%" mkdir "%NUITKA_CACHE_DIR%"
"%BUILD_PYTHON%" -m nuitka --standalone --enable-plugin=tk-inter --assume-yes-for-downloads ^
 --include-package-data=customtkinter ^
 --nofollow-import-to=pillow_heif,pi_heif,_pillow_heif,_pi_heif ^
 --product-name=FormatForge --file-description="FormatForge photo converter" ^
 --product-version=1.0.0.0 --file-version=1.0.0.0 ^
 --windows-console-mode=disable --output-filename=FormatForge.exe ^
 --output-dir=build --report=build\report.xml main.py
if errorlevel 1 exit /b 1
"%BUILD_PYTHON%" scripts\package.py
if errorlevel 1 exit /b 1
popd
