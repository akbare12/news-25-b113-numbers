#!/usr/bin/env python3
"""Copy the rendered newspaper image to the grader's output directory.

Stdlib only (os, shutil): the grader runs with no network and no Pillow,
so this program must not import anything else. The image itself is
rendered at build time by gen.py (Pillow) and committed as entry.png.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(src, "rb") as f:
        magic = f.read(8)
    assert magic[:8] == b"\x89PNG\r\n\x1a\n", "entry.png is not a PNG"
    size = os.path.getsize(src)
    assert size <= 1048576, "entry.png over 1 MiB: %d bytes" % size
    shutil.copyfile(src, dst)
    print("wrote %s (%d bytes)" % (dst, os.path.getsize(dst)))
    assert os.path.getsize(dst) == size, "copy size mismatch"


if __name__ == "__main__":
    main()
