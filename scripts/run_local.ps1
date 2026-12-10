# Run Secure Knowledge Assistant locally (Windows)
$Root = Split-Path $PSScriptRoot -Parent
Set-Location $Root

$Python = Join-Path $Root ".venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    Write-Error "Virtual env not found. Create it first: python -m venv .venv; .\.venv\Scripts\pip install -r requirements.txt"
    exit 1
}

$env:PYTHONPATH = $Root
$env:LLM_PROVIDER = "extractive"

if (-not (Test-Path "$Root\data\chroma")) {
    & $Python "$Root\scripts\ingest_documents.py"
}

& "$Root\.venv\Scripts\uvicorn.exe" app.main:app --host 127.0.0.1 --port 8000 --reload