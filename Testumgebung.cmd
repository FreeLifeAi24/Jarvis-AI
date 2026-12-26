@echo off
setlocal
where docker.exe >nul 2>nul
if errorlevel 1 (
 echo Docker Desktop wird fuer die optionalen Container-Tests benoetigt.
 echo Aktiviere Linux-Container. Ohne Docker bleiben die statischen Pruefungen aktiv.
 pause
 exit /b 1
)
echo Dieses Setup laedt das offizielle Python-Testimage von Docker Hub.
choice /C JN /M "python:3.12-slim herunterladen"
if errorlevel 2 exit /b 0
docker pull python:3.12-slim
if errorlevel 1 (
 echo Download fehlgeschlagen. Pruefe Docker Desktop.
 pause
 exit /b 1
)
echo Jetzt in Jarvis unter Projekt auf Pruefen klicken.
pause
