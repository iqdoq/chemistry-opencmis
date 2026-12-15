# Contributing

Start with a public issue containing a minimal synthetic example and expected behavior. Use the private channel in SECURITY.md for vulnerabilities. Write in English and omit internal identifiers, customer data, local paths and personal details.

1. Compare the fork with [upstream](https://github.com/kgs-software/chemistry-opencmis). Review incoming changes for API, dependency and packaging compatibility before proposing a merge.
2. Branch from main. Describe behavior changes in openspec/changes and add regression tests. Run `mvn -B clean install` on JDK 17 and 21. Integration tests need local ports.
3. Include `Refs #N` in every relevant commit, including a squash commit. Put `Fixes #N` in the resolving pull request. Use the public issue number throughout.
4. Review the outgoing commits and metadata, build logs and generated files for sensitive information. Submit a focused pull request and wait for required checks.

Maintainers should review dependency updates weekly. Investigate failures before merging. Compare main with upstream before each release and record the selected commit and compatibility impact.
