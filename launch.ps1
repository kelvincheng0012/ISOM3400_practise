$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$candidates = @(
    "C:\Users\lamch\miniconda3\python.exe",
    "$env:USERPROFILE\miniconda3\python.exe",
    "$env:USERPROFILE\anaconda3\python.exe"
)

$py = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $py) {
    $found = Get-Command python -ErrorAction SilentlyContinue | Where-Object { $_.Source -notlike "*WindowsApps*" } | Select-Object -First 1
    if ($found) { $py = $found.Source }
}

if (-not $py) {
    Write-Error "Could not locate Miniconda/Python executable."
    exit 1
}

Write-Host "Launching ISOM 3400 Practical Exam Studio using $py ..." -ForegroundColor Cyan
& $py -m streamlit run (Join-Path $PSScriptRoot "app.py")
