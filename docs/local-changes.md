# Local runtime extensions

This snapshot carries the runtime changes used by the local Linux application work. Features are in the source; they are not a claim that every Linux application is compatible.

| Area | Implementation |
| --- | --- |
| Large non-PIE x86-64 images | `src/core/guest.c` relocates heap/stack/RX/RW arenas above large reserved images; bootstrap, exec, memory allocation and fork snapshots retain those runtime bases. |
| CPU feature reporting and memory ordering | `src/core/cpu-features.c` probes FEAT_AFP, verifies the ACTLR TSO setting and exposes an explicit `ELFUSE_REQUIRE_TSO=1` requirement. |
| Private guest zeroing | `ELFUSE_SPARSE_ZERO=1` uses bounded hole punching only for eligible private slab ranges; small/unaligned ranges and unsupported filesystems keep the exact memset fallback. Active file overlays are excluded. |
| File mapping and execution investigation | Shared file replacement, executable slab handling and offset-sensitive memory paths retain their local changes and opt-in diagnostic controls. |
| Startup/runtime profiling | Debug syscall histories, startup tracing and optional VM profiling remain available through their existing environment switches. |
| Native frontend integration | Unix sockets, threads, descriptor ownership and shared runtime paths are retained; the runtime has no build dependency on Qt or the Cocoa bridge. |

Diagnostic controls such as `ELFUSE_DIAG_*`, `ELFUSE_LINK502_ANON_WINDOW`, `ELFUSE_SHARED_FILE_REPLACE` and slab experiments are retained for reproducibility. They are not enabled by the ordinary build/run commands. Inspect their guarded implementation before enabling them for a new application. The public runtime ABI and normal defaults remain those of this source snapshot.

Build integration adds `scripts/macho2bin.py` as a fallback for the narrow shim extraction task. No application-specific executable patch or application distribution is part of this runtime repository.
