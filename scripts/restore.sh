#!/usr/bin/env bash

set -Eeuo pipefail
umask 077

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

source "$SCRIPT_DIR/common.sh"

[[ "$#" -eq 1 ]] ||
    die "Usage: $0 <backup-directory>"

require_command realpath
require_command sha256sum
require_command mktemp

verify_environment

BACKUP_DIR="$(realpath -e -- "$1")" ||
    die "Backup directory unavailable"

BACKUP_FILE="$BACKUP_DIR/ecommerce.dump"

[[ -d "$BACKUP_DIR" ]] ||
    die "Invalid backup directory"

for file in \
    ecommerce.dump \
    ecommerce.dump.sha256 \
    metadata.txt \
    COMPLETE
do
    [[ -f "$BACKUP_DIR/$file" ]] ||
        die "Missing backup artifact: $file"
done

[[ -s "$BACKUP_FILE" ]] ||
    die "Backup archive is empty"

log "Verifying backup checksum"

(
    cd "$BACKUP_DIR"
    sha256sum -c ecommerce.dump.sha256
)

DB_CONTAINER="$(container_id db)"

DB_IMAGE="$(docker inspect "$DB_CONTAINER" \
    --format '{{.Image}}')"

RESTORE_ROOT="$STATE_DIR/restore-tests"

mkdir -p "$RESTORE_ROOT"

REPORT_DIR="$(mktemp -d \
    "$RESTORE_ROOT/$(date +%Y%m%d-%H%M%S).XXXXXX")"

SUFFIX="$(basename "$REPORT_DIR" | tr '[:upper:]' '[:lower:]')"

RESTORE_CONTAINER="ecommerce-restore-$SUFFIX"

RESTORE_VOLUME="ecommerce-restore-data-$SUFFIX"

CONTAINER_CREATED=0
VOLUME_CREATED=0

cleanup() {

    local result=$?

    trap - EXIT

    if [[ "$CONTAINER_CREATED" == "1" ]]; then

        log "Removing isolated restore container"

        docker rm -f "$RESTORE_CONTAINER" \
            >/dev/null || result=1

    fi

    if [[ "$VOLUME_CREATED" == "1" ]]; then

        log "Removing isolated restore volume"

        docker volume rm "$RESTORE_VOLUME" \
            >/dev/null || result=1

    fi

    exit "$result"
}

trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

START_TIME="$(date +%s)"

log "Creating isolated restore volume"

docker volume create "$RESTORE_VOLUME" \
    >/dev/null

VOLUME_CREATED=1

log "Starting isolated PostgreSQL container"

docker create \
    --name "$RESTORE_CONTAINER" \
    --network none \
    --memory 512m \
    --cpus 1 \
    -e POSTGRES_USER=restore_user \
    -e POSTGRES_DB=restore_db \
    -e POSTGRES_HOST_AUTH_METHOD=trust \
    -v "$RESTORE_VOLUME:/var/lib/postgresql/data" \
    "$DB_IMAGE" >/dev/null

CONTAINER_CREATED=1

docker start "$RESTORE_CONTAINER" >/dev/null

log "Waiting for PostgreSQL readiness"

READY=0

for ((attempt=1; attempt<=30; attempt++))
do
    log "PostgreSQL readiness attempt $attempt/30"

    if docker exec "$RESTORE_CONTAINER" \
        pg_isready \
        -h 127.0.0.1 \
        -U restore_user \
        -d restore_db \
        >/dev/null 2>&1
    then
        READY=1
        break
    fi

    sleep 2
done

[[ "$READY" == "1" ]] ||
    die "Isolated PostgreSQL failed to start"

log "Verifying network isolation"

NETWORK_MODE="$(docker inspect "$RESTORE_CONTAINER" \
    --format '{{.HostConfig.NetworkMode}}')"

[[ "$NETWORK_MODE" == "none" ]] ||
    die "Restore container is not isolated"

log "Restoring PostgreSQL backup"

docker exec -i "$RESTORE_CONTAINER" \
    pg_restore \
    --username=restore_user \
    --dbname=restore_db \
    --no-owner \
    --no-privileges \
    --exit-on-error \
    < "$BACKUP_FILE" \
    > "$REPORT_DIR/restore.log" 2>&1

log "Database restoration completed"

TABLE_COUNT="$(docker exec "$RESTORE_CONTAINER" \
    psql -X -U restore_user -d restore_db -Atc \
    "SELECT count(*) FROM information_schema.tables
     WHERE table_schema='public'
     AND table_type='BASE TABLE';")"

MIGRATION_COUNT="$(docker exec "$RESTORE_CONTAINER" \
    psql -X -U restore_user -d restore_db -Atc \
    "SELECT count(*) FROM django_migrations;")"

RESTORED_SIZE="$(docker exec "$RESTORE_CONTAINER" \
    psql -X -U restore_user -d restore_db -Atc \
    "SELECT pg_size_pretty(pg_database_size(current_database()));")"

[[ "$TABLE_COUNT" =~ ^[1-9][0-9]*$ ]] ||
    die "No restored tables found"

[[ "$MIGRATION_COUNT" =~ ^[1-9][0-9]*$ ]] ||
    die "No Django migration records found"

log "Restored tables: $TABLE_COUNT"
log "Django migration records: $MIGRATION_COUNT"
log "Restored database size: $RESTORED_SIZE"

docker exec "$RESTORE_CONTAINER" \
    psql -X -U restore_user -d restore_db -Atc \
    "SELECT table_name FROM information_schema.tables
     WHERE table_schema='public'
     AND table_type='BASE TABLE'
     ORDER BY table_name;" \
    > "$REPORT_DIR/restored-tables.txt"

END_TIME="$(date +%s)"

DURATION="$((END_TIME - START_TIME))"

{
    printf 'backup_directory=%s\n' "$BACKUP_DIR"
    printf 'restore_time=%s\n' "$(date -Is)"
    printf 'database_image=%s\n' "$DB_IMAGE"
    printf 'restored_tables=%s\n' "$TABLE_COUNT"
    printf 'django_migrations=%s\n' "$MIGRATION_COUNT"
    printf 'restored_database_size=%s\n' "$RESTORED_SIZE"
    printf 'duration_seconds=%s\n' "$DURATION"
    printf 'network_mode=%s\n' "$NETWORK_MODE"
    printf 'status=success\n'
} > "$REPORT_DIR/metadata.txt"

touch "$REPORT_DIR/SUCCESS"

log "DATABASE RESTORE TEST PASSED"
log "Duration: $DURATION seconds"
log "Restore report: $REPORT_DIR"
log "Application database was not modified"
