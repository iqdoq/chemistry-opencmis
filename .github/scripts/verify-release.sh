#!/usr/bin/env bash
set -euo pipefail
tag=${1:?expected approved tag}
commit=${2:?expected approved commit}
[[ $tag =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ && $commit =~ ^[0-9a-f]{40}$ ]] || exit 1
repo=iqdoq/chemistry-opencmis
bundle="opencmis-${tag#v}.zip"
gh attestation verify "$bundle" --repo "$repo" --deny-self-hosted-runners \
  --signer-workflow "$repo/.github/workflows/release.yml" \
  --source-ref "refs/tags/$tag" --source-digest "$commit"
echo "$(sha256sum "$bundle")" | cmp - "$bundle.sha256"
python3 - "$bundle" <<'PY'
import hashlib
from pathlib import PurePosixPath
import sys
import zipfile

with zipfile.ZipFile(sys.argv[1]) as archive:
    names = archive.namelist()
    if len(set(names)) != len(names):
        raise SystemExit("Duplicate ZIP entries")
    names.remove("SHA256SUMS")
    manifest = []
    for name in sorted(names):
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or str(path) != name or "\\" in name:
            raise SystemExit("Unsafe ZIP path")
        digest = hashlib.sha256(archive.read(name)).hexdigest()
        manifest.append(f"{digest}  {name}\n")
    if archive.read("SHA256SUMS") != "".join(manifest).encode():
        raise SystemExit("Invalid manifest")
PY
