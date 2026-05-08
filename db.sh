#!/bin/bash
set -e

cd "$(dirname "$0")"

CONTAINER=cloth_store_db
VOLUME=cloth_store_db_data
POSTGRES_VERSION=18.3

# Pull DB_PORT (and other vars) from .env so we know what port was used last time.
# set -a exports every variable defined after it, set +a stops that.
if [ -f .env ]; then
    set -a; source .env; set +a
fi

# Find the first free port starting from 5432.
free_port() {
    python3 -c "
import socket
for p in range(5432, 5500):
    try:
        s = socket.socket()
        s.bind(('', p))
        s.close()
        print(p)
        break
    except OSError:
        pass
"
}

# ss lists active sockets. We grep for the port number in the LISTEN column.
is_port_free() {
    ! ss -tlnp 2>/dev/null | grep -q ":$1 "
}

# Write or update DB_PORT in .env so the Python app reads the correct port.
write_env_port() {
    if grep -q "^DB_PORT=" .env 2>/dev/null; then
        sed -i "s/^DB_PORT=.*/DB_PORT=$1/" .env
    else
        echo "DB_PORT=$1" >> .env
    fi
}

# Docker maps a host port → container port 5432 (postgres always listens on 5432 inside).
# Only the host side (left of the colon) needs to be free.
# The named volume keeps postgres data alive across container recreation.
create_container() {
    docker run --name "$CONTAINER" \
        -e POSTGRES_PASSWORD="${DB_PASSWORD}" \
        -p "$1:5432" \
        -v "$VOLUME:/var/lib/postgresql" \
        -d "postgres:$POSTGRES_VERSION"
}

if docker container inspect "$CONTAINER" > /dev/null 2>&1; then
    # Container already exists. Try to start it — may fail if its host port was taken
    # by another process (e.g. a local postgres instance) since it was last stopped.
    if ! docker start "$CONTAINER" 2>/tmp/docker_start_err; then
        echo "Failed to start container:"
        cat /tmp/docker_start_err
        PORT=$(free_port)
        echo "Recreating on port $PORT"
        docker rm "$CONTAINER"
        create_container "$PORT"
    else
        # Read the host port the existing container was created with.
        # HostConfig.PortBindings is set at creation time and persists across start/stop.
        PORT=$(docker inspect "$CONTAINER" --format '{{range .HostConfig.PortBindings}}{{range .}}{{.HostPort}}{{end}}{{end}}')
        # Docker can silently fail to bind the port (another process holds it) while still
        # reporting a successful start. Verify the port is actually exposed.
        if [ -z "$(docker inspect "$CONTAINER" --format '{{json .NetworkSettings.Ports}}' | grep -v '{}')" ]; then
            echo "Port $PORT is taken, recreating container on a free port"
            docker rm -f "$CONTAINER"
            PORT=$(free_port)
            create_container "$PORT"
        fi
    fi
else
    # First run — container doesn't exist yet. Prefer the port from .env, fall back to any free port.
    DESIRED="${DB_PORT:-5432}"
    if is_port_free "$DESIRED"; then
        PORT="$DESIRED"
    else
        PORT=$(free_port)
        echo "Port $DESIRED in use, using $PORT"
    fi
    create_container "$PORT"
fi

# Keep .env in sync so the app always connects to the right port.
if [ "${DB_PORT:-}" != "$PORT" ]; then
    write_env_port "$PORT"
    echo "Updated .env: DB_PORT=$PORT"
fi

echo "Waiting for PostgreSQL to be ready..."
until docker exec "$CONTAINER" pg_isready -U postgres > /dev/null 2>&1; do
    sleep 0.3
done
echo "PostgreSQL ready"

uv run alembic upgrade head
