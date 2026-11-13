@echo off
rem Recalcule toute l'etude des mutashabihat et ouvre la page d'accueil.
cd /d "%~dp0"
"..\.venv\Scripts\python.exe" -X utf8 -m etude --ouvrir
pause
