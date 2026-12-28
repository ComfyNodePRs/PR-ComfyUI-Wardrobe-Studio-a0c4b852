@echo off
setlocal
set "SCRIPT=%~dp0preview_generator_gui.py"

REM 1) Try ComfyUI Portable python_embeded (3 or 4 levels up from custom_nodes/ComfyUI-Wardrobe-Studio/tools)
for %%P in (
    "%~dp0..\..\..\python_embeded\pythonw.exe"
    "%~dp0..\..\..\..\python_embeded\pythonw.exe"
    "%~dp0..\..\..\venv\Scripts\pythonw.exe"
    "%~dp0..\..\..\.venv\Scripts\pythonw.exe"
) do (
    if exist "%%~P" (
        start "" "%%~P" "%SCRIPT%"
        exit /b 0
    )
)

REM 2) Fallback to system pythonw on PATH (no console window)
where pythonw >nul 2>&1
if %errorlevel%==0 (
    start "" pythonw "%SCRIPT%"
    exit /b 0
)

REM 3) Final fallback to python
where python >nul 2>&1
if %errorlevel%==0 (
    start "" python "%SCRIPT%"
    exit /b 0
)

echo Could not find Python. Make sure Python 3.10+ or ComfyUI Portable is installed.
pause
