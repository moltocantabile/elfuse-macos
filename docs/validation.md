# Extraction validation — 2026-12-01

Validated on an Apple Silicon Mac using only the new repository's source tree and build entry point:

- `make -j8 elfuse`: success; host objects compiled, native executable linked and entitlement signed.
- `make test-elf-headers-host test-guest-env-host test-fork-ipc-protocol-host`: success. ELF header checks:46 passed; guest environment checks:1459 passed; fork IPC protocol magic/behavior check passed.
- `examples/hello-x86_64.S`, assembled and linked as a static Linux ELF, executed through the newly built runtime and printed `elfuse generic guest OK`, exit0.
- The separately extracted Qt Cocoa bridge's generic Qt4 demo and combined X11/GL/GLX checks used this newly built runtime.
- All155 files in the runtime's `src/` subtree were compared with the original local source snapshot: no missing or changed source file. The packaging changes are the shim extractor fallback, source-only fixture exclusions and new standalone documentation/example.

The imported upstream test matrix was not rerun in full during extraction. Prebuilt upstream ELF/rootfs fixtures are intentionally absent, with source/rebuild instructions retained. This record does not imply application-specific numerical validation or a general Linux conformance result.

The repository's optional workflow repeats the arm64 build; selected native host checks run when the runner architecture is ARM64. It runs only when manually dispatched. Local build outputs and verification logs are ignored rather than committed.
