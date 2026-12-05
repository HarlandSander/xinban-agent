@echo off
chcp 65001 >nul
cd /d "%~dp0"
py -m pip install -r requirements.txt
py -m PyInstaller --noconfirm --clean --onefile --name XinbanAgent --add-data "web;web" --add-data "config.json;." app\server.py
echo.
echo Build complete: dist\XinbanAgent.exe
pause
