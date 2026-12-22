#!/usr/bin/env bash

set -Eeuo pipefail
umask 077

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

source "$SCRIPT_DIR/common.sh"

require_command sha256sum
require_command mktemp
require_command stat

verify_environment

BACKUP_ROOT="$STATE_DIR/database-backups"

mkdir -p "$BACKUP_ROOT"

BACKUP_DIR="$(mktemp -d \
    "$BACKUP_ROOT/$(date +%Y%m%d-%H%M%S).XXXXXX")"

BACKUP_FILE="$BACKUP_DIR/ecommerce.dump"

TEMP_FILE="$BACKUP_DIR/ecommerce.dump.partial"

trap 'rm -f -- "$TEMP_FILE"' EXIT

log "Starting PostgreSQL backup" >&2

log "Verifying PostgreSQL availability" >&2

# Variables expand inside the PostgreSQL container.
# shellcheck disable=SC2016
dc exec -T db sh -c \
    'pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB"' \
    >&2

# Variables expand inside the PostgreSQL container.
# shellcheck disable=SC2016
DB_NAME="$(dc exec -T db sh -c \
    'printf "%s" "$POSTGRES_DB"')"

# Variables expand inside the PostgreSQL container.
# shellcheck disable=SC2016
DB_VERSION="$(dc exec -T db sh -c \
    'psql -X -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Atc "SHOW server_version;"')"

# Variables expand inside the PostgreSQL container.
# shellcheck disable=SC2016
DB_SIZE="$(dc exec -T db sh -c \
    'psql -X -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Atc "SELECT pg_size_pretty(pg_database_size(current_database()));"')"

DB_CONTAINER="$(container_id db)"

DB_IMAGE="$(docker inspect "$DB_CONTAINER" \
    --format '{{.Image}}')"

log "Database: $DB_NAME" >&2
log "PostgreSQL version: $DB_VERSION" >&2
log "Database size: $DB_SIZE" >&2

log "Creating compressed PostgreSQL backup" >&2

# Variables expand inside the PostgreSQL container.
# shellcheck disable=SC2016
dc exec -T db sh -c '
    exec pg_dump \
        --username="$POSTGRES_USER" \
        --dbname="$POSTGRES_DB" \
        --format=custom \
        --no-owner \
        --no-privileges
' > "$TEMP_FILE"

test -s "$TEMP_FILE" ||
    die "Backup file is empty"

mv "$TEMP_FILE" "$BACKUP_FILE"

chmod 600 "$BACKUP_FILE"

log "Validating PostgreSQL archive" >&2

docker exec -i "$DB_CONTAINER" \
    pg_restore --list \
    < "$BACKUP_FILE" \
    > "$BACKUP_DIR/archive-contents.txt"

test -s "$BACKUP_DIR/archive-contents.txt"

log "Generating SHA-256 checksum" >&2

(
    cd "$BACKUP_DIR"

    sha256sum ecommerce.dump \
        > ecommerce.dump.sha256

    sha256sum -c ecommerce.dump.sha256 >&2
)

BACKUP_SIZE="$(stat -c '%s' "$BACKUP_FILE")"

ARCHIVE_ENTRIES="$(grep -Ec '^[0-9]+;' \
    "$BACKUP_DIR/archive-contents.txt")"

{
    printf 'backup_time=%s\n' "$(date -Is)"
    printf 'database=%s\n' "$DB_NAME"
    printf 'database_version=%s\n' "$DB_VERSION"
    printf 'database_size=%s\n' "$DB_SIZE"
    printf 'database_image=%s\n' "$DB_IMAGE"
    printf 'application_image=%s\n' "$(current_backend_image)"
    printf 'backup_size_bytes=%s\n' "$BACKUP_SIZE"
    printf 'archive_entries=%s\n' "$ARCHIVE_ENTRIES"
    printf 'backup_format=postgresql_custom\n'
    printf 'checksum_algorithm=sha256\n'
} > "$BACKUP_DIR/metadata.txt"

touch "$BACKUP_DIR/COMPLETE"

log "Backup size: $BACKUP_SIZE bytes" >&2
log "Archive entries: $ARCHIVE_ENTRIES" >&2

log "DATABASE BACKUP COMPLETED" >&2

printf '%s\n' "$BACKUP_DIR"
