#!/bin/bash
set -e

CONTAINER=cloth_store_db

docker start "$CONTAINER" 2>/dev/null || docker run --name "$CONTAINER" \
    -e POSTGRES_PASSWORD=1234 \
    -p 5432:5432 \
    -d postgres

trap "echo 'Stopping database...'; docker stop $CONTAINER" EXIT

echo "Waiting for PostgreSQL to be ready..."
until docker exec "$CONTAINER" pg_isready -U postgres > /dev/null 2>&1; do
    sleep 0.3
done
echo "PostgreSQL ready"

uv run fastapi dev main.py --port 8000
