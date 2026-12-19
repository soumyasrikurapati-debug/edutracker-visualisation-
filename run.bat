@echo off
title EduTracker - CSV-Based Student Academic & Tracking System
color 0B
echo ====================================================================
echo  EduTracker - CSV-Based Student Academic System
echo  Permanent Storage: data/*.csv
echo ====================================================================
echo.
echo Launching EduTracker in browser...
start "" http://127.0.0.1:5000
python app.py
pause
