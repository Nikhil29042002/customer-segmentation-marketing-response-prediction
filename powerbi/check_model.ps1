$ErrorActionPreference='Stop'
$folder=Join-Path $PSScriptRoot 'Marketing.SemanticModel/definition'
$tables=Get-ChildItem (Join-Path $folder 'tables') -Filter *.tmdl
$measures=($tables | Select-String -Pattern '^\s*measure ').Count
$relations=(Select-String -Path (Join-Path $folder 'relationships.tmdl') -Pattern '^relationship ').Count
if ($tables.Count -ne 7 -or $relations -ne 3 -or $measures -ne 29){throw "Unexpected TMDL structure, $measures measures and $relations relationships"}
'TMDL inventory verified. 7 tables, 3 relationships, 29 measures.'
