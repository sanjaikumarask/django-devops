#!/usr/bin/env bash

set -Eeuo pipefail
umask 077

export AWS_PAGER=""

if [ "$#" -ne 3 ]; then
    echo "Usage: $0 RELEASE_MANIFEST SECURITY_SUMMARY REPORT_DIR"
    exit 1
fi

MANIFEST="$(realpath "$1")"
SECURITY="$(realpath "$2")"
REPORT_DIR="$3"

: "${AWS_ACCOUNT_ID:?AWS_ACCOUNT_ID is required}"
: "${AWS_REGION:?AWS_REGION is required}"

REGISTRY="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"

mkdir -p "$REPORT_DIR"
REPORT_DIR="$(realpath "$REPORT_DIR")"

for CMD in aws docker python3; do
    command -v "$CMD" >/dev/null
done

echo "===== VALIDATE AWS IDENTITY ====="

ACTUAL_ACCOUNT="$(aws sts get-caller-identity \
    --query Account --output text)"

ACTUAL_ARN="$(aws sts get-caller-identity \
    --query Arn --output text)"

test "$ACTUAL_ACCOUNT" = "$AWS_ACCOUNT_ID"

case "$ACTUAL_ARN" in
    arn:aws:sts::*:assumed-role/GitHubActionsECRPublishRole/*)
        echo "Expected publishing role: PASS"
        ;;
    *)
        echo "Unexpected AWS role."
        exit 1
        ;;
esac

echo "===== VALIDATE RELEASE SECURITY GATE ====="

python3 - "$MANIFEST" "$SECURITY" <<'PY'
import json
import re
import sys
from pathlib import Path

manifest, security = map(Path, sys.argv[1:])

expected = {
    "ecommerce-backend",
    "ecommerce-frontend",
    "ecommerce-adminpanel",
    "ecommerce-gateway",
}

report = json.loads(security.read_text())

assert report["status"] == "PASS"
assert not report["blocked_images"]

rows = [
    line.split("\t")
    for line in manifest.read_text().splitlines()
    if line.strip()
]

assert len(rows) == 4

repositories = set()
release_tags = set()
image_names = set()

for image, image_id in rows:
    repository, tag = image.rsplit(":", 1)

    assert repository in expected
    assert re.fullmatch(r"ci-[0-9a-f]{40}-\d+-\d+", tag)
    assert re.fullmatch(r"sha256:[0-9a-f]{64}", image_id)

    assert image not in image_names

    result = report["images"][image]

    assert result["image_id"] == image_id
    assert result["status"] == "PASS"
    assert result["critical"] == 0
    assert result["fixable_high"] == 0
    assert not result["unsupported_os"]

    repositories.add(repository)
    release_tags.add(tag)
    image_names.add(image)

    print(
        image,
        "PASS",
        "unfixed high:", result["unfixed_high"]
    )

assert repositories == expected
assert len(release_tags) == 1
assert set(report["images"]) == image_names

print("Four Trivy-validated candidate images: PASS")
PY

echo "===== VERIFY ALL LOCAL IMAGE IDENTITIES ====="

while IFS=$'\t' read -r IMAGE EXPECTED_ID; do

    [ -n "$IMAGE" ] || continue

    ACTUAL_ID="$(docker image inspect "$IMAGE" \
        --format '{{.Id}}')"

    test "$ACTUAL_ID" = "$EXPECTED_ID"

    echo "$IMAGE: identity PASS"

done < "$MANIFEST"

echo "===== AUTHENTICATE WITH PRIVATE ECR ====="

DOCKER_CONFIG="$(mktemp -d)"
export DOCKER_CONFIG

cleanup() {
    docker logout "$REGISTRY" >/dev/null 2>&1 || true
    rm -rf -- "$DOCKER_CONFIG"
}

trap cleanup EXIT

aws ecr get-login-password \
    --region "$AWS_REGION" |
    docker login \
        --username AWS \
        --password-stdin "$REGISTRY"

echo "ECR authentication: PASS"

echo "===== PUBLISH VERIFIED RELEASE IMAGES ====="

REMOTE_MANIFEST="$REPORT_DIR/remote-release.tsv"

printf 'repository\ttag\tlocal_image_id\tremote_digest\tdeployment_uri\n' \
    > "$REMOTE_MANIFEST"

while IFS=$'\t' read -r IMAGE EXPECTED_ID; do

    [ -n "$IMAGE" ] || continue

    REPO="${IMAGE%:*}"
    TAG="${IMAGE##*:}"

    REMOTE_IMAGE="$REGISTRY/$REPO:$TAG"

    echo "Publishing: $REMOTE_IMAGE"

    ACTUAL_ID="$(docker image inspect "$IMAGE" \
        --format '{{.Id}}')"

    test "$ACTUAL_ID" = "$EXPECTED_ID"

    docker tag "$EXPECTED_ID" "$REMOTE_IMAGE"

    docker push --platform linux/amd64 "$REMOTE_IMAGE" 2>&1 |
        tee "$REPORT_DIR/$REPO-push.log"

    aws ecr describe-images \
        --repository-name "$REPO" \
        --image-ids imageTag="$TAG" \
        > "$REPORT_DIR/$REPO-description.json"

    aws ecr batch-get-image \
        --repository-name "$REPO" \
        --image-ids imageTag="$TAG" \
        > "$REPORT_DIR/$REPO-manifest.json"

    DIGEST="$(python3 - \
        "$REPORT_DIR" "$REPO" "$TAG" "$EXPECTED_ID" <<'PY'
import hashlib
import json
import re
import sys
from pathlib import Path

directory, repo, tag, expected_id = sys.argv[1:]
directory = Path(directory)

description = json.loads(
    (directory / f"{repo}-description.json").read_text()
)["imageDetails"]

response = json.loads(
    (directory / f"{repo}-manifest.json").read_text()
)

assert len(description) == 1
assert not response["failures"]
assert len(response["images"]) == 1

remote = response["images"][0]
digest = description[0]["imageDigest"]

assert re.fullmatch(r"sha256:[0-9a-f]{64}", digest)
assert remote["imageId"]["imageDigest"] == digest
assert tag in description[0]["imageTags"]

manifest_text = remote["imageManifest"]
manifest = json.loads(manifest_text)

if manifest.get("mediaType") not in {
    "application/vnd.oci.image.manifest.v1+json",
    "application/vnd.docker.distribution.manifest.v2+json",
}:
    raise RuntimeError("Expected a single-platform image manifest")

if manifest["config"]["digest"] != expected_id:
    raise RuntimeError("Published image configuration digest mismatch")

calculated = "sha256:" + hashlib.sha256(
    manifest_text.encode()
).hexdigest()

assert calculated == digest

print(digest)
PY
)"

    DEPLOYMENT_URI="$REGISTRY/$REPO@$DIGEST"

    printf '%s\t%s\t%s\t%s\t%s\n' \
        "$REPO" \
        "$TAG" \
        "$EXPECTED_ID" \
        "$DIGEST" \
        "$DEPLOYMENT_URI" \
        >> "$REMOTE_MANIFEST"

    echo "Remote digest verification: PASS"
    echo "Remote image configuration identity: PASS"
    echo "Deployment URI: $DEPLOYMENT_URI"

done < "$MANIFEST"

test "$(wc -l < "$REMOTE_MANIFEST")" -eq 5

echo "SUCCESS" > "$REPORT_DIR/status.txt"

echo
echo "========================================"
echo "ECR CANDIDATE PUBLISHING: SUCCESS"
echo "========================================"

cat "$REMOTE_MANIFEST"

if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then

    {
        echo "## Amazon ECR Release"
        echo ""
        echo "- OIDC authentication: PASS"
        echo "- Four candidate images published; ECR approval pending"
        echo "- Remote image identities verified"
        echo "- Immutable release tags"
        echo "- Permanent AWS access keys: NONE"
        echo ""
        echo '```text'
        cat "$REMOTE_MANIFEST"
        echo '```'
    } >> "$GITHUB_STEP_SUMMARY"

fi
