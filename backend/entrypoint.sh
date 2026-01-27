#!/bin/sh
set -e

alembic upgrade head

python -m src.main &

exec nginx -g "daemon off;"
