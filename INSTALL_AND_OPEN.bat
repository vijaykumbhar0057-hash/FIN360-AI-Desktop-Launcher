@echo off
setlocal
cd /d "%~dp0"
python -m unittest -v test_launcher test_v5 test_m2_fix test_m2_layout
if errorlevel 1 goto fail
python launcher.py --audit > install_inventory.txt
if errorlevel 1 goto fail
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0FIX_DESKTOP_ICON.ps1"
if errorlevel 1 echo Shortcut creation unavailable. Open OPEN_FIN360_V5.bat directly instead.
echo Starting v5.0.2. Existing financial module files are retained.
call "%~dp0OPEN_FIN360_V5.bat"
exit /b %errorlevel%
:fail
echo Installation checks failed. No financial model was modified.
pause
exit /b 1
