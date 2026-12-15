## ADDED Requirements

### Requirement: release integrity
The project SHALL stage the reactor and parent POMs with source and documentation archives, a CycloneDX inventory and checksums.

#### Scenario: An importer receives a valid ZIP signed for a different commit
- **WHEN** an importer receives a valid ZIP signed for a different commit
- **THEN** the importer rejects the ZIP before extracting any files
