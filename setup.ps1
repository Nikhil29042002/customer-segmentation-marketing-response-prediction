$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (!(Test-Path .venv312\Scripts\python.exe)) {
 py -3.12 -m venv .venv312
 if ($LASTEXITCODE) {throw 'Install Python 3.12 with the Windows launcher'}
}
.\.venv312\Scripts\python.exe -m pip install -r requirements.txt
if ($LASTEXITCODE) {throw 'Dependency installation failed'}
