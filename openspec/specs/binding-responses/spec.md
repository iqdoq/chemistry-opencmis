# binding-responses Specification

## Purpose
Binding responses keep resources on the request origin or a server-configured origin, avoid exposing internal diagnostics and preserve valid document text.

## Requirements

### Requirement: Resource headers
Bindings SHALL preserve encoded identifiers and queries. They SHALL use an absolute HTTP(S) location only when its authority and scheme match the server-configured base. Otherwise they SHALL return an origin-relative path.

#### Scenario: An operator configures a public base
- **WHEN** a resource location matches the configured origin
- **THEN** the response uses its absolute public URL

#### Scenario: An encoded resource identifier is returned
- **WHEN** a service emits a resource location without a configured base
- **THEN** the header contains one leading slash and the original encoded path and query

### Requirement: Response integrity
Bindings SHALL escape XML substitutions, mark transaction cookies HttpOnly and omit internal stack traces from AtomPub error pages.

#### Scenario: A service document contains a URL
- **WHEN** a service substitutes the URL into an XML attribute
- **THEN** XML special characters are escaped and literal replacement characters are preserved

### Requirement: Bounded input handling
The XML reader SHALL disable external resources and the buffered stream SHALL limit skips to available bytes.

#### Scenario: An oversized skip is requested
- **WHEN** a reader requests more bytes than remain
- **THEN** the stream advances only to the end and returns the actual skipped count

### Requirement: CMIS 1.1 compatibility
The integration suite SHALL exercise CMIS 1.1 over Browser, AtomPub and Web Services with both versionable and nonversionable documents.

#### Scenario: Regression testing the bindings
- **WHEN** the default integration suite runs on Java 17 or 21
- **THEN** all six CMIS 1.1 configurations run without binding failures
- **AND** the release review compares warnings and skipped subchecks with the previous release
