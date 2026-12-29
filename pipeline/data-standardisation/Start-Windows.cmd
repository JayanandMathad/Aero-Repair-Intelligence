@echo off
cd /d "%~dp0"
set "src=demo\ARI-stage.sqlite"
if exist "output\ARI-stage.sqlite" set "src=output\ARI-stage.sqlite"
if not "%~1"=="" set "src=%~1"
set "dest=review-%RANDOM%-%RANDOM%"
python normalise.py "%src%" "%dest%"
if not errorlevel 1 start "" explorer.exe "%dest%"
pause
