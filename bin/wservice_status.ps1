# Emit one JSON event per cycle with service inventory health (TA-wservice status input).
. (Join-Path $PSScriptRoot 'wservice_common.ps1')
$st = Get-WServiceStatus
Write-WServiceJson $st