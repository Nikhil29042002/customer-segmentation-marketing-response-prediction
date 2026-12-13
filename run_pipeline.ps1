Set-Location $PSScriptRoot
& .\.venv312\Scripts\python.exe main.py @args
exit $LASTEXITCODE
