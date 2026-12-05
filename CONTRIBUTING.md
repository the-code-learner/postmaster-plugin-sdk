# Contributing to the Postmaster Plugin SDK

The SDK is currently a **proposed API v1 metadata contract**, not a stable runtime execution API. Changes to `manifest.py` require tests, explicit compatibility rationale, and coordination with the core's [Permission Broker PR #135](https://github.com/the-code-learner/mail-task-mcp-server/pull/135).

Do not add privileged access to the host filesystem, direct core SQLite handles, unrestricted network requests, credentials or tools that can self-approve permissions. Any RPC client introduced later must be attached to a non-forgeable host-supervisor identity. Declare new capabilities with exact visibility, operation, scope and update reapproval semantics.

Run `python -m pip install -e . && python -m unittest discover -s tests -v` before contributing. Open an issue for incompatible changes.
