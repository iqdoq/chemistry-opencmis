#!/usr/bin/env bash
set -euo pipefail
tag=${1:?expected approved tag}
commit=${2:?expected approved commit}
[[ $tag =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ && $commit =~ ^[0-9a-f]{40}$ ]] || exit 1
repo=iqdoq/chemistry-opencmis
bundle="opencmis-${tag#v}.zip"
for asset in "$bundle" "${bundle%.zip}.sbom.cdx.json" "${bundle%.zip}.vex.cdx.json" notes.md; do
  gh attestation verify "$asset" --repo "$repo" --deny-self-hosted-runners \
  --signer-workflow "$repo/.github/workflows/release.yml" \
  --source-ref "refs/tags/$tag" --source-digest "$commit"
done
python3 -B "$(dirname "$0")/evidence.py" "$tag" --verify
echo "$(sha256sum "$bundle")" | cmp - "$bundle.sha256"
python3 "$(dirname "$0")/verify_bundle.py" "$bundle"
