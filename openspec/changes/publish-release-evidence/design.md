## Decisions

Copy the aggregate release inventory byte for byte. Scan that exact file, link the VEX to its SHA-256 and product, and preserve unresolved findings as in triage. Allow resolved assessments only for documented component versions with explicit evidence. Reject contradictions. Validate both documents before approval.

Use the highest lower reachable stable tag, accepting the legacy unprefixed form. Include every non-merge commit once, with reviewed descriptions for legacy subjects. Exclude mechanical merges. Keep curated migration guidance above the generated list. Fail on missing classifications or incomplete breaking change instructions.

## Rollout

Exercise a local candidate, negative tests and PR checks before any tag. Publication still requires separate approval.
