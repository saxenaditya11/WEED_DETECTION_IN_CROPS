#!/usr/bin/env bash
# run.sh — one command to start the WeedVision web app
# Works on macOS and Linux. For Windows, use setup.bat instead.
set -e
cd "$(dirname "$0")"

# ─── Check for Windows (Git Bash / WSL edge case) ─────────
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
  echo "⚠️  On Windows? Use setup.bat instead (double-click it)."
  echo "   Or run:  python -m venv .venv && .venv\\Scripts\\pip install -r requirements.txt"
  exit 1
fi

# ─── Find Python ──────────────────────────────────────────
PYTHON=""
if command -v python3 &>/dev/null; then
  PYTHON=python3
elif command -v python &>/dev/null; then
  PYTHON=python
else
  echo "❌ Python not found. Install Python 3.10+ first."
  exit 1
fi

echo "→ Using $($PYTHON --version)"

# ─── Create virtual environment on first run ──────────────
if [ ! -d ".venv" ]; then
  echo "→ Creating virtual environment..."
  $PYTHON -m venv .venv
  ./.venv/bin/pip install --upgrade pip
  echo "→ Installing dependencies..."
  ./.venv/bin/pip install -r requirements.txt
fi

# ─── Ensure output directory exists ───────────────────────
mkdir -p static/output

echo ""
echo "→ Starting server at http://127.0.0.1:8000  (Ctrl+C to stop)"
echo ""
./.venv/bin/uvicorn app:app --host 127.0.0.1 --port 8000 --reload
