@echo off
chcp 65001 >nul
title ELECTRONICS-DUMP-LAB BUILD

echo ======================================
echo ELECTRONICS-DUMP-LAB WINDOWS BUILDER
echo ======================================

python -m pip install --upgrade pip
python -m pip install -r requirements-desktop.txt

python -m PyInstaller --noconfirm --clean --windowed --name ELECTRONICS-DUMP-LAB desktop.py

echo.
echo BUILD FINISHED
echo Check the dist folder.
pause
