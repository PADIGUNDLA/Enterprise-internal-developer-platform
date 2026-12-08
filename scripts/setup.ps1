$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw "Docker is required. Install Docker Desktop and enable WSL2 integration."
}
docker compose up -d --build
Write-Host "DevOpsHub core profile is starting."
Write-Host "Portal: http://localhost:8080"
