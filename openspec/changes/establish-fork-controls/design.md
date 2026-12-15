## Context

The current workflow ignores Maven test failures and publishes a server-only report. Contributors need a reliable merge signal.

## Goals / Non-Goals

Run the full reactor on Java 17 and 21 with JaCoCo. Pin actions, restrict job tokens and document contribution and disclosure procedures. Existing Maven group IDs and Java API signatures remain unchanged.

## Decisions

Use separate dependency review and CodeQL jobs so that untrusted builds cannot publish results with a write token. Require stable job names only after successful runs to avoid blocking the initial rollout.

## Verification

Document maintenance and issue references. Verify both JDKs and collect coverage. Enable weekly grouped updates, secret protection and scheduled analysis. Verify checks on GitHub and require passing checks on main.
