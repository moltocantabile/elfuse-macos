# elfuse for macOS

A reusable source snapshot of our modified [sysprog21/elfuse](https://github.com/sysprog21/elfuse) runtime. It runs Linux ELF programs on Apple Silicon through Hypervisor.framework, translates Linux system calls to macOS, and uses Apple's locally installed Rosetta for x86-64 guests. The Qt/Cocoa frontend lives separately in [qt-cocoa-bridge](https://github.com/moltocantabile/qt-cocoa-bridge).

This repository contains the complete runtime source, build system, source tests and upstream documentation. It builds independently of the originating application workspace. The extraction preserves upstream copyright and Apache-2.0 licensing. See [PROVENANCE.md](PROVENANCE.md) and [docs/local-changes.md](docs/local-changes.md).

## What we changed from upstream

[Upstream elfuse](https://github.com/sysprog21/elfuse) supplies the Linux syscall translation, Hypervisor.framework execution engine and Rosetta hosting. Our work extends that foundation for large scientific executables and native desktop applications. The changes below describe our October 2026 source snapshot and subsequent local work; [PROVENANCE.md](PROVENANCE.md) records its source history.

| Our modification | Implementation | Practical advantage |
| --- | --- | --- |
| **Large non-PIE executable support** | [Image placement](src/core/guest.c) moves the heap, stack and executable mapping arena above a large fixed-address image. Bootstrap, `exec`, memory allocation and fork snapshots use the resulting runtime bases; the writable arena moves only when necessary. | Large static-data/BSS images can reserve their address range without colliding with the default heap/stack layout. This addressed the `failed to reserve initial vm for elf` failure encountered with scientific executables with gigabyte-scale image ranges. |
| **Host-aware floating-point feature exposure** | [CPU feature probing](src/core/cpu-features.c) detects FEAT_AFP. [Bootstrap](src/core/bootstrap.c) verifies that the virtual CPU can execute it, and [register emulation](src/syscall/proc.c) exposes the supported feature consistently with the guest capability policy. | Rosetta can select the floating-point path supported by the host instead of being forced onto its scalar fallback by a hidden feature bit. |
| **Explicit, verified TSO mode** | `ELFUSE_REQUIRE_TSO=1` requests the hardware memory-ordering mode and reads back ACTLR to verify it. Checks cover initial guest entry, fork/worker execution and [exec transitions](src/syscall/exec.c); an unavailable required mode exits with status 125. | Workloads that require this ordering can enforce it across their process/thread lifecycle and receive a clear failure when the host cannot provide it. |
| **Optional sparse zeroing of private guest memory** | [Guest zeroing](src/core/guest.c) uses `F_PUNCHHOLE` for eligible page-aligned interiors of private slab ranges of at least 1 MiB. Partial pages retain explicit zeroing; file overlays are excluded and unsupported cases fall back to `memset`. | Large zero-filled allocations can avoid writing every page in userspace, reducing zeroing work while retaining the existing fallback behavior. Enable with `ELFUSE_SPARSE_ZERO=1`. |
| **Translated-workload profiling and diagnostics** | [Per-vCPU VM accounting](src/syscall/proc.c) adds opt-in `ELFUSE_VM_PROFILE=1` timing and image filtering. The snapshot also retains mapping/slab experiments and integrates with the existing startup/syscall tracing. | Developers can separate VM run time from host-side exit handling and investigate expensive application stages. Experimental mapping controls remain opt-in; see [local changes](docs/local-changes.md). |
| **Standalone build and frontend reuse** | The build includes a narrow [Mach-O shim extractor](scripts/macho2bin.py) fallback. The runtime has independent build/run documentation, and the [Qt/Cocoa bridge](https://github.com/moltocantabile/qt-cocoa-bridge) is a separate consumer. | A Mac with Xcode tools and Python3 can build the runtime without adding GNU binutils for shim extraction. The same runtime can serve command-line and native-window applications. |

## Why use this fork?

This fork is useful when a Linux x86-64 workload combines large fixed-address images, substantial zero-initialized memory and Rosetta-sensitive CPU behavior. It brings those compatibility changes into one build, exposes memory-ordering requirements explicitly, and provides diagnostics for tuning real workloads. The separate Cocoa frontend adds a route to native macOS windows for compatible Qt4/X11 applications while keeping the runtime reusable for command-line programs.

The reusable extraction has been built on Apple Silicon and checked with 46 ELF-header cases, 1459 guest-environment cases, fork IPC checks, a static x86-64 guest and the separate Qt/Cocoa demo and combined graphics checks. [Validation details](docs/validation.md) give the scope.

## Build

Requirements: Apple Silicon Mac, macOS 13+, Xcode Command Line Tools, make and Python3. x86-64 execution also requires Apple's Rosetta installation. The optional hardware features are checked at runtime.

```sh
git clone https://github.com/moltocantabile/elfuse-macos.git
cd elfuse-macos
make -j8 elfuse
build/elfuse --help
```

The default shim extraction falls back to the included `scripts/macho2bin.py` when the standard Homebrew GNU objcopy location is absent. It handles this build's single `__TEXT,__text` shim section, and is not a general objcopy replacement. Override `OBJCOPY` to use another compatible tool.

## Run a Linux program

```sh
build/elfuse --sysroot /path/to/linux-sysroot /path/to/program [arguments]
```

Supply the guest's matching loader and shared libraries in the sysroot. The source repository does not bundle a Linux rootfs, Rosetta, application binaries or commercial libraries. The runtime accesses host files; it is not a security isolation boundary.

For the optional sparse-zero optimization:

```sh
ELFUSE_SPARSE_ZERO=1 build/elfuse --sysroot /path/to/linux-sysroot /path/to/program
```

Other runtime and experimental configuration is documented in [docs/local-changes.md](docs/local-changes.md). Leave experimental options off unless investigating their corresponding behavior.

## Verify

```sh
make test-elf-headers-host test-guest-env-host test-fork-ipc-protocol-host
```

These checks need no guest cross-toolchain. The broader upstream matrix needs additional cross-compilers and guest fixtures; see [docs/testing.md](docs/testing.md) and [tests/fixtures/rosetta/README.md](tests/fixtures/rosetta/README.md). Prebuilt ELF fixtures and the glibc rootfs were excluded from this source extraction. Rebuild them from the retained sources using the recipes there before running those lanes.

The extraction was built on Apple Silicon and the three host checks above passed. A static Linux guest and the separate Qt/Cocoa demo are also used for integration validation; the record is in [docs/validation.md](docs/validation.md).

For upstream usage, architecture and contribution guidance, see [README.upstream.md](README.upstream.md), [docs/internals.md](docs/internals.md) and [CONTRIBUTING.md](CONTRIBUTING.md).
