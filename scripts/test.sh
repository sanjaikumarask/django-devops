#!/usr/bin/env bash

set -Eeuo pipefail
umask 077
export GIT_PAGER=cat

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_ROOT"

STATE_DIR="${DEVOPS_STATE_DIR:-$HOME/.local/state/ecommerce-devops}"

MIN_TESTS=273
MIN_COVERAGE=70

BUILD_MODE="${1:---build}"

if [[ $# -gt 1 ]]; then
    echo "Usage: $0 [--build|--reuse-images]" >&2
    exit 1
fi

case "$BUILD_MODE" in
    --build|--reuse-images)
        ;;
    *)
        echo "Usage: $0 [--build|--reuse-images]" >&2
        exit 1
        ;;
esac

log() {
    printf '[%s] %s\n' "$(date '+%F %T')" "$*"
}

die() {
    log "ERROR: $*" >&2
    exit 1
}

for COMMAND in docker python3 tee; do
    command -v "$COMMAND" >/dev/null \
        || die "Missing command: $COMMAND"
done

docker info >/dev/null
docker compose version >/dev/null

mkdir -p "$STATE_DIR/test-runs"

REPORT_DIR="$(mktemp -d \
    "$STATE_DIR/test-runs/$(date +%Y%m%d-%H%M%S).XXXXXX")"

TEST_PROJECT="ecommerce-test-$(date +%s)-$$"
TEST_CONTAINER="${TEST_PROJECT}-runner"
TEST_NETWORK="${TEST_PROJECT}_test-network"

export TEST_ENV_FILE="$REPORT_DIR/test.env"

if [[ "$BUILD_MODE" == "--build" ]]; then
    BASE_IMAGE="${TEST_PROJECT}-runtime:local"
    export TEST_IMAGE="${TEST_PROJECT}-runner:local"
else
    BASE_IMAGE="ecommerce-backend:1.0.2"
    export TEST_IMAGE="ecommerce-backend-test:1.0.2"
fi

log "Reports: $REPORT_DIR"

log "Build mode: $BUILD_MODE"

log "Creating dummy test environment"

cat > "$TEST_ENV_FILE" <<'ENV'
DEVOPS_TEST_MODE=1
DJANGO_SETTINGS_MODULE=core.settings_test
SECRET_KEY=test-only-secret-key-not-for-production
DEBUG=False
DB_ENGINE=django.db.backends.postgresql
POSTGRES_DB=ecommerce_test
POSTGRES_USER=test_user
POSTGRES_PASSWORD=test_only_password
POSTGRES_HOST=test-db
POSTGRES_PORT=5432
REDIS_HOST=test-redis
REDIS_PORT=6379
REDIS_URL=redis://test-redis:6379/0
KAFKA_HOST=127.0.0.1
KAFKA_PORT=1
KAFKA_BROKER_URL=127.0.0.1:1
MINIO_ROOT_USER=test-only-user
MINIO_ROOT_PASSWORD=test-only-password
MINIO_BUCKET=test-bucket
MINIO_ENDPOINT_URL=http://127.0.0.1:1
AWS_EC2_METADATA_DISABLED=true
AWS_ACCESS_KEY_ID=test-only-key
AWS_SECRET_ACCESS_KEY=test-only-secret
FRONTEND_URL=http://localhost
GOOGLE_CLIENT_ID=test-only-id
GOOGLE_CLIENT_SECRET=test-only-secret
GOOGLE_REDIRECT_URI=http://localhost
FB_CLIENT_ID=test-only-id
FB_CLIENT_SECRET=test-only-secret
FB_REDIRECT_URI=http://localhost
EMAIL_HOST=localhost
EMAIL_PORT=25
EMAIL_USE_TLS=False
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
RAZORPAY_KEY_ID=rzp_test_dummy
RAZORPAY_KEY_SECRET=test-only-secret
RAZORPAY_WEBHOOK_SECRET=test-only-webhook-secret
SHIPPING_MODE=MOCK
SHIPROCKET_ENABLED=False
SHIPROCKET_TEST_MODE=True
SHIPROCKET_EMAIL=test@example.invalid
SHIPROCKET_PASSWORD=test-only-password
SHIPROCKET_BASE_URL=http://127.0.0.1:1
SHIPROCKET_WEBHOOK_SECRET=test-only-webhook-secret
CELERY_BROKER_URL=memory://
CELERY_RESULT_BACKEND=cache+memory://
ENV

