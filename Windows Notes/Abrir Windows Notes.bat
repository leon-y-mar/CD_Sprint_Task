@echo off
rem Abre Windows Notes como ventana de app (sin barra del navegador) usando Microsoft Edge.
set "APP=%~dp0index.html"
set "APP=%APP:\=/%"
start "" msedge --app="file:///%APP%" --window-size=1200,780
if errorlevel 1 start "" "%~dp0index.html"
