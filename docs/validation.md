# Validation

## Upstream merge, 2026-12-02

The merged runtime was built and run on Apple Silicon. The comparison spans 74 upstream commits and 164 changed files, from October 26 to November 28. It includes CPU and memory resource limits, SIGCHLD delivery, timed signal waits, futex wake counts, SysV shared memory, truncated shared mappings, and paired benchmark tooling. [Upstream comparison](https://github.com/sysprog21/elfuse/compare/33471885ceefd0e59ed81289aee28d8506f503d0...d3c07851c5b290a80aa9c94b3028e5f421d6fc4d)

| Check | Observed result |
| --- | --- |
| Host build and tests | Default and optional TSO/exec-slab builds succeeded. All 14 selected host test targets passed, including ELF headers, guest environment, fork IPC and vCPU hooks. |
| Upstream AArch64 guest tests | Memory limits, SysV shared memory, futex wake counts and timed signal waits passed. SIGCHLD passed in all four modes (normal, late drain, exit race and fallback). |
| Rosetta memory and process handling | A static x86-64 guest ran. A fixed-address test image with 320 MiB of BSS completed fork, child memory writes, executable mapping, exec and parent wait with required TSO and sparse zeroing. The existing high-address mremap, msync and madvise fixtures passed all eight checks. |
| Gaussian | The locally supplied Gaussian 16 ran an HF/STO-3G single point for water using the optional exec-slab build and JIT. It terminated normally with five alpha and five beta electrons and an RHF energy of −74.9632993680 hartree, matching the saved reference to the printed precision. |
| Qt/Cocoa | The Qt4 demo passed its Unicode clipboard and GL pixel-readback checks. The combined graphics guest passed all 15 groups. |
| Benchmark tools and source checks | The benchmark self-tests passed, as did the syscall coverage, interrupted syscall, lock ordering, atomics and shim return-path audits. |

The fork IPC header now carries the relocated executable and writable arena bases and the end of the premapped heap. A distinct protocol identifier rejects helpers from builds using the old layout.

The fork/exec test above used an initialized data segment followed by BSS. An x86-64 ELF with a writable BSS-only segment starting partway into a page exited with status 139 on both builds. The fix below covers that layout.

## Unaligned x86-64 BSS fix, 2026-12-02

Rosetta skipped the leading partial page of a writable ELF segment with no file data. elfuse now aligns that segment down in a temporary copy used by Rosetta. The original file and its segment end are preserved.

- `make test-rosetta-bss` checks zero initialization and writes at both ends of a segment that starts within a page. It exercises single-page and multi-page segments, `execve`, and temporary-file cleanup. The single-page case exited with status 133 before the fix.
- The original 320 MiB layout passed direct launch, fork and child re-exec with TSO and sparse zeroing enabled.
- The Rosetta CLI, high-address mmap fixtures, ELF header, guest environment and fork IPC checks passed.

## Extraction, 2026-12-01

Validated on an Apple Silicon Mac using only the new repository's source tree and build entry point:

- `make -j8 elfuse`: success; host objects compiled, native executable linked and entitlement signed.
- `make test-elf-headers-host test-guest-env-host test-fork-ipc-protocol-host`: success. ELF header checks:46 passed; guest environment checks:1459 passed; fork IPC protocol magic/behavior check passed.
- `examples/hello-x86_64.S`, assembled and linked as a static Linux ELF, executed through the newly built runtime and printed `elfuse generic guest OK`, exit0.
- The separately extracted Qt Cocoa bridge's generic Qt4 demo and combined X11/GL/GLX checks used this newly built runtime.
- All155 files in the runtime's `src/` subtree were compared with the original local source snapshot: no missing or changed source file. The packaging changes are the shim extractor fallback, source-only fixture exclusions and new standalone documentation/example.

The imported upstream test matrix was not rerun in full during extraction. Prebuilt upstream ELF/rootfs fixtures are intentionally absent, with source/rebuild instructions retained. This record does not imply application-specific numerical validation or a general Linux conformance result.

The repository's optional workflow repeats the arm64 build; selected native host checks run when the runner architecture is ARM64. It runs only when manually dispatched. Local build outputs and verification logs are ignored rather than committed.
