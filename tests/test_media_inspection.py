"""Media inspection tests on a synthetic video (ffmpeg required)."""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from clipforge_common import run_command  # noqa: E402
from inspect_media import inspect as inspect_media  # noqa: E402

FFMPEG = shutil.which("ffmpeg") is not None


@unittest.skipUnless(FFMPEG, "ffmpeg not available")
class TestMediaInspection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="clipforge-media-test-"))
        cls.src = cls.tmp / "source.mp4"
        rc, _, err = run_command([
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "testsrc=duration=10:size=1280x720:rate=30",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=10",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-shortest", "-y", str(cls.src),
        ], timeout=120)
        assert rc == 0, f"synthetic video generation failed: {err}"

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_inspect_reports_video(self):
        report = inspect_media(str(self.src))
        self.assertEqual(report["video"]["codec"], "h264")
        self.assertEqual(report["video"]["width"], 1280)
        self.assertEqual(report["video"]["height"], 720)
        self.assertAlmostEqual(report["duration_seconds"], 10.0, delta=0.5)

    def test_inspect_reports_audio(self):
        report = inspect_media(str(self.src))
        self.assertEqual(len(report["audio"]), 1)
        self.assertEqual(report["audio"][0]["codec"], "aac")

    def test_inspect_missing_file_raises(self):
        with self.assertRaises(FileNotFoundError):
            inspect_media(str(self.tmp / "nope.mp4"))

    def test_report_is_json_serialisable(self):
        report = inspect_media(str(self.src))
        json.dumps(report)


if __name__ == "__main__":
    unittest.main()
