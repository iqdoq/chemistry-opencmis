# Security reports

IQDoQ maintains this fork of [Apache Chemistry OpenCMIS](https://chemistry.apache.org/java/opencmis.html) via [kgs-software/chemistry-opencmis](https://github.com/kgs-software/chemistry-opencmis). Releases are published by IQDoQ independently of the Apache Software Foundation.

Use [private vulnerability reporting](https://github.com/iqdoq/chemistry-opencmis/security/advisories/new). Include the affected version, impact and a minimal sanitized reproducer. Keep sensitive details out of public issues, pull requests and CI logs.

Maintainers triage reports against main and the latest fork release, coordinate a fix privately and publish an advisory when a corrected version is available.

## Maven dependency scanning

**Security Scan** runs for pull requests to main, pushes to main and every Monday at 04:37 UTC. Maintainers can also run the workflow manually. It complements dependency review and Java source analysis.

The build resolves project dependencies for all reactor modules. CycloneDX includes direct, transitive, provided, runtime and test dependencies. Build plugins and the runner operating system are outside this inventory. Grype checks the complete inventory against its vulnerability database. A high or critical match fails the check even if it predates the pull request. Lower severities remain visible for triage. The scan also fails if resolution, inventory validation or scanning fails.

Use JDK 17, Maven 3.9, Python 3 and Grype 0.122.1 with a current database to reproduce the check from a clean checkout:

```sh
python3 -B -m unittest discover -s .github/security
mvn -B -ntp -DskipTests -DincludeTestScope=true -DoutputFormat=json \
  -DoutputName=security-bom package org.cyclonedx:cyclonedx-maven-plugin:2.9.3:makeAggregateBom
bash .github/security/scan.sh
```

Open **Security → Code scanning** and select Grype. The report in `target/security.sarif` links to the nearest reactor POM, or the root POM when ownership is ambiguous. A shared dependency may reach several modules. Use `mvn dependency:tree -Dincludes=GROUP:ARTIFACT` to trace the paths. Verify the selected versions, upgrade the direct dependency or its managing BOM, then rerun the scan and both Java test jobs. Investigate scheduled failures promptly. Report sensitive details privately.

Pull request jobs have read-only tokens. Main and scheduled runs publish an isolated SARIF artifact from a separate job with code scanning write access. Update the pinned Linux binary and its SHA-256 together after checking the upstream release.
