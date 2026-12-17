@echo off
setlocal

set "OLLAMA_HOST=127.0.0.1:11434"
set "PROJECT_DIR=D:\jarvis\OpenJarvis"

if not exist "%PROJECT_DIR%\pyproject.toml" goto missing_project

if exist "%USERPROFILE%\.local\bin\uv.exe" set "PATH=%USERPROFILE%\.local\bin;%PATH%"

cd /d "%PROJECT_DIR%"
if errorlevel 1 goto missing_project

where uv >nul 2>&1
if errorlevel 1 goto missing_uv

uv run jarvis chat --engine ollama --model llama3.2:1b
if errorlevel 1 goto launch_failed
exit /b 0

:missing_project
echo OpenJarvis was not found next to this launcher.
pause
exit /b 1

:missing_uv
echo uv was not found. Install uv, then try again.
pause
exit /b 1

:launch_failed
echo Jarvis could not start. Check that Ollama is running and try again.
pause
exit /b 1
