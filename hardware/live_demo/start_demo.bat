@echo off
rem Kibbly live demo, Windows: double click this file. It serves this folder on http://localhost:8080
rem and opens it in the browser. Use Chrome or Edge: Web Serial, needed to read the board, only works there.
cd /d "%~dp0"
start "Kibbly demo server (close to stop)" python -m http.server 8080 --bind 127.0.0.1
timeout /t 2 /nobreak >nul
start "" "http://localhost:8080"
