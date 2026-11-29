@echo off
setlocal
if not exist "%~dp0.venv311\Scripts\python.exe" (
    echo Project Python environment .venv311 is missing. See docs\IDE_USER_GUIDE.md. 1>&2
    exit /b 1
)
pushd "%~dp0"
if errorlevel 1 exit /b 1
"%~dp0.venv311\Scripts\python.exe" -m hardware_dsl_ide %*
set "ideExitCode=%errorlevel%"
popd
exit /b %ideExitCode%
