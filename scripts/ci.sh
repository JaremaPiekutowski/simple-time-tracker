#!/usr/bin/env bash
# Local CI script - runs same checks as GitHub Actions

set -e

# Install Python 3.12 only if not already available
if ! uv python find 3.12 &>/dev/null; then
  echo "=== Install Python 3.12 ==="
  uv python install 3.12
fi

echo "=== uv sync ==="
uv sync

echo "=== Ruff check ==="
uv run ruff check src tests

echo "=== Ruff format ==="
uv run ruff format src tests

echo "=== Ruff format check ==="
uv run ruff format --check src tests

echo "=== Pylint ==="
uv run pylint src tests

echo "=== Mypy ==="
uv run mypy src

echo "=== Pytest ==="
uv run pytest -m "not gui"

echo "=== All checks passed ==="
