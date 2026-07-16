@echo off
REM CSV Reader - Windows exe derleme scripti
REM Gereksinim: pip install pyinstaller

echo ============================================
echo  CSV Reader exe derleniyor...
echo ============================================

where pyinstaller >nul 2>nul
if errorlevel 1 (
    echo PyInstaller bulunamadi, yukleniyor...
    pip install pyinstaller
    if errorlevel 1 (
        echo HATA: PyInstaller yuklenemedi.
        exit /b 1
    )
)

pyinstaller --noconfirm --clean ^
    --onefile ^
    --windowed ^
    --name CSVReader ^
    main.py

if errorlevel 1 (
    echo HATA: Derleme basarisiz.
    exit /b 1
)

echo.
echo ============================================
echo  Tamamlandi! Cikti: dist\CSVReader.exe
echo ============================================
pause
