$ErrorActionPreference = "Stop"

py -m pip install numpy pyinstaller
if ($LASTEXITCODE -ne 0) { throw "Could not install build dependencies." }

py -m PyInstaller --clean --onefile --console --name audio-stego main.py
if ($LASTEXITCODE -ne 0) { throw "Windows executable build failed." }

Write-Host "Built dist\audio-stego.exe"
Write-Host "Test it on a clean Windows PC before submission."
