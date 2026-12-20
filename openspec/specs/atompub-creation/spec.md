# atompub-creation Specification

## Purpose

Prevent unintended object creation when AtomPub shares a collection across operations.

## Requirements

### Requirement: Validate the requested base type

The AtomPub client SHALL check the resolved base type of cmis:objectTypeId before
creating a document, folder, policy or item.

#### Scenario: Conflicting type
- **WHEN** the declared type belongs to a different base type
- **THEN** the client throws CmisInvalidArgumentException without a create POST

#### Scenario: Compatible subtype
- **WHEN** the type matches the operation, including a document without content
- **THEN** the client sends the original create request

#### Scenario: Missing type ID
- **WHEN** the caller omits cmis:objectTypeId
- **THEN** the client still throws CmisInvalidArgumentException before lookup
