#!/usr/bin/env python3
"""news-image-20261128 entrypoint.

Copies the bundled front page (entry.png, Saturday 28 November 2026) to
$MAKEFUN_OUTPUT_DIR/entry.png and verifies it: PNG signature, 1024x1024
dimensions from the IHDR chunk, size within the 1 MiB gate, and sha256
identical to the bundled file. Standard library only, no network, fully
deterministic: two runs write the same bytes.
"""

import hashlib
import os
import shutil
import struct
import sys

EXPECTED_SHA256 = "3faac1122cc37256a2e04e626bd7a58893fbed9a50c9ec3d167be744c1d79a00"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1048576
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def read_png_size(data):
    """Return (width, height) from the IHDR chunk of a PNG byte string."""
    if data[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file: bad signature")
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise ValueError("missing IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    with open(source, "rb") as handle:
        data = handle.read()
    if len(data) > MAX_BYTES:
        print(f"entry.png too large: {len(data)} bytes", file=sys.stderr)
        return 1
    width, height = read_png_size(data)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        print(f"unexpected dimensions: {width}x{height}", file=sys.stderr)
        return 1
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        print(f"sha256 mismatch: {digest}", file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)
    with open(target, "rb") as handle:
        copied = handle.read()
    if len(copied) != len(data):
        print("copied file size differs from source", file=sys.stderr)
        return 1
    if hashlib.sha256(copied).hexdigest() != EXPECTED_SHA256:
        print("copied file failed sha256 check", file=sys.stderr)
        return 1
    print(f"entry.png written: {len(copied)} bytes, "
          f"{width}x{height}, sha256 {EXPECTED_SHA256}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
