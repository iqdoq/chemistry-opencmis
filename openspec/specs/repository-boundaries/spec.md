# repository-boundaries Specification

## Purpose
Client transports, the sample file repository, the web test runner and the Workbench honor explicit trust boundaries: configured destinations, repository paths and JVM TLS checks.

## Requirements

### Requirement: Transport policy
The client SHALL enforce the configured binding origin and the Workbench SHALL retain platform TLS verification.

#### Scenario: Repository provides a link on another port
- **WHEN** a link has a different effective port
- **THEN** the transport rejects it before connecting

#### Scenario: Compatible redirects
- **WHEN** an HTTP GET receives a redirect to another resource on the same origin
- **THEN** the client follows at most five allowed redirects and never automatically replays writes

### Requirement: File boundaries
The sample repository SHALL constrain file lookups to its configured root and reject linked path components.

#### Scenario: Linked folder
- **WHEN** a path crosses a symbolic link
- **THEN** resolution fails

### Requirement: Web test runner
The runner SHALL use the configured endpoint and escape report data.

#### Scenario: Missing configuration
- **WHEN** the administrator has not configured the endpoint
- **THEN** the servlet returns a service unavailable response
