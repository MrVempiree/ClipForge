"""Quality-gate tests: validate_render pass/fail behaviour."""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from clipforge_common import run_command  # noqa: E402
from validate_render import validate_render  # noqa: E402

FFMPEG = shutil.which("ffmpeg") is not None


@unittest.skipUnless(FFMPEG, "ffmpeg not available")
class TestQualityGates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="clipforge-qc-test-"))
        cls.good = cls.tmp / "good.mp4"
        rc, _, err = run_command([
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "testsrc=duration=5:size=1080x1920:rate=30",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=5",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-shortest", "-y", str(cls.good),
        ], timeout=120)
        assert rc == 0, f"synthetic video generation failed: {err}"
        cls.empty = cls.tmp / "empty.mp4"
        cls.empty.write_bytes(b"")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_good_clip_passes(self):
        passed, checks, _ = validate_render(
            str(self.good), expected_duration=5.0,
            expected_width=1080, expected_height=1920, expect_audio=True)
        failed = [c for c in checks if not c["passed"]]
        self.assertTrue(passed, f"failed checks: {failed}")

    def test_wrong_dimensions_fail(self):
        passed, _, _ = validate_render(
            str(self.good), expected_width=720, expected_height=1280)
        self.assertFalse(passed)

    def test_wrong_duration_fails(self):
        passed, _, _ = validate_render(
            str(self.good), expected_duration=60.0)
        self.assertFalse(passed)

    def test_missing_file_raises(self):
        with self.assertRaises(FileNotFoundError):
            validate_render(str(self.tmp / "nope.mp4"))

    def test_empty_file_fails(self):
        passed, _, _ = validate_render(str(self.empty))
        self.assertFalse(passed)


if __name__ == "__main__":
    unittest.main()
