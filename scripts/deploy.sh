#!/usr/bin/env bash

set -Eeuo pipefail
umask 077

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

source "$SCRIPT_DIR/common.sh"

VERSION="${1:-}"

[[ "$#" -eq 1 ]] ||
    die "Usage: $0 <version>"

[[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] ||
    die "Invalid version. Expected format: 1.0.2"

TARGET_IMAGE="ecommerce-backend:$VERSION"

RELEASE_FILE="$PROJECT_ROOT/docker-compose.release.yml"

require_command flock
require_command mktemp
require_command sha256sum

verify_environment

mkdir -p "$STATE_DIR"

exec 9>"$STATE_DIR/deployment.lock"

flock -n 9 ||
    die "Another deployment is already running"

log "Deployment lock acquired"

TARGET_ID="$(docker image inspect "$TARGET_IMAGE" \
    --format '{{.Id}}')" ||
    die "Target image unavailable: $TARGET_IMAGE"

CURRENT_IMAGE="$(current_backend_image)" ||
    die "Unable to identify current backend image"

CURRENT_ID="$(docker inspect "$(container_id web)" \
    --format '{{.Image}}')"

[[ "$(docker image inspect "$CURRENT_IMAGE" \
    --format '{{.Id}}')" == "$CURRENT_ID" ]] ||
    die "Current image tag does not match running image"

log "Current image: $CURRENT_IMAGE"
log "Target image: $TARGET_IMAGE"

log "Verifying current application"

"$SCRIPT_DIR/healthcheck.sh" "$CURRENT_IMAGE"

if [[ "$CURRENT_IMAGE" == "$TARGET_IMAGE" &&
      "$CURRENT_ID" == "$TARGET_ID" ]]; then

    log "Requested version is already deployed"
    log "NO DEPLOYMENT REQUIRED"

    exit 0
fi

DEPLOYMENT_ROOT="$STATE_DIR/deployments"

mkdir -p "$DEPLOYMENT_ROOT"

DEPLOYMENT_DIR="$(mktemp -d \
    "$DEPLOYMENT_ROOT/$(date +%Y%m%d-%H%M%S).XXXXXX")"

exec > >(tee -a "$DEPLOYMENT_DIR/deployment.log") 2>&1

START_TIME="$(date +%s)"

log "Deployment directory: $DEPLOYMENT_DIR"

log "Saving previous release configuration"

cp -p "$RELEASE_FILE" \
    "$DEPLOYMENT_DIR/release.previous.yml"

record_infrastructure \
    > "$DEPLOYMENT_DIR/infrastructure.before.txt"

log "Creating pre-deployment database backup"

BACKUP_DIR="$("$SCRIPT_DIR/backup.sh")"

test -f "$BACKUP_DIR/COMPLETE" ||
    die "Database backup is incomplete"

(
    cd "$BACKUP_DIR"
    sha256sum -c ecommerce.dump.sha256
)

printf '%s\n' "$BACKUP_DIR" \
    > "$DEPLOYMENT_DIR/database-backup-path.txt"

{
    printf 'previous_image=%s\n' "$CURRENT_IMAGE"
    printf 'previous_image_id=%s\n' "$CURRENT_ID"
    printf 'target_image=%s\n' "$TARGET_IMAGE"
    printf 'target_image_id=%s\n' "$TARGET_ID"
    printf 'started_at=%s\n' "$(date -Is)"
} > "$DEPLOYMENT_DIR/metadata.txt"

rollback_on_failure() {

    local original_exit="$1"

    trap - ERR INT TERM

    set +e

    log "DEPLOYMENT FAILED"
    log "Restoring previous release configuration"

    if ! cp -p \
        "$DEPLOYMENT_DIR/release.previous.yml" \
        "$RELEASE_FILE"
    then
        log "ROLLBACK FAILED: configuration restore failed"

        touch "$DEPLOYMENT_DIR/ROLLBACK_FAILED"

        exit 2
    fi

    if ! dc config --quiet
    then
        log "ROLLBACK FAILED: invalid Compose configuration"

        touch "$DEPLOYMENT_DIR/ROLLBACK_FAILED"

        exit 2
    fi

    if [[ "$(docker image inspect "$CURRENT_IMAGE" \
        --format '{{.Id}}')" != "$CURRENT_ID" ]]
    then
        log "ROLLBACK FAILED: previous image identity changed"

        touch "$DEPLOYMENT_DIR/ROLLBACK_FAILED"

        exit 2
    fi

    log "Redeploying previous backend release"

    if dc up -d \
        --no-build \
        --no-deps \
        --force-recreate \
        "${BACKEND_SERVICES[@]}" &&
        "$SCRIPT_DIR/healthcheck.sh" "$CURRENT_IMAGE" &&
        record_infrastructure \
            > "$DEPLOYMENT_DIR/infrastructure.rollback.txt" &&
        cmp \
            "$DEPLOYMENT_DIR/infrastructure.before.txt" \
            "$DEPLOYMENT_DIR/infrastructure.rollback.txt"
    then

        log "AUTOMATIC APPLICATION ROLLBACK PASSED"

        touch "$DEPLOYMENT_DIR/ROLLED_BACK"

        log "Database was not automatically restored"

        exit "$original_exit"
    fi

    log "ROLLBACK FAILED: manual intervention required"

    touch "$DEPLOYMENT_DIR/ROLLBACK_FAILED"

    exit 2
}

trap 'rollback_on_failure $?' ERR
trap 'rollback_on_failure 130' INT
trap 'rollback_on_failure 143' TERM

log "Updating backend release configuration"

python3 - "$RELEASE_FILE" "$CURRENT_IMAGE" "$TARGET_IMAGE" <<'PY'
import re
import sys
from pathlib import Path

path = Path(sys.argv[1])
current = sys.argv[2]
target = sys.argv[3]

original = path.read_text()

pattern = (
    r"(?m)^([ \t]*image:[ \t]*)"
    + re.escape(current)
    + r"([ \t]*)$"
)

updated, count = re.subn(
    pattern,
    lambda match: match.group(1) + target + match.group(2),
    original
)

if count != 8:
    raise SystemExit(
        f"Expected 8 backend image references, found {count}"
    )

temporary = path.with_name(path.name + ".tmp")

temporary.write_text(updated)

temporary.chmod(path.stat().st_mode & 0o777)

temporary.replace(path)

print("Updated backend image references:", count)
PY

log "Validating updated Compose configuration"

dc config --quiet

log "Deploying target backend release"

dc up -d \
    --no-build \
    --no-deps \
    --force-recreate \
    "${BACKEND_SERVICES[@]}"

log "Executing post-deployment health checks"

"$SCRIPT_DIR/healthcheck.sh" "$TARGET_IMAGE"

log "Verifying deployed image identity"

for service in "${BACKEND_SERVICES[@]}"
do
    cid="$(container_id "$service")"

    actual_id="$(docker inspect "$cid" \
        --format '{{.Image}}')"

    [[ "$actual_id" == "$TARGET_ID" ]]

    log "$service image identity: PASS"
done

log "Checking Django migration status"

dc exec -T web \
    python manage.py migrate --check

log "Verifying infrastructure preservation"

record_infrastructure \
    > "$DEPLOYMENT_DIR/infrastructure.after.txt"

cmp \
    "$DEPLOYMENT_DIR/infrastructure.before.txt" \
    "$DEPLOYMENT_DIR/infrastructure.after.txt"

cp -p "$RELEASE_FILE" \
    "$DEPLOYMENT_DIR/release.deployed.yml"

END_TIME="$(date +%s)"

DURATION="$((END_TIME - START_TIME))"

{
    printf 'completed_at=%s\n' "$(date -Is)"
    printf 'duration_seconds=%s\n' "$DURATION"
    printf 'status=success\n'
} >> "$DEPLOYMENT_DIR/metadata.txt"

touch "$DEPLOYMENT_DIR/SUCCESS"

trap - ERR INT TERM

log "DEPLOYMENT COMPLETED SUCCESSFULLY"
log "Running release: $TARGET_IMAGE"
log "Duration: $DURATION seconds"
log "Database backup: $BACKUP_DIR"
log "Deployment records: $DEPLOYMENT_DIR"
