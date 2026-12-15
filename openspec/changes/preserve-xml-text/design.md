## Context

The character filter in XMLUtils removes ordinary letters from SOAP faults because its pattern contains escaped backslashes and invisible characters.

## Goals / Non-Goals

Preserve XML 1.0 characters and substitute a space for each invalid code point. Existing Maven group IDs and Java API signatures remain unchanged.

## Decisions

Use Java regex hexadecimal code point ranges. Preserve supplementary pairs and replace isolated surrogates. Keep XML escaping in the serializer. Exercise the shared helper and SOAP fault path.

## Verification

Cover legal boundaries, controls, surrogate pairs and SOAP faults. Correct the character filter and run tests on both supported JDKs.
