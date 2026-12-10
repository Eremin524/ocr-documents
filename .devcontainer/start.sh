#!/usr/bin/env bash
set -euo pipefail

if curl --fail --silent http://127.0.0.1:7860/health >/dev/null; then
    exit 0
fi
nohup .venv/bin/gunicorn --bind 0.0.0.0:7860 --workers 1 --threads 2 --timeout 120 app:app     > /tmp/ocr-documents.log 2>&1 < /dev/null &
