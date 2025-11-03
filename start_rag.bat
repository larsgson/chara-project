@echo off
echo Starting The Chara Project RAG System...

REM Check if virtual environment exists
if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
)

REM Set environment variables if .env file exists
if exist ".env" (
    echo Loading environment variables...
    for /f "tokens=*" %%i in (.env) do set %%i
)

echo Starting web interface...
python web_interface.py

pause
