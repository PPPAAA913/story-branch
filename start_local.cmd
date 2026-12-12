@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto dependencies
python -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1
if not errorlevel 1 (
    python -m venv .venv
) else (
    py -3 -m venv .venv
)
if errorlevel 1 goto failed
:dependencies
".venv\Scripts\python.exe" -c "import fastapi, uvicorn; assert fastapi.__version__ == '0.115.12' and uvicorn.__version__ == '0.34.2'" >nul 2>&1
if errorlevel 1 (
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 goto failed
)
set "open_page=--open"
if /i "%~1"=="--no-open" set "open_page="
".venv\Scripts\python.exe" -m studio.review %open_page%
if errorlevel 1 goto failed
exit /b 0
:failed
echo Could not start the demo. See README.md for Python setup and troubleshooting.
pause
exit /b 1
