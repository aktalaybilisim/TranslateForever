@echo off
rem Kopruyu tek dosyalik TranslateForever.exe olarak derler (dist klasorune). Python ve internet gerekir.
python -m pip install --upgrade pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed --name TranslateForever --paths "%~dp0app" --distpath "%~dp0dist" --workpath "%~dp0build" --specpath "%~dp0build" "%~dp0app\main.pyw"
echo.
echo Hazir: %~dp0dist\TranslateForever.exe
