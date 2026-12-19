## Decisions

- **Bundles are untrusted input.** `download-attestations.sh` only fetches what the public attestations API returns for each digest. Authenticity still comes from `gh attestation verify`, which checks the Sigstore signature and the signer, source ref and source digest constraints against the bundle.
- **One bundle file per asset.** `ASSET.sigstore.jsonl` keeps every attestation returned for the digest, because a retried release run can attest the same bytes more than once. Verification passes when one of them meets all constraints.
- **Placeholder token.** The GitHub CLI refuses to start without a token even when it verifies a local bundle. In bundle mode the script supplies a placeholder unless a token is already set.
- **No new release assets.** Bundles are fetched after publication, so existing releases gain offline verification without a new release.
