# SDK security and disclosure

This SDK currently validates metadata; it is **not a security sandbox**. Its API does not grant capabilities, authenticate callers, stop subprocesses or restrict sockets. Only a separate host-side broker + enforceable isolated runner can mediate Postmaster internal data.

Never pass core database paths, encryption keys, mail passwords, environment secrets or arbitrary file-system access to plugin code. Report suspected manifest privilege escalation, namespace collision, update permission bypass or scope confusion privately through GitHub security advisories (when enabled) or the maintainer.

Security isolation project: https://github.com/the-code-learner/mail-task-mcp-server/issues/136
