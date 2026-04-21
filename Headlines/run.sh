#!/usr/bin/env bash
# One-click launcher for macOS / Linux.
set -e
cd "$(dirname "$0")"

if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate

pip install --upgrade pip >/dev/null
pip install -r requirements.txt

if [ -f ".env" ]; then
    set -a
    # shellcheck disable=SC1091
    source .env
    set +a
fi

echo ""
echo "Open http://127.0.0.1:8000 in your browser."
echo "Press Ctrl+C to stop."
echo ""

exec python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
