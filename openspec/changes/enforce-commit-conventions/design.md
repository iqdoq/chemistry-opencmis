## Context

The initial pull requests share a published base. Rewriting that base would invalidate reviews.

## Decisions

Exempt exact historical hashes only. Read commit messages from Git and pull request metadata from the event file. Check the title and body as the merge candidate and verify the actual first-parent messages on main. Require matching issue trailers for fixes. Allow signed Dependabot updates to rely on the reviewed squash footer. Never interpolate pull request text into shell commands.

## Risks

A maintainer can edit a message during merge. Review it before confirmation. The push check detects later discrepancies. Language quality remains a review responsibility.
