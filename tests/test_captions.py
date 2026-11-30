"""Caption validation tests."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from validate_captions import parse_srt, validate_captions  # noqa: E402

GOOD_SRT = ("1\n00:00:00,000 --> 00:00:02,000\nHello world\n\n"
            "2\n00:00:02,500 --> 00:00:05,000\nSecond caption\n")


class TestCaptions(unittest.TestCase):
    def test_valid_srt_passes(self):
        caps = parse_srt(GOOD_SRT)
        self.assertEqual(len(caps), 2)
        self.assertEqual(validate_captions(caps, duration=60), [])

    def test_vtt_header_stripped(self):
        vtt = "WEBVTT\n\n" + GOOD_SRT
        caps = parse_srt(vtt)
        self.assertEqual(len(caps), 2)

    def test_reversed_timing_rejected(self):
        caps = parse_srt("1\n00:00:05,000 --> 00:00:02,000\nBackwards\n")
        self.assertTrue(validate_captions(caps))

    def test_overlap_rejected(self):
        caps = parse_srt(
            "1\n00:00:00,000 --> 00:00:03,000\nOne\n\n"
            "2\n00:00:02,000 --> 00:00:04,000\nTwo\n")
        errors = validate_captions(caps)
        self.assertTrue(any("overlap" in e for e in errors))

    def test_empty_caption_rejected(self):
        caps = [{"index": 1, "start_seconds": 0.0, "end_seconds": 2.0,
                 "text": "", "lines": []}]
        self.assertTrue(validate_captions(caps))

    def test_long_line_rejected(self):
        caps = [{"index": 1, "start_seconds": 0.0, "end_seconds": 5.0,
                 "text": "x" * 60, "lines": ["x" * 60]}]
        errors = validate_captions(caps)
        self.assertTrue(any("too long" in e for e in errors))

    def test_too_fast_reading_rejected(self):
        caps = [{"index": 1, "start_seconds": 0.0, "end_seconds": 1.0,
                 "text": "a" * 50, "lines": ["a" * 50]}]
        errors = validate_captions(caps)
        self.assertTrue(any("too fast" in e for e in errors))

    def test_no_captions_rejected(self):
        self.assertTrue(validate_captions([]))

    def test_bad_timing_line_raises(self):
        with self.assertRaises(ValueError):
            parse_srt("1\nnot a timing line\nHello\n")


if __name__ == "__main__":
    unittest.main()
