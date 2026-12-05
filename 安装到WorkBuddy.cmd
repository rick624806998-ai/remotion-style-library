@echo off
setlocal
set "SKILL_ROOT=%~dp0"
if exist "%SKILL_ROOT%runtime\windows-x64\python\python.exe" (
  "%SKILL_ROOT%runtime\windows-x64\python\python.exe" "%SKILL_ROOT%scripts\manage.py" install --agent workbuddy
) else (
  python "%SKILL_ROOT%scripts\manage.py" install --agent workbuddy
)
if errorlevel 1 echo Installation did not complete. Read the error above.
pause
