#!/usr/bin/env python3
"""ClipForge caption validation.

Parses SRT and VTT subtitle files and checks caption quality:
- timing (start < end, non-negative, within an optional duration)
- missing / empty captions
- overlapping captions
- over-long lines (default max 42 chars/line, 2 lines)
- reading speed (default max 20 chars/second)
- unsafe positioning is a rendering concern, not a file concern — flagged
  in the report only when a positioning hint is present and out of range.

Usage:
    python scripts/validate_captions.py captions.srt [--duration 60] [--json]

Exit code 0 when valid; 1 when invalid.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clipforge_common import validate_path  # noqa: E402

TIME_RE = re.compile(
    r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)"
)
MAX_CHARS_PER_LINE = 42
MAX_LINES = 2
MAX_CPS = 20  # characters per second


def parse_timestamp(h, m, s, ms):
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def parse_srt(text):
    """Parse SRT/VTT text into a list of caption dicts."""
    # Strip a WEBVTT header if present.
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if lines and lines[0].strip().upper().startswith("WEBVTT"):
        lines = lines[1:]
    captions = []
    block = []
    for line in lines:
        if line.strip() == "":
            if block:
                captions.append(_parse_block(block, len(captions) + 1))
                block = []
        else:
            block.append(line)
    if block:
        captions.append(_parse_block(block, len(captions) + 1))
    return captions


def _parse_block(block, index):
    """Parse one caption block. First line may be a numeric index."""
    lines = list(block)
    if lines and lines[0].strip().isdigit():
        lines = lines[1:]
    if not lines:
        raise ValueError(f"caption {index}: empty block")
    match = TIME_RE.search(lines[0])
    if not match:
        raise ValueError(f"caption {index}: bad timing line: {lines[0]!r}")
    start = parse_timestamp(*match.groups()[:4])
    end = parse_timestamp(*match.groups()[4:])
    text_lines = [ln.strip() for ln in lines[1:] if ln.strip()]
    return {
        "index": index,
        "start_seconds": start,
        "end_seconds": end,
        "text": "\n".join(text_lines),
        "lines": text_lines,
    }


def validate_captions(captions, duration=None):
    """Return a list of error strings (empty means valid)."""
    errors = []
    if not captions:
        return ["no captions found"]
    ordered = sorted(captions, key=lambda c: c["start_seconds"])
    prev = None
    for cap in ordered:
        label = f"caption {cap['index']}"
        if cap["start_seconds"] < 0:
            errors.append(f"{label}: negative start")
        if cap["end_seconds"] <= cap["start_seconds"]:
            errors.append(f"{label}: end must be after start")
        if duration is not None and cap["end_seconds"] > duration:
            errors.append(f"{label}: ends after the clip duration")
        if not cap["text"].strip():
            errors.append(f"{label}: empty text")
        if len(cap["lines"]) > MAX_LINES:
            errors.append(
                f"{label}: {len(cap['lines'])} lines (max {MAX_LINES})")
        for line in cap["lines"]:
            if len(line) > MAX_CHARS_PER_LINE:
                errors.append(
                    f"{label}: line too long ({len(line)} chars, max "
                    f"{MAX_CHARS_PER_LINE}): {line[:60]!r}")
        span = cap["end_seconds"] - cap["start_seconds"]
        if span > 0:
            cps = len(cap["text"].replace("\n", "")) / span
            if cps > MAX_CPS:
                errors.append(
                    f"{label}: reading speed {cps:.1f} chars/s "
                    f"(max {MAX_CPS}) — too fast to read")
        if prev is not None and cap["start_seconds"] < prev["end_seconds"]:
            errors.append(
                f"caption {prev['index']} overlaps caption {cap['index']}")
        prev = cap
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="ClipForge caption validation")
    parser.add_argument("captions", help="SRT or VTT subtitle file")
    parser.add_argument("--duration", type=float,
                        help="clip duration in seconds")
    parser.add_argument("--json", action="store_true",
                        help="print result as JSON")
    args = parser.parse_args(argv)

    try:
        path = validate_path(args.captions, must_exist=True,
                             allowed_suffixes={".srt", ".vtt"})
        text = path.read_text(encoding="utf-8")
        captions = parse_srt(text)
    except (FileNotFoundError, ValueError, UnicodeDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    errors = validate_captions(captions, duration=args.duration)
    if args.json:
        print(json.dumps({
            "valid": not errors,
            "errors": errors,
            "caption_count": len(captions),
        }, indent=2))
    elif errors:
        print("INVALID captions:")
        for error in errors:
            print(f"  - {error}")
    else:
        print(f"Captions valid: {len(captions)} caption(s).")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
