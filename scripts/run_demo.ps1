$ErrorActionPreference = "Stop"

if (-not (Test-Path ".venv")) {
    py -3.12 -m venv .venv
}

$Python = ".\.venv\Scripts\python.exe"
& $Python -m pip install -e .
& $Python -m loggroup analyze examples\demo.log --format text --period hour --output report
Write-Host "Report created: report\report.html"
Start-Process (Resolve-Path "report\report.html")
