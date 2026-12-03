@echo off
rem Kopruyu klasor olarak derler ve dist\TranslateForever-windows-<surum>.zip yapar. Python ve internet gerekir.
rem GitHub'daki derleme is akisi (.github/workflows/build.yml) ile ayni PyInstaller surumu
python -m pip install pyinstaller==6.22.3 pillow
python "%~dp0tools\build_bridge.py"
echo.
echo Hazir: %~dp0dist\TranslateForever\TranslateForever.exe
