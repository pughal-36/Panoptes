#!/usr/bin/env sh
set -eu

mkdir -p "${PANOPTES_DATA_DIR:-/app/data}/uploads" \
         "${PANOPTES_DATA_DIR:-/app/data}/reports" \
         "${PANOPTES_DATA_DIR:-/app/data}/tmp" \
         "${PANOPTES_DATA_DIR:-/app/data}/models"

alembic upgrade head

exec uvicorn main:app --host 0.0.0.0 --port "${PORT:-8000}" --workers 1
