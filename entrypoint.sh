#!/bin/sh

# Exit immediately if a command exits with a non-zero status
set -e

echo "Waiting for PostgreSQL database..."
while ! nc -z $POSTGRES_HOST $POSTGRES_PORT; do
  sleep 0.5
done
echo "PostgreSQL is up and running!"

# Apply database migrations
if [ "$RUN_MIGRATIONS" = "true" ]; then
  echo "Creating and applying database migrations..."
  python manage.py makemigrations --noinput
  python manage.py migrate --noinput
fi

# Collect static files if in production mode
# python manage.py collectstatic --noinput

exec "$@"
