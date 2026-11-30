#!/usr/bin/env python3
"""ClipForge contact-sheet creation.

Tiles a set of extracted frames into one contact-sheet image using ffmpeg's
tile filter — no extra image library needed. Contact sheets let an agent (or
a human) scan a whole clip's visual flow at a glance: scene changes,
framing problems, caption placement.

Usage:
    python scripts/create_contact_sheet.py frames/ --out sheet.png [--cols 4] [--thumb 320x180]

Exit code 0 on success; 1 on failure.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clipforge_common import run_command  # noqa: E402

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg"}


def list_frames(directory):
    frames = sorted(
        p for p in Path(directory).expanduser().resolve().iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES
    )
    if not frames:
        raise ValueError(f"no image frames found in {directory}")
    return frames


def create_contact_sheet(frame_dir, out_path, cols=4, thumb="320x180"):
    """Tile frames into a contact sheet. Returns the output path."""
    frames = list_frames(frame_dir)
    out = Path(out_path).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    width, height = thumb.lower().split("x")
    if not width.isdigit() or not height.isdigit():
        raise ValueError(f"invalid thumbnail size: {thumb!r} (want WxH)")
    if cols < 1:
        raise ValueError("cols must be >= 1")
    # ffmpeg image2 input with a glob pattern; tile filter lays them out.
    pattern = str(Path(frame_dir).expanduser().resolve() / "*.png")
    # Use the explicit file list via concat is overkill; glob is fine for
    # our own frame directories (filenames are generated, not user input).
    rc, _, err = run_command([
        "ffmpeg", "-hide_banner", "-loglevel", "error",
        "-pattern_type", "glob", "-i", pattern,
        "-filter_complex",
        f"scale={width}:{height},tile={cols}x{len(frames) // cols + 1}",
        "-frames:v", "1", "-y", str(out),
    ], timeout=180)
    if rc != 0:
        raise RuntimeError(f"ffmpeg tile failed: {err.strip()[:400]}")
    if not out.exists() or out.stat().st_size == 0:
        raise RuntimeError("contact sheet was not created")
    return str(out)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="ClipForge contact-sheet creation")
    parser.add_argument("frames", help="directory of frame images")
    parser.add_argument("--out", required=True, help="output image path")
    parser.add_argument("--cols", type=int, default=4,
                        help="columns in the grid (default 4)")
    parser.add_argument("--thumb", default="320x180",
                        help="thumbnail size WxH (default 320x180)")
    args = parser.parse_args(argv)

    try:
        result = create_contact_sheet(args.frames, args.out,
                                      cols=args.cols, thumb=args.thumb)
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
