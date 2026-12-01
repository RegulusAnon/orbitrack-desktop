# Orbitrack Desktop – one-command Windows build.
#   powershell -ExecutionPolicy Bypass -File build.ps1            # zip + installer (if Inno Setup is installed)
#   powershell -ExecutionPolicy Bypass -File build.ps1 -OneFile   # + single-file portable .exe
# Requirements: Python 3.11+ and Node.js 20+ on PATH; optional Inno Setup 6.
param([switch]$OneFile, [switch]$SkipWeb)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path ".venv")) { python -m venv .venv }
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements-build.txt

$buildArgs = @("packaging\build.py")
if ($OneFile) { $buildArgs += "--onefile" }
if ($SkipWeb) { $buildArgs += "--skip-web" }
& .\.venv\Scripts\python.exe @buildArgs
if ($LASTEXITCODE -ne 0) { throw "Build failed" }

Write-Host "`nTesting the packaged app..."
$p = Start-Process -FilePath "dist\Orbitrack\Orbitrack.exe" -ArgumentList "--self-test","--data-dir","$env:TEMP\orbitrack-selftest" -Wait -PassThru
Get-Content "$env:TEMP\orbitrack-selftest\self-test.json"
if ($p.ExitCode -ne 0) { throw "Self-test failed" }
Write-Host "`nArtifacts:"; Get-ChildItem release
