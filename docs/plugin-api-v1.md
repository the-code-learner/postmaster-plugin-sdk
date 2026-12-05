# Plugin API v1 — draft contract

This is **not yet a stable executable API**. The first SDK component validates **declarations**, not plugin implementations. The authoritative core-side prototype is [PR #135](https://github.com/the-code-learner/mail-task-mcp-server/pull/135).

## Declared capabilities
A manifest may request individual operation rights on Postmaster services. Read, write, delete, export, anonymized/masked/full account identity and selected resource scopes are distinct. Requested permissions start denied. New or broader scopes after an update require renewed approval.

Current draft categories: `plugin.storage`, `plugin.database`, `knowledge.memories`, `knowledge.skills`, `files.shared`, `mail.identities`, `mail.messages`, `contacts`, `scheduler.tasks`, `tracking.events`, `structured.tables`, `network.http`, `mcp.tools`, `webgui`.

An identity must be bound to plugin ID and reviewed artifact SHA-256 by a trusted supervisor, **not self-supplied by plugin JSON**. Host adapters must perform real authorization on account/project/file/row scope and only return permitted fields.

## Runtime boundaries
No raw Postmaster `/data`, core SQLite or decrypted mail passwords are passed to plugin code. Plugin-owned private storage may be available by default, after verifying ownership in the host. Network egress is blocked by default and must be enforced outside in-process Python. A broker API call is not a Linux sandbox.

## API evolution
Version 1 is proposed, not released. Manifest fields for scope selectors, signing, update feeds, scheduler actions and invocation schemas are still being designed; unknown keys are rejected intentionally until explicitly specified. A future stable SDK will provide type-safe RPC clients, fixtures and compatibility tests.

Security gate: [#136](https://github.com/the-code-learner/mail-task-mcp-server/issues/136). ZIP system RFC: [#128](https://github.com/the-code-learner/mail-task-mcp-server/issues/128).
