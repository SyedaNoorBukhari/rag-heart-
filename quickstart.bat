@echo off
REM Quick start script for RAG Heart Disease System
REM This script will set up and run the system with minimal user input

echo.
echo ========================================
echo RAG Heart Disease System - Quick Start
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo Step 1: Checking Python installation...
python --version
echo.

REM Check if venv already exists
if exist "venv\" (
    echo Step 2: Virtual environment found. Activating...
    call venv\Scripts\activate.bat
) else (
    echo Step 2: Creating virtual environment...
    python -m venv venv
    call venv\Scripts\activate.bat
    echo Virtual environment created and activated.
)
echo.

REM Install requirements
echo Step 3: Installing dependencies...
echo (This may take 3-5 minutes on first run)
pip install -r requirements.txt
if errorlevel 1 (
    echo Error: Failed to install dependencies
    pause
    exit /b 1
)
echo Dependencies installed successfully!
echo.

REM Run tests
echo Step 4: Testing system components...
python test_system.py
if errorlevel 1 (
    echo Warning: Some tests failed. Continuing anyway...
)
echo.

REM Initialize system
echo Step 5: Initializing RAG system...
echo (This may take 2-3 minutes)
python initialize.py
if errorlevel 1 (
    echo Error: Failed to initialize system
    pause
    exit /b 1
)
echo.

REM Start the app
echo ========================================
echo System ready! Starting web application...
echo ========================================
echo.
echo Opening browser at http://localhost:5000
echo Press Ctrl+C to stop the server
echo.

start http://localhost:5000
python app.py
