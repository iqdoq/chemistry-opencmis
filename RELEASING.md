# Releasing the Maven bundle

IQDoQ maintains this fork of [Apache Chemistry OpenCMIS](https://chemistry.apache.org/java/opencmis.html) via [kgs-software/chemistry-opencmis](https://github.com/kgs-software/chemistry-opencmis). Releases are published by IQDoQ independently of the Apache Software Foundation.

1. Review the diff against upstream and verify both Java jobs, dependency review and CodeQL. Confirm the reactor version, optional release highlights in `releases/vVERSION.md`, approval of the exact main commit and the release environment reviewer. Enable release immutability first.
2. Create a lightweight tag `vVERSION` on that commit. Dispatch Release at that tag, supplying its full commit SHA. The read-only job runs the reactor and stages Maven files locally. The legacy Javadoc uses HTML tags unsupported by HTML5, so release builds check syntax and references.
3. Inspect the candidate, logs, POMs, metadata, source archives, checksums and notes before approving the environment. Confirm the tag still points at the reviewed SHA. Immediately before approval, run `bash .github/scripts/check-release-settings.sh vVERSION APPROVED_SHA` from a trusted checkout with repository administration read access. Stop on any error. Keep these credentials outside Actions. The publish job checks the tag again and verifies the published release is immutable. Approval authorizes publication. Investigate failed drafts before retrying. Never move a published tag.
4. Download the ZIP, its SHA-256 sidecar, both CycloneDX files and notes.md into an empty directory. With a trusted copy of this repository, run `bash /path/to/.github/scripts/verify-release.sh vVERSION APPROVED_SHA` using GitHub CLI and GNU sha256sum. Obtain both arguments from the independent approval record. Reject failures before extraction. To verify without a GitHub login, first run `bash /path/to/.github/scripts/download-attestations.sh bundles` with the ZIP, both CycloneDX files and notes.md, then pass `bundles` as the third argument. The saved bundles can be archived with the import record and checked again later.
5. The ZIP contains Maven paths rooted at the group directory, the parent chain, coordinates.txt, bom.json and SHA256SUMS. Import only reviewed coordinates. The sidecar checks transport integrity. The attestation binds the ZIP to the repository, workflow, tag and commit.

Use the coordinate index inside the attested ZIP as the authoritative list. The separate index is for preview only. The Apache parent is an external dependency. Compare it with Maven Central and never redeploy it as a fork artifact.

## Release notes

The workflow uses full Git history. It selects the highest lower stable version tag reachable from the approved commit, accepting both `1.2.2` and `v1.2.2` formats. Without an earlier tag, it starts at the beginning of history. For 1.2.4 the last available tag is 1.2.2. The notes therefore include the untagged 1.2.3 changes.

Each change gets a commit link. Conventional Commit types select the section. Breaking changes take precedence and include migration instructions. Pure merges are skipped. A merge with a manual resolution is included. Historical messages have explicit classifications keyed by full commit hash. An unknown type stops generation for review. Keep unrelated changes in separate commits when squashing. Add migration guidance or user-facing context under `releases/vVERSION.md`. Review the generated notes for omissions and private details before approval.

## CycloneDX evidence

- `opencmis-VERSION.sbom.cdx.json` is byte-identical to the ZIP's bom.json. It covers the released reactor, excluding test dependencies. PR security scans include tests separately.
- `opencmis-VERSION.vex.cdx.json` identifies the same fork, product version, SBOM serial number and SHA-256. It records Grype and its database build time. Active matches start in triage. High or critical matches stop the release.
- To document resolved advisories, review the advisory fix versions against the exact Maven packages and add a version-specific `releases/vVERSION.resolved.json` file. Keys are Maven package URLs without qualifiers. Values map CVE IDs to documented fix versions. Check the applicable maintenance line and advisory ranges manually. An absent package, lower version or contradictory scanner match stops generation. An empty assessment list makes no claim of immunity.
- The workflow validates both documents against CycloneDX 1.6. `evidence.sha256` covers the two documents and `notes.md`. Verify the attestation for each file with the same trusted tag, commit and workflow as the ZIP. Review the binding with `verify-release.sh` from a trusted checkout.

To preview the notes at a candidate commit, run `mkdir -p out && python3 -B .github/scripts/release_notes.py v1.2.4`. After local staging and ZIP creation, run `python3 -B .github/scripts/evidence.py v1.2.4` with Grype available. Validate each JSON using `cyclonedx validate --input-file FILE --input-version v1_6 --fail-on-errors`. Local previews have no publication authority.
