#!/bin/bash
set -e

cd "$(dirname "$0")"

CONTAINER=cloth_store_db
BACKEND_PORT=8000

if ! docker container inspect "$CONTAINER" > /dev/null 2>&1; then
    echo "Container '$CONTAINER' not found. Run ./db.sh first."
    exit 1
fi
docker start "$CONTAINER"

echo "Waiting for PostgreSQL to be ready..."
until docker exec "$CONTAINER" pg_isready -U postgres > /dev/null 2>&1; do
    sleep 0.3
done
echo "PostgreSQL ready"

trap "echo 'Stopping database...'; docker stop $CONTAINER" EXIT

uv run fastapi dev main.py --host 0.0.0.0 --port $BACKEND_PORT
