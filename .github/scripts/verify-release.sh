#!/usr/bin/env bash
set -euo pipefail
tag=${1:?expected approved tag}
commit=${2:?expected approved commit}
bundles=${3:-}
[[ $tag =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ && $commit =~ ^[0-9a-f]{40}$ ]] || exit 1
repo=iqdoq/chemistry-opencmis
bundle="opencmis-${tag#v}.zip"
if [[ -n $bundles ]]; then
  # gh requires a token even when it verifies a local bundle without calling the GitHub API.
  export GH_TOKEN=${GH_TOKEN:-offline}
fi
for asset in "$bundle" "${bundle%.zip}.sbom.cdx.json" "${bundle%.zip}.vex.cdx.json" notes.md; do
  bundle_args=()
  if [[ -n $bundles ]]; then
    attestation="$bundles/$asset.sigstore.jsonl"
    [[ -s $attestation ]] || { echo "Missing attestation bundle: $attestation" >&2; exit 1; }
    bundle_args=(--bundle "$attestation")
  fi
  gh attestation verify "$asset" --repo "$repo" ${bundle_args[@]+"${bundle_args[@]}"} --deny-self-hosted-runners \
  --signer-workflow "$repo/.github/workflows/release.yml" \
  --source-ref "refs/tags/$tag" --source-digest "$commit"
done
python3 -B "$(dirname "$0")/evidence.py" "$tag" --verify
echo "$(sha256sum "$bundle")" | cmp - "$bundle.sha256"
python3 "$(dirname "$0")/verify_bundle.py" "$bundle"
