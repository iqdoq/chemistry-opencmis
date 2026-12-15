# Maintaining this fork

IQDoQ maintains this fork of [Apache Chemistry OpenCMIS](https://chemistry.apache.org/java/opencmis.html) via [kgs-software/chemistry-opencmis](https://github.com/kgs-software/chemistry-opencmis). Releases are published by IQDoQ independently of the Apache Software Foundation.

Read CONTRIBUTING.md and SECURITY.md before editing. Keep local account and environment instructions in ignored AGENTS.override.md files. Never commit credentials or local configuration.

Use English in public work. Link each commit to its public issue with `Refs #N`. Include `Fixes #N` in the pull request that resolves it. Preserve references in squash commits. Review the entire outgoing range, author metadata, logs, generated POMs and release assets for private information before publishing.

Use OpenSpec for behavior and workflow changes. Run `openspec validate --all --strict` and update the change checklist with verified results. Generate local assistant skills with `openspec init --tools codex` if needed.

Keep production code compatible with Java 17. Test on 17 and 21. Keep PR jobs read-only and pin third-party actions to full commit hashes. Never publish from a pull request.

## AI assistance

Follow [AI-assisted contributions](CONTRIBUTING.md#ai-assisted-contributions). Disclose the tool in issues and review comments, and name the tool, model and scope in the PR. Add one `Assisted-by: <tool>` trailer per tool to each affected commit, including merge and squash messages. Never claim human review on someone else's behalf.

## Commit policy

Use English Conventional Commits for commits and PR titles. Choose `fix`, `feat`, `security`, `deps`, `refactor`, `test`, `docs`, `ci`, `build` or `chore`. A lowercase scope is optional. For example:

```text
fix(xml): preserve Unicode characters in faults

Refs #5
```

For breaking changes pair a header such as `feat(api)!: remove the legacy adapter` with a `BREAKING CHANGE: use the replacement adapter` footer. Keep `Refs #N` on its own footer line in each commit. Include `Fixes #N` in the resolving PR. Check the final merge or squash message against CONTRIBUTING.md. Do not rewrite published history or infer release authorization from a commit type.
