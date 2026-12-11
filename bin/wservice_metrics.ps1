# Emit flat numeric metrics (one JSON event per cycle) for analytics (TA-wservice metrics input).
. (Join-Path $PSScriptRoot 'wservice_common.ps1')
$metrics = Get-WServiceMetrics
Write-WServiceJson $metrics