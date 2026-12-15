## Why

Dependency review checks changes to manifests. Existing direct and transitive dependencies also need periodic assessment as new advisories appear.

## What Changes

Add an independent Security Scan to pull requests, main pushes and a weekly schedule. Block high and critical findings, publish SARIF to GitHub code scanning and test the policy before requiring it.

## Capabilities

### New Capabilities

- `maven-security` — assess the resolved reactor inventory.

## Impact

Maven project dependencies, security reporting and main branch protection. Release approval and version selection remain separate.
