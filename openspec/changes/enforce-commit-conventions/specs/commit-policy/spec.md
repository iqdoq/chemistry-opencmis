## ADDED Requirements

### Requirement: Traceable changes

New contributor commits SHALL use a supported type, a summary and a public issue footer.

#### Scenario: An invalid commit precedes a valid one
- **WHEN** a pull request contains a new invalid commit followed by a valid one
- **THEN** the commit check fails

#### Scenario: A breaking change loses its explanation
- **WHEN** a title has a breaking marker but the proposed squash message omits the breaking footer
- **THEN** the check fails

#### Scenario: Published commits are retained
- **WHEN** a pull request adds new work after a known historical commit
- **THEN** only the historical commit is exempt
