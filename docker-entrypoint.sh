#!/bin/sh
set -e
python /app/scripts/ingest_documents.py || true
exec "$@"