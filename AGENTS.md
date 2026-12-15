# Maintaining this fork

Read CONTRIBUTING.md and SECURITY.md before editing. Keep local account and environment instructions in ignored AGENTS.override.md files. Never commit credentials or local configuration.

Use English in public work. Link each commit to its public issue with `Refs #N`. Include `Fixes #N` in the pull request that resolves it. Preserve references in squash commits. Review the entire outgoing range, author metadata, logs, generated POMs and release assets for private information before publishing.

Use OpenSpec for behavior and workflow changes. Run `openspec validate --all --strict` and update the change checklist with verified results. Generate local assistant skills with `openspec init --tools codex` if needed.

Keep production code compatible with Java 17. Test on 17 and 21. Keep PR jobs read-only and pin third-party actions to full commit hashes. Never publish from a pull request.
