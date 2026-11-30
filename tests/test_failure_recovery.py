"""Failure-recovery tests: invalid inputs fail cleanly, never silently."""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from render_clip import render  # noqa: E402
from validate_render import validate_render  # noqa: E402

FFMPEG = shutil.which("ffmpeg") is not None


class TestFailureRecovery(unittest.TestCase):
    def test_render_missing_source_fails_cleanly(self):
        tmp = Path(tempfile.mkdtemp(prefix="clipforge-fail-"))
        try:
            bp = tmp / "bp.json"
            bp.write_text(json.dumps({
                "source_start_seconds": 0, "source_end_seconds": 5,
            }), encoding="utf-8")
            result = render(str(tmp / "missing.mp4"), str(bp),
                            str(tmp / "out.mp4"), force=True)
            self.assertFalse(result["ok"])
            self.assertTrue(result["errors"])
            self.assertFalse((tmp / "out.mp4").exists())
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_render_malformed_blueprint_fails_cleanly(self):
        tmp = Path(tempfile.mkdtemp(prefix="clipforge-fail-"))
        try:
            bad = tmp / "bad.json"
            bad.write_text("{not json", encoding="utf-8")
            result = render(str(tmp / "x.mp4"), str(bad),
                            str(tmp / "out.mp4"), force=True)
            self.assertFalse(result["ok"])
            self.assertTrue(result["errors"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_validate_render_missing_file_raises(self):
        with self.assertRaises(FileNotFoundError):
            validate_render("/nonexistent/clip.mp4")

    @unittest.skipUnless(FFMPEG, "ffmpeg not available")
    def test_corrupt_video_fails_validation(self):
        tmp = Path(tempfile.mkdtemp(prefix="clipforge-fail-"))
        try:
            corrupt = tmp / "corrupt.mp4"
            corrupt.write_bytes(b"this is not a video file" * 100)
            passed, _, _ = validate_render(str(corrupt))
            self.assertFalse(passed)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
