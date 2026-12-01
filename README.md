# elfuse for macOS

A reusable source snapshot of our modified [sysprog21/elfuse](https://github.com/sysprog21/elfuse) runtime. It runs Linux ELF programs on Apple Silicon through Hypervisor.framework, translates Linux system calls to macOS, and uses Apple's locally installed Rosetta for x86-64 guests. The Qt/Cocoa frontend lives separately in [qt-cocoa-bridge](https://github.com/moltocantabile/qt-cocoa-bridge).

This repository contains the complete runtime source, build system, source tests and upstream documentation. It builds independently of the originating application workspace. The extraction preserves upstream copyright and Apache-2.0 licensing. See [PROVENANCE.md](PROVENANCE.md) and [docs/local-changes.md](docs/local-changes.md).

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
