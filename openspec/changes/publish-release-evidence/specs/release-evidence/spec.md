## ADDED Requirements

### Requirement: Attested release evidence

Each release SHALL publish a standalone CycloneDX SBOM and VEX with a version and digest binding.

#### Scenario: An unresolved advisory is found
- **WHEN** a finding lacks a supported resolution
- **THEN** its VEX state is in triage and high or critical severity prevents publication

#### Scenario: The inventory differs from the packaged report
- **WHEN** an SBOM byte changes
- **THEN** verification fails

### Requirement: Complete release notes

Notes SHALL group changes by type since the previous stable release.

#### Scenario: A breaking feature is introduced
- **WHEN** a feature has a breaking marker and migration instructions
- **THEN** the breaking section contains the summary, instructions and commit reference
