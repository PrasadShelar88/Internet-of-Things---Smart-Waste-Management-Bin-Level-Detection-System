Set-Location -Path $PSScriptRoot
Write-Host "Starting Smart Waste Management frontend at http://127.0.0.1:5500"
Write-Host "Keep this window open while using the dashboard."
try {
    py -m http.server 5500 --bind 127.0.0.1
} catch {
    python -m http.server 5500 --bind 127.0.0.1
}
