@echo off
title Flight Fare Intelligence - Backend (FastAPI)
echo ========================================================
echo  Starting SIH 2026 FastAPI Backend on http://127.0.0.1:8000
echo ========================================================
cd /d "%~dp0"
python -m uvicorn api:app --reload --host 127.0.0.1 --port 8000
pause
