#!/usr/bin/env python3
"""ClipForge capability detection.

Inspects the actual environment and reports, for each capability, whether
it is Available / Installed / Configured / Tested / Unavailable / Optional.
Installation is never treated as proof of functionality: ffmpeg/ffprobe are
actually executed; optional Python packages are import-checked only.

Usage:
    python scripts/check_environment.py [--json] [--out report.json]

Exit code 0 when the core capabilities (python, ffmpeg, ffprobe) are
present; 1 otherwise.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clipforge_common import env_info, run_command, save_json, tool_version  # noqa: E402


CORE_TOOLS = ("ffmpeg", "ffprobe")

OPTIONAL_TOOLS = (
    ("whisper", "transcription (OpenAI Whisper CLI)"),
    ("yt-dlp", "direct media URL download"),
    ("scenedetect", "scene detection"),
)

OPTIONAL_MODULES = (
    ("cv2", "OpenCV — frame analysis"),
    ("PIL", "Pillow — image handling"),
    ("whisper", "Whisper — transcription (Python package)"),
    ("faster_whisper", "faster-whisper — transcription"),
    ("torch", "PyTorch — ML models (optional, heavy)"),
)


def check_tool(name):
    """Check a command-line tool: installed, and actually executable."""
    path = shutil.which(name)
    if not path:
        return {"status": "unavailable", "detail": "not on PATH"}
    version = tool_version(name)
    if version is None:
        return {"status": "installed-not-tested",
                "detail": "found but --version failed"}
    return {"status": "available", "detail": version, "path": path}


def check_ffmpeg_functional():
    """Actually run ffmpeg on a 1-frame synthetic source. Proves it works."""
    try:
        rc, _, err = run_command(
            ["ffmpeg", "-hide_banner", "-loglevel", "error",
             "-f", "lavfi", "-i", "color=c=black:s=16x16:d=0.04",
             "-frames:v", "1", "-f", "null", "-"],
            timeout=30,
        )
    except Exception as exc:  # noqa: BLE001 - report, don't crash
        return {"status": "unavailable", "detail": f"functional test failed: {exc}"}
    if rc != 0:
        return {"status": "installed-not-tested",
                "detail": f"functional test exited {rc}: {err.strip()[:200]}"}
    return {"status": "tested", "detail": "rendered 1 synthetic frame OK"}


def check_module(name):
    spec = importlib.util.find_spec(name)
    if spec is None:
        return {"status": "unavailable", "detail": "not importable"}
    return {"status": "installed", "detail": f"importable ({spec.origin})"}


def disk_free_gb(path="."):
    try:
        total, _used, free = shutil.disk_usage(path)
        return round(free / (1024 ** 3), 2), round(total / (1024 ** 3), 2)
    except OSError:
        return None, None


def build_report():
    report = {
        "tool": "clipforge check_environment",
        "host": env_info(),
        "core": {},
        "optional_tools": {},
        "optional_modules": {},
        "storage": {},
    }
    for tool in CORE_TOOLS:
        report["core"][tool] = check_tool(tool)
    report["core"]["ffmpeg"]["functional"] = check_ffmpeg_functional()
    for tool, purpose in OPTIONAL_TOOLS:
        entry = check_tool(tool)
        entry["purpose"] = purpose
        report["optional_tools"][tool] = entry
    for module, purpose in OPTIONAL_MODULES:
        entry = check_module(module)
        entry["purpose"] = purpose
        report["optional_modules"][module] = entry
    free_gb, total_gb = disk_free_gb()
    report["storage"] = {"free_gb": free_gb, "total_gb": total_gb}
    core_ok = all(
        entry.get("status") in ("available", "tested")
        for entry in report["core"].values()
    ) and report["core"]["ffmpeg"]["functional"].get("status") == "tested"
    report["core_ready"] = core_ok
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description="ClipForge environment check")
    parser.add_argument("--json", action="store_true", help="print JSON report")
    parser.add_argument("--out", help="write JSON report to this path")
    args = parser.parse_args(argv)

    report = build_report()
    if args.out:
        save_json(report, args.out)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("ClipForge capability report")
        print(f"  Python {report['host']['python']} on "
              f"{report['host']['platform']} ({report['host']['machine']})")
        print(f"  CPUs: {report['host']['cpu_count']}  "
              f"Disk free: {report['storage']['free_gb']} GB")
        print("  Core:")
        for name, entry in report["core"].items():
            if name == "ffmpeg":
                print(f"    {name}: {entry['status']} — {entry['detail']}")
                print(f"      functional: "
                      f"{entry['functional']['status']} — "
                      f"{entry['functional']['detail']}")
            else:
                print(f"    {name}: {entry['status']} — {entry['detail']}")
        print("  Optional tools:")
        for name, entry in report["optional_tools"].items():
            print(f"    {name}: {entry['status']} ({entry['purpose']})")
        print("  Optional Python modules:")
        for name, entry in report["optional_modules"].items():
            print(f"    {name}: {entry['status']} ({entry['purpose']})")
        print(f"  Core ready: {'YES' if report['core_ready'] else 'NO'}")
        if not report["core_ready"]:
            print("  Install ffmpeg + ffprobe to enable rendering and "
                  "inspection. See docs/installation.md.")
    return 0 if report["core_ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
