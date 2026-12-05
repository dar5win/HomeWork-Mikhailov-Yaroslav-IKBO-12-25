@echo off
setlocal
cd /d "%~dp0"
if exist "%~dp0..\offline\lark\__init__.py" (
    set "PYTHONPATH=%~dp0..\offline;%PYTHONPATH%"
)
if not defined PYTHON_EXE (
    set "PYTHON_EXE=python"
    where python.exe >nul 2>nul
    if errorlevel 1 if exist "C:\msys64\ucrt64\bin\python.exe" (
        set "PYTHON_EXE=C:\msys64\ucrt64\bin\python.exe"
    )
)
if /i "%~1"=="test" (
    "%PYTHON_EXE%" -m unittest discover -s tests -v
) else (
    "%PYTHON_EXE%" -m src %*
)
exit /b %errorlevel%
