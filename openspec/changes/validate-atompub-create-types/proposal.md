# Proposal

## Why

AtomPub uses the same children collection for several create operations.
A folder request carrying a document type can silently create an empty document.

## What Changes

Check the requested type against the operation before sending an Atom entry.
Preserve valid creates and retain existing property checks.

## Capabilities

### New Capabilities

- `atompub-creation` covers type checks for typed creates.

### Modified Capabilities

## Impact

Only the AtomPub client binding changes. A cache miss can require a type lookup.
The public API and dependencies stay unchanged.