chmod 600 "$TEST_ENV_FILE"

tc() {
    docker compose \
        --project-name "$TEST_PROJECT" \
        --env-file "$TEST_ENV_FILE" \
        -f "$PROJECT_ROOT/docker-compose.test.yml" \
        "$@" </dev/null
}

cleanup() {
    local status=$?

    trap - EXIT

    log "Cleaning temporary test resources"

    docker rm -f "$TEST_CONTAINER" \
        >/dev/null 2>&1 || true

    if ! tc down --volumes --remove-orphans; then
        log "ERROR: Test resource cleanup failed" >&2
        status=1
    fi

    if docker network inspect "$TEST_NETWORK" \
        >/dev/null 2>&1; then
        log "ERROR: Test network still exists" >&2
        status=1
    fi

    if [[ "$BUILD_MODE" == "--build" ]]; then

        docker image rm "$TEST_IMAGE" \
            >/dev/null 2>&1 || true

        if [[ "$status" -eq 0 &&
              "${DEVOPS_KEEP_RUNTIME_IMAGE:-0}" == "1" ]]; then

            if docker image inspect "$BASE_IMAGE" \
                --format '{{.Id}}' \
                > "$REPORT_DIR/runtime-image-id.txt" &&
                printf '%s\n' "$BASE_IMAGE" \
                > "$REPORT_DIR/runtime-image-tag.txt"; then

                log "Preserved validated runtime image: $BASE_IMAGE"

            else
                log "ERROR: Runtime image metadata unavailable" >&2
                status=1
            fi
        fi

        if [[ "$status" -ne 0 ||
              "${DEVOPS_KEEP_RUNTIME_IMAGE:-0}" != "1" ]]; then

            docker image rm "$BASE_IMAGE" \
                >/dev/null 2>&1 || true

            rm -f \
                "$REPORT_DIR/runtime-image-id.txt" \
                "$REPORT_DIR/runtime-image-tag.txt"
        fi
    fi

    rm -f "$TEST_ENV_FILE"

    log "Reports: $REPORT_DIR"
    log "Final exit code: $status"

    exit "$status"
}

trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

log "Validating test Compose configuration"

tc config --quiet

if [[ "$BUILD_MODE" == "--build" ]]; then

    log "Building runtime image from current source"

    docker build \
        --progress=plain \
        -f backend/Dockerfile \
        -t "$BASE_IMAGE" \
        backend </dev/null \
        2>&1 | tee "$REPORT_DIR/runtime-build.log"

    log "Building dedicated test image"

    docker build \
        --progress=plain \
        --build-arg "BASE_IMAGE=$BASE_IMAGE" \
        -f backend/Dockerfile.test \
        -t "$TEST_IMAGE" \
        backend </dev/null \
        2>&1 | tee "$REPORT_DIR/test-build.log"

else

    log "Reusing existing images"

    docker image inspect "$BASE_IMAGE" >/dev/null
    docker image inspect "$TEST_IMAGE" >/dev/null

    log "WARNING: Reused images may not contain current source changes"

fi

log "Checking infrastructure images"

for IMAGE in postgres:15-alpine redis:7-alpine; do
    if ! docker image inspect "$IMAGE" >/dev/null 2>&1; then
        docker pull "$IMAGE" </dev/null
    fi
done

log "Starting isolated test infrastructure"

tc up -d \
    --wait \
    --wait-timeout 90 \
    test-db test-redis

log "Validating network isolation"

test "$(docker network inspect "$TEST_NETWORK" \
    --format '{{.Internal}}')" = "true"

test -z "$(docker port "$(tc ps -q test-db)")"
test -z "$(docker port "$(tc ps -q test-redis)")"

log "Test isolation: PASS"

log "Executing automated tests"

TEST_EXIT=0

START_TIME="$(date +%s)"

