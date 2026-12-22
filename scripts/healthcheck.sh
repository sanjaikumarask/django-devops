#!/usr/bin/env bash

set -Eeuo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

source "$SCRIPT_DIR/common.sh"

EXPECTED_IMAGE="${1:-}"

MAX_ATTEMPTS="${HEALTH_MAX_ATTEMPTS:-12}"

RETRY_INTERVAL="${HEALTH_RETRY_INTERVAL:-5}"

[[ "$MAX_ATTEMPTS" =~ ^[1-9][0-9]*$ ]] ||
    die "Invalid HEALTH_MAX_ATTEMPTS"

[[ "$RETRY_INTERVAL" =~ ^[0-9]+$ ]] ||
    die "Invalid HEALTH_RETRY_INTERVAL"

verify_environment

EXPECTED_ID=""

if [[ -n "$EXPECTED_IMAGE" ]]; then

    EXPECTED_ID="$(docker image inspect "$EXPECTED_IMAGE" \
        --format '{{.Id}}')" ||
        die "Expected image unavailable: $EXPECTED_IMAGE"

fi

check_backend() {

    local service cid health image_id oom

    for service in "${BACKEND_SERVICES[@]}"
    do
        cid="$(container_id "$service")" || return 1

        health="$(container_health "$cid")" || return 1

        image_id="$(docker inspect "$cid" \
            --format '{{.Image}}')" || return 1

        oom="$(docker inspect "$cid" \
            --format '{{.State.OOMKilled}}')" || return 1

        [[ "$health" == "healthy" ]] || return 1

        [[ "$oom" == "false" ]] || return 1

        if [[ -n "$EXPECTED_ID" ]]; then
            [[ "$image_id" == "$EXPECTED_ID" ]] || return 1
        fi

    done
}

check_infrastructure() {

    local service cid health

    for service in "${INFRASTRUCTURE_SERVICES[@]}"
    do
        cid="$(container_id "$service")" || return 1

        health="$(container_health "$cid")" || return 1

        case "$service" in
            minio)
                [[ "$health" == "running" ||
                   "$health" == "healthy" ]] || return 1
                ;;
            *)
                [[ "$health" == "healthy" ]] || return 1
                ;;
        esac

    done

    # Variables expand inside the PostgreSQL container.
    # shellcheck disable=SC2016
    dc exec -T db sh -c \
        'pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB"' \
        >/dev/null || return 1

    [[ "$(dc exec -T redis redis-cli ping)" == "PONG" ]] ||
        return 1

    dc exec -T redpanda rpk cluster health |
        grep -Eq '^Healthy:[[:space:]]+true' || return 1

    curl -fsS \
        --max-time 10 \
        -o /dev/null \
        http://127.0.0.1:9000/minio/health/live ||
        return 1
}

check_endpoints() {

    local endpoint status

    local endpoints=(
        /healthz
        /api/health/
        /
        /dashboard/
        /admin/login/
    )

    for endpoint in "${endpoints[@]}"
    do
        status="$(curl \
            --max-time 10 \
            -sS \
            -o /dev/null \
            -w '%{http_code}' \
            "$BASE_URL$endpoint")" || return 1

        log "$endpoint HTTP $status"

        [[ "$status" == "200" ]] || return 1

    done
}

log "Starting application health validation"

for ((attempt=1; attempt<=MAX_ATTEMPTS; attempt++))
do
    log "Health check attempt $attempt/$MAX_ATTEMPTS"

    if check_backend &&
       check_infrastructure &&
       check_endpoints
    then
        log "Backend services: PASS"
        log "Infrastructure services: PASS"
        log "Application endpoints: PASS"
        log "Current image: $(current_backend_image)"
        log "HEALTH CHECK PASSED"

        exit 0
    fi

    if (( attempt < MAX_ATTEMPTS )); then
        sleep "$RETRY_INTERVAL"
    fi
done

log "HEALTH CHECK FAILED"

dc ps || true

exit 1
