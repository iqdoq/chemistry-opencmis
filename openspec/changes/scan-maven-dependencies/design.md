## Context

The reactor includes applications, libraries and test fixtures. Each module can resolve different transitive versions. Existing dependency review and CodeQL remain independent.

## Decisions

Generate one CycloneDX aggregate after package with test scope enabled. Check module coverage and dependency edges before scanning. Use a checksum-pinned Grype binary and a current vulnerability database. Map findings to repository POMs and produce SARIF even when the policy fails. Do not execute Maven in a job with write access. Restrict pull requests to read-only permissions. Fail on scanner, inventory or upload errors.

## Rollout

Inspect the existing inventory first. Resolve high and critical findings without blanket exemptions. Compare the open branch inventories, including dependency bot changes. Require the stable check only after successful trials. Run weekly to detect new advisories. A failing scheduled scan needs maintainer triage even without an open PR.
