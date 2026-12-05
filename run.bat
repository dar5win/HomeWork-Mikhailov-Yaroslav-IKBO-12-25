@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
if exist "%~dp0..\offline\lark\__init__.py" (
    set "PYTHONPATH=%~dp0..\offline;%PYTHONPATH%"
)

if defined PYTHON_EXE goto check_override
call :select_python "python.exe"
if errorlevel 1 call :select_python "py.exe" -3
if errorlevel 1 call :select_python "C:\msys64\ucrt64\bin\python.exe"
if errorlevel 1 goto missing_python
goto run

:check_override
call :select_python "%PYTHON_EXE%"
if errorlevel 1 goto missing_python

:run
if /i "%~1"=="test" (
    "%PYTHON_EXE%" %PYTHON_ARGS% -m unittest discover -s tests -v
) else (
    "%PYTHON_EXE%" %PYTHON_ARGS% -m src %*
)
exit /b %errorlevel%

:select_python
"%~1" %2 -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>nul
if errorlevel 1 exit /b 1
set "PYTHON_EXE=%~1"
set "PYTHON_ARGS=%2"
exit /b 0

:missing_python
>&2 echo Python 3.11 or later is required. Set PYTHON_EXE to a valid python.exe path.
exit /b 1
