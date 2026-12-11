# Shared collection logic for TA-wservice scripted inputs (Win32_Service inventory).
$ErrorActionPreference = 'Stop'

function Get-WServiceStatus {
    try {
        $svcs = @(Get-CimInstance Win32_Service -ErrorAction Stop)
        if ($svcs.Count -eq 0) {
            return [ordered]@{ status = 'absent'; services_total = 0; running_count = 0; stopped_count = 0; auto_stopped_count = 0; auto_stopped = @(); collected = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ') }
        }
        $running = @($svcs | Where-Object { $_.State -eq 'Running' })
        $stopped = @($svcs | Where-Object { $_.State -eq 'Stopped' })
        $autoStopped = @($svcs | Where-Object { $_.StartMode -match '^Auto' -and $_.State -eq 'Stopped' })
        $worst = 'ok'
        if ($autoStopped.Count -gt 0) { $worst = 'alarm' }
        return [ordered]@{
            status            = $worst
            services_total    = $svcs.Count
            running_count     = $running.Count
            stopped_count     = $stopped.Count
            auto_stopped_count = $autoStopped.Count
            auto_stopped      = @($autoStopped | ForEach-Object { [string]$_.Name } | Select-Object -First 10)
            collected         = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
        }
    } catch {
        return [ordered]@{ status = 'error'; error = [string]$_ }
    }
}

function Get-WServiceMetrics {
    $st = Get-WServiceStatus
    if ($st.Contains('error')) { return $st }
    $payload = [ordered]@{
        services_total     = [int]$st.services_total
        running_count      = [int]$st.running_count
        stopped_count      = [int]$st.stopped_count
        auto_stopped_count = [int]$st.auto_stopped_count
    }
    return $payload
}

function Write-WServiceJson {
    param($obj)
    $obj | ConvertTo-Json -Compress -Depth 8
}