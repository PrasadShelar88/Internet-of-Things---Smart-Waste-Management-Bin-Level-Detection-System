@echo off
cd /d "%~dp0"
echo Starting Smart Waste Management frontend at http://127.0.0.1:5500
echo Keep this window open while using the dashboard.
echo.
py -m http.server 5500 --bind 127.0.0.1
if errorlevel 1 (
  echo.
  echo Python launcher failed. Trying python command...
  python -m http.server 5500 --bind 127.0.0.1
)
pause