tc run \
    --name "$TEST_CONTAINER" \
    -T \
    --no-deps \
    -e COVERAGE_FILE=/tmp/.coverage \
    tests \
    apps \
    --ds=core.settings_test \
    --import-mode=importlib \
    -p no:cacheprovider \
    -o addopts="" \
    --tb=short \
    --durations=5 \
    --junitxml=/tmp/junit.xml \
    --cov \
    --cov-config=/app/.coveragerc \
    --cov-fail-under="$MIN_COVERAGE" \
    --cov-report=term \
    --cov-report=xml:/tmp/coverage.xml \
    -q \
    2>&1 | tee "$REPORT_DIR/test-results.txt" \
    || TEST_EXIT=$?

END_TIME="$(date +%s)"

printf '%s\n' "$TEST_EXIT" \
    > "$REPORT_DIR/test-exit-code.txt"

log "Extracting test artifacts"

for FILE in junit.xml coverage.xml .coverage; do

    if docker cp \
        "$TEST_CONTAINER:/tmp/$FILE" \
        "$REPORT_DIR/$FILE"; then

        log "Extracted: $FILE"

    else

        log "Report unavailable: $FILE"

    fi

done

log "Validating quality gates"

python3 - \
    "$REPORT_DIR" \
    "$TEST_EXIT" \
    "$MIN_TESTS" \
    "$MIN_COVERAGE" \
    "$((END_TIME - START_TIME))" <<'PY' \
    | tee "$REPORT_DIR/quality-summary.txt"

import sys
import json
import xml.etree.ElementTree as ET
from pathlib import Path

directory = Path(sys.argv[1])
test_exit = int(sys.argv[2])
minimum_tests = int(sys.argv[3])
minimum_coverage = float(sys.argv[4])
duration = int(sys.argv[5])

for filename in ("junit.xml", "coverage.xml"):
    if not (directory / filename).is_file():
        raise SystemExit(f"Required report missing: {filename}")

junit = ET.parse(directory / "junit.xml").getroot()
coverage = ET.parse(directory / "coverage.xml").getroot()

suites = (
    [junit]
    if junit.tag == "testsuite"
    else junit.findall("testsuite")
)

counts = {
    key: sum(int(s.get(key, 0)) for s in suites)
    for key in ("tests", "failures", "errors", "skipped")
}

passed = (
    counts["tests"]
    - counts["failures"]
    - counts["errors"]
    - counts["skipped"]
)

covered = int(coverage.get("lines-covered", 0))
total = int(coverage.get("lines-valid", 0))

if total <= 0:
    raise SystemExit("No application coverage measured")

rate = covered / total * 100

unexpected = []

for item in coverage.findall(".//class"):
    filename = item.get("filename", "")
    path = Path(filename)

    if (
        "tests" in path.parts
        or "migrations" in path.parts
        or path.name == "conftest.py"
        or path.name == "tests.py"
        or path.name.startswith("test_")
        or path.name.endswith("_tests.py")
    ):
        unexpected.append(filename)

gates = {
    "pytest_exit_code": test_exit == 0,
    "minimum_test_count": counts["tests"] >= minimum_tests,
    "zero_failures": counts["failures"] == 0,
    "zero_errors": counts["errors"] == 0,
    "zero_skipped": counts["skipped"] == 0,
    "minimum_coverage": rate >= minimum_coverage,
    "coverage_scope": not unexpected,
}

success = all(gates.values())

summary = {
    "tests": counts,
    "passed": passed,
    "coverage_percent": round(rate, 2),
    "minimum_coverage": minimum_coverage,
    "minimum_tests": minimum_tests,
    "application_statements": total,
    "covered_statements": covered,
    "duration_seconds": duration,
    "unexpected_coverage_files": unexpected,
    "quality_gates": gates,
    "status": "PASS" if success else "FAIL",
}

(directory / "quality-summary.json").write_text(
    json.dumps(summary, indent=2) + "\n"
)

print(json.dumps(summary, indent=2))

print("\n===== QUALITY GATES =====")

for name, result in gates.items():
    print(f"{name}: {'PASS' if result else 'FAIL'}")

print(f"\nOverall quality gate: {summary['status']}")

sys.exit(0 if success else 1)

PY

log "AUTOMATED TESTING PASSED"
