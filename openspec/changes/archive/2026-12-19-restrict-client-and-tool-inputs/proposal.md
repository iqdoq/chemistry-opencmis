## Why

Repository access and the web test runner need explicit trust boundaries.

## What Changes

Use the configured origin for binding links. Restrict file access to repository entries, honor JVM TLS checks, and constrain web test settings and output.

## Capabilities

### New Capabilities

- `repository-boundaries` — Enforce configured destinations and repository paths.

## Impact

Clients must configure the final HTTP or HTTPS binding URL. GET requests can follow up to five same-origin redirects. Use regular client key stores with normalized absolute paths or relative paths confined to the working directory. Use trusted session configuration and a JVM trust store. The web runner requires an operator-configured AtomPub endpoint.
