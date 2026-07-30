@echo off
REM ============================================================
REM  ONE-TIME SETUP for the Land Values (ATTOM) updater.
REM  The pipeline uses only Python's standard library, so there
REM  is nothing to pip-install - this just checks Python and
REM  helps you drop in your ATTOM API key.
REM ============================================================
cd /d "%~dp0"
echo.
echo Checking for Python...
python --version >nul 2>&1
if errorlevel 1 (
  echo.
  echo   Python is not installed or not on PATH.
  echo   Install it from https://www.python.org/downloads/ and be sure to
  echo   tick "Add python.exe to PATH" during install, then run setup.cmd again.
  echo.
  pause
  exit /b 1
)

if not exist "attom_api_key.txt" (
  copy /y "attom_api_key.txt.example" "attom_api_key.txt" >nul
  echo.
  echo   Created attom_api_key.txt - open it in Notepad and paste your ATTOM
  echo   API key on the first line ^(replace the PASTE-... placeholder^).
)

echo.
echo ============================================================
echo  Setup complete.
echo   1^) Put your ATTOM key in  attom_api_key.txt
echo   2^) Double-click  run_update.cmd  to refresh the land values.
echo ============================================================
echo.
pause
