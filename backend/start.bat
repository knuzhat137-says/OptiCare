@echo off
echo ========================================
echo OptiCare AI Backend - Quick Start
echo ========================================
echo.

REM Activate virtual environment
call venv\Scripts\activate

echo Virtual environment activated!
echo.
echo Starting FastAPI server...
echo Visit: http://localhost:8000/docs
echo.

REM Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
