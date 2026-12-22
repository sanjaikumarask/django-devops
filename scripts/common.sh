#!/usr/bin/env bash

set -Eeuo pipefail
umask 077

export GIT_PAGER=cat

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# Shared variable used by scripts sourcing this file.
# shellcheck disable=SC2034
STATE_DIR="${DEVOPS_STATE_DIR:-$HOME/.local/state/ecommerce-devops}"

# Shared variable used by scripts sourcing this file.
# shellcheck disable=SC2034
BASE_URL="${DEVOPS_BASE_URL:-http://127.0.0.1}"

COMPOSE_FILES=(
    -f "$PROJECT_ROOT/docker-compose.yml"
    -f "$PROJECT_ROOT/docker-compose.celery.yml"
    -f "$PROJECT_ROOT/docker-compose.release.yml"
    -f "$PROJECT_ROOT/docker-compose.security.yml"
)

# Shared variable used by scripts sourcing this file.
# shellcheck disable=SC2034
BACKEND_SERVICES=(
    web
    orders_worker
    inventory_worker
    payment_worker
    notifications_worker
    billing_worker
    celery_worker
)

INFRASTRUCTURE_SERVICES=(
    db
    redis
    redpanda
    minio
    frontend
    adminpanel
    gateway
)

log() {
    printf '[%s] %s\n' \
        "$(date '+%Y-%m-%d %H:%M:%S')" \
        "$*"
}

die() {
    log "ERROR: $*" >&2
    exit 1
}

require_command() {
    command -v "$1" >/dev/null 2>&1 ||
        die "Required command unavailable: $1"
}

dc() {
    docker compose \
        --project-directory "$PROJECT_ROOT" \
        "${COMPOSE_FILES[@]}" \
        "$@" </dev/null
}

verify_environment() {

    require_command docker
    require_command curl
    require_command python3

    docker info >/dev/null 2>&1 ||
        die "Docker daemon unavailable or permission denied"

    dc config --quiet ||
        die "Invalid Docker Compose configuration"
}

container_id() {

    local service="$1"
    local cid

    cid="$(dc ps -q "$service")" || return 1

    [[ -n "$cid" ]] || return 1

    printf '%s\n' "$cid"
}

container_health() {

    local cid="$1"

    docker inspect "$cid" \
        --format '{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}'
}

current_backend_image() {

    local cid

    cid="$(container_id web)" || return 1

    docker inspect "$cid" \
        --format '{{.Config.Image}}'
}

record_infrastructure() {

    local service cid

    for service in "${INFRASTRUCTURE_SERVICES[@]}"
    do
        cid="$(container_id "$service")" || return 1

        printf '%s %s\n' "$service" "$cid"
    done
}
