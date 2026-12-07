@echo off
chcp 65001 >nul
setlocal EnableExtensions
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
set "MPLCONFIGDIR=%TEMP%\moc_sang_mpl"

pushd "%~dp0"
set "ROOT_DIR=%CD%"

:: Auto-detect Python interpreter (workspace .python312 -> .venv -> python -> py -3)
set "PY_EXE="
if exist "%ROOT_DIR%\..\.python312\python.exe" (
    set "PY_EXE=%ROOT_DIR%\..\.python312\python.exe"
) else if exist "%ROOT_DIR%\.venv\Scripts\python.exe" (
    set "PY_EXE=%ROOT_DIR%\.venv\Scripts\python.exe"
) else (
    for /f "delims=" %%P in ('where python 2^>nul') do (
        if not defined PY_EXE set "PY_EXE=%%P"
    )
    if not defined PY_EXE (
        for /f "delims=" %%P in ('py -3 -c "import sys; print(sys.executable)" 2^>nul') do set "PY_EXE=%%P"
    )
)

if "%PY_EXE%"=="" (
    echo [ERROR] Khong tim thay Python 3.11/3.12 tren may. Vui long cai Python va thu lai.
    popd
    pause
    exit /b 1
)

:: Support direct CLI mode for automation/testing
if /i "%~1"=="--check" goto :DO_CHECK
if /i "%~1"=="--pipeline" goto :DO_PIPELINE
if /i "%~1"=="--interactive" goto :DO_INTERACTIVE
if /i "%~1"=="--web" goto :DO_WEB
if /i "%~1"=="--all" goto :DO_ALL

:MENU
cls
echo ============================================================================
echo   CHUOI CA PHE MOC SANG - BAI GIUA KY DA301 (DE 02) LAUNCHER
echo   Thu muc: %ROOT_DIR%
echo   Python : %PY_EXE%
echo ============================================================================
echo.
echo   [1] Chay toan bo Pipeline (Skill 1-4 + Log Timestamp + HITL Audit)
echo   [2] Chay Pipeline co hoi xac nhan thu cong HITL Gates (--interactive)
echo   [3] Mo Web App Dashboard (FastAPI + Chart.js tai http://127.0.0.1:8000)
echo   [4] CHAY TAT CA (Chay Pipeline + QA 8/8 -> Sau do mo Web App)
echo   [5] Kiem tra moi truong & cai thu vien con thieu (pip install)
echo   [6] Mo Trang Web Tong hop Toan bo Noi dung Bai lam (BAI_GIUA_KY_DA301_TOAN_BO.html)
echo   [0] Thoat
echo.
set /p "CHOICE=Chon che do (0-6, mac dinh 4): "
if "%CHOICE%"=="" set "CHOICE=4"

if "%CHOICE%"=="1" goto :DO_PIPELINE_PAUSE
if "%CHOICE%"=="2" goto :DO_INTERACTIVE_PAUSE
if "%CHOICE%"=="3" goto :DO_WEB
if "%CHOICE%"=="4" goto :DO_ALL
if "%CHOICE%"=="5" goto :DO_INSTALL_PAUSE
if "%CHOICE%"=="6" goto :DO_PORTAL
if "%CHOICE%"=="0" goto :END
echo Lua chon khong hop le!
timeout /t 2 >nul
goto :MENU

:ENSURE_DEPS
"%PY_EXE%" -c "import fastapi, uvicorn, pandas, numpy" >nul 2>&1
if errorlevel 1 (
    echo [INFO] Dang cai dat thu vien Web App tu moc_sang_analytics_agent\requirements.txt...
    "%PY_EXE%" -m pip install -r "%ROOT_DIR%\moc_sang_analytics_agent\requirements.txt"
)
exit /b 0

:ENSURE_FULL_DEPS
call :ENSURE_DEPS
"%PY_EXE%" -c "import matplotlib, scipy" >nul 2>&1
if errorlevel 1 (
    echo [INFO] Dang cai dat matplotlib, scipy cho Skill 2 EDA...
    "%PY_EXE%" -m pip install matplotlib scipy
)
exit /b 0

:DO_CHECK
"%PY_EXE%" -c "import sys, fastapi, uvicorn, pandas, numpy, matplotlib, scipy; print('ENV_OK', sys.version.split()[0], pandas.__version__, numpy.__version__)"
set "RC=%errorlevel%"
popd
exit /b %RC%

:DO_INSTALL_PAUSE
call :ENSURE_FULL_DEPS
echo [OK] Moi truong va thu vien da san sang.
pause
goto :MENU

:DO_PORTAL
start "" "%ROOT_DIR%\BAI_GIUA_KY_DA301_TOAN_BO.html"
goto :MENU

:DO_PIPELINE
call :ENSURE_FULL_DEPS
echo.
echo [INFO] Dang chay run_pipeline.py (4 Skills + Timestamped Logs + HITL Audit)...
"%PY_EXE%" "%ROOT_DIR%\run_pipeline.py"
set "RC=%errorlevel%"
popd
exit /b %RC%

:DO_PIPELINE_PAUSE
call :ENSURE_FULL_DEPS
echo.
echo [INFO] Dang chay run_pipeline.py (4 Skills + Timestamped Logs + HITL Audit)...
"%PY_EXE%" "%ROOT_DIR%\run_pipeline.py"
echo.
echo [DONE] Xem log tai: output\logs\pipeline_console.log va output\HITL_Gates_Confirmation_Log.md
pause
goto :MENU

:DO_INTERACTIVE
call :ENSURE_FULL_DEPS
"%PY_EXE%" "%ROOT_DIR%\run_pipeline.py" --interactive
set "RC=%errorlevel%"
popd
exit /b %RC%

:DO_INTERACTIVE_PAUSE
call :ENSURE_FULL_DEPS
"%PY_EXE%" "%ROOT_DIR%\run_pipeline.py" --interactive
pause
goto :MENU

:DO_WEB
call :ENSURE_DEPS
echo.
echo [INFO] Khoi chay Moc Sang Data Analytics Agent Web App tai http://127.0.0.1:8000
echo [INFO] Nhan Ctrl+C trong cua so nay de tat server khi xong.
start "" /b cmd /c "ping 127.0.0.1 -n 3 >nul & start http://127.0.0.1:8000"
pushd "%ROOT_DIR%\moc_sang_analytics_agent"
"%PY_EXE%" -m uvicorn api.index:app --host 127.0.0.1 --port 8000
popd
goto :END

:DO_ALL
call :ENSURE_FULL_DEPS
echo.
echo [BUOC 1/2] Dang chay Pipeline Skills 1-4 + QA 8/8 Tests + Logs...
"%PY_EXE%" "%ROOT_DIR%\run_pipeline.py"
if errorlevel 1 (
    echo [ERROR] Pipeline bi dung (HITL Gate hoac loi thuc thi). Khong mo Web App.
    pause
    goto :MENU
)
echo.
echo [BUOC 2/2] Pipeline PASS 100%%! Dang mo Web App tai http://127.0.0.1:8000 ...
start "" /b cmd /c "ping 127.0.0.1 -n 3 >nul & start http://127.0.0.1:8000"
pushd "%ROOT_DIR%\moc_sang_analytics_agent"
"%PY_EXE%" -m uvicorn api.index:app --host 127.0.0.1 --port 8000
popd

:END
popd
exit /b 0
