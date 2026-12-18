## Context

The HTTP transports, sample file repository, TCK and Workbench handle configuration and externally supplied values.

## Decisions

Validate scheme, host and effective port against the active binding and disable automatic redirects in transport libraries. Follow at most five validated same-origin GET redirects in shared code. Only explicitly configured WSDLs are eligible for SOAP. Return other redirects to the caller without replaying writes. Constrain paths from IDs and names to the real repository root. Reject symbolic links and omit them during listing. Treat the key store as trusted operator configuration. The web runner accepts only credentials and repository ID from the form. Render HTML with context-aware escaping and omit diagnostics from web reports.

## Risks / Trade-offs

Configure the final canonical URL including the proxy origin. The sample repository requires exclusive write control of its directory, since filesystem checks cannot guard against concurrent local replacement. Do not expose the test runner publicly. Configure its servlet initialization parameter org.apache.chemistry.opencmis.binding.atompub.url. Validate trust stores before upgrading.

## Certificate compatibility

When the provider loads client credentials, it initializes the socket factory with the JVM default X509 trust manager and returns the same manager to OkHttp. The client key store supplies identities only. Operators still configure server trust separately. A temporary TLS test server verified the three transports on Java 17 and 21 with server trust enabled and disabled, a mismatched hostname, a redirect and client authentication.

## Sample login decision

Keep the sample token generator unchanged in this change. Its key format mismatch predates the response changes and can be reproduced with v1.2.4. Correcting only the key format enables a login path whose identity check depends on the configured repository and whose callback policy needs a separate review. Do not depend on this example as a production identity provider. A follow-up should require deliberate configuration, positive authentication by the deployment identity provider, validation of registered callback destinations and isolated end-to-end session tests before rollout.
