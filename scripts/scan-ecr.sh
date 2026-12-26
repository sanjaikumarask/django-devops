#!/usr/bin/env bash

set -Eeuo pipefail
umask 077

export AWS_PAGER=""

if [[ $# -ne 2 ]]; then
    echo "Usage: $0 REMOTE_RELEASE_TSV REPORT_DIRECTORY" >&2
    exit 1
fi

: "${AWS_ACCOUNT_ID:?AWS_ACCOUNT_ID is required}"
: "${AWS_REGION:?AWS_REGION is required}"

MANIFEST="$(realpath "$1")"
REPORT="$(realpath -m "$2")"

mkdir -p "$REPORT"

export MANIFEST REPORT

python3 <<'PY'
import csv
import hashlib
import json
import os
import re
import subprocess
import time
from pathlib import Path
manifest = Path(os.environ['MANIFEST'])
report = Path(os.environ['REPORT'])
account = os.environ['AWS_ACCOUNT_ID']
region = os.environ['AWS_REGION']
registry = f'{account}.dkr.ecr.{region}.amazonaws.com'
expected = {'ecommerce-backend', 'ecommerce-frontend', 'ecommerce-adminpanel', 'ecommerce-gateway'}
approval = report / 'approved-release.tsv'
if approval.exists():
    raise RuntimeError('Approval manifest already exists')
summary = {'status': 'FAIL', 'images': {}, 'blocked_images': []}

def save_summary():
    (report / 'ecr-security-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
save_summary()

def aws(*args):
    result = subprocess.run(['aws', *args, '--region', region, '--output', 'json', '--cli-connect-timeout', '10', '--cli-read-timeout', '30'], capture_output=True, text=True, timeout=90)
    if result.returncode:
        raise RuntimeError(result.stderr.strip())
    return json.loads(result.stdout)

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def fetch_manifest(repo, digest):
    response = aws('ecr', 'batch-get-image', '--repository-name', repo, '--image-ids', f'imageDigest={digest}')
    require(not response.get('failures'), 'ECR manifest retrieval failed')
    images = response['images']
    require(len(images) == 1, 'Expected exactly one image manifest')
    image = images[0]
    require(image['registryId'] == account, 'Manifest registry account mismatch')
    require(image['repositoryName'] == repo, 'Manifest repository mismatch')
    require(image['imageId']['imageDigest'] == digest, 'Manifest image digest mismatch')
    raw = image['imageManifest']
    actual = 'sha256:' + hashlib.sha256(raw.encode()).hexdigest()
    require(actual == digest, 'Manifest content digest mismatch')
    return json.loads(raw)

def resolve_scan_digest(repo, digest):
    manifest = fetch_manifest(repo, digest)
    if 'manifests' in manifest:
        candidates = [entry['digest'] for entry in manifest['manifests'] if entry.get('platform', {}).get('os') == 'linux' and entry.get('platform', {}).get('architecture') == 'amd64']
        require(len(candidates) == 1, 'Expected one Linux AMD64 manifest')
        digest = candidates[0]
        require(re.fullmatch('sha256:[0-9a-f]{64}', digest), 'Invalid platform manifest digest')
        manifest = fetch_manifest(repo, digest)
    require(manifest.get('mediaType') in {'application/vnd.oci.image.manifest.v1+json', 'application/vnd.docker.distribution.manifest.v2+json'}, 'Unsupported platform manifest media type')
    require('config' in manifest and 'layers' in manifest, 'Invalid platform image manifest')
    return digest
identity = aws('sts', 'get-caller-identity')
require(identity['Account'] == account, "Security validation failed: identity['Account'] == account")
with manifest.open() as handle:
    reader = csv.DictReader(handle, delimiter='\t')
    rows = list(reader)
require(len(rows) == 4, 'Security validation failed: len(rows) == 4')
require({row['repository'] for row in rows} == expected, "Security validation failed: {row['repository'] for row in rows} == expected")
require(len({row['tag'] for row in rows}) == 1, "Security validation failed: len({row['tag'] for row in rows}) == 1")
for row in rows:
    repo = row['repository']
    digest = row['remote_digest']
    require(re.fullmatch('sha256:[0-9a-f]{64}', digest), "Security validation failed: re.fullmatch('sha256:[0-9a-f]{64}', digest)")
    require(row['deployment_uri'] == f'{registry}/{repo}@{digest}', "Security validation failed: row['deployment_uri'] == f'{registry}/{repo}@{digest}'")
    require(re.fullmatch('ci-[0-9a-f]{40}-\\d+-\\d+', row['tag']), "Security validation failed: re.fullmatch('ci-[0-9a-f]{40}-\\\\d+-\\\\d+', row['tag'])")
for row in rows:
    repo = row['repository']
    digest = row['remote_digest']
    print(f'\nChecking {repo}@{digest}', flush=True)
    deadline = time.monotonic() + 300
    result = {'digest': digest, 'status': 'FAIL'}
    try:
        scan_digest = resolve_scan_digest(repo, digest)
        result['scan_digest'] = scan_digest
        while True:
            try:
                response = aws('ecr', 'describe-image-scan-findings', '--repository-name', repo, '--image-id', f'imageDigest={scan_digest}')
            except RuntimeError as exc:
                if 'ScanNotFoundException' not in str(exc):
                    raise
                if time.monotonic() >= deadline:
                    raise RuntimeError('ECR scan not found before timeout')
                time.sleep(10)
                continue
            status = response['imageScanStatus']['status']
            print(f'{repo}: {status}', flush=True)
            (report / f'{repo}-scan.json').write_text(json.dumps(response, indent=2) + '\n')
            if status == 'COMPLETE':
                break
            if status not in {'IN_PROGRESS', 'PENDING'}:
                raise RuntimeError(f'Unacceptable ECR scan status: {status}')
            if time.monotonic() >= deadline:
                raise RuntimeError('ECR scan timeout')
            time.sleep(10)
        require(response['imageId']['imageDigest'] == scan_digest, 'Scan digest mismatch')
        require(response['registryId'] == account, 'Scan registry account mismatch')
        require(response['repositoryName'] == repo, "Security validation failed: response['repositoryName'] == repo")
        require(not response.get('nextToken'), "Security validation failed: not response.get('nextToken')")
        findings = response['imageScanFindings']
        require(findings.get('imageScanCompletedAt'), "Security validation failed: findings.get('imageScanCompletedAt')")
        from collections import Counter
        counts = findings.get('findingSeverityCounts') or {}
        entries = findings['findings']
        require(isinstance(counts, dict), 'Security validation failed: isinstance(counts, dict)')
        require(isinstance(entries, list), 'Security validation failed: isinstance(entries, list)')
        allowed = {'CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'INFORMATIONAL', 'UNDEFINED'}
        require(set(counts) <= allowed, 'Security validation failed: set(counts) <= allowed')
        require(all((type(value) is int and value >= 0 for value in counts.values())), 'Security validation failed: all((type(value) is int and value >= 0 for value in counts.values()))')
        observed = Counter((entry['severity'] for entry in entries))
        require(set(observed) <= allowed, 'Security validation failed: set(observed) <= allowed')
        for severity in set(counts) | set(observed):
            require(counts.get(severity, 0) == observed.get(severity, 0), f'Incomplete scan findings: {severity}')
        critical = counts.get('CRITICAL', 0)
        high = counts.get('HIGH', 0)
        from datetime import date
        rules = Path('security/ecr-exceptions.tsv')
        accepted = set()
        if rules.exists():
            for line in rules.read_text().splitlines():
                if not line.strip() or line.startswith('#'):
                    continue
                image, cve, package, expires = line.split()
                if date.today() <= date.fromisoformat(expires):
                    accepted.add((image, cve, package))
        blocking = []
        waived = []
        for entry in entries:
            if entry['severity'] not in {'CRITICAL', 'HIGH'}:
                continue
            package = next((a['value'] for a in entry.get('attributes', []) if a['key'] == 'package_name'), '')
            key = (repo, entry.get('name'), package)
            (waived if key in accepted else blocking).append(entry.get('name'))
        result['waived'] = waived
        passed = not blocking
        result.update({'scan_status': status, 'severity_counts': counts, 'critical': critical, 'high': high, 'status': 'PASS' if passed else 'FAIL'})
    except Exception as exc:
        result['error'] = str(exc)
    summary['images'][repo] = result
    if result['status'] != 'PASS':
        summary['blocked_images'].append(repo)
    print(json.dumps(result, indent=2), flush=True)
    save_summary()
if summary['blocked_images']:
    print('\nECR SECURITY GATE: FAIL')
    raise SystemExit(1)
summary['status'] = 'PASS'
save_summary()
temporary = report / 'approved-release.tsv.tmp'
with temporary.open('w', newline='') as handle:
    writer = csv.DictWriter(handle, fieldnames=['repository', 'tag', 'local_image_id', 'remote_digest', 'deployment_uri'], delimiter='\t', lineterminator='\n')
    writer.writeheader()
    for original in rows:
        approved = dict(original)
        repo = approved['repository']
        approved['remote_digest'] = summary['images'][repo]['scan_digest']
        approved['deployment_uri'] = f"{registry}/{repo}@{approved['remote_digest']}"
        writer.writerow(approved)
temporary.replace(approval)
print('\nECR SECURITY GATE: PASS')
print(f'Approved manifest: {approval}')
PY
