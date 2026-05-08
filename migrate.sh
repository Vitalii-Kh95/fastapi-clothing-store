#!/bin/bash
# Usage:
#   ./migrate.sh                      — apply all pending migrations
#   ./migrate.sh new <name>           — generate migration from model changes (autogenerate)
#   ./migrate.sh new <name> --empty   — generate an empty migration to fill in manually
set -e
cd "$(dirname "$0")"

if [ -f .env ]; then
    set -a; source .env; set +a
fi

if [ "${1}" = "new" ]; then
    NAME="${2:?provide a name, e.g. ./migrate.sh new add_user_email}"
    if [ "${3}" = "--empty" ]; then
        uv run alembic revision -m "$NAME"
    else
        uv run alembic revision --autogenerate -m "$NAME"
    fi
else
    uv run alembic upgrade head
fi
