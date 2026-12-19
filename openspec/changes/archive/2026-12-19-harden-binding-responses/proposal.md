## Why

Binding responses must keep resources on the request origin, avoid exposing internal diagnostics and preserve valid document text.

## What Changes

Restrict resource headers to configured origins or local paths and queries, encode service document substitutions, protect transaction cookies and omit stack traces from error pages. Deny external XML resources and bound buffered skips.

## Capabilities

### New Capabilities

- `binding-responses` — Safe XML and response handling.

## Impact

Clients must resolve relative Location values against the request URL. Deployments with a configured external origin should check reverse proxy routing. Scripts should use the browser binding last-result operation instead of reading transaction cookies.
