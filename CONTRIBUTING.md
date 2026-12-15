# Contributing

Start with a public issue containing a minimal synthetic example and expected behavior. Use the private channel in SECURITY.md for vulnerabilities. Write in English and omit internal identifiers, customer data, local paths and personal details.

1. Compare the fork with [upstream](https://github.com/kgs-software/chemistry-opencmis). Review incoming changes for API, dependency and packaging compatibility before proposing a merge.
2. Branch from main. Describe behavior changes in openspec/changes and add regression tests. Run `mvn -B clean install` on JDK 17 and 21. Integration tests need local ports.
3. Include `Refs #N` in every relevant commit, including a squash commit. Put `Fixes #N` in the resolving pull request. Use the public issue number throughout.
4. Review the outgoing commits and metadata, build logs and generated files for sensitive information. Submit a focused pull request and wait for required checks.

Maintainers should review dependency updates weekly. Investigate failures before merging. Compare main with upstream before each release and record the selected commit and compatibility impact.

## Commit and pull request messages

Write in English. Use `type: summary` or `type(scope): summary` for commits and PR titles. Keep the header within 100 characters including any PR number added at merge. Use a lowercase scope such as `xml` or `client-api`. Choose the closest type:

| Type | Purpose |
| --- | --- |
| fix | Correct a defect |
| feat | Add functionality |
| security | Harden security |
| deps | Update dependencies |
| refactor | Restructure without changing behavior |
| test | Add or correct tests |
| docs | Update documentation |
| ci | Change workflows |
| build | Change packaging or the build |
| chore | Other maintenance |

Separate the footer with a blank line. Put each public issue on a separate line. A complete commit looks like this:

```text
fix(xml): preserve Unicode characters in faults

Refs #5
```

For a breaking change, include both the exclamation mark and migration instructions. This illustrative example uses a placeholder issue number:

```text
feat(api)!: remove the legacy adapter

BREAKING CHANGE: switch to the replacement adapter before upgrading.
Refs #123
```

Use the PR title as the merge header. End the PR body with all applicable `Refs #N` lines. When resolving a bug, add a matching `Fixes #N` line in that same footer. Keep breaking change instructions there too. Review the final merge or squash text in GitHub before confirming. The PR check validates the candidate. A push check verifies actual first-parent messages on main. If a merged message is incorrect, document the correction in a follow-up PR. Never rewrite published commits.

Run the same checks locally with Node.js 24 and npm:

```sh
cd .github/commitlint
npm ci --ignore-scripts
npm test
git log -1 --format=%B | ./node_modules/.bin/commitlint
```

Only the exact historical commits listed in check.js predate enforcement. Verified Dependabot dependency commits may omit the issue footer. Maintainers must link the public issue in the PR body and squash those updates with the complete footer. Check English wording during review.

## Creating a release

1. Compare the proposed changes with upstream and the previous release. Choose a version manually. Use a patch for compatible fixes, a minor version for compatible features and a major version for incompatible API changes. Commit types do not change Maven versions, create tags or trigger publication.
2. Update `global.version` in the root POM and write English release notes in `releases/vVERSION.md`. Review the changes through a PR. Wait for all required checks and the main builds on Java 17 and 21. Record approval for the exact main commit and version.
3. Create a lightweight tag such as `v1.2.4` at that SHA. In GitHub Actions, run **Release** from that tag and supply the full approved SHA. Confirm the run uses the intended source.
4. Download the candidate before approving the protected release environment. Inspect the logs, notes, Maven coordinates, POMs, source and Javadoc archives, CycloneDX inventory and SHA-256 manifest. Reject a mismatched or incomplete candidate.
5. Approval permits the workflow to attest the ZIP, attach the assets to a draft and publish the immutable release. Verify the published ZIP against the approved workflow, tag and SHA before importing. If a correction is needed, prepare a new version.

See [the release runbook](RELEASING.md) for staging and verification commands.
