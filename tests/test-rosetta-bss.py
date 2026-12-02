#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Run x86-64 ELF images with unaligned, entirely zero-filled PT_LOADs."""

import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile


BASE = 0x400000
TEXT = BASE + 0x1000
RODATA = BASE + 0x2000
BSS = BASE + 0x300B
ELF_HEADER = struct.Struct("<16sHHIQQQIHHHHHH")
PROGRAM_HEADER = struct.Struct("<IIQQQQQQ")


def load_segment(flags, offset, address, filesz, memsz):
    return PROGRAM_HEADER.pack(1, flags, offset, address, address, filesz,
                               memsz, 0x1000)


def image(code, bss_size=0):
    count = 4 if bss_size else 3
    header_size = ELF_HEADER.size + count * PROGRAM_HEADER.size
    header = ELF_HEADER.pack(
        b"\x7fELF\x02\x01\x01", 2, 62, 1, TEXT, ELF_HEADER.size,
        0, 0, ELF_HEADER.size, PROGRAM_HEADER.size, count, 0, 0, 0,
    )
    marker = b"\x5a" * 11
    headers = (
        load_segment(4, 0, BASE, header_size, header_size)
        + load_segment(5, TEXT - BASE, TEXT, len(code), len(code))
        + load_segment(4, RODATA - BASE, RODATA, len(marker), len(marker))
    )
    if bss_size:
        headers += load_segment(6, BSS & 0xFFF, BSS, 0, bss_size)
    return (header + headers).ljust(0x1000, b"\0") + code.ljust(
        0x1000, b"\0"
    ) + marker


def check_bss_byte(address):
    # Read the initial byte, then write and read it back. Accumulate any
    # mismatch in EDI so the fixture can report it through the exit status.
    return (
        b"\x48\xbe" + struct.pack("<Q", address)  # movabs address, %rsi
        + b"\x0f\xb6\x06"                       # movzbl (%rsi), %eax
        + b"\x09\xc7"                           # or %eax, %edi
        + b"\xc6\x06\x57"                       # movb $0x57, (%rsi)
        + b"\x80\x3e\x57"                       # cmpb $0x57, (%rsi)
        + b"\x0f\x95\xc0"                       # setne %al
        + b"\x09\xc7"                           # or %eax, %edi
    )


EXIT = b"\xb8\x3c\x00\x00\x00\x0f\x05"  # exit(edi)
EXEC = (
    b"\x48\x8b\x7c\x24\x10"     # mov 16(%rsp), %rdi (argv[1])
    b"\x48\x8d\x74\x24\x10"     # lea 16(%rsp), %rsi (argv + 1)
    b"\x31\xd2"                 # xor %edx, %edx (empty environment)
    b"\xb8\x3b\x00\x00\x00"     # mov $59, %eax
    b"\x0f\x05"                 # syscall (execve)
    b"\xbf\x01\x00\x00\x00"     # mov $1, %edi if exec failed
)


def run(elfuse, work):
    env = os.environ | {"ELFUSE_DISABLE_AOT": "1", "ELFUSE_TMPDIR": str(work)}
    for label, size in (("partial page", 0x55), ("multiple pages", 0x2190)):
        guest = work / f"bss-{size}"
        code = (
            b"\x31\xff"  # xor %edi, %edi
            + check_bss_byte(BSS)
            + check_bss_byte(BSS + size - 1)
            + EXIT
        )
        original = image(code, size)
        guest.write_bytes(original)
        guest.chmod(0o755)
        subprocess.run([elfuse, "--timeout", "20", guest],
                       env=env, check=True, timeout=30)
        print(f"PASS BSS load across {label}")
        if guest.read_bytes() != original:
            raise RuntimeError(f"elfuse modified the original ELF: {guest}")

    driver = work / "exec-driver"
    driver.write_bytes(image(EXEC + EXIT))
    driver.chmod(0o755)
    subprocess.run([elfuse, "--timeout", "20", driver, guest],
                   env=env, check=True, timeout=30)
    print("PASS execve into an ELF with an unaligned BSS segment")
    if list(work.glob("elfuse-rosetta-bss-*")):
        raise RuntimeError("elfuse left a staged BSS image behind")


if __name__ == "__main__":
    rosetta = os.environ.get(
        "MATRIX_ROSETTA_TRANSLATOR",
        "/Library/Apple/usr/libexec/oah/RosettaLinux/rosetta",
    )
    if not os.access(rosetta, os.X_OK):
        print("Rosetta Linux translator is unavailable")
        sys.exit(77)
    with tempfile.TemporaryDirectory(prefix="elfuse-bss-") as work:
        run(Path(sys.argv[1]).resolve(), Path(work))
