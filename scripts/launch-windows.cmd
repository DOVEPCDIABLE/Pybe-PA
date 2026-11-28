@echo off
cd /d "%~dp0\.."
if exist "Pybe-PA.exe" (
  start "" "Pybe-PA.exe"
) else if exist ".venv\Scripts\pythonw.exe" (
  start "" ".venv\Scripts\pythonw.exe" -m pybe --desktop
) else (
  py -3 -m pybe --desktop
  if errorlevel 1 pause
)
