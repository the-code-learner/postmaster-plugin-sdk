# Compatibility and versioning

Treat as **four distinct versions**: Postmaster core SemVer, deployment YAML schema, Plugin API major, and individual plugin package SemVer. An updated plugin package never implies a Postmaster core update.

The SDK currently uses API identifier `1` for draft manifests. Postmaster 9.x **cannot install plugins**. The published v10 plugin runner, signed ZIP format and deployment migration are not available yet.

An update's requested permissions must be diffed against the installed approved artifact. New permission IDs, broader scopes/visibility, source/publisher/signature changes and new egress destinations cannot silently inherit a previous approval.

Postmaster v9 legacy deployment and migration safety are tracked in [#130](https://github.com/the-code-learner/mail-task-mcp-server/issues/130).
