#!/usr/bin/env python3
"""ClipForge media inspection.

Runs ffprobe on a local media file and produces a machine-readable media
report: duration, size, container, codecs, resolution, aspect ratio, frame
rate, pixel format, audio streams, and warnings (missing audio, variable
frame rate, damaged streams).

Usage:
    python scripts/inspect_media.py input.mp4 [--json] [--out report.json]

Exit code 0 on a valid, readable file; 1 on inspection failure; 2 when the
file is readable but has warnings that should block planning (no video
stream, zero duration).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clipforge_common import (  # noqa: E402
    load_json, run_command, save_json, validate_path,
)


def probe(path):
    """Run ffprobe and return its parsed JSON output."""
    rc, out, err = run_command([
        "ffprobe", "-v", "quiet", "-print_format", "json",
        "-show_format", "-show_streams", str(path),
    ], timeout=60)
    if rc != 0:
        raise RuntimeError(f"ffprobe failed (exit {rc}): {err.strip()[:500]}")
    return json.loads(out)


def parse_fps(value):
    """Parse an ffprobe frame-rate string like '30000/1001' to a float."""
    if not value:
        return None
    try:
        if "/" in str(value):
            num, den = str(value).split("/", 1)
            den = float(den)
            return float(num) / den if den else None
        return float(value)
    except (ValueError, ZeroDivisionError):
        return None


def inspect(path):
    """Inspect a media file and return the report dict."""
    resolved = validate_path(path, must_exist=True)
    data = probe(resolved)
    fmt = data.get("format", {})
    streams = data.get("streams", [])

    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audios = [s for s in streams if s.get("codec_type") == "audio"]

    warnings = []
    if video is None:
        warnings.append("no video stream found")
    if not audios:
        warnings.append("no audio stream found — captions/audio work is limited")
    duration = None
    try:
        duration = float(fmt.get("duration") or 0) or None
    except (TypeError, ValueError):
        duration = None
    if duration is not None and duration <= 0:
        warnings.append("duration is zero or missing")
    if video is not None:
        avg_fps = parse_fps(video.get("avg_frame_rate"))
        r_fps = parse_fps(video.get("r_frame_rate"))
        if avg_fps and r_fps and abs(avg_fps - r_fps) > 0.5:
            warnings.append(
                "possible variable frame rate "
                f"(avg {avg_fps:.2f} vs r_frame {r_fps:.2f}) — "
                "normalise with fps filter before frame-accurate edits"
            )

    report = {
        "tool": "clipforge inspect_media",
        "file": str(resolved),
        "size_bytes": resolved.stat().st_size,
        "container": fmt.get("format_name"),
        "duration_seconds": duration,
        "video": None,
        "audio": [],
        "warnings": warnings,
    }
    if video is not None:
        width = video.get("width")
        height = video.get("height")
        report["video"] = {
            "codec": video.get("codec_name"),
            "width": width,
            "height": height,
            "aspect_ratio": video.get("display_aspect_ratio")
            or (f"{width}:{height}" if width and height else None),
            "fps": parse_fps(video.get("avg_frame_rate")),
            "pixel_format": video.get("pix_fmt"),
            "duration_seconds": (
                float(video["duration"]) if video.get("duration") else duration
            ),
        }
    for stream in audios:
        report["audio"].append({
            "codec": stream.get("codec_name"),
            "channels": stream.get("channels"),
            "sample_rate": stream.get("sample_rate"),
            "language": stream.get("tags", {}).get("language"),
        })
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description="ClipForge media inspection")
    parser.add_argument("input", help="media file to inspect")
    parser.add_argument("--json", action="store_true", help="print JSON report")
    parser.add_argument("--out", help="write JSON report to this path")
    args = parser.parse_args(argv)

    try:
        report = inspect(args.input)
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    if args.out:
        save_json(report, args.out)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"File: {report['file']} ({report['size_bytes']} bytes)")
        print(f"Container: {report['container']}  "
              f"Duration: {report['duration_seconds']}s")
        if report["video"]:
            v = report["video"]
            print(f"Video: {v['codec']} {v['width']}x{v['height']} "
                  f"({v['aspect_ratio']}) {v['fps']} fps {v['pixel_format']}")
        for a in report["audio"]:
            print(f"Audio: {a['codec']} {a['channels']}ch {a['sample_rate']}Hz"
                  + (f" [{a['language']}]" if a["language"] else ""))
        for warning in report["warnings"]:
            print(f"WARNING: {warning}")
    if report["video"] is None or not report["duration_seconds"]:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
