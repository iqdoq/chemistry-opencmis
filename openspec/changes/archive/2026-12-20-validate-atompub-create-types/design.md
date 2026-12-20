# Design

## Context

The Atom entry omits the original method name. Content is optional for documents.

## Goals / Non-Goals

Reject conflicting types before link discovery. Keep server and other bindings unchanged.

## Decisions

Use a shared check in ObjectServiceImpl and the binding repository service for
repository-scoped caching. Compare base IDs to support custom subtypes.
Reject missing keys as before and skip lookup for empty values. Keep type lookup errors visible.

## Risks / Trade-offs

A cold cache may require a read before creation. Test both cache states and
verify that a cached mismatch needs no HTTP request.
