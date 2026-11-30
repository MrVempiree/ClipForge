#!/usr/bin/env python3
"""ClipForge render validation.

Technically inspects a rendered clip and decides whether it passes the
hard quality gates. A successful ffmpeg exit code is NOT proof of a good
clip — this script checks the actual output:

- file exists and is non-empty
- media decodes without error (ffmpeg decode pass)
- duration is plausible vs the expected duration
- dimensions and aspect ratio match the blueprint
- video and audio streams exist when expected
- codec and container are correct
- frame rate is appropriate

Produces a quality-report-shaped JSON (see schemas/quality-report.schema.json).

Usage:
    python scripts/validate_render.py clip.mp4 --expected-duration 30 \
        --expected-width 1080 --expected-height 1920 [--expect-audio] [--json]

Exit code 0 when all hard gates pass; 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clipforge_common import run_command, save_json, validate_path  # noqa: E402
from inspect_media import inspect as inspect_media  # noqa: E402


def decode_check(path):
    """Decode the whole file; return (ok, error_text)."""
    rc, _, err = run_command([
        "ffmpeg", "-hide_banner", "-v", "error",
        "-i", str(path), "-f", "null", "-",
    ], timeout=600)
    return rc == 0, err.strip()[:500]


def validate_render(path, expected_duration=None, expected_width=None,
                    expected_height=None, expect_audio=True,
                    duration_tolerance=0.5):
    """Validate a rendered clip. Returns (passed, checks list, media dict)."""
    checks = []

    def add(name, passed, detail=""):
        checks.append({"check": name, "passed": bool(passed),
                       "detail": detail})
        return bool(passed)

    resolved = validate_path(path, must_exist=True)
    add("file_exists", True, str(resolved))
    size = resolved.stat().st_size
    add("file_nonempty", size > 0, f"{size} bytes")
    if size == 0:
        return False, checks, {}

    try:
        media = inspect_media(str(resolved))
    except RuntimeError as exc:
        add("media_probe", False, str(exc))
        return False, checks, {}
    add("media_probe", True, "ffprobe OK")

    video = media.get("video")
    add("video_stream", video is not None,
        video["codec"] if video else "missing")
    if video is None:
        return False, checks, media
    add("video_codec", video["codec"] in ("h264", "hevc", "vp9", "av1"),
        video["codec"])
    if expected_width is not None:
        add("width", video["width"] == expected_width,
            f"{video['width']} vs {expected_width}")
    if expected_height is not None:
        add("height", video["height"] == expected_height,
            f"{video['height']} vs {expected_height}")
    if expected_width and expected_height:
        expected_ar = expected_width / expected_height
        actual_ar = (video["width"] / video["height"]
                     if video["height"] else 0)
        add("aspect_ratio", abs(actual_ar - expected_ar) < 0.02,
            f"{actual_ar:.3f} vs {expected_ar:.3f}")
    fps = video.get("fps") or 0
    add("frame_rate", 20 <= fps <= 60, f"{fps} fps")
    if expected_duration is not None:
        actual = media.get("duration_seconds") or 0
        add("duration", abs(actual - expected_duration) <= duration_tolerance,
            f"{actual}s vs {expected_duration}s")

    audios = media.get("audio", [])
    if expect_audio:
        add("audio_stream", len(audios) > 0,
            audios[0]["codec"] if audios else "missing")
        if audios:
            add("audio_codec", audios[0]["codec"] in ("aac", "mp3", "opus"),
                audios[0]["codec"])
    else:
        add("audio_stream", True, "not required")

    decodes, err = decode_check(resolved)
    add("decodes_cleanly", decodes, err or "no decode errors")

    passed = all(c["passed"] for c in checks)
    return passed, checks, media


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="ClipForge render validation")
    parser.add_argument("clip", help="rendered clip to validate")
    parser.add_argument("--expected-duration", type=float,
                        help="expected duration in seconds")
    parser.add_argument("--expected-width", type=int)
    parser.add_argument("--expected-height", type=int)
    parser.add_argument("--expect-audio", action="store_true",
                        help="require an audio stream")
    parser.add_argument("--out", help="write quality-report JSON here")
    parser.add_argument("--json", action="store_true",
                        help="print result as JSON")
    args = parser.parse_args(argv)

    try:
        passed, checks, media = validate_render(
            args.clip,
            expected_duration=args.expected_duration,
            expected_width=args.expected_width,
            expected_height=args.expected_height,
            expect_audio=args.expect_audio,
        )
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    report = {
        "tool": "clipforge validate_render",
        "file": str(Path(args.clip).expanduser().resolve()),
        "passed": passed,
        "checks": checks,
        "media": media,
    }
    if args.out:
        save_json(report, args.out)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for check in checks:
            mark = "PASS" if check["passed"] else "FAIL"
            print(f"  [{mark}] {check['check']}: {check['detail']}")
        print("RESULT:", "PASS" if passed else "FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
