$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$src = Join-Path $root 'dist\Squad FC27'
$exeSrc = Join-Path $src 'Squad FC27.exe'

if (-not (Test-Path -LiteralPath $exeSrc)) {
    & (Join-Path $PSScriptRoot 'build.ps1')
}

$installDir = Join-Path $env:LOCALAPPDATA 'Programs\Squad FC27'
$exePath = Join-Path $installDir 'Squad FC27.exe'
$iconPath = Join-Path $installDir 'app_icon.ico'
$desktopLnk = Join-Path ([Environment]::GetFolderPath('Desktop')) 'Squad FC27.lnk'
$startMenuLnk = Join-Path ([Environment]::GetFolderPath('Programs')) 'Squad FC27.lnk'
$uninstCmd = Join-Path $installDir 'Uninstall Squad FC27.cmd'

Get-Process -Name 'Squad FC27' -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Milliseconds 400

if (Test-Path -LiteralPath $installDir) {
    Remove-Item -LiteralPath $installDir -Recurse -Force
}
New-Item -ItemType Directory -Path $installDir -Force | Out-Null
Copy-Item -Path (Join-Path $src '*') -Destination $installDir -Recurse -Force
Copy-Item -LiteralPath (Join-Path $root 'assets\app_icon.ico') -Destination $iconPath -Force

# Create clean uninstaller (does NOT touch EA SPORTS FC 27 saves)
$uninstContent = @"
@echo off
title Uninstall Squad FC27
echo Uninstalling Squad FC27...
taskkill /F /IM "Squad FC27.exe" >nul 2>&1
del /F /Q "$desktopLnk" >nul 2>&1
del /F /Q "$startMenuLnk" >nul 2>&1
reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\SquadFC27" /f >nul 2>&1
rmdir /S /Q "$env:LOCALAPPDATA\Squad FC27" >nul 2>&1
echo Squad FC27 has been uninstalled. Your EA SPORTS FC 27 squad files were kept safe.
start "" /b cmd /c "timeout /t 1 /nobreak >nul & rmdir /S /Q ""$installDir"""
exit /b 0
"@
Set-Content -LiteralPath $uninstCmd -Value $uninstContent -Encoding ASCII

# Desktop & Start Menu shortcuts
$wsh = New-Object -ComObject WScript.Shell
foreach ($lnkPath in @($desktopLnk, $startMenuLnk)) {
    $s = $wsh.CreateShortcut($lnkPath)
    $s.TargetPath = $exePath
    $s.WorkingDirectory = $installDir
    $s.Description = 'Squad FC27 - PC64 Official Roster Sync'
    $s.IconLocation = "$iconPath,0"
    $s.Save()
}

# Register in Windows Installed Apps (current user)
$sizeKB = [int]([math]::Ceiling(((Get-ChildItem -LiteralPath $installDir -Recurse -File | Measure-Object -Property Length -Sum).Sum) / 1024))
$regKey = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\SquadFC27'
New-Item -Path $regKey -Force | Out-Null
Set-ItemProperty -Path $regKey -Name 'DisplayName' -Value 'Squad FC27'
Set-ItemProperty -Path $regKey -Name 'DisplayVersion' -Value '1.0.0'
Set-ItemProperty -Path $regKey -Name 'Publisher' -Value 'Squad FC27'
Set-ItemProperty -Path $regKey -Name 'InstallLocation' -Value $installDir
Set-ItemProperty -Path $regKey -Name 'DisplayIcon' -Value $iconPath
Set-ItemProperty -Path $regKey -Name 'UninstallString' -Value ('"' + $uninstCmd + '"')
Set-ItemProperty -Path $regKey -Name 'NoModify' -Value 1 -Type DWord
Set-ItemProperty -Path $regKey -Name 'NoRepair' -Value 1 -Type DWord
Set-ItemProperty -Path $regKey -Name 'EstimatedSize' -Value $sizeKB -Type DWord

Write-Host "Installed Squad FC27 v1.0.0 to: $installDir" -ForegroundColor Green
Write-Host "Shortcuts created on Desktop and Start Menu." -ForegroundColor Green
