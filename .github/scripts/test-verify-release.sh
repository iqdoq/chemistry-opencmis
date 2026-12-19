#!/usr/bin/env bash
# Checks how verify-release.sh calls gh online and with saved bundles. The attestation itself is
# verified by gh; the evidence and ZIP checks have their own tests and are stubbed here.
set -euo pipefail
scripts=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/scripts" "$work/release" "$work/bundles"
cp "$scripts/verify-release.sh" "$work/scripts/"
printf '' > "$work/scripts/evidence.py"
printf '' > "$work/scripts/verify_bundle.py"
cd "$work/release"
assets=(opencmis-1.2.4.zip opencmis-1.2.4.sbom.cdx.json opencmis-1.2.4.vex.cdx.json notes.md)
for asset in "${assets[@]}"; do
  echo "$asset" > "$asset"
  echo '{}' > "$work/bundles/$asset.sigstore.jsonl"
done
sha256sum opencmis-1.2.4.zip > opencmis-1.2.4.zip.sha256
commit=0123456789012345678901234567890123456789

gh() {
  echo "token=${GH_TOKEN:-} $*" >> "$calls"
  return "$code"
}
export -f gh
export calls="$work/calls" code=0

run() {
  : > "$calls"
  bash "$work/scripts/verify-release.sh" v1.2.4 "$commit" "$@"
}
fail() {
  echo "FAIL: $*" >&2
  exit 1
}

(unset GH_TOKEN; run)
[[ $(wc -l < "$calls") -eq 4 ]] || fail "online mode must verify four assets"
! grep -q -- --bundle "$calls" || fail "online mode must not pass --bundle"
grep -q '^token= ' "$calls" || fail "online mode must not invent a token"

(unset GH_TOKEN; run "$work/bundles")
[[ $(wc -l < "$calls") -eq 4 ]] || fail "bundle mode must verify four assets"
for asset in "${assets[@]}"; do
  grep -q "^token=offline attestation verify $asset .*--bundle $work/bundles/$asset.sigstore.jsonl " "$calls" \
    || fail "bundle mode must verify $asset with its own bundle"
done
grep -q -- "--source-digest $commit" "$calls" || fail "the approved commit must be passed"

(export GH_TOKEN=supplied; run "$work/bundles")
grep -q '^token=supplied ' "$calls" || fail "a supplied token must be kept"

rm "$work/bundles/notes.md.sigstore.jsonl"
if run "$work/bundles" 2> /dev/null; then fail "a missing bundle must fail"; fi
echo '{}' > "$work/bundles/notes.md.sigstore.jsonl"

if code=1 run "$work/bundles"; then fail "a failed attestation must fail"; fi
echo "verify-release.sh tests passed"
