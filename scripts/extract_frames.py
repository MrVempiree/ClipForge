#!/usr/bin/env python3
"""ClipForge frame extraction.

Extracts still frames from a video at explicit timestamps or at a regular
interval, using ffmpeg's select/thumbnail-safe approach. Frames are written
as PNG files into an output directory. Used for visual inspection: clip
openings, edit boundaries, speaker changes, endings.

Usage:
    python scripts/extract_frames.py input.mp4 --out frames/ --times 0.5,12.0,29.5
    python scripts/extract_frames.py input.mp4 --out frames/ --interval 5 --max 12

Exit code 0 on success; 1 on failure.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clipforge_common import run_command, validate_path  # noqa: E402


def parse_times(raw):
    times = []
    for part in raw.split(","):
        part = part.strip()
        if not part:
            continue
        value = float(part)
        if value < 0:
            raise ValueError(f"timestamp must be >= 0: {part}")
        times.append(value)
    if not times:
        raise ValueError("no valid timestamps given")
    return sorted(set(times))


def extract_frames(video, out_dir, times=None, interval=None, max_frames=24):
    """Extract frames. Returns the list of written file paths."""
    resolved = validate_path(video, must_exist=True)
    out = Path(out_dir).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)

    if times is None:
        if interval is None or interval <= 0:
            raise ValueError("give --times or a positive --interval")
        # Sample at interval seconds; cap the count to avoid huge jobs.
        times = [round(i * interval, 3) for i in range(max_frames)]

    written = []
    for index, ts in enumerate(times):
        target = out / f"frame_{index:03d}_t{ts:07.2f}.png"
        rc, _, err = run_command([
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-ss", str(ts), "-i", str(resolved),
            "-frames:v", "1", "-y", str(target),
        ], timeout=120)
        if rc != 0:
            raise RuntimeError(
                f"ffmpeg failed extracting frame at {ts}s: {err.strip()[:300]}"
            )
        if not target.exists() or target.stat().st_size == 0:
            raise RuntimeError(f"frame extraction produced no file at {ts}s")
        written.append(str(target))
    return written


def main(argv=None):
    parser = argparse.ArgumentParser(description="ClipForge frame extraction")
    parser.add_argument("input", help="video file")
    parser.add_argument("--out", required=True, help="output directory")
    parser.add_argument("--times", help="comma-separated timestamps in seconds")
    parser.add_argument("--interval", type=float,
                        help="extract one frame every N seconds")
    parser.add_argument("--max", type=int, default=24,
                        help="max frames when using --interval (default 24)")
    args = parser.parse_args(argv)

    try:
        if args.times:
            times = parse_times(args.times)
            written = extract_frames(args.input, args.out, times=times)
        else:
            written = extract_frames(args.input, args.out,
                                     interval=args.interval,
                                     max_frames=args.max)
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    for path in written:
        print(path)
    print(f"Extracted {len(written)} frame(s) to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
