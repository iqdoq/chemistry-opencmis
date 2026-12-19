## Why

Release verification needs a GitHub login only because the GitHub CLI fetches attestations from the API. Automated importers then have to hold a GitHub token that expires and belongs to someone, and the import record cannot be checked again without GitHub.

## What Changes

Save the public attestation bundles of the release assets without a login. Let `verify-release.sh` verify against those bundles with the same repository, workflow, tag and commit constraints. Online verification stays the default.

## Capabilities

### New Capabilities

- `release-verification` — verify a published release online or from saved attestation bundles.

## Impact

Verification scripts, their tests in the release checks and RELEASING.md. Release assets and the release workflow do not change.
