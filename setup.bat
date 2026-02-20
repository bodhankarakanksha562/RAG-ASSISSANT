@echo off
REM RAG Assistant Deployment Setup Script for Windows
REM Usage: setup.bat

setlocal enabledelayedexpansion

echo ================================
echo RAG Assistant - Setup Script
echo ================================
echo.

REM Check Python version
echo Checking Python version...
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH.
    echo Please install Python 3.9 or higher and add it to PATH.
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Python %PYTHON_VERSION% found
echo.

REM Create virtual environment
echo Creating virtual environment...
if exist "venv" (
    echo Virtual environment already exists. Skipping...
) else (
    python -m venv venv
    echo [OK] Virtual environment created
)
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo [OK] Virtual environment activated
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip setuptools wheel
echo [OK] Pip upgraded
echo.

REM Install dependencies
echo Installing dependencies from requirements.txt...
pip install -r requirements.txt
echo [OK] Dependencies installed
echo.

REM Create environment file
if not exist ".env" (
    echo Creating .env file from template...
    copy .env.example .env
    
    REM Generate SECRET_KEY
    for /f "delims=" %%i in ('python -c "import secrets; print(secrets.token_hex(32))"') do set SECRET_KEY=%%i
    
    REM Update .env with SECRET_KEY (simple text replacement)
    powershell -Command "(Get-Content .env) -replace 'your-random-secret-key-here-generate-a-new-one-for-production', '%SECRET_KEY%' | Set-Content .env"
    
    echo [OK] .env file created
) else (
    echo .env file already exists. Skipping...
)
echo.

REM Create data directories
echo Creating data directories...
if not exist "data\chroma_db" mkdir data\chroma_db
if not exist "data\uploads" mkdir data\uploads
if not exist "logs" mkdir logs
echo [OK] Data directories created
echo.

REM Initialize database
echo Initializing database...
python -c "from src.database import db; db.init_db(); print('[OK] Database initialized')"
echo.

REM Summary
echo ================================
echo Setup Complete!
echo ================================
echo.
echo Next steps:
echo 1. Edit .env file and add your API keys
echo 2. Run: venv\Scripts\activate.bat
echo 3. Run: python app.py
echo 4. Open: http://localhost:5000
echo.
echo For Docker deployment:
echo   docker-compose up -d
echo.
echo For production deployment:
echo   See DEPLOYMENT.md for detailed instructions
echo.
pause
