## ADDED Requirements

### Requirement: Resolved dependency checks

Security Scan SHALL scan direct and transitive project dependencies on pull requests, pushes to main and a weekly schedule.

#### Scenario: An indirect dependency has a high or critical finding
- **WHEN** a module resolves an affected transitive version
- **THEN** the scan fails and reports the affected package via SARIF

#### Scenario: Only lower severities are present
- **WHEN** the inventory and scan are valid and no high or critical finding exists
- **THEN** the check passes and retains lower severity findings in the report

#### Scenario: Inventory or scanner failure
- **WHEN** inventory generation is incomplete or the scanner fails
- **THEN** the check fails instead of reporting a clean scan

#### Scenario: Pull request isolation
- **WHEN** the workflow runs on a pull request
- **THEN** the token has no write permissions and no repository secrets are required
