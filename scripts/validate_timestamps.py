#!/usr/bin/env python3
"""ClipForge timestamp validation.

Validates an editing blueprint's timestamps against the source duration
before any rendering happens. All timestamps are in seconds, source time.

Checks:
- source start < source end, both >= 0 and within the source duration
- positive clip duration, within the configured max (default 180s)
- caption intervals inside the clip, start < end, no overlaps
- crop keyframe times inside the clip, strictly increasing
- overlay and transition intervals inside the clip

Usage:
    python scripts/validate_timestamps.py blueprint.json --duration 3600 [--max-clip 180]

Exit code 0 when valid; 1 when invalid (errors printed as JSON or text).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clipforge_common import load_json  # noqa: E402


def _check_interval(errors, label, start, end, lo, hi):
    """Validate one [start, end) interval lives inside [lo, hi)."""
    if start is None or end is None:
        errors.append(f"{label}: missing start or end")
        return
    if not isinstance(start, (int, float)) or not isinstance(end, (int, float)):
        errors.append(f"{label}: start/end must be numbers")
        return
    if start < lo:
        errors.append(f"{label}: start {start} is before {lo}")
    if end > hi:
        errors.append(f"{label}: end {end} is after {hi}")
    if start >= end:
        errors.append(f"{label}: start {start} must be before end {end}")


def validate_blueprint(blueprint, source_duration, max_clip_seconds=180):
    """Return a list of error strings (empty means valid)."""
    errors = []
    if not isinstance(blueprint, dict):
        return ["blueprint must be a JSON object"]
    start = blueprint.get("source_start_seconds")
    end = blueprint.get("source_end_seconds")
    if start is None or end is None:
        errors.append("missing source_start_seconds or source_end_seconds")
        return errors
    _check_interval(errors, "clip", start, end, 0, source_duration)
    if isinstance(start, (int, float)) and isinstance(end, (int, float)):
        duration = end - start
        if duration > max_clip_seconds:
            errors.append(
                f"clip duration {duration}s exceeds max {max_clip_seconds}s"
            )
        clip_lo, clip_hi = 0.0, float(duration)
    else:
        clip_lo, clip_hi = 0.0, 0.0

    # Captions are clip-relative in the blueprint.
    for i, cap in enumerate(blueprint.get("captions", []) or []):
        _check_interval(errors, f"captions[{i}]",
                        cap.get("start_seconds"), cap.get("end_seconds"),
                        clip_lo, clip_hi)
        if not (cap.get("text") or "").strip():
            errors.append(f"captions[{i}]: empty text")
    # Caption overlaps (clip-relative).
    caps = blueprint.get("captions", []) or []
    ordered = sorted(
        (c for c in caps
         if isinstance(c.get("start_seconds"), (int, float))
         and isinstance(c.get("end_seconds"), (int, float))),
        key=lambda c: c["start_seconds"],
    )
    for prev, cur in zip(ordered, ordered[1:]):
        if cur["start_seconds"] < prev["end_seconds"]:
            errors.append(
                f"captions overlap: {prev.get('text', '')!r} and "
                f"{cur.get('text', '')!r}"
            )
    # Crop keyframes: source-relative times, strictly increasing, in range.
    keyframes = blueprint.get("crop_keyframes", []) or []
    prev_t = None
    for i, kf in enumerate(keyframes):
        t = kf.get("time_seconds")
        if not isinstance(t, (int, float)):
            errors.append(f"crop_keyframes[{i}]: time_seconds must be a number")
            continue
        if t < start or t > end:
            errors.append(f"crop_keyframes[{i}]: time {t} outside clip range")
        if prev_t is not None and t <= prev_t:
            errors.append(f"crop_keyframes[{i}]: times must increase")
        prev_t = t
    # Overlays / transitions: clip-relative.
    for field in ("overlays", "transitions"):
        for i, item in enumerate(blueprint.get(field, []) or []):
            _check_interval(errors, f"{field}[{i}]",
                            item.get("start_seconds"), item.get("end_seconds"),
                            clip_lo, clip_hi)
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="ClipForge timestamp validation")
    parser.add_argument("blueprint", help="editing blueprint JSON file")
    parser.add_argument("--duration", type=float, required=True,
                        help="source duration in seconds")
    parser.add_argument("--max-clip", type=float, default=180,
                        help="max clip duration in seconds (default 180)")
    parser.add_argument("--json", action="store_true",
                        help="print result as JSON")
    args = parser.parse_args(argv)

    try:
        blueprint = load_json(args.blueprint)
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    errors = validate_blueprint(blueprint, args.duration, args.max_clip)
    if args.json:
        print(json.dumps({"valid": not errors, "errors": errors}, indent=2))
    elif errors:
        print("INVALID blueprint:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("Blueprint timestamps are valid.")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
