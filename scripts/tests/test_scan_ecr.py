#!/usr/bin/env python3

import csv
import hashlib
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]

SCRIPT = ROOT / "scripts" / "scan-ecr.sh"

ACCOUNT = "123456789012"
REGION = "ap-south-1"

REPOSITORIES = [
    "ecommerce-backend",
    "ecommerce-frontend",
    "ecommerce-adminpanel",
    "ecommerce-gateway",
]


def platform_manifest(repo):
    return json.dumps({
        "schemaVersion": 2,
        "mediaType": (
            "application/vnd.oci.image.manifest.v1+json"
        ),
        "config": {
            "digest": "sha256:" + "a" * 64,
        },
        "layers": [],
        "annotations": {
            "repository": repo,
        },
    }, sort_keys=True)


def digest_of(raw):
    return "sha256:" + hashlib.sha256(
        raw.encode()
    ).hexdigest()


def index_manifest(repo, ambiguous=False):
    child = digest_of(platform_manifest(repo))

    entry = {
        "digest": child,
        "platform": {
            "os": "linux",
            "architecture": "amd64",
        },
    }

    return json.dumps({
        "schemaVersion": 2,
        "mediaType": (
            "application/vnd.oci.image.index.v1+json"
        ),
        "manifests": (
            [entry, entry] if ambiguous else [entry]
        ),
    }, sort_keys=True)


MOCK_AWS = r'''#!/usr/bin/env python3

import json
import hashlib
import os
import sys

args = sys.argv[1:]
scenario = os.environ["MOCK_SCENARIO"]
account = os.environ["AWS_ACCOUNT_ID"]

if args[:2] == ["sts", "get-caller-identity"]:
    print(json.dumps({
        "Account": (
            "999999999999"
            if scenario == "wrong-account"
            else account
        )
    }))
    sys.exit(0)


def platform_manifest(repo):
    return json.dumps({
        "schemaVersion": 2,
        "mediaType": (
            "application/vnd.oci.image.manifest.v1+json"
        ),
        "config": {
            "digest": "sha256:" + "a" * 64,
        },
        "layers": [],
        "annotations": {
            "repository": repo,
        },
    }, sort_keys=True)


def digest_of(raw):
    return "sha256:" + hashlib.sha256(
        raw.encode()
    ).hexdigest()


def index_manifest(repo, ambiguous=False):
    child = digest_of(platform_manifest(repo))

    entry = {
        "digest": child,
        "platform": {
            "os": "linux",
            "architecture": "amd64",
        },
    }

    return json.dumps({
        "schemaVersion": 2,
        "mediaType": (
            "application/vnd.oci.image.index.v1+json"
        ),
        "manifests": (
            [entry, entry] if ambiguous else [entry]
        ),
    }, sort_keys=True)



if args[:2] == ["ecr", "batch-get-image"]:
    repo = args[
        args.index("--repository-name") + 1
    ]

    digest = args[
        args.index("--image-ids") + 1
    ].split("=", 1)[1]

    raw = platform_manifest(repo)

    if scenario in {
        "oci-index",
        "ambiguous-index",
    } and repo == "ecommerce-backend":

        index = index_manifest(
            repo,
            scenario == "ambiguous-index",
        )

        if digest == digest_of(index):
            raw = index

    if scenario == "tampered-manifest" and (
        repo == "ecommerce-backend"
    ):
        raw += " "

    print(json.dumps({
        "failures": [],
        "images": [{
            "registryId": account,
            "repositoryName": repo,
            "imageId": {
                "imageDigest": digest,
            },
            "imageManifest": raw,
        }],
    }))

    sys.exit(0)

if args[:2] != ["ecr", "describe-image-scan-findings"]:
    print("Unexpected AWS operation", file=sys.stderr)
    sys.exit(99)

repo = args[args.index("--repository-name") + 1]

digest = args[args.index("--image-id") + 1].split("=", 1)[1]

backend = repo == "ecommerce-backend"

if scenario == "access-denied" and backend:
    print("AccessDeniedException", file=sys.stderr)
    sys.exit(254)

if scenario == "malformed" and backend:
    print("Invalid JSON")
    sys.exit(0)

counts = {}
findings = []
status = "COMPLETE"

if backend:
    severity = {
        "critical": "CRITICAL",
        "high": "HIGH",
        "medium": "MEDIUM",
    }.get(scenario)

    if severity:
        counts[severity] = 1

        findings.append({
            "name": "CVE-MOCK-0001",
            "severity": severity,
        })

    if scenario == "incomplete":
        counts["MEDIUM"] = 2

        findings.append({
            "name": "CVE-MOCK-0002",
            "severity": "MEDIUM",
        })

    if scenario == "wrong-digest":
        digest = "sha256:" + "f" * 64

    if scenario == "unsupported":
        status = "UNSUPPORTED_IMAGE"

print(json.dumps({
    "registryId": (
        "999999999999"
        if scenario == "wrong-registry" and backend
        else account
    ),
    "repositoryName": repo,
    "imageId": {
        "imageDigest": digest,
    },
    "imageScanStatus": {
        "status": status,
    },
    "imageScanFindings": {
        "imageScanCompletedAt": "2026-12-23T00:00:00Z",
        "findingSeverityCounts": counts,
        "findings": findings,
    },
}))
'''


