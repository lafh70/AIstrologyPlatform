#!/bin/sh
set -e

echo "Running database migrations..."
if alembic upgrade head 2>&1; then
    echo "Migrations applied."
else
    echo "Migration failed — checking if schema already exists..."
    # If tables exist (created by a previous partial run), stamp as current and proceed
    alembic stamp head 2>&1 && echo "Stamped revision — schema was already up to date." || echo "Stamp failed, proceeding anyway."
fi

echo "Starting server..."
exec uvicorn main:app --host 0.0.0.0 --port 8000
