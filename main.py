#!/usr/bin/env python3
"""news-image-20261206 entry program.

Writes the bundled 1024x1024 editorial image of Sunday 6 December
2026's world news to /output/entry.png. Standard library only: no
Pillow, no fonts, no network. The image file is resolved from this
program's own directory, never from the working directory, so the
grader can run it from anywhere. Two runs are byte-identical.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def destination():
    if len(sys.argv) > 1:
        return sys.argv[1]
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(out_dir, "entry.png")


def main():
    dest = destination()
    parent = os.path.dirname(os.path.abspath(dest))
    os.makedirs(parent, exist_ok=True)
    shutil.copyfile(SRC, dest)
    print("wrote", dest, os.path.getsize(dest), "bytes")


if __name__ == "__main__":
    main()
