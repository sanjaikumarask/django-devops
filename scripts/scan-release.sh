#!/usr/bin/env bash
set -Eeuo pipefail
umask 077

if [[ $# -ne 2 ]]; then
    echo "Usage: $0 RELEASE_IMAGES_TSV REPORT_DIRECTORY" >&2
    exit 1
fi

MANIFEST="$(realpath "$1")"
REPORT_DIR="$(realpath -m "$2")"

mkdir -p "$REPORT_DIR"

TRIVY_IMAGE="aquasec/trivy@sha256:6c905f47039ccead7e05e9c452b9a880e02d5a410d7eb6b70fa71fd9f7f54a36"

docker pull "$TRIVY_IMAGE" </dev/null
docker volume create ecommerce_trivy_cache >/dev/null

trivy() {
    docker run --rm \
        --memory 1g \
        --cpus 2 \
        -v ecommerce_trivy_cache:/root/.cache/trivy \
        -v /var/run/docker.sock:/var/run/docker.sock \
        "$TRIVY_IMAGE" "$@" </dev/null
}

trivy --version > "$REPORT_DIR/trivy-version.txt"

trivy image \
    --download-db-only \
    --timeout 15m

python3 - "$MANIFEST" <<'PY'
import re
import sys
from pathlib import Path

rows = [
    line.split("\t")
    for line in Path(sys.argv[1]).read_text().splitlines()
]

assert rows, "Empty image manifest"
assert len(rows) == len({row[0] for row in rows})

for row in rows:
    assert len(row) == 2
    assert re.fullmatch(r"[a-zA-Z0-9_.:-]+", row[0])
    assert re.fullmatch(r"sha256:[a-f0-9]{64}", row[1])
PY

while IFS=$'\t' read -r IMAGE EXPECTED_ID; do

    ACTUAL_ID="$(docker image inspect "$IMAGE" \
        --format '{{.Id}}')"

    test "$EXPECTED_ID" = "$ACTUAL_ID"

    NAME="${IMAGE//:/_}"

    echo "Scanning $IMAGE"

    trivy image \
        --image-src docker \
        --scanners vuln \
        --severity UNKNOWN,LOW,MEDIUM,HIGH,CRITICAL \
        --skip-db-update \
        --parallel 1 \
        --timeout 15m \
        --format json \
        --exit-code 0 \
        "$ACTUAL_ID" \
        > "$REPORT_DIR/$NAME.json.partial" \
        2> "$REPORT_DIR/$NAME.log"

    python3 -m json.tool \
        "$REPORT_DIR/$NAME.json.partial" >/dev/null

    mv "$REPORT_DIR/$NAME.json.partial" \
        "$REPORT_DIR/$NAME.json"

done < "$MANIFEST"

python3 - "$MANIFEST" "$REPORT_DIR" <<'PY'
import json
import sys
from pathlib import Path
from collections import Counter

manifest = Path(sys.argv[1])
root = Path(sys.argv[2])

summary = {}
blocked = []

for line in manifest.read_text().splitlines():
    image, image_id = line.split("\t")
    name = image.replace(":", "_")

    report = json.loads(
        (root / f"{name}.json").read_text()
    )

    results = report.get("Results")
    assert isinstance(results, list) and results, image

    os_info = report.get("Metadata", {}).get("OS", {})
    assert os_info.get("Family"), f"OS detection missing: {image}"

    assert any(
        item.get("Class") == "os-pkgs"
        for item in results
    ), f"OS package scan missing: {image}"

    findings = {}

    for result in results:
        for vuln in result.get("Vulnerabilities") or []:
            key = (
                result.get("Class"),
                result.get("Type"),
                vuln.get("PkgName"),
                vuln.get("InstalledVersion"),
                vuln.get("VulnerabilityID"),
            )
            findings[key] = vuln

    counts = Counter(
        v.get("Severity", "UNKNOWN").upper()
        for v in findings.values()
    )

    critical = [
        v for v in findings.values()
        if v.get("Severity", "").upper() == "CRITICAL"
    ]

    fixable_high = [
        v for v in findings.values()
        if v.get("Severity", "").upper() == "HIGH"
        and v.get("FixedVersion")
    ]

    unfixed_high = [
        v for v in findings.values()
        if v.get("Severity", "").upper() == "HIGH"
        and not v.get("FixedVersion")
    ]

    log = (root / f"{name}.log").read_text().lower()

    unsupported = (
        bool(os_info.get("EOSL"))
        or "no longer supported" in log
        or "end of life" in log
    )

    failed = bool(
        critical or fixable_high or unsupported
    )

    if failed:
        blocked.append(image)

    summary[image] = {
        "image_id": image_id,
        "os": os_info,
        "severity_counts": dict(counts),
        "total": len(findings),
        "critical": len(critical),
        "fixable_high": len(fixable_high),
        "unfixed_high": len(unfixed_high),
        "unsupported_os": unsupported,
        "status": "FAIL" if failed else "PASS",
    }

    print("\nImage:", image)
    print("Total findings:", len(findings))
    print("CRITICAL:", len(critical))
    print("Fixable HIGH:", len(fixable_high))
    print("Unfixed HIGH:", len(unfixed_high))
    print("Security gate:", summary[image]["status"])

    for vuln in critical + fixable_high:
        print(
            vuln.get("VulnerabilityID"),
            vuln.get("PkgName"),
            "Installed=" + str(vuln.get("InstalledVersion")),
            "Fixed=" + str(vuln.get("FixedVersion")),
        )

overall = {
    "images": summary,
    "blocked_images": blocked,
    "status": "FAIL" if blocked else "PASS",
}

(root / "security-summary.json").write_text(
    json.dumps(overall, indent=2) + "\n"
)

print("\nOVERALL SECURITY GATE:", overall["status"])

sys.exit(1 if blocked else 0)
PY
