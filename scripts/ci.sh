#!/usr/bin/env bash
# Local CI script - runs same checks as GitHub Actions

set -e

echo "=== uv sync ==="
uv sync

echo "=== ruff check ==="
uv run ruff check src tests

echo "=== pylint ==="
uv run pylint src tests

echo "=== ruff format --check ==="
uv run ruff format --check src tests

echo "=== mypy ==="
uv run mypy src

echo "=== pytest ==="
uv run pytest

echo "=== All checks passed ==="
