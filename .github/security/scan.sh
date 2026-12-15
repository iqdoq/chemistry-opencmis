#!/usr/bin/env bash
set -euo pipefail

# Run from the repository root with Grype on PATH.
bom=target/security-bom.json
python3 .github/security/report.py "$bom"
status=0
grype "sbom:$bom" --fail-on high --output sarif > target/grype.sarif || status=$?
# Grype returns 2 for policy violations. Preserve those results for code scanning.
if [[ $status != 0 && $status != 2 ]]; then
  exit "$status"
fi
python3 .github/security/report.py "$bom" target/grype.sarif target/security.sarif
exit "$status"
