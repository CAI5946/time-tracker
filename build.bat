@echo off
setlocal

echo [1/3] Installing dependencies...
pip install -r requirements.txt

echo [2/3] Building exe...
pyinstaller ^
    --onefile ^
    --windowed ^
    --name TimeTracker ^
    --add-data "src/time_tracker/gui/web;time_tracker/gui/web" ^
    --hidden-import pystray._win32 ^
    src/time_tracker/__main__.py

echo [3/3] Done. exe is in dist\TimeTracker.exe
pause
