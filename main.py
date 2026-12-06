#!/usr/bin/env python3
"""Copy the bundled entry image to the output location (stdlib only)."""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def resolve_output():
    if len(sys.argv) > 1 and sys.argv[1].strip():
        target = sys.argv[1]
    elif os.environ.get("MAKEFUN_OUTPUT_DIR"):
        target = os.environ["MAKEFUN_OUTPUT_DIR"]
    else:
        target = "/output"
    if target.lower().endswith(".png"):
        return target
    return os.path.join(target, "entry.png")


def main():
    out = resolve_output()
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    shutil.copyfile(SRC, out)
    print("copied", SRC, "->", out)


if __name__ == "__main__":
    main()
