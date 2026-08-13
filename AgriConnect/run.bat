@echo off
title AgriConnect - Main Platform Launcher
cls

:menu
echo ============================================================
echo           AGRICONNECT UNIFIED PLATFORM LAUNCHER
echo ============================================================
echo.
echo 1. 🌐 Launch Full-Stack Web App (Node.js Express - http://localhost:3000)
echo 2. 📊 Launch Streamlit Dashboard (Python Web App - http://localhost:8501)
echo 3. 💻 Launch Python Terminal CLI Application
echo 4. 🚪 Exit
echo.
set /p choice="Select an option (1-4): "

if "%choice%"=="1" (
    call launcher\run_web_node.bat
    goto menu
)
if "%choice%"=="2" (
    call launcher\run_streamlit.bat
    goto menu
)
if "%choice%"=="3" (
    call launcher\run_cli.bat
    goto menu
)
if "%choice%"=="4" (
    echo Thank you for using AgriConnect!
    exit /b 0
)

echo Invalid choice! Please select 1, 2, 3, or 4.
pause
goto menu
