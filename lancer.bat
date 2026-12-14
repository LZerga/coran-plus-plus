@echo off
rem Recalcule toute l'etude des mutashabihat (M-95 : une seule commande, depuis un code enregistre) et ouvre l'accueil.
cd /d "%~dp0"
"..\.venv\Scripts\python.exe" -X utf8 -m etude.tout --ouvrir
pause
