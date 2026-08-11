param(
    [int]$Seconds = 0,
    [int]$Min = 0,
    [int]$H = 0,
    [switch]$Cancel,
    [switch]$ForceNow,
    [switch]$Help
)

if ($Help) {
    Write-Host "Force Shutdown Timer" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Usage:" -ForegroundColor Yellow
    Write-Host "  .\force-shutdown.ps1 -H 1 -Min 30   Shutdown in 1 hour 30 minutes"
    Write-Host "  .\force-shutdown.ps1 -Seconds 600   Shutdown in 600 seconds"
    Write-Host "  .\force-shutdown.ps1               Interactive mode"
    Write-Host "  .\force-shutdown.ps1 -Cancel       Cancel a pending shutdown"
    Write-Host "  .\force-shutdown.ps1 -ForceNow     Shutdown immediately"
    exit 0
}

if ($Cancel) {
    shutdown /a
    Write-Host "Shutdown cancelled." -ForegroundColor Green
    exit 0
}

if ($ForceNow) {
    shutdown /s /f /t 0
    Write-Host "Shutting down now..." -ForegroundColor Red
    exit 0
}

$seconds = $Seconds
$min = $Min
$h = $H

if ($h -eq 0 -and $min -eq 0 -and $seconds -eq 0) {
    $answer = Read-Host "Time before shutdown (e.g. 1h 30m 5s, 'now', or 'cancel')"
    if ($answer -match '(\d+)\s*h') { $h = [int]$matches[1] }
    if ($answer -match '(\d+)\s*m') { $min = [int]$matches[1] }
    if ($answer -match '(\d+)\s*s') { $seconds = [int]$matches[1] }
    if ($answer -match 'cancel') {
        shutdown /a
        Write-Host "Shutdown cancelled." -ForegroundColor Green
        exit 0
    }
    if ($answer -match 'now') {
        shutdown /s /f /t 0
        Write-Host "Shutting down now..." -ForegroundColor Red
        exit 0
    }
}

$total = ($h * 3600) + ($min * 60) + $seconds
if ($total -le 0) {
    Write-Host "Invalid time. Use -Help for usage." -ForegroundColor Red
    exit 0
}

shutdown /s /f /t $total

$now = Get-Date
$target = $now.AddSeconds($total)
Write-Host ("Shutdown scheduled for {0:HH:mm:ss} ({1} seconds from now)." -f $target, $total) -ForegroundColor Green
Write-Host "Run '.\force-shutdown.ps1 -Cancel' to abort." -ForegroundColor Yellow