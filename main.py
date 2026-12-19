#!/usr/bin/env python3
"""Entry for the make.fun one-image bounty: a friendly robot baking bread.

The artwork (entry.png, 1024x1024) ships inside this repo. Running this
script copies it to /output/entry.png, creating the directory when needed.
If /output cannot be created (e.g. a read-only root on a dev machine), it
falls back to ./output/entry.png relative to the current directory.
"""

import shutil
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "entry.png"
MAX_BYTES = 1024 * 1024  # 1 MiB gate


def pick_output_dir() -> Path:
    primary = Path("/output")
    try:
        primary.mkdir(parents=True, exist_ok=True)
        probe = primary / ".write-probe"
        probe.touch()
        probe.unlink()
        return primary
    except OSError:
        fallback = Path.cwd() / "output"
        fallback.mkdir(parents=True, exist_ok=True)
        return fallback


def main() -> int:
    if not SOURCE.is_file():
        print(f"missing artwork: {SOURCE}", file=sys.stderr)
        return 1
    size = SOURCE.stat().st_size
    if size > MAX_BYTES:
        print(f"entry.png is {size} bytes, over the 1 MiB gate", file=sys.stderr)
        return 1
    dest = pick_output_dir() / "entry.png"
    shutil.copyfile(SOURCE, dest)
    print(f"wrote {dest} ({dest.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
