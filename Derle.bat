@echo off
rem Kopruyu tek dosyalik TranslateForever.exe olarak derler (dist klasorune). Python ve internet gerekir.
rem GitHub'daki derleme is akisi (.github/workflows/build.yml) ile ayni PyInstaller surumu
python -m pip install pyinstaller==6.22.3
python -m PyInstaller --noconfirm --clean --onefile --windowed --name TranslateForever --paths "%~dp0app" --distpath "%~dp0dist" --workpath "%~dp0build" --specpath "%~dp0build" "%~dp0app\main.pyw"
echo.
echo Hazir: %~dp0dist\TranslateForever.exe
