@echo off
setlocal
set "DIR=%~dp0"

if exist "%DIR%.venv\Scripts\activate.bat" (
    call "%DIR%.venv\Scripts\activate.bat"
) else if exist "%DIR%venv\Scripts\activate.bat" (
    call "%DIR%venv\Scripts\activate.bat"
) else (
    echo [INFO] Virtual environment tidak ditemukan, membuat .venv baru...
    python -m venv "%DIR%.venv"
    call "%DIR%.venv\Scripts\activate.bat"
    pip install -r "%DIR%requirements.txt"
)

set "FLASK_APP=%DIR%app.py"
set "FLASK_ENV=development"

echo ==========================================================
echo PlaySense: Video Game Rating Classification System
echo ==========================================================

python "%DIR%app.py"
pause
