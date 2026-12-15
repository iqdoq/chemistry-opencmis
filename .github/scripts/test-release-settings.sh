#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
commit=0123456789012345678901234567890123456789
gh() {
  case "$2" in
    repos/iqdoq/chemistry-opencmis/immutable-releases)
      echo "$enabled"
      return "$code" ;;
    repos/iqdoq/chemistry-opencmis/git/ref/tags/v1.2.4) echo "$target" ;;
    *) return 1 ;;
  esac
}
export -f gh
export code=0 enabled=true target="$commit"
check() { bash check-release-settings.sh v1.2.4 "$commit"; }
check
if enabled=false check; then exit 1; fi
if code=1 check; then exit 1; fi
if target=unexpected check; then exit 1; fi
