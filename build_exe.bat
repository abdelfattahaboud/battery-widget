@echo off
chcp 65001 >nul
echo Installing PyInstaller...
python -m pip install pyinstaller
echo Building exe...
python -m PyInstaller --onefile --noconsole --icon battery.ico --name BatteryWidget battery_widget.py
echo.
echo Done. Your exe is here: dist\BatteryWidget.exe
pause
