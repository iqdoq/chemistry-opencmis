## Why

The character filter in XMLUtils removes ordinary letters from SOAP faults because its pattern contains escaped backslashes and invisible characters.

## What Changes

Preserve XML 1.0 characters and substitute a space for each invalid code point.

## Capabilities

### New Capabilities

- `xml-fault-text` — Preserve XML 1.0 characters and substitute a space for each invalid code point.

### Modified Capabilities

None.

## Impact

Use Java regex hexadecimal code point ranges. Preserve supplementary pairs and replace isolated surrogates. Keep XML escaping in the serializer. Exercise the shared helper and SOAP fault path.
