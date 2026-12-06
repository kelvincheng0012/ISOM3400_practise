@echo off
setlocal
cd /d "%~dp0"

set "PY_EXE="
if exist "C:\Users\lamch\miniconda3\python.exe" (
    set "PY_EXE=C:\Users\lamch\miniconda3\python.exe"
) else if exist "%USERPROFILE%\miniconda3\python.exe" (
    set "PY_EXE=%USERPROFILE%\miniconda3\python.exe"
) else if exist "%USERPROFILE%\anaconda3\python.exe" (
    set "PY_EXE=%USERPROFILE%\anaconda3\python.exe"
) else (
    for /f "delims=" %%P in ('where python 2^>nul') do (
        echo "%%P" | findstr /I "WindowsApps" >nul
        if errorlevel 1 (
            set "PY_EXE=%%P"
            goto :found
        )
    )
)

:found
if "%PY_EXE%"=="" (
    echo [ERROR] Could not find Python / Miniconda installation.
    pause
    exit /b 1
)

echo Launching ISOM 3400 Practical Exam Studio using:
echo %PY_EXE%
echo.
"%PY_EXE%" -m streamlit run "%~dp0app.py" --server.headless false
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to start Streamlit. Press any key to exit.
    pause
)
