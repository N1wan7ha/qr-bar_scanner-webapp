@echo off
setlocal

rem Run from anywhere
set "SCRIPT_DIR=%~dp0"
for %%I in ("%SCRIPT_DIR%..") do set "PROJECT_ROOT=%%~fI"
set "VENV_PY=%PROJECT_ROOT%\.venv\Scripts\python.exe"

if not exist "%VENV_PY%" (
  echo Creating venv at .venv ...
  python -m venv "%PROJECT_ROOT%\.venv"
)

echo Installing dependencies ...
"%VENV_PY%" -m pip --version >nul 2>nul
if errorlevel 1 (
  echo Bootstrapping pip (ensurepip) ...
  "%VENV_PY%" -m ensurepip --upgrade
)
"%VENV_PY%" -m pip install --upgrade pip
"%VENV_PY%" -m pip install -r "%PROJECT_ROOT%\requirements.txt"

echo Starting webapp ...
echo Open: http://127.0.0.1:5000
"%VENV_PY%" "%PROJECT_ROOT%\app.py"

endlocal
