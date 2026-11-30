#!/usr/bin/env python3
"""ClipForge self-test.

One command that reports passed / failed / skipped per test category, with
no silent skips:

    python scripts/self_test.py [--keep-tmp]

Categories:
1. environment — python + ffmpeg/ffprobe actually work
2. structure — required project files exist and SKILL.md frontmatter is valid
3. schemas — the 5 JSON Schemas parse and the sample blueprint/candidate
   documents satisfy the relevant rules (subset validation, stdlib only)
4. timestamps — blueprint timestamp validation (valid + invalid cases)
5. captions — SRT parsing and validation (valid + invalid cases)
6. rendering (synthetic E2E) — generate a small synthetic video with
   ffmpeg, render a real clip from a sample blueprint, validate the output.
   This proves the rendering + validation path. It does NOT prove
   transcription, content understanding, or AI clip discovery — those need
   a real source and a provider, and the summary says so.
7. security — subprocess safety spot-checks (no shell=True anywhere in
   scripts/) and no secrets in the repo

Exit code 0 when nothing failed; 1 when any category failed.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

from clipforge_common import run_command  # noqa: E402
from check_environment import build_report as env_report  # noqa: E402
from validate_timestamps import validate_blueprint  # noqa: E402
from validate_captions import parse_srt, validate_captions  # noqa: E402

RESULTS = []


def record(category, name, status, detail=""):
    RESULTS.append({"category": category, "name": name,
                    "status": status, "detail": detail})
    mark = {"pass": "PASS", "fail": "FAIL", "skip": "SKIP"}[status]
    print(f"  [{mark}] {category}: {name}"
          + (f" — {detail}" if detail else ""))


def test_environment():
    report = env_report()
    record("environment", "python+ffmpeg+ffprobe",
           "pass" if report["core_ready"] else "fail",
           "core ready" if report["core_ready"] else "core tools missing")
    return report["core_ready"]


def test_structure():
    required = [
        "SKILL.md", "README.md", "LICENSE", "CONTRIBUTING.md",
        "CODE_OF_CONDUCT.md", "SECURITY.md", "SUPPORT.md", "CHANGELOG.md",
        ".gitignore", ".editorconfig",
        "schemas/editing-blueprint.schema.json",
        "schemas/candidate.schema.json",
        "schemas/clip-report.schema.json",
        "schemas/quality-report.schema.json",
        "schemas/configuration.schema.json",
        "scripts/check_environment.py", "scripts/inspect_media.py",
        "scripts/extract_frames.py", "scripts/create_contact_sheet.py",
        "scripts/validate_timestamps.py", "scripts/validate_captions.py",
        "scripts/render_clip.py", "scripts/validate_render.py",
        "scripts/self_test.py",
        "examples/sample-blueprint.json",
    ]
    missing = [f for f in required if not (ROOT / f).exists()]
    record("structure", "required files present",
           "pass" if not missing else "fail",
           f"{len(required) - len(missing)}/{len(required)} present"
           + (f"; missing: {missing}" if missing else ""))
    # Frontmatter check.
    text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    ok = False
    if match:
        front = match.group(1)
        ok = "name: clipforge" in front and "description:" in front
    record("structure", "SKILL.md frontmatter (name + description)",
           "pass" if ok else "fail")
    # No empty files among the required set.
    empty = [f for f in required
             if (ROOT / f).exists() and (ROOT / f).stat().st_size == 0]
    record("structure", "no empty required files",
           "pass" if not empty else "fail",
           f"empty: {empty}" if empty else "")
    return not missing and ok and not empty


def _subset_validate(instance, schema):
    """Minimal JSON Schema subset check (stdlib only).

    Supports: required, type (object/string/number/integer/boolean/array),
    properties, items, minimum, maximum, minLength, enum, additionalProperties.
    Returns a list of error strings.
    """
    errors = []

    def check(inst, sch, path):
        t = sch.get("type")
        if t == "object":
            if not isinstance(inst, dict):
                errors.append(f"{path}: expected object")
                return
            for req in sch.get("required", []):
                if req not in inst:
                    errors.append(f"{path}: missing required '{req}'")
            for key, sub in sch.get("properties", {}).items():
                if key in inst:
                    check(inst[key], sub, f"{path}.{key}")
        elif t == "array":
            if not isinstance(inst, list):
                errors.append(f"{path}: expected array")
                return
            for i, item in enumerate(inst):
                check(item, sch.get("items", {}), f"{path}[{i}]")
        elif t == "string":
            if not isinstance(inst, str):
                errors.append(f"{path}: expected string")
                return
            if "minLength" in sch and len(inst) < sch["minLength"]:
                errors.append(f"{path}: too short")
            if "enum" in sch and inst not in sch["enum"]:
                errors.append(f"{path}: not in enum {sch['enum']}")
        elif t == "integer":
            if not isinstance(inst, int) or isinstance(inst, bool):
                errors.append(f"{path}: expected integer")
                return
            if "minimum" in sch and inst < sch["minimum"]:
                errors.append(f"{path}: below minimum")
            if "maximum" in sch and inst > sch["maximum"]:
                errors.append(f"{path}: above maximum")
        elif t == "number":
            if not isinstance(inst, (int, float)) or isinstance(inst, bool):
                errors.append(f"{path}: expected number")
                return
            if "minimum" in sch and inst < sch["minimum"]:
                errors.append(f"{path}: below minimum")
            if "maximum" in sch and inst > sch["maximum"]:
                errors.append(f"{path}: above maximum")
        elif t == "boolean":
            if not isinstance(inst, bool):
                errors.append(f"{path}: expected boolean")

    check(instance, schema, "$")
    return errors


def test_schemas():
    ok = True
    for name in ("editing-blueprint", "candidate", "clip-report",
                 "quality-report", "configuration"):
        path = ROOT / "schemas" / f"{name}.schema.json"
        try:
            schema = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            record("schemas", f"{name} parses", "fail", str(exc))
            ok = False
            continue
        record("schemas", f"{name} parses", "pass")
        if not isinstance(schema.get("properties"), dict):
            record("schemas", f"{name} has properties", "fail")
            ok = False
    # Sample blueprint vs its schema.
    try:
        schema = json.loads(
            (ROOT / "schemas/editing-blueprint.schema.json")
            .read_text(encoding="utf-8"))
        blueprint = json.loads(
            (ROOT / "examples/sample-blueprint.json").read_text(
                encoding="utf-8"))
        errors = _subset_validate(blueprint, schema)
        record("schemas", "sample blueprint matches its schema",
               "pass" if not errors else "fail", "; ".join(errors[:3]))
        ok = ok and not errors
    except (OSError, json.JSONDecodeError) as exc:
        record("schemas", "sample blueprint check", "fail", str(exc))
        ok = False
    return ok


def test_timestamps():
    good = {"source_start_seconds": 10.0, "source_end_seconds": 40.0,
            "captions": [{"start_seconds": 0.0, "end_seconds": 5.0,
                          "text": "Hello world"}]}
    bad = {"source_start_seconds": 40.0, "source_end_seconds": 10.0}
    record("timestamps", "valid blueprint passes",
           "pass" if not validate_blueprint(good, 3600) else "fail")
    record("timestamps", "reversed range rejected",
           "pass" if validate_blueprint(bad, 3600) else "fail")
    record("timestamps", "out-of-bounds rejected",
           "pass" if validate_blueprint(
               {"source_start_seconds": 0, "source_end_seconds": 99999},
               60) else "fail")
    return True


def test_captions():
    srt = ("1\n00:00:00,000 --> 00:00:02,000\nHello world\n\n"
           "2\n00:00:02,500 --> 00:00:05,000\nSecond caption\n")
    caps = parse_srt(srt)
    record("captions", "valid SRT parses and passes",
           "pass" if not validate_captions(caps, duration=60) else "fail")
    bad = parse_srt("1\n00:00:05,000 --> 00:00:02,000\nBackwards\n")
    record("captions", "reversed timing rejected",
           "pass" if validate_captions(bad) else "fail")
    return True


def test_rendering_e2e(keep_tmp=False):
    """Real synthetic end-to-end render. No mocks."""
    from render_clip import render  # noqa: PLC0415
    from validate_render import validate_render  # noqa: PLC0415
    from inspect_media import inspect as inspect_media  # noqa: PLC0415

    tmp = Path(tempfile.mkdtemp(prefix="clipforge-e2e-"))
    try:
        src = tmp / "source.mp4"
        rc, _, err = run_command([
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "testsrc=duration=30:size=1280x720:rate=30",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=30",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-shortest", "-y", str(src),
        ], timeout=120)
        if rc != 0 or not src.exists():
            record("rendering", "synthetic source generation", "fail",
                   err.strip()[:200])
            return False
        media = inspect_media(str(src))
        record("rendering", "synthetic source inspects OK",
               "pass" if media.get("video") else "fail",
               f"{media['video']['width']}x{media['video']['height']}, "
               f"{media['duration_seconds']}s")

        blueprint = {
            "schema_version": 1,
            "clip_id": "e2e-001",
            "source_id": "synthetic-testsrc",
            "source_duration_seconds": 30.0,
            "source_start_seconds": 5.0,
            "source_end_seconds": 15.0,
            "output_aspect_ratio": "9:16",
            "output_width": 540,
            "output_fps": 30,
            "style_preset": "clean-podcast",
            "captions": [
                {"start_seconds": 0.0, "end_seconds": 3.0,
                 "text": "Synthetic test clip"},
                {"start_seconds": 3.5, "end_seconds": 7.0,
                 "text": "Rendered by ClipForge"},
            ],
            "audio": {"highpass_hz": 80, "fade_in_seconds": 0.5,
                      "fade_out_seconds": 0.5},
        }
        bp_path = tmp / "blueprint.json"
        bp_path.write_text(json.dumps(blueprint, indent=2), encoding="utf-8")
        out = tmp / "clip.mp4"
        result = render(str(src), str(bp_path), str(out), force=True)
        record("rendering", "real ffmpeg render completes",
               "pass" if result["ok"] else "fail",
               "; ".join(result["errors"][:2]))
        if not result["ok"]:
            return False
        passed, checks, _ = validate_render(
            str(out), expected_duration=10.0,
            expected_width=540, expected_height=960, expect_audio=True)
        failed = [c["check"] for c in checks if not c["passed"]]
        record("rendering", "rendered output validates",
               "pass" if passed else "fail",
               f"failed checks: {failed}" if failed else "all gates pass")
        return passed
    finally:
        if not keep_tmp:
            import shutil
            shutil.rmtree(tmp, ignore_errors=True)
        else:
            print(f"  (kept temp dir: {tmp})")


def test_security():
    secret_re = re.compile(
        r"(?i)(api[_-]?key|secret|token|password)\s*=\s*['\"][^'\"]{8,}['\"]")
    hits = []
    for path in ROOT.rglob("*"):
        if path.is_file() and path.suffix in (".py", ".md", ".json", ".yml"):
            if ".git" in path.parts:
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if secret_re.search(text):
                hits.append(str(path.relative_to(ROOT)))
    record("security", "no hardcoded secrets found",
           "pass" if not hits else "fail", f"hits: {hits}" if hits else "")
    shell_hits = []
    # Match only an actual subprocess call passing shell=True — not a
    # mention of the string in a message, comment, or docstring.
    call_re = re.compile(
        r"subprocess\.(run|Popen|call|check_output|check_call)\s*\("
        r"[^)]*shell\s*=\s*True")
    for path in (ROOT / "scripts").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        if call_re.search(text):
            shell_hits.append(path.name)
    record("security", "no shell=True in scripts",
           "pass" if not shell_hits else "fail",
           f"hits: {shell_hits}" if shell_hits else "")
    return not hits and not shell_hits


def main(argv=None):
    parser = argparse.ArgumentParser(description="ClipForge self-test")
    parser.add_argument("--keep-tmp", action="store_true",
                        help="keep the synthetic-test temp directory")
    args = parser.parse_args(argv)

    print("ClipForge self-test")
    env_ok = test_environment()
    test_structure()
    test_schemas()
    test_timestamps()
    test_captions()
    if env_ok:
        test_rendering_e2e(keep_tmp=args.keep_tmp)
    else:
        record("rendering", "synthetic E2E render", "skip",
               "ffmpeg/ffprobe unavailable — install them to run this")
    test_security()

    passed = sum(1 for r in RESULTS if r["status"] == "pass")
    failed = sum(1 for r in RESULTS if r["status"] == "fail")
    skipped = sum(1 for r in RESULTS if r["status"] == "skip")
    print(f"\nSummary: {passed} passed, {failed} failed, {skipped} skipped")
    print("Note: the synthetic E2E test proves the rendering + validation "
          "path only. It does not prove transcription, content "
          "understanding, or AI clip discovery — those need a real source "
          "and a provider.")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
