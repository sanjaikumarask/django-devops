#!/usr/bin/env bash

set -Eeuo pipefail
umask 077

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

source "$SCRIPT_DIR/common.sh"

[[ "$#" -eq 1 ]] ||
    die "Usage: $0 <previous-version>"

VERSION="$1"

[[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] ||
    die "Invalid rollback version"

TARGET_IMAGE="ecommerce-backend:$VERSION"

verify_environment

TARGET_ID="$(docker image inspect "$TARGET_IMAGE" \
    --format '{{.Id}}')" ||
    die "Rollback image unavailable: $TARGET_IMAGE"

CURRENT_IMAGE="$(current_backend_image)" ||
    die "Unable to identify current release"

log "Current release: $CURRENT_IMAGE"
log "Requested rollback: $TARGET_IMAGE"

log "Checking successful deployment history"

VALIDATED_RECORD="$(python3 - \
    "$STATE_DIR/deployments" \
    "$TARGET_IMAGE" \
    "$TARGET_ID" <<'PY'
import sys
from pathlib import Path

root = Path(sys.argv[1])
target_image = sys.argv[2]
target_id = sys.argv[3]

if not root.is_dir():
    raise SystemExit("Deployment history unavailable")

for directory in sorted(root.iterdir(), reverse=True):

    if not directory.is_dir():
        continue

    if not (directory / "SUCCESS").is_file():
        continue

    if (directory / "ROLLED_BACK").exists():
        continue

    if (directory / "ROLLBACK_FAILED").exists():
        continue

    metadata_file = directory / "metadata.txt"

    if not metadata_file.is_file():
        continue

    metadata = dict(
        line.split("=", 1)
        for line in metadata_file.read_text().splitlines()
        if "=" in line
    )

    if (
        metadata.get("target_image") == target_image
        and metadata.get("target_image_id") == target_id
        and metadata.get("status") == "success"
    ):
        print(directory)
        sys.exit(0)

raise SystemExit(
    "No matching successful deployment record found"
)
PY
)" || die "Rollback target has not been validated"

log "Validated deployment record: $VALIDATED_RECORD"

if [[ "$CURRENT_IMAGE" == "$TARGET_IMAGE" ]]; then

    "$SCRIPT_DIR/healthcheck.sh" "$TARGET_IMAGE"

    log "Requested release is already running"
    log "NO ROLLBACK REQUIRED"

    exit 0
fi

log "Starting operator-requested rollback"

log "Database will not be automatically restored"

exec "$SCRIPT_DIR/deploy.sh" "$VERSION"
