# Releasing the Maven bundle

1. Review the diff against upstream and verify both Java jobs, dependency review and CodeQL. Confirm the reactor version, release notes in `releases/vVERSION.md`, approval of the exact main commit and the release environment reviewer. Enable release immutability first.
2. Create a lightweight tag `vVERSION` on that commit. Dispatch Release at that tag, supplying its full commit SHA. The read-only job runs the reactor and stages Maven files locally. The legacy Javadoc uses HTML tags unsupported by HTML5, so release builds check syntax and references.
3. Inspect the candidate, logs, POMs, metadata, source archives, checksums and notes before approving the environment. Confirm the tag still points at the reviewed SHA. Approval authorizes publication. Investigate failed drafts before retrying. Never move a published tag.
4. Download the ZIP and sidecar into an empty directory. With a trusted copy of this repository, run `bash /path/to/.github/scripts/verify-release.sh vVERSION APPROVED_SHA` using GitHub CLI and GNU sha256sum. Obtain both arguments from the independent approval record. Reject failures before extraction.
5. The ZIP contains Maven paths rooted at the group directory, the parent chain, coordinates.txt, bom.json and SHA256SUMS. Import only reviewed coordinates. The sidecar checks transport integrity. The attestation binds the ZIP to the repository, workflow, tag and commit.

Use the coordinate index inside the attested ZIP as the authoritative list. The separate index is for preview only. The Apache parent is an external dependency. Compare it with Maven Central and never redeploy it as a fork artifact.
