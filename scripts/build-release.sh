#!/usr/bin/env bash

set -Eeuo pipefail
umask 077

export GIT_PAGER=cat

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$PROJECT_ROOT"

STATE_DIR="${DEVOPS_STATE_DIR:-$HOME/.local/state/ecommerce-devops}"

if [[ "$#" -ne 2 ]]; then
    echo "Usage: $0 TEST_REPORT RELEASE_TAG" >&2
    exit 1
fi

TEST_REPORT="$(realpath "$1")"
RELEASE_TAG="$2"

if [[ ! "$RELEASE_TAG" =~ ^[a-zA-Z0-9_][a-zA-Z0-9_.-]{0,127}$ ]]; then
    echo "Invalid release tag" >&2
    exit 1
fi

if [[ "$RELEASE_TAG" == "latest" ]]; then
    echo "Mutable latest tag is not permitted" >&2
    exit 1
fi

for COMMAND in docker python3 tee; do
    command -v "$COMMAND" >/dev/null
done

docker info >/dev/null

mkdir -p "$STATE_DIR/release-builds"

REPORT_DIR="$(mktemp -d "$STATE_DIR/release-builds/$(date +%Y%m%d-%H%M%S).XXXXXX")"

echo "Release reports: $REPORT_DIR"

echo "===== VERIFY TEST QUALITY GATES ====="

python3 - "$TEST_REPORT/quality-summary.json" <<'PY'
import json
import sys
from pathlib import Path

data = json.loads(Path(sys.argv[1]).read_text())

assert data["status"] == "PASS"
assert data["passed"] >= 273
assert data["coverage_percent"] >= 70
assert data["tests"]["failures"] == 0
assert data["tests"]["errors"] == 0
assert data["tests"]["skipped"] == 0
assert all(data["quality_gates"].values())

print("Passed tests:", data["passed"])
print("Coverage:", data["coverage_percent"])
print("Quality gates: PASS")
PY

RUNTIME_IMAGE="$(cat "$TEST_REPORT/runtime-image-tag.txt")"

EXPECTED_ID="$(cat "$TEST_REPORT/runtime-image-id.txt")"

ACTUAL_ID="$(docker image inspect "$RUNTIME_IMAGE" \
    --format '{{.Id}}')"

test "$EXPECTED_ID" = "$ACTUAL_ID"

echo "Runtime image identity: PASS"

echo "===== PREVENT RELEASE TAG OVERWRITES ====="

for COMPONENT in backend frontend adminpanel gateway; do

    IMAGE="ecommerce-${COMPONENT}:$RELEASE_TAG"

    if docker image inspect "$IMAGE" >/dev/null 2>&1; then
        echo "Release tag already exists: $IMAGE" >&2
        exit 1
    fi

done

echo "===== PROMOTE BACKEND RUNTIME IMAGE ====="

BACKEND_IMAGE="ecommerce-backend:$RELEASE_TAG"

docker tag "$RUNTIME_IMAGE" "$BACKEND_IMAGE"

test "$(docker image inspect "$BACKEND_IMAGE" \
    --format '{{.Id}}')" = "$EXPECTED_ID"

echo "Backend artifact promotion: PASS"

echo "===== VALIDATE BACKEND RUNTIME ====="

docker run --rm \
    --network none \
    --memory 384m \
    --cpus 1 \
    --entrypoint python \
    "$BACKEND_IMAGE" \
    -c '
import os
import importlib.util
from pathlib import Path

root = Path("/app")

assert os.getuid() != 0
assert importlib.util.find_spec("pytest") is None
assert not (root / "core/settings_test.py").exists()

for required in (
    "manage.py",
    "core/settings.py",
    "docker-entrypoint.sh",
):
    assert (root / required).is_file(), required

migrations = list(root.glob("apps/**/migrations/*.py"))
assert len(migrations) >= 98

