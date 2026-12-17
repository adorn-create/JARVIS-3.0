@echo off
setlocal

set "PROJECT_DIR=D:\jarvis\OpenJarvis"
set "OPENJARVIS_CONFIG=%~dp0Jarvis-Code.toml"
set "OLLAMA_HOST=127.0.0.1:11434"

if not exist "%PROJECT_DIR%\pyproject.toml" goto missing_project
if not exist "%OPENJARVIS_CONFIG%" goto missing_config

if exist "%USERPROFILE%\.local\bin\uv.exe" set "PATH=%USERPROFILE%\.local\bin;%PATH%"
where uv >nul 2>&1
if errorlevel 1 goto missing_uv

cd /d "%PROJECT_DIR%"
if errorlevel 1 goto missing_project

uv run --extra desktop python "%~dp0launch-code-hud.py" --desktop
if errorlevel 1 goto launch_failed
exit /b 0

:missing_project
echo OpenJarvis was not found at "%PROJECT_DIR%".
pause
exit /b 1

:missing_config
echo The Jarvis Code configuration was not found at "%OPENJARVIS_CONFIG%".
pause
exit /b 1

:missing_uv
echo uv was not found. Install uv, then try again.
pause
exit /b 1

:launch_failed
echo Jarvis Code HUD could not start. Check the console output and make sure Ollama is running.
pause
exit /b 1
