## Why

The current workflow ignores Maven test failures and publishes a server-only report. Contributors need a reliable merge signal.

## What Changes

Run the full reactor on Java 17 and 21 with JaCoCo. Pin actions, restrict job tokens and document contribution and disclosure procedures.

## Capabilities

### New Capabilities

- `fork-controls` — Run the full reactor on Java 17 and 21 with JaCoCo. Pin actions, restrict job tokens and document contribution and disclosure procedures.

### Modified Capabilities

None.

## Impact

Use separate dependency review and CodeQL jobs so that untrusted builds cannot publish results with a write token. Require stable job names only after successful runs to avoid blocking the initial rollout.
