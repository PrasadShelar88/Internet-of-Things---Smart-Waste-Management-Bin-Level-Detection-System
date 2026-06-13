@echo off
cd /d "%~dp0"
echo Starting Smart Waste Management Backend...
echo.

if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

call .venv\Scripts\activate.bat

echo Installing requirements...
python -m pip install --upgrade pip
pip install -r requirements.txt

echo.
echo Backend running at: http://127.0.0.1:8000
echo API docs:           http://127.0.0.1:8000/docs
echo Keep this window open while using the frontend.
echo.

python main.py
pause
