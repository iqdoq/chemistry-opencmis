## Context

AtomPub and browser services construct resource identifiers from a base URL and encoded identifiers.

## Decisions

Keep the raw path and query for Location and Content-Location. Retain the absolute origin when a trusted server component has set Dispatcher.BASE_URL_ATTRIBUTE. Never populate this attribute directly from incoming headers. Reject ambiguous paths. Use literal replacement and XML attribute escaping for service documents. Disable DTDs and external entities and reject resolver requests. Bound each skip by remaining bytes before converting to an integer.

## Risks / Trade-offs

Absolute link consumers may need adjustment. HttpOnly cookies remain available to the server. Keep diagnostics in server logs. Test deployments with public proxy prefixes separately.
