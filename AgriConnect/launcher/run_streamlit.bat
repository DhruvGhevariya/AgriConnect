@echo off
title AgriConnect - Streamlit Web Dashboard
cd /d "%~dp0\..\python_app"
echo ============================================================
echo Starting AgriConnect Streamlit Application
echo Dashboard URL: http://localhost:8501
echo ============================================================
streamlit run streamlit_app.py
pause
