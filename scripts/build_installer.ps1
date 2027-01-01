$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root

# 1. Build main Squad FC27 app (v1.0.0)
& (Join-Path $PSScriptRoot 'build.ps1')

# 2. Pack dist\Squad FC27 into embedded zip payload
$payloadDir = Join-Path $root 'installer_payload'
$payloadZip = Join-Path $payloadDir 'SquadFC27.zip'
$releaseDir = Join-Path $root 'release'
New-Item -ItemType Directory -Path $payloadDir -Force | Out-Null
New-Item -ItemType Directory -Path $releaseDir -Force | Out-Null
if (Test-Path -LiteralPath $payloadZip) {
    Remove-Item -LiteralPath $payloadZip -Force
}

Write-Host 'Packing Squad FC27 payload zip...' -ForegroundColor Cyan
python -c "
import os, zipfile
src = r'$root\dist\Squad FC27'
dst = r'$payloadZip'
with zipfile.ZipFile(dst, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    for r, _, fs in os.walk(src):
        for fn in fs:
            full = os.path.join(r, fn)
            rel = os.path.relpath(full, src)
            zf.write(full, rel)
print('Payload zip size:', round(os.path.getsize(dst)/1024/1024, 2), 'MB')
"

# 3. Build single-file Setup EXE
Write-Host 'Building standalone Setup installer...' -ForegroundColor Green
python -m PyInstaller --noconfirm --clean --onefile --windowed `
    --name 'Squad-FC27-Setup-v1.0.0' `
    --distpath $releaseDir `
    --icon 'assets\app_icon.ico' `
    --version-file 'installer_version_info.txt' `
    --add-data 'assets;assets' `
    --add-data 'installer_payload;installer_payload' `
    --exclude-module matplotlib --exclude-module numpy --exclude-module cv2 `
    --exclude-module mediapipe --exclude-module sounddevice --exclude-module pandas `
    --exclude-module scipy --exclude-module tkinter.test --exclude-module unittest `
    installer.py

if ($LASTEXITCODE -ne 0) {
    throw "Installer build failed with exit code $LASTEXITCODE"
}

$setupExe = Join-Path $releaseDir 'Squad-FC27-Setup-v1.0.0.exe'
$szMB = [math]::Round((Get-Item -LiteralPath $setupExe).Length / 1MB, 2)
Write-Host "Setup installer ready: $setupExe ($szMB MB)" -ForegroundColor Green
