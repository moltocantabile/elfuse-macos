#!/usr/bin/env python3
"""Tiny stand-in for `objcopy -O binary` on a Mach-O relocatable object.

elfuse's build only needs the raw bytes of the __TEXT,__text section of
src/core/shim.S (a single-section object), so this keeps the build working
without installing GNU binutils.

Usage: macho2bin.py <in.o> <out.bin>
"""
import struct
import sys

MH_MAGIC_64 = 0xFEEDFACF
LC_SEGMENT_64 = 0x19


def main(src, dst):
    data = open(src, "rb").read()
    if struct.unpack_from("<I", data, 0)[0] != MH_MAGIC_64:
        sys.exit(f"{src}: not a little-endian 64-bit Mach-O object")
    ncmds, = struct.unpack_from("<I", data, 16)
    off = 32
    chunks = []
    for _ in range(ncmds):
        cmd, cmdsize = struct.unpack_from("<II", data, off)
        if cmd == LC_SEGMENT_64:
            nsects, = struct.unpack_from("<I", data, off + 64)
            soff = off + 72
            for _ in range(nsects):
                sectname = data[soff:soff + 16].rstrip(b"\0").decode()
                segname = data[soff + 16:soff + 32].rstrip(b"\0").decode()
                size, = struct.unpack_from("<Q", data, soff + 40)
                fileoff, = struct.unpack_from("<I", data, soff + 48)
                flags, = struct.unpack_from("<I", data, soff + 56)
                if size and (flags & 0xFF) != 0x1 and (segname, sectname) == ("__TEXT", "__text"):
                    chunks.append(data[fileoff:fileoff + size])
                soff += 80
        off += cmdsize
    if not chunks:
        sys.exit(f"{src}: no __TEXT,__text section found")
    blob = b"".join(chunks)
    with open(dst, "wb") as fh:
        fh.write(blob)
    print(f"  OBJCOPY {dst} ({len(blob)} bytes)")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["-O"]:          # tolerate `-O binary`, like objcopy
        args = args[2:]
    main(args[0], args[1])
