@echo off
title AI Resume Analyzer
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
  echo Python 3.10 or newer was not found. Install Python and enable Add Python to PATH.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  echo Creating Python environment...
  python -m venv .venv
  if errorlevel 1 (
    echo Could not create virtual environment.
    pause
    exit /b 1
  )
)
echo Installing required packages. Internet is needed the first time.
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
  echo Package installation failed. Check internet connection and try again.
  pause
  exit /b 1
)
echo.
echo Open http://127.0.0.1:5000 in your browser.
".venv\Scripts\python.exe" main.py
pause
