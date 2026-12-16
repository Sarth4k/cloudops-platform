$ErrorActionPreference = "Stop"
$marker = [guid]::NewGuid().ToString()
$env:GATEWAY_PORT = "18083"
function Invoke-CheckCompose {
    docker compose -p cloudops-verify @args
    if ($LASTEXITCODE) { throw "Compose check failed" }
}
try {
    Invoke-CheckCompose up -d --build --no-recreate --wait
    Get-Content -Raw scripts/smoke.py | docker compose -p cloudops-verify exec -T gateway python - http://localhost:8000 --marker $marker
    if ($LASTEXITCODE) { throw "API test failed" }
    Invoke-CheckCompose restart db
    Get-Content -Raw scripts/smoke.py | docker compose -p cloudops-verify exec -T gateway python - http://localhost:8000 --marker $marker --verify
    if ($LASTEXITCODE) { throw "API test failed" }
} finally {
    docker compose -p cloudops-verify stop
    Remove-Item Env:GATEWAY_PORT
}
