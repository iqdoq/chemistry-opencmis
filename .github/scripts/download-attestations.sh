#!/usr/bin/env bash
# Saves the public attestations of release assets as Sigstore bundles for offline verification.
# Usage: download-attestations.sh OUTPUT_DIR ASSET...
# Writes OUTPUT_DIR/ASSET.sigstore.jsonl. GH_TOKEN is optional and only raises the API rate limit.
set -euo pipefail
output=${1:?expected output directory}
shift
(( $# > 0 )) || { echo "expected at least one asset" >&2; exit 1; }
repo=iqdoq/chemistry-opencmis
api=${GITHUB_API_URL:-https://api.github.com}
mkdir -p "$output"
for asset in "$@"; do
  digest=$(sha256sum "$asset" | cut -d' ' -f1)
  headers=(--header "Accept: application/vnd.github+json")
  if [[ -n ${GH_TOKEN:-} ]]; then
    headers+=(--header "Authorization: Bearer $GH_TOKEN")
  fi
  response=$(curl --fail --silent --show-error --proto '=https' --max-time 60 "${headers[@]}" \
    "$api/repos/$repo/attestations/sha256:$digest")
  target="$output/$(basename "$asset").sigstore.jsonl"
  # Authenticity comes from verify-release.sh, not from this download.
  python3 -c '
import json, sys
attestations = json.load(sys.stdin).get("attestations") or []
if not attestations:
    sys.exit("No attestation found for " + sys.argv[1])
with open(sys.argv[2], "w", encoding="utf-8") as target:
    for attestation in attestations:
        target.write(json.dumps(attestation["bundle"]) + "\n")
' "$asset" "$target" <<< "$response"
done
