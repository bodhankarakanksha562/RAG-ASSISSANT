@echo off
echo ============================================================
echo   OpenAI API Key Setup
echo ============================================================
echo.
echo This script will help you add your OpenAI API key.
echo.
echo Step 1: Get your API key from:
echo         https://platform.openai.com/account/api-keys
echo.
echo Step 2: Copy your API key (starts with sk-)
echo.
pause

cd /d "%~dp0"
call venv311\Scripts\activate.bat
python setup_api_key.py

pause
