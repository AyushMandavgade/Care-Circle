@echo off
cd /d "%~dp0"
echo Installing Care Circle requirements...
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo.
  echo Installation failed. Check the error above.
  pause
  exit /b 1
)
echo.
echo Starting Care Circle...
python -m streamlit run app.py
pause
