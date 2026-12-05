# ZIP package preflight — experimental SDK API

The SDK adds `postmaster_plugin_sdk.inspect_plugin_zip(path)`. It **does not execute, import or extract** plugin contents. It parses ZIP metadata, validates names and file types, streams entry bytes to check integrity/CRC, applies size and expansion-ratio budgets, and returns a SHA-256 digest and basic counts.

Example:

```python
from postmaster_plugin_sdk import inspect_plugin_zip
report = inspect_plugin_zip("plugin-release.zip")
print(report.sha256, report.file_count)
```

This API rejects:
- Path traversal (`..`), absolute and Windows drive paths, backslashes, empty/dot segments and control characters.
- Unix symlinks, special files and inconsistent file-vs-directory types.
- Duplicate or case-colliding archive entries.
- Encrypted archives and unsupported compression algorithms.
- Missing root-level `plugin.yaml`.
- Oversized ZIPs/files, pathological compression ratios and too many files.
- Corrupted ZIP members and invalid checksums.

Current **development budgets:** 32 MiB compressed archive, 256 files, 8 MiB uncompressed per file, 64 MiB total uncompressed, 100:1 maximum expansion per file. These are conservative defaults under review and not a final package specification.

## Critical trust boundaries

Passing this validator **does not** make an archive safe to execute or approve for installation. In particular:
- SHA-256 is integrity metadata, not a publisher signature, source verification or malware assessment.
- The scanner reads but does not parse the contents of `plugin.yaml`; trusted host code must safely parse the manifest, check its version and permissions, verify artifact signatures and obtain explicit consent.
- ZIP processing can still contain parser vulnerabilities; run checks in an appropriately constrained, low-privilege environment.
- A malicious Python file inside a valid ZIP remains malicious. The plugin runtime must enforce strict OS/process isolation and brokered ACLs, as tracked in [Postmaster security issue #136](https://github.com/the-code-learner/mail-task-mcp-server/issues/136).
- Never store an inspected ZIP in a live core Python `sys.path`, execute install hooks or import archived modules.
- Verify the digest again when transferring it between validation, storage and activation to avoid TOCTOU replacement.

The installer and Plugin Runner **do not yet exist**. This preflight is intentionally standalone and can be tested locally or in GitHub Actions without credentials, Modal or the user's Postmaster instance.
