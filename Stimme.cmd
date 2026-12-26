@echo off
cd /d "%~dp0"
py -3 -V >nul 2>&1
if errorlevel 1 goto python
py -3 voice_local.py
goto done
:python
python -V >nul 2>&1
if errorlevel 1 goto missing
python voice_local.py
goto done
:missing
echo Bitte Python 3.10 oder neuer installieren und erneut starten.
pause
exit /b 1
:done
pause
