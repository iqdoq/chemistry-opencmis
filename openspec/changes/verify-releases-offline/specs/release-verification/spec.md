## ADDED Requirements

### Requirement: Offline release verification

Release verification SHALL accept saved attestation bundles and apply the same repository, workflow, tag, commit and runner constraints as online verification.

#### Scenario: Bundles are verified without a login
- **WHEN** the bundles of all four attested assets are saved and verification runs without a GitHub token
- **THEN** each asset is verified against its own bundle and the evidence, sidecar and ZIP checks follow

#### Scenario: A bundle is missing
- **WHEN** an attested asset has no saved bundle
- **THEN** verification fails

#### Scenario: An asset was altered after download
- **WHEN** an asset no longer matches its bundle
- **THEN** verification fails
