"""Timestamp validation tests."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from validate_timestamps import validate_blueprint  # noqa: E402


def blueprint(**overrides):
    base = {"source_start_seconds": 10.0, "source_end_seconds": 40.0,
            "captions": [{"start_seconds": 0.0, "end_seconds": 5.0,
                          "text": "Hello world"}]}
    base.update(overrides)
    return base


class TestTimestamps(unittest.TestCase):
    def test_valid_blueprint(self):
        self.assertEqual(validate_blueprint(blueprint(), 3600), [])

    def test_reversed_range(self):
        errors = validate_blueprint(blueprint(source_start_seconds=40.0,
                                              source_end_seconds=10.0), 3600)
        self.assertTrue(errors)

    def test_out_of_source_bounds(self):
        errors = validate_blueprint(
            blueprint(source_start_seconds=0, source_end_seconds=99999), 60)
        self.assertTrue(errors)

    def test_negative_start(self):
        errors = validate_blueprint(
            blueprint(source_start_seconds=-5.0), 3600)
        self.assertTrue(errors)

    def test_clip_too_long(self):
        errors = validate_blueprint(
            blueprint(source_start_seconds=0, source_end_seconds=400),
            3600, max_clip_seconds=180)
        self.assertTrue(any("exceeds max" in e for e in errors))

    def test_caption_outside_clip(self):
        errors = validate_blueprint(blueprint(captions=[
            {"start_seconds": 25.0, "end_seconds": 35.0, "text": "Late"}]),
            3600)
        self.assertTrue(errors)

    def test_caption_overlap_rejected(self):
        errors = validate_blueprint(blueprint(captions=[
            {"start_seconds": 0.0, "end_seconds": 5.0, "text": "One"},
            {"start_seconds": 4.0, "end_seconds": 8.0, "text": "Two"}]),
            3600)
        self.assertTrue(any("overlap" in e for e in errors))

    def test_empty_caption_text_rejected(self):
        errors = validate_blueprint(blueprint(captions=[
            {"start_seconds": 0.0, "end_seconds": 5.0, "text": "  "}]),
            3600)
        self.assertTrue(errors)

    def test_crop_keyframes_must_increase(self):
        errors = validate_blueprint(blueprint(crop_keyframes=[
            {"time_seconds": 20.0, "x": 0.5, "y": 0.5},
            {"time_seconds": 15.0, "x": 0.5, "y": 0.5}]), 3600)
        self.assertTrue(errors)


if __name__ == "__main__":
    unittest.main()
