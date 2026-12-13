$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot)
$env:LC_ALL='English_United States.utf8'
$env:R_LIBS_USER=Join-Path $PWD '.Rlib'
New-Item -ItemType Directory -Force $env:R_LIBS_USER | Out-Null
New-Item -ItemType Directory -Force reports/r_analysis | Out-Null
$rs=(Get-Command Rscript.exe -ErrorAction SilentlyContinue).Source
if (!$rs) {$rs=(Get-ChildItem "$env:ProgramFiles\R\R-*\bin\Rscript.exe" | Sort-Object FullName -Descending | Select-Object -First 1).FullName}
if (!$rs) {throw 'Install R for Windows'}
foreach ($task in 'install_packages','exploratory_analysis','statistical_analysis','customer_segmentation') {
 & $rs "r_analysis/$task.R"
 if ($LASTEXITCODE) {throw "$task failed"}
}
& $rs -e "library(tidyverse); library(cluster); library(pROC); capture.output(sessionInfo(),file='reports/r_analysis/session.txt')"
if ($LASTEXITCODE) {throw 'Session audit failed'}
