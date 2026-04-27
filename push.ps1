# Skumppa-loadcells -> GitHub push -skripti
# Aja: Set-ExecutionPolicy -Scope Process Bypass; .\push.ps1

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "1/6 Siivotaan rikki .git jos on..." -ForegroundColor Cyan
if (Test-Path .git) {
    Remove-Item -Recurse -Force .git
}

Write-Host "2/6 git init -b main" -ForegroundColor Cyan
git init -b main

Write-Host "3/6 git config" -ForegroundColor Cyan
git config user.email "lindfors.nooa@gmail.com"
git config user.name "NooaL1"

Write-Host "4/6 git add + commit" -ForegroundColor Cyan
git add .
git commit -m "Initial commit: Arduino + 4x HX711 load cell readout

- skumppa_loadcells/skumppa_loadcells.ino: Arduino Uno koodi joka striimaa neljan load cellin painot 115200 baud / 10 Hz
- VERBOSE ja CSV tulostustilat (V vaihtaa)
- Sarjakomennot: T, T1-T4, C, V
- Kalibraatio tehty 211g referenssipainolla
- Cell 3 ja 4 negatiivisilla kertoimilla (A+/A- toisin pain)
- skumppa_wiring.png: kytkentakaavio
- make_wiring.py: kaavion generointiskripti
- README.md: kytkennat, kalibrointi, sarjaprotokolla"

Write-Host "5/6 git remote add" -ForegroundColor Cyan
git remote add origin https://github.com/NooaL1/loadcells.git

Write-Host "6/6 git push -u origin main" -ForegroundColor Cyan
Write-Host "    (jos pyytaa kirjautumista, kirjaudu selaimeen tai anna PAT)" -ForegroundColor Yellow
git push -u origin main

Write-Host ""
Write-Host "VALMIS! Repo: https://github.com/NooaL1/loadcells" -ForegroundColor Green
