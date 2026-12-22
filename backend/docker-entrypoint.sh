#!/bin/sh
set -e

############################################
# MODE RESOLUTION
############################################
if [ -n "$MODE" ]; then
  MODE="$MODE"
elif [ -n "$1" ]; then
  MODE="$1"
  shift
else
  echo "[entrypoint] ❌ No MODE provided"
  exit 1
fi

echo "[entrypoint] ✅ MODE = $MODE"

############################################
# REQUIRED ENV VALIDATION
############################################
: "${POSTGRES_DB:?POSTGRES_DB not set}"
: "${POSTGRES_USER:?POSTGRES_USER not set}"
: "${POSTGRES_PASSWORD:?POSTGRES_PASSWORD not set}"
: "${POSTGRES_HOST:?POSTGRES_HOST not set}"

REDIS_HOST=${REDIS_HOST:-redis}
KAFKA_HOST=${KAFKA_HOST:-redpanda}
KAFKA_PORT=${KAFKA_PORT:-9092}

export DJANGO_SETTINGS_MODULE=${DJANGO_SETTINGS_MODULE:-core.settings}

############################################
# WAIT FOR POSTGRES
############################################
echo "[entrypoint] ⏳ Waiting for Postgres..."
until PGPASSWORD=$POSTGRES_PASSWORD \
  psql -h "$POSTGRES_HOST" -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c '\q' >/dev/null 2>&1; do
  sleep 1
done
echo "[entrypoint] ✅ Postgres ready"

############################################
# WAIT FOR REDIS
############################################
echo "[entrypoint] ⏳ Waiting for Redis..."
until redis-cli -h "$REDIS_HOST" ping >/dev/null 2>&1; do
  sleep 1
done
echo "[entrypoint] ✅ Redis ready"

############################################
# WAIT FOR KAFKA (WORKERS ONLY)
############################################
if [ "$MODE" != "web" ] && [ "$MODE" != "test" ]; then
  echo "[entrypoint] ⏳ Waiting for Kafka..."
  if command -v nc >/dev/null 2>&1; then
    until nc -z "$KAFKA_HOST" "$KAFKA_PORT"; do
      echo "[entrypoint] Kafka not ready → retrying..."
      sleep 2
    done
  fi
  echo "[entrypoint] ✅ Kafka ready"
else
  echo "[entrypoint] ⚠️ Kafka check skipped for MODE=$MODE"
fi

############################################
# EXECUTION MODES
############################################
case "$MODE" in

  web)
    echo "[entrypoint] 🚀 Running migrations"
    python manage.py migrate --noinput

    echo "[entrypoint] 📦 Collecting static files"
    python manage.py collectstatic --noinput

    echo "[entrypoint] ✅ Starting Daphne ASGI Server"
    exec daphne -b 0.0.0.0 -p 8000 core.asgi:application
    ;;

  orders_worker)
    echo "[entrypoint] ✅ Starting Orders Worker"
    exec python manage.py orders_worker
    ;;

  payment_worker)
    echo "[entrypoint] ✅ Starting Payment Worker"
    exec python manage.py payment_worker
    ;;

  billing_worker)
    echo "[entrypoint] ✅ Starting Billing Worker"
    exec python manage.py billing_worker
    ;;

  notifications_worker)
    echo "[entrypoint] ✅ Starting Notifications Worker"
    exec python manage.py notifications_worker
    ;;

  shipping_worker)
    echo "[entrypoint] ✅ Starting Shipping Worker (management command)"
    exec python manage.py shipping_worker
    ;;


  inventory_worker)
    echo "[entrypoint] ✅ Starting Inventory Worker"
    exec python manage.py inventory_worker
    ;;

  worker)
    echo "[entrypoint] ✅ Starting Celery Worker"
    exec celery -A core worker --loglevel=info "$@"
    ;;

  beat)
    echo "[entrypoint] ✅ Starting Celery Beat"
    exec celery -A core beat --loglevel=info \
      --pidfile=/app/celery-data/celerybeat.pid "$@"
    ;;

  test)
    echo "[entrypoint] ✅ Running Tests"
    exec pytest
    ;;

  shell)
    echo "[entrypoint] ✅ Opening Shell"
    exec sh
    ;;

  *)
    echo "[entrypoint] ❌ Invalid MODE: $MODE"
    exit 1
    ;;
esac
