# Local CI script for Windows - runs same checks as GitHub Actions

$ErrorActionPreference = "Stop"

Write-Host "=== uv sync ===" -ForegroundColor Cyan
uv sync

Write-Host "=== ruff check ===" -ForegroundColor Cyan
uv run ruff check src tests

Write-Host "=== pylint ===" -ForegroundColor Cyan
uv run pylint src tests

Write-Host "=== ruff format --check ===" -ForegroundColor Cyan
uv run ruff format --check src tests

Write-Host "=== mypy ===" -ForegroundColor Cyan
uv run mypy src

Write-Host "=== pytest ===" -ForegroundColor Cyan
uv run pytest

Write-Host "=== All checks passed ===" -ForegroundColor Green
