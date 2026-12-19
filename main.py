#!/usr/bin/env python3
"""Entry for the make.fun one-image bounty: a friendly robot baking bread.

The artwork (entry.png, 1024x1024) ships inside this repo. Running this
script copies it to /output/entry.png, creating the directory when needed.
If /output cannot be created (e.g. a read-only root on a dev machine), it
falls back to ./output/entry.png relative to the current directory.
"""

import shutil
import struct
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "entry.png"
MAX_BYTES = 1024 * 1024  # 1 MiB gate
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def validate_png(path: Path) -> tuple[int, int]:
    """Check the PNG signature and IHDR dimensions using only the stdlib.

    Returns (width, height). Raises ValueError with a clear message when the
    file is not a PNG or its dimensions are not exactly 1024x1024.
    """
    with path.open("rb") as fh:
        header = fh.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE:
        raise ValueError(f"{path.name} is not a PNG file (bad signature)")
    if header[12:16] != b"IHDR":
        raise ValueError(f"{path.name} has no IHDR chunk after the signature")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            f"{path.name} is {width}x{height}, expected "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )
    return width, height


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
    try:
        width, height = validate_png(SOURCE)
    except ValueError as exc:
        print(f"invalid entry image: {exc}", file=sys.stderr)
        return 1
    print(f"validated {SOURCE.name}: PNG {width}x{height}, {size} bytes")
    out_dir = pick_output_dir()
    dest = out_dir / "entry.png"
    # Atomic publish: copy to a temp file in the same directory, then rename
    # over the destination so readers never see a half-written entry.png.
    tmp = out_dir / ".entry.png.tmp"
    try:
        shutil.copyfile(SOURCE, tmp)
        tmp.replace(dest)
    finally:
        tmp.unlink(missing_ok=True)
    final_size = dest.stat().st_size
    print(
        f"wrote {dest} atomically: {final_size} bytes, "
        f"{width}x{height} PNG"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
