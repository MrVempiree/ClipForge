"""JSON Schema tests: all schemas parse; sample documents validate.

Uses a minimal subset validator (stdlib only) — the same one used by
scripts/self_test.py — because jsonschema is not a project dependency.
"""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from self_test import _subset_validate  # noqa: E402


class TestSchemas(unittest.TestCase):
    def _load(self, name):
        path = ROOT / "schemas" / f"{name}.schema.json"
        return json.loads(path.read_text(encoding="utf-8"))

    def test_all_schemas_parse_and_have_properties(self):
        for name in ("editing-blueprint", "candidate", "clip-report",
                     "quality-report", "configuration"):
            schema = self._load(name)
            self.assertIsInstance(schema.get("properties"), dict,
                                  f"{name}: missing properties")
            self.assertIn("$schema", schema)

    def test_sample_blueprint_validates(self):
        schema = self._load("editing-blueprint")
        blueprint = json.loads(
            (ROOT / "examples/sample-blueprint.json").read_text(
                encoding="utf-8"))
        errors = _subset_validate(blueprint, schema)
        self.assertEqual(errors, [], f"sample blueprint errors: {errors}")

    def test_blueprint_missing_required_fails(self):
        schema = self._load("editing-blueprint")
        errors = _subset_validate({"clip_id": "x"}, schema)
        self.assertTrue(any("missing required" in e for e in errors))

    def test_candidate_scores_bounded(self):
        schema = self._load("candidate")
        candidate = {
            "candidate_id": "c1", "source_id": "s.mp4",
            "source_start_seconds": 0, "source_end_seconds": 30,
            "scores": {"hook": 12, "value": 15, "narrative": 15,
                       "context": 15, "retention": 12, "payoff": 10,
                       "originality": 8, "visual": 5, "audio": 3,
                       "boundaries": 5},
            "evidence": ["transcript quote at 0:12"],
        }
        errors = _subset_validate(candidate, schema)
        self.assertEqual(errors, [], f"candidate errors: {errors}")

    def test_all_presets_are_valid_json(self):
        for path in (ROOT / "presets").glob("*.json"):
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertIsInstance(data, dict, f"{path.name} is not an object")


if __name__ == "__main__":
    unittest.main()
