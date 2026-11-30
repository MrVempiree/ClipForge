"""Renderer integration tests: real ffmpeg render of a synthetic clip.

This proves the rendering + validation path on generated media. It does
NOT prove transcription, content understanding, or AI clip discovery.
"""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from clipforge_common import run_command  # noqa: E402
from render_clip import render, srt_from_blueprint  # noqa: E402
from validate_render import validate_render  # noqa: E402

FFMPEG = shutil.which("ffmpeg") is not None


def make_blueprint():
    return {
        "schema_version": 1, "clip_id": "test-001",
        "source_id": "synthetic-testsrc", "source_duration_seconds": 30.0,
        "source_start_seconds": 5.0, "source_end_seconds": 15.0,
        "output_aspect_ratio": "9:16", "output_width": 540,
        "output_fps": 30, "style_preset": "clean-podcast",
        "captions": [
            {"start_seconds": 0.0, "end_seconds": 3.0,
             "text": "Synthetic test clip"},
            {"start_seconds": 3.5, "end_seconds": 7.0,
             "text": "Rendered by ClipForge"},
        ],
        "audio": {"highpass_hz": 80, "fade_in_seconds": 0.5,
                  "fade_out_seconds": 0.5},
    }


@unittest.skipUnless(FFMPEG, "ffmpeg not available")
class TestRendering(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="clipforge-render-test-"))
        cls.src = cls.tmp / "source.mp4"
        rc, _, err = run_command([
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "testsrc=duration=30:size=1280x720:rate=30",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=30",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-shortest", "-y", str(cls.src),
        ], timeout=120)
        assert rc == 0, f"synthetic video generation failed: {err}"
        cls.bp_path = cls.tmp / "blueprint.json"
        cls.bp_path.write_text(json.dumps(make_blueprint(), indent=2),
                               encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_srt_generation(self):
        srt_path = self.tmp / "caps.srt"
        srt_from_blueprint(make_blueprint(), srt_path)
        text = srt_path.read_text(encoding="utf-8")
        self.assertIn("00:00:00,000 --> 00:00:03,000", text)
        self.assertIn("Synthetic test clip", text)

    def test_real_render_succeeds(self):
        out = self.tmp / "clip.mp4"
        result = render(str(self.src), str(self.bp_path), str(out),
                        force=True)
        self.assertTrue(result["ok"], f"render errors: {result['errors']}")
        self.assertTrue(out.exists())
        self.assertGreater(out.stat().st_size, 0)

    def test_rendered_output_validates(self):
        out = self.tmp / "clip2.mp4"
        result = render(str(self.src), str(self.bp_path), str(out),
                        force=True)
        self.assertTrue(result["ok"])
        passed, checks, _ = validate_render(
            str(out), expected_duration=10.0,
            expected_width=540, expected_height=960, expect_audio=True)
        failed = [c for c in checks if not c["passed"]]
        self.assertTrue(passed, f"failed checks: {failed}")

    def test_invalid_blueprint_refuses_to_render(self):
        bad = make_blueprint()
        bad["source_start_seconds"] = 25.0
        bad["source_end_seconds"] = 20.0
        bad_path = self.tmp / "bad.json"
        bad_path.write_text(json.dumps(bad), encoding="utf-8")
        result = render(str(self.src), str(bad_path),
                        str(self.tmp / "bad.mp4"), force=True)
        self.assertFalse(result["ok"])
        self.assertTrue(result["errors"])

    def test_existing_output_not_overwritten_without_force(self):
        out = self.tmp / "clip3.mp4"
        first = render(str(self.src), str(self.bp_path), str(out), force=True)
        self.assertTrue(first["ok"])
        second = render(str(self.src), str(self.bp_path), str(out),
                        force=False)
        self.assertFalse(second["ok"])
        self.assertTrue(any("already exists" in e
                            for e in second["errors"]))


if __name__ == "__main__":
    unittest.main()
