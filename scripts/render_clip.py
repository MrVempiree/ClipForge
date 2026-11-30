#!/usr/bin/env python3
"""ClipForge real rendering pipeline.

Takes a validated source video and a validated editing blueprint and renders
a real clip with ffmpeg:

    validate blueprint -> trim -> crop/scale -> burn subtitles ->
    audio filters -> MP4/H.264/AAC out -> inspect output

All subprocess calls use argument arrays (no shell). Input paths are
validated; numeric blueprint values are range-checked; the output is never
written over an existing file without --force.

Usage:
    python scripts/render_clip.py source.mp4 blueprint.json --out clip.mp4 [--force] [--json]

Exit code 0 when the render and the output inspection both pass;
1 on validation/render/inspection failure.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clipforge_common import (  # noqa: E402
    ffmpeg_escape, load_json, run_command, save_json, validate_path,
)
from validate_timestamps import validate_blueprint  # noqa: E402
from inspect_media import inspect as inspect_media  # noqa: E402

VIDEO_SUFFIXES = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"}

# Aspect-ratio targets: (width, height). The blueprint may override width.
ASPECT_TARGETS = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
}


def srt_from_blueprint(blueprint, path):
    """Write the blueprint's caption intervals as an SRT file."""
    def fmt(seconds):
        ms = int(round(seconds * 1000))
        h, rem = divmod(ms, 3_600_000)
        m, rem = divmod(rem, 60_000)
        s, ms = divmod(rem, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    lines = []
    for i, cap in enumerate(blueprint.get("captions", []) or [], start=1):
        lines.append(str(i))
        lines.append(
            f"{fmt(cap['start_seconds'])} --> {fmt(cap['end_seconds'])}")
        lines.append(cap["text"])
        lines.append("")
    Path(path).write_text("\n".join(lines), encoding="utf-8")
    return str(path)


def build_video_filter(blueprint, srt_path):
    """Build the ffmpeg video filter chain for one clip."""
    aspect = blueprint.get("output_aspect_ratio", "9:16")
    width, height = ASPECT_TARGETS.get(
        aspect, ASPECT_TARGETS["9:16"])
    if blueprint.get("output_width"):
        width = int(blueprint["output_width"])
        height = int(round(width * int(aspect.split(":")[1])
                           / int(aspect.split(":")[0])))

    crop = blueprint.get("crop") or {}
    crop_mode = crop.get("mode", "center")
    # Center-crop the source to the target aspect, then scale. This is the
    # safe default: no face is cut by an aggressive side crop.
    filters = [
        f"crop=ih*{width}/{height}:ih" if crop_mode in ("center", "static")
        else f"crop=ih*{width}/{height}:ih",
        f"scale={width}:{height}",
        "setsar=1",
    ]
    # Optional gentle punch-in (zoom) when the blueprint requests it.
    if crop.get("punch_in"):
        zoom = float(crop.get("punch_in_zoom", 1.1))
        if not 1.0 <= zoom <= 1.5:
            raise ValueError("punch_in_zoom must be between 1.0 and 1.5")
        filters.append(f"scale={width * zoom:.0f}:{height * zoom:.0f},"
                       f"crop={width}:{height}")
    # Optional visual finishing (conservative, source-aware).
    visual = blueprint.get("visual") or {}
    if visual.get("eq_brightness") is not None:
        filters.append(f"eq=brightness={float(visual['eq_brightness']):.3f}")
    if visual.get("unsharp"):
        filters.append("unsharp=5:5:0.5:5:5:0.0")
    filters.append(f"fps={blueprint.get('output_fps', 30)}")
    if srt_path:
        style = blueprint.get("caption_style") or {}
        force_style = ""
        if style.get("font_size"):
            force_style += f"FontSize={int(style['font_size'])},"
        if style.get("primary_color"):
            force_style += f"PrimaryColour={style['primary_color']},"
        if style.get("outline"):
            force_style += f"Outline={float(style['outline'])},"
        if style.get("bold"):
            force_style += "Bold=1,"
        if force_style:
            force_style = f":force_style='{force_style.rstrip(',')}'"
        filters.append(
            f"subtitles={ffmpeg_escape(srt_path)}{force_style}")
    filters.append("format=yuv420p")
    return ",".join(filters)


def build_audio_filter(blueprint):
    """Build the ffmpeg audio filter chain (conservative by default)."""
    audio = blueprint.get("audio") or {}
    filters = []
    if audio.get("highpass_hz"):
        filters.append(f"highpass=f={int(audio['highpass_hz'])}")
    if audio.get("loudnorm"):
        # Single-pass loudnorm; target is configurable, -16 LUFS default
        # for short-form speech.
        target = float(audio.get("loudnorm_target_lufs", -16))
        filters.append(f"loudnorm=I={target}:TP=-1.5:LRA=11")
    if audio.get("volume_db"):
        filters.append(f"volume={float(audio['volume_db'])}dB")
    if audio.get("fade_in_seconds"):
        filters.append(f"afade=t=in:st=0:d={float(audio['fade_in_seconds'])}")
    if audio.get("fade_out_seconds"):
        dur = float(blueprint["source_end_seconds"]
                    - blueprint["source_start_seconds"])
        filters.append(
            f"afade=t=out:st={dur - float(audio['fade_out_seconds']):.3f}"
            f":d={float(audio['fade_out_seconds'])}")
    return ",".join(filters) if filters else None


def render(source, blueprint_path, out_path, force=False):
    """Render one clip. Returns a result dict (never raises on render fail)."""
    result = {"ok": False, "errors": [], "output": None}
    try:
        src = validate_path(source, must_exist=True,
                            allowed_suffixes=VIDEO_SUFFIXES)
        blueprint = load_json(blueprint_path)
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as exc:
        result["errors"].append(str(exc))
        return result

    out = Path(out_path).expanduser().resolve()
    if out.exists() and not force:
        result["errors"].append(
            f"output already exists: {out} (use --force to overwrite)")
        return result
    out.parent.mkdir(parents=True, exist_ok=True)

    try:
        media = inspect_media(str(src))
    except RuntimeError as exc:
        result["errors"].append(str(exc))
        return result
    duration = media.get("duration_seconds")
    if not duration:
        result["errors"].append("source duration unknown — cannot validate")
        return result

    errors = validate_blueprint(blueprint, duration)
    if errors:
        result["errors"].extend(errors)
        return result

    start = float(blueprint["source_start_seconds"])
    end = float(blueprint["source_end_seconds"])
    clip_duration = end - start

    srt_path = None
    if blueprint.get("captions"):
        srt_path = str(out.with_suffix(".srt"))
        srt_from_blueprint(blueprint, srt_path)

    try:
        video_filter = build_video_filter(blueprint, srt_path)
        audio_filter = build_audio_filter(blueprint)
    except ValueError as exc:
        result["errors"].append(str(exc))
        return result

    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error",
        "-ss", f"{start:.3f}", "-i", str(src),
        "-t", f"{clip_duration:.3f}",
        "-vf", video_filter,
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p",
    ]
    if audio_filter:
        cmd += ["-af", audio_filter]
    cmd += [
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        "-y", str(out),
    ]
    rc, _out, err = run_command(cmd, timeout=1800)
    if rc != 0:
        result["errors"].append(f"ffmpeg exited {rc}: {err.strip()[:800]}")
        return result
    if not out.exists() or out.stat().st_size == 0:
        result["errors"].append("ffmpeg produced no output file")
        return result

    # Inspect the rendered output.
    try:
        rendered = inspect_media(str(out))
    except RuntimeError as exc:
        result["errors"].append(f"output inspection failed: {exc}")
        return result
    expected_w, expected_h = ASPECT_TARGETS.get(
        blueprint.get("output_aspect_ratio", "9:16"), (1080, 1920))
    if blueprint.get("output_width"):
        expected_w = int(blueprint["output_width"])
    if rendered.get("video") is None:
        result["errors"].append("rendered output has no video stream")
        return result
    if rendered["video"]["width"] != expected_w:
        result["errors"].append(
            f"rendered width {rendered['video']['width']} != {expected_w}")
    rendered_dur = rendered.get("duration_seconds") or 0
    if abs(rendered_dur - clip_duration) > 0.5:
        result["errors"].append(
            f"rendered duration {rendered_dur}s != expected {clip_duration}s")

    result["ok"] = not result["errors"]
    result["output"] = str(out)
    result["rendered"] = rendered
    result["srt"] = srt_path
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description="ClipForge rendering")
    parser.add_argument("source", help="source video file")
    parser.add_argument("blueprint", help="editing blueprint JSON file")
    parser.add_argument("--out", required=True, help="output MP4 path")
    parser.add_argument("--force", action="store_true",
                        help="overwrite an existing output file")
    parser.add_argument("--json", action="store_true",
                        help="print result as JSON")
    args = parser.parse_args(argv)

    result = render(args.source, args.blueprint, args.out, force=args.force)
    if args.json:
        print(json.dumps(result, indent=2, default=str))
    elif result["ok"]:
        print(f"Rendered OK: {result['output']}")
        if result.get("rendered", {}).get("video"):
            v = result["rendered"]["video"]
            print(f"  {v['width']}x{v['height']} "
                  f"{result['rendered']['duration_seconds']}s {v['codec']}")
    else:
        print("Render FAILED:")
        for error in result["errors"]:
            print(f"  - {error}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
