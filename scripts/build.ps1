$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root

Write-Host 'Building Squad FC27...' -ForegroundColor Green
python -m PyInstaller --noconfirm --clean 'Squad FC27.spec'
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller build failed with exit code $LASTEXITCODE"
}

Write-Host "Build complete: $root\dist\Squad FC27\Squad FC27.exe" -ForegroundColor Green
