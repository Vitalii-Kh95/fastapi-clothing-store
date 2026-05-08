# Store — FastAPI Backend

## Prerequisites

- [uv](https://docs.astral.sh/uv/)
- Docker

## Setup

```bash
cp .env.example .env
# fill in .env values
```

## Database

Start postgres (stays running after the script exits), and apply migrations:

```bash
./db.sh
```

## Running the app

```bash
./run.sh
```

## Tests

Tests use SQLite in-memory — no running postgres needed.

```bash
uv run pytest
```
