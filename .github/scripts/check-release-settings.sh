#!/usr/bin/env bash
# Run with the reviewer's credentials immediately before environment approval.
set -euo pipefail
tag=${1:?expected tag}
commit=${2:?expected approved commit}
[[ $tag =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ && $commit =~ ^[0-9a-f]{40}$ ]] || exit 1
repo=iqdoq/chemistry-opencmis
enabled=$(gh api "repos/$repo/immutable-releases" --jq .enabled)
[[ $enabled == true ]] || { echo 'Immutable releases must be enabled' >&2; exit 1; }
target=$(gh api "repos/$repo/git/ref/tags/$tag" --jq .object.sha)
[[ $target == "$commit" ]] || { echo 'Unexpected tag target' >&2; exit 1; }
