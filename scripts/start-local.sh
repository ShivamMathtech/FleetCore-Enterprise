#!/usr/bin/env bash
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [ ! -d .venv ]; then
  python -m venv .venv
fi
. .venv/bin/activate
pip install -r requirements.txt
(cd apps/api && python -m app.seed)
(cd apps/api && uvicorn app.main:app --reload --port 8000) &
API_PID=$!
trap 'kill $API_PID 2>/dev/null || true' EXIT
cd apps/web
npm install
npm run dev
