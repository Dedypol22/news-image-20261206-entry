#!/usr/bin/env python3
"""
main.py — stdlib-only entry point for news-image-20261206 v4
Copies entry.png from the program's directory to /output/entry.png
or to MAKEFUN_OUTPUT_DIR or first CLI argument.
No Pillow, no fonts, no network. Two runs byte-identical.
"""

import os
import shutil
import sys
from pathlib import Path

def main() -> int:
    # Source: entry.png in the same directory as this script
    script_dir = Path(__file__).resolve().parent
    src = script_dir / "entry.png"

    if not src.is_file():
        print(f"ERROR: {src} not found", file=sys.stderr)
        return 1

    # Destination: priority order
    # 1. First CLI argument
    # 2. MAKEFUN_OUTPUT_DIR environment variable
    # 3. /output/entry.png
    if len(sys.argv) > 1:
        dst = Path(sys.argv[1])
    elif os.environ.get("MAKEFUN_OUTPUT_DIR"):
        dst = Path(os.environ["MAKEFUN_OUTPUT_DIR"]) / "entry.png"
    else:
        dst = Path("/output/entry.png")

    # Ensure parent directory exists
    dst.parent.mkdir(parents=True, exist_ok=True)

    # Copy file
    try:
        shutil.copy2(src, dst)
    except Exception as e:
        print(f"ERROR: failed to copy: {e}", file=sys.stderr)
        return 1

    return 0

if __name__ == "__main__":
    sys.exit(main())