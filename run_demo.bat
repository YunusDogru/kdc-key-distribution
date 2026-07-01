@echo off
REM ===================================================================
REM  run_demo.bat - One-shot demo/test runner (Windows) for the
REM  KDC key-distribution project. Equivalent of run_demo.sh.
REM
REM  Starts the KDC and Bob in the background, runs Alice (normal flow)
REM  and then alice_tampered (integrity test), prints all output in one
REM  window, and cleans up automatically.
REM
REM  Usage:  run_demo.bat   (double-click, or run from cmd)
REM ===================================================================
setlocal
chcp 65001 >nul
cd /d "%~dp0"

REM Pick a Python interpreter: prefer a local venv, else python on PATH.
if exist "venv\Scripts\python.exe" (
    set "PY=venv\Scripts\python.exe"
) else (
    set "PY=python"
)

set "KDC_LOG=kdc_demo.log"
set "BOB_LOG=bob_demo.log"

echo ===================================================================
echo  KDC Key-Distribution Demo - starting servers (KDC + Bob)
echo ===================================================================

REM Launch servers in their own (minimized) titled windows so we can
REM kill them by title on cleanup. Output goes to relative log files.
start "KDC_DEMO" /min cmd /c "%PY% -u kdc.py > %KDC_LOG% 2>&1"
start "BOB_DEMO" /min cmd /c "%PY% -u bob.py > %BOB_LOG% 2>&1"

REM Give the servers a moment to bind their ports.
timeout /t 2 /nobreak >nul

echo.
echo ########  SCENARIO 1: Normal flow (expect: Verification Successful)  ########
echo.
"%PY%" -u alice.py
timeout /t 1 /nobreak >nul

echo.
echo ########  SCENARIO 2: Tampered message (expect: Verification Failed)  ########
echo.
"%PY%" -u alice_tampered.py
timeout /t 1 /nobreak >nul

echo.
echo ====================================================================
echo  KDC LOG (server side)
echo ====================================================================
type "%KDC_LOG%"

echo.
echo ====================================================================
echo  BOB LOG (server side - verification results are here)
echo ====================================================================
type "%BOB_LOG%"

echo.
echo ====================================================================
echo  Demo finished. Verification results (from Bob):
echo ====================================================================
findstr /C:"Verification Successful" /C:"Verification Failed" "%BOB_LOG%"

REM ---- Cleanup: stop the server windows and remove the log files ----
taskkill /FI "WINDOWTITLE eq KDC_DEMO" /T /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq BOB_DEMO" /T /F >nul 2>&1
del "%KDC_LOG%" "%BOB_LOG%" >nul 2>&1

echo.
pause
endlocal
