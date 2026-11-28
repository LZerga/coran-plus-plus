@echo off
rem Ouvre les pages de l'étude, sans rien recalculer.
rem Une petite fenêtre « serveur » reste ouverte : elle enregistre vos réponses aux validations dans le projet.
cd /d "%~dp0"
start "Serveur des pages - laisser ouvert" "..\.venv\Scripts\python.exe" -X utf8 etude\serveur.py 8765
timeout /t 2 /nobreak >nul
start "" "http://127.0.0.1:8765/validations.html"
