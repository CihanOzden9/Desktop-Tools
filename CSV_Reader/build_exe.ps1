# CSV Reader - Windows exe derleme scripti (PowerShell)
# Kullanim:  .\build_exe.ps1
# Gereksinim: pip install pyinstaller

$ErrorActionPreference = "Stop"

Write-Host "============================================" -ForegroundColor Cyan
Write-Host " CSV Reader exe derleniyor..." -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

if (-not (Get-Command pyinstaller -ErrorAction SilentlyContinue)) {
    Write-Host "PyInstaller bulunamadi, yukleniyor..." -ForegroundColor Yellow
    pip install pyinstaller
    if ($LASTEXITCODE -ne 0) {
        Write-Host "HATA: PyInstaller yuklenemedi." -ForegroundColor Red
        exit 1
    }
}

pyinstaller --noconfirm --clean `
    --onefile `
    --windowed `
    --name CSVReader `
    main.py

if ($LASTEXITCODE -ne 0) {
    Write-Host "HATA: Derleme basarisiz." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host " Tamamlandi! Cikti: dist\CSVReader.exe" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
