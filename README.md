# Postmaster Plugin SDK

Public **development contract and helper library** for extending [Postmaster MCP](https://github.com/the-code-learner/mail-task-mcp-server) with independent MCP tools and WebGUI tabs.

**Status: experimental Plugin API v1 draft. Not installable or compatible with production Postmaster v9.** The source-of-truth permission prototype is core [PR #135](https://github.com/the-code-learner/mail-task-mcp-server/pull/135). This repository deliberately supplies **manifest validation, types and request planning**, NOT privileged host access or an executable sandbox.

### Where to start

Read the sample [manifest](https://github.com/the-code-learner/postmaster-plugin-template/blob/main/plugin.yaml) alongside the contract. Compare the ID, tool prefix and sidebar path before introducing permissions.
[Selected changes](./docs/project-tour/changes.md)

## What a plugin can declare
- Stable `id`, name, SemVer package version, Plugin API version.
- Postmaster internal **requested permissions** (e.g. `knowledge.memories.read`, `files.shared.read`, `mail.identities.aliases`, `structured.tables.read`) and purpose.
- Namespaced MCP tool names and isolated `/dashboard/plugins/<plugin_id>/...` sidebar routes.
- Independent releases and updates; permission changes are reviewed before activation.

A manifest is **never authorization**. Permission grants, file access, network access and tokens must be mediated by the trusted Postmaster host/runner. Plugins are not allowed direct access to Postmaster SQLite databases, the raw `/data` volume, email credentials or the Docker socket.

## Development workflow
Use the [plugin template](https://github.com/the-code-learner/postmaster-plugin-template). The template provides a sample `plugin.yaml`; validate it locally using this library or its own metadata checks. Package a versioned ZIP with independent provenance. Once v10 is ready, submit to the [marketplace](https://github.com/the-code-learner/postmaster-plugin-marketplace).

## Offline ZIP safety preflight (experimental)

The SDK also provides `inspect_plugin_zip(path)`: a **non-executing, non-extracting** archive validator that rejects ZIP traversal, symlinks, case-colliding paths, oversized members, compression bombs and corrupted entries, while producing a SHA-256 integrity digest. A successful preflight is **not** permission to execute a ZIP or proof of its publisher's identity. See [ZIP package preflight](docs/zip-package-preflight.md).

## Repository contents
- `src/postmaster_plugin_sdk/manifest.py`: strict metadata-only schema and permission delta inspection.
- `tests/`: policy and compatibility tests.
- `docs/plugin-api-v1.md`: proposed runtime contract and permission semantics.
- `docs/compatibility.md`: versioning and lifecycle.
- `examples/plugin.yaml`: illustrative metadata for a demo plugin.

## API stability
`plugin_api: 1` is a **draft identifier**, not a stable v10 API guarantee. The runtime adapter, signed ZIP format, permissions UI, authenticated RPC transport and sandbox are still being built. Design: [RFC #128](https://github.com/the-code-learner/mail-task-mcp-server/issues/128), [security blocker #136](https://github.com/the-code-learner/mail-task-mcp-server/issues/136).

## License
Apache-2.0; see [LICENSE](LICENSE).
