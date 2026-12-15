## Context

Consumers need a complete Maven repository subset with verifiable origin.

## Goals / Non-Goals

Stage the reactor and parent POMs with source and documentation archives, a CycloneDX inventory and checksums. Existing Maven group IDs and Java API signatures remain unchanged.

## Decisions

Build without write access. Separate publication from compilation and use a protected environment. Verify the approved tag, commit, workflow and ZIP digest before import. Publish a draft only after attaching all assets. A bad release requires a new version.

The reviewer checks the immutable release setting immediately before approval. Only the reviewer needs administration read access. The workflow verifies the tag and checksums before publishing and the release immutability flag afterwards.

## Verification

Build and test the staged Maven layout. Validate checksums, coordinates and provenance including negative cases. Configure approval and immutable publication. Review the candidate and obtain release approval.
