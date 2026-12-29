@echo off
cd /d "%~dp0"
if not exist inbox mkdir inbox
if not exist .venv\Scripts\python.exe python -m venv .venv
.venv\Scripts\python.exe -c "import pymupdf" || .venv\Scripts\python.exe -m pip install PyMuPDF==1.26.6
.venv\Scripts\python.exe extract.py inbox output
pause
