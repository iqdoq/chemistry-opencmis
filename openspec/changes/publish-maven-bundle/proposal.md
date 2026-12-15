## Why

Consumers need a complete Maven repository subset with verifiable origin.

## What Changes

Stage the reactor and parent POMs with source and documentation archives, a CycloneDX inventory and checksums.

## Capabilities

### New Capabilities

- `release-integrity` — Stage the reactor and parent POMs with source and documentation archives, a CycloneDX inventory and checksums.

### Modified Capabilities

None.

## Impact

Build without write access. Separate publication from compilation and use a protected environment. Verify the approved tag, commit, workflow and ZIP digest before import. Publish a draft only after attaching all assets. A bad release requires a new version.
