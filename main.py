#!/usr/bin/env python3
"""Ship the day's news image: copy the pre-rendered entry.png to the
grader's output directory, verifying it is a whole PNG within the limits
(<=1024x1024 pixels, <=1 MiB). Standard library only; deterministic."""
import os
import shutil
import struct
import sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
MAX_BYTES = 1048576
MAX_DIM = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print(f"main.py: {message}", file=sys.stderr)
    raise SystemExit(1)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        fail("MAKEFUN_OUTPUT_DIR is not set")
    if not os.path.isfile(SRC):
        fail(f"missing {SRC}")
    with open(SRC, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        fail(f"entry.png is {len(data)} bytes, over the 1 MiB limit")
    if data[:8] != PNG_MAGIC:
        fail("entry.png is not a PNG (bad magic bytes)")
    if not data.rstrip().endswith(b"IEND\xaeB`\x82"):
        fail("entry.png is truncated (no IEND chunk at the end)")
    width, height = struct.unpack(">II", data[16:24])
    if data[12:16] != b"IHDR":
        fail("entry.png has no IHDR chunk where expected")
    if width > MAX_DIM or height > MAX_DIM:
        fail(f"entry.png is {width}x{height}, over the 1024x1024 limit")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    with open(dest, "wb") as fh:
        fh.write(data)
    print(f"main.py: wrote {dest} ({len(data)} bytes, {width}x{height})")


if __name__ == "__main__":
    main()
