## Context

The reactor includes applications, libraries and test fixtures. Each module can resolve different transitive versions. Existing dependency review and CodeQL remain independent.

## Decisions

Generate one CycloneDX aggregate after package with test scope enabled. Check module coverage and dependency edges before scanning. Use a checksum-pinned Grype binary and a current vulnerability database. Map findings to repository POMs and produce SARIF even when the policy fails. Do not execute Maven in a job with write access. Restrict pull requests to read-only permissions. Fail on scanner, inventory or upload errors.

## Rollout

Inspect the existing inventory first. Resolve high and critical findings without blanket exemptions. Compare the open branch inventories, including dependency bot changes. Require the stable check only after successful trials. Run weekly to detect new advisories. A failing scheduled scan needs maintainer triage even without an open PR.

## Verification

The original inventory triggered the high severity gate and still produced SARIF. The updated reactor passed with the same database. The dependency bot change was tested locally both on its original base and with the updates. Its findings matched the corresponding reactor in both cases. Refresh the bot branch after the workflow reaches main.

GitHub accepted read-only PR uploads for the governance, release and SOAP branches. The repository ruleset requires Security Scan. Push and scheduled publication start when this workflow reaches main.

## Follow-up dependency review

Remove the redundant Commons Lang 2 dependency from the bridge. Upgrade Commons Text and OkHttp so Maven resolves maintained Commons Lang 3 and Okio versions. Align Log4j across the reactor. The follow-up scan covered 140 components and returned no findings with the same database. Keep the high severity gate unchanged.
