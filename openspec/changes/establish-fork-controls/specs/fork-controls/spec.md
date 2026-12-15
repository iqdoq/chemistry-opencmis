## ADDED Requirements

### Requirement: fork controls
The project SHALL run the full reactor on Java 17 and 21 with JaCoCo. Pin actions, restrict job tokens and document contribution and disclosure procedures.

#### Scenario: A pull request introduces a failing test or a critical dependency
- **WHEN** a pull request introduces a failing test or a critical dependency
- **THEN** the affected check fails and blocks merging once protection is active
