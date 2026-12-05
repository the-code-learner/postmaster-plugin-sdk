# Changelog

## Unreleased — ZIP preflight v1 (2026-12-05)

- Added `inspect_plugin_zip` with metadata-only preflight, bounded decompression and SHA-256 integrity digest; no extraction or imports.
- Rejects traversal, Windows paths, special files/symlinks, duplicate casefolded names, excessive compression, malformed archives and forged directory-only root manifests.
- Added adversarial tests and developer guide `docs/zip-package-preflight.md`.
- Still **not** a signed installer, sandbox, provenance guarantee or permission approval flow.

## 0.1.0-dev — experimental Plugin API v1 manifest support (2026-12-05)
- Initial standard-library-only metadata parser, namespaced MCP tool/WebGUI route validation.
- Added requested permission delta reporting for new, modified, removed and unchanged operations.
- Added unit tests, draft API documentation, compatibility and security policies.
- No stable API or executable plugin runtime has been released.

### Release blockers
- Authenticate host-to-plugin RPC, stable permission scope representations, package signatures, real SDK client/runner and v10 compatibility tests.
