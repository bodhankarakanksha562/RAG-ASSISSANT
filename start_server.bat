@echo off
echo ========================================
echo Starting RAG Assistant Server
echo ========================================
echo.

cd /d "%~dp0"

echo Activating virtual environment...
call venv311\Scripts\activate.bat

echo.
echo Starting Flask server...
echo.
python app.py

pause