class SecurityGateTests(unittest.TestCase):

    def run_scenario(
        self,
        scenario,
        expected_pass,
        missing_repo=False,
        invalid_uri=False,
    ):
        with tempfile.TemporaryDirectory(
            prefix="ecr-gate-test-"
        ) as directory:

            root = Path(directory)

            mock_bin = root / "bin"
            mock_bin.mkdir()

            aws = mock_bin / "aws"
            aws.write_text(MOCK_AWS)
            aws.chmod(0o755)

            manifest = root / "remote-release.tsv"

            repositories = REPOSITORIES.copy()

            if missing_repo:
                repositories.pop()

            with manifest.open("w", newline="") as handle:
                writer = csv.writer(
                    handle,
                    delimiter="\t",
                    lineterminator="\n",
                )

                writer.writerow([
                    "repository",
                    "tag",
                    "local_image_id",
                    "remote_digest",
                    "deployment_uri",
                ])

                for index, repo in enumerate(
                    repositories, start=1
                ):
                    raw = platform_manifest(repo)

                    if scenario in {
                        "oci-index",
                        "ambiguous-index",
                    } and index == 1:
                        raw = index_manifest(
                            repo,
                            scenario == "ambiguous-index",
                        )

                    digest = digest_of(raw)

                    registry = (
                        f"{ACCOUNT}.dkr.ecr."
                        f"{REGION}.amazonaws.com"
                    )

                    uri = f"{registry}/{repo}@{digest}"

                    if invalid_uri and index == 1:
                        uri = "invalid.example/backend:latest"

                    writer.writerow([
                        repo,
                        "ci-" + "a" * 40 + "-100-1",
                        digest,
                        digest,
                        uri,
                    ])

            env = os.environ.copy()

            env.update({
                "PATH": (
                    str(mock_bin)
                    + os.pathsep
                    + env["PATH"]
                ),
                "AWS_ACCOUNT_ID": ACCOUNT,
                "AWS_REGION": REGION,
                "MOCK_SCENARIO": scenario,
            })

            env.pop("PYTHONOPTIMIZE", None)

            report = root / "reports"

            result = subprocess.run(
                [
                    "bash",
                    str(SCRIPT),
                    str(manifest),
                    str(report),
                ],
                env=env,
                capture_output=True,
                text=True,
                timeout=20,
            )

            approval = report / "approved-release.tsv"

            self.assertEqual(
                result.returncode == 0,
                expected_pass,
                result.stdout + result.stderr,
            )

            self.assertEqual(
                approval.exists(),
                expected_pass,
            )

            summary = json.loads(
                (
                    report
                    / "ecr-security-summary.json"
                ).read_text()
            )

            self.assertEqual(
                summary["status"],
                "PASS" if expected_pass else "FAIL",
            )

            if expected_pass:
                with approval.open() as handle:
                    approved_rows = list(
                        csv.DictReader(handle, delimiter="\t")
                    )

                self.assertEqual(len(approved_rows), 4)

                for row in approved_rows:
                    repo = row["repository"]

                    expected_digest = digest_of(
                        platform_manifest(repo)
                    )

                    self.assertEqual(
                        row["remote_digest"],
                        expected_digest,
                    )

                    self.assertEqual(
                        row["deployment_uri"],
                        f"{ACCOUNT}.dkr.ecr.{REGION}."
                        f"amazonaws.com/{repo}@{expected_digest}",
                    )

                self.assertEqual(
                    len(summary["images"]),
                    4,
                )

                self.assertFalse(
                    summary["blocked_images"]
                )

    def test_01_clean_release(self):
        self.run_scenario("clean", True)

    def test_02_critical_vulnerability(self):
        self.run_scenario("critical", False)

    def test_03_high_vulnerability(self):
        self.run_scenario("high", False)

    def test_04_medium_vulnerability(self):
        self.run_scenario("medium", True)

    def test_05_wrong_digest(self):
        self.run_scenario("wrong-digest", False)

    def test_06_access_denied(self):
        self.run_scenario("access-denied", False)

    def test_07_unsupported_image(self):
        self.run_scenario("unsupported", False)

    def test_08_incomplete_findings(self):
        self.run_scenario("incomplete", False)

    def test_09_wrong_account(self):
        self.run_scenario("wrong-account", False)

    def test_10_missing_repository(self):
        self.run_scenario(
            "clean",
            False,
            missing_repo=True,
        )

    def test_11_invalid_deployment_uri(self):
        self.run_scenario(
            "clean",
            False,
            invalid_uri=True,
        )

    def test_12_malformed_response(self):
        self.run_scenario("malformed", False)



    def test_13_oci_index(self):
        self.run_scenario("oci-index", True)

    def test_14_ambiguous_index(self):
        self.run_scenario("ambiguous-index", False)

    def test_15_tampered_manifest(self):
        self.run_scenario("tampered-manifest", False)

    def test_16_wrong_registry(self):
        self.run_scenario("wrong-registry", False)


if __name__ == "__main__":
    unittest.main(verbosity=2)
