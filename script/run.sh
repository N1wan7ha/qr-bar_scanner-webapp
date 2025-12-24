#!/usr/bin/env bash
set -euo pipefail

# Run from anywhere
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd -- "${SCRIPT_DIR}/.." && pwd)"
VENV_PY="${PROJECT_ROOT}/.venv/bin/python"

# Pick a base python to create venv if needed
if command -v python3 >/dev/null 2>&1; then
  PY_BASE="python3"
elif command -v python >/dev/null 2>&1; then
  PY_BASE="python"
else
  echo "Error: python3 (or python) not found in PATH." >&2
  exit 1
fi

if [[ ! -x "$VENV_PY" ]]; then
  echo "Creating venv at .venv ..."
  "$PY_BASE" -m venv "${PROJECT_ROOT}/.venv"
fi

echo "Installing dependencies ..."
if ! "$VENV_PY" -m pip --version >/dev/null 2>&1; then
  echo "Bootstrapping pip (ensurepip) ..."
  "$VENV_PY" -m ensurepip --upgrade
fi

"$VENV_PY" -m pip install --upgrade pip
"$VENV_PY" -m pip install -r "${PROJECT_ROOT}/requirements.txt"

echo "Starting webapp ..."
echo "Open: http://127.0.0.1:5000"
"$VENV_PY" "${PROJECT_ROOT}/app.py"