for path in root.rglob("*"):
    if not path.is_file():
        continue

    relative = path.relative_to(root)

    assert "tests" not in relative.parts, relative
    assert path.name not in {"tests.py", "conftest.py"}, relative
    assert not path.name.startswith("test_"), relative
    assert not path.name.endswith("_tests.py"), relative

    assert path.name != ".env", relative
    assert not path.name.startswith(".env."), relative
    assert path.name not in {"id_rsa", "id_ed25519"}, relative

    assert not any(
        part in {".git", ".ssh", ".aws"}
        for part in relative.parts
    ), relative

    assert path.suffix.lower() not in {
        ".pem", ".key", ".p12", ".pfx",
        ".dump", ".sqlite3", ".tfstate", ".tfvars"
    }, relative

print("Runtime UID:", os.getuid())
print("Migration files:", len(migrations))
print("Runtime filesystem validation: PASS")
' </dev/null | tee "$REPORT_DIR/backend-runtime.txt"

docker run --rm \
    --network none \
    --memory 384m \
    --cpus 1 \
    --entrypoint python \
    "$BACKEND_IMAGE" \
    -c "import importlib.util; assert importlib.util.find_spec('pip') is None; print('Production pip absence: PASS')" </dev/null

docker run --rm \
    --network none \
    --memory 256m \
    --cpus 1 \
    --entrypoint /usr/local/bin/python \
    "$BACKEND_IMAGE" \
    -c "import importlib.util; assert importlib.util.find_spec('pip') is None; print('System pip absence: PASS')" \
    </dev/null

echo "===== BUILD REMAINING RELEASE IMAGES ====="

for COMPONENT in frontend adminpanel gateway; do

    IMAGE="ecommerce-${COMPONENT}:$RELEASE_TAG"

    docker build \
        --progress=plain \
        -f "$COMPONENT/Dockerfile" \
        -t "$IMAGE" \
        "$COMPONENT" \
        </dev/null \
        2>&1 | tee "$REPORT_DIR/${COMPONENT}-build.txt"

    echo "$COMPONENT build: PASS"

done

echo "===== VALIDATE IMAGE CONFIGURATION ====="

for COMPONENT in backend frontend adminpanel gateway; do

    IMAGE="ecommerce-${COMPONENT}:$RELEASE_TAG"

    USER_VALUE="$(docker image inspect "$IMAGE" \
        --format '{{.Config.User}}')"

    if [[ "$COMPONENT" == "backend" ]]; then
        test "$USER_VALUE" = "appuser"
    else
        test "$USER_VALUE" = "101"
    fi

    docker image inspect "$IMAGE" \
        --format 'Tags={{json .RepoTags}} ID={{.Id}} User={{.Config.User}} Architecture={{.Architecture}} Size={{.Size}}'

done | tee "$REPORT_DIR/image-inspection.txt"

echo "===== VALIDATE NGINX IMAGES ====="

for COMPONENT in frontend adminpanel gateway; do

    IMAGE="ecommerce-${COMPONENT}:$RELEASE_TAG"

    docker run --rm \
        --network none \
        --memory 128m \
        --cpus 0.5 \
        --entrypoint /bin/sh \
        "$IMAGE" \
        -ec '
            test "$(id -u)" -ne 0
            test -s /etc/nginx/conf.d/default.conf

            if [ "$1" != "gateway" ]; then
                test -s /usr/share/nginx/html/index.html
            fi

            nginx -t
        ' sh "$COMPONENT" </dev/null

    echo "$COMPONENT validation: PASS"

done

echo "===== SAVE RELEASE METADATA ====="

printf '%s\n' "$RELEASE_TAG" \
    > "$REPORT_DIR/release-tag.txt"

for COMPONENT in backend frontend adminpanel gateway; do

    IMAGE="ecommerce-${COMPONENT}:$RELEASE_TAG"

    IMAGE_ID="$(docker image inspect "$IMAGE" \
        --format '{{.Id}}')"

    printf '%s\t%s\n' "$IMAGE" "$IMAGE_ID"

done > "$REPORT_DIR/release-images.tsv"

cp "$TEST_REPORT/quality-summary.json" "$REPORT_DIR/"

test "$(wc -l < "$REPORT_DIR/release-images.tsv")" -eq 4

cat "$REPORT_DIR/release-images.tsv"

touch "$REPORT_DIR/SUCCESS"

echo "========================================"
echo "RELEASE IMAGE BUILD COMPLETED"
echo "========================================"
echo "Release tag: $RELEASE_TAG"
echo "Release reports: $REPORT_DIR"
