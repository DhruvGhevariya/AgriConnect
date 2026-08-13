@echo off
title AgriConnect - Express Web Server
cd /d "%~dp0\.."
echo ============================================================
echo Starting AgriConnect Full-Stack Web Application (Node.js)
echo Web App URL: http://localhost:3000
echo ============================================================
node server/server.js
pause
