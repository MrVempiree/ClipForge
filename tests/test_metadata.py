"""Metadata tests: SKILL.md frontmatter and README honesty."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class TestMetadata(unittest.TestCase):
    def test_skill_frontmatter(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
        self.assertIsNotNone(match, "SKILL.md must start with YAML frontmatter")
        front = match.group(1)
        self.assertIn("name: clipforge", front)
        self.assertIn("description:", front)
        self.assertIn(
            "Quality-first AI agent skill for intelligent long-form "
            "to short-form video clipping",
            front)

    def test_skill_body_has_workflow(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for heading in ("Core workflow", "Mandatory decision rules",
                        "Failure handling", "Quality control"):
            self.assertIn(heading, text)

    def test_readme_has_no_fake_claims(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        for banned in ("millions of users", "guaranteed", "100% accurate",
                       "best in the world"):
            self.assertNotIn(banned.lower(), text.lower(),
                             f"README must not claim: {banned}")
        self.assertIn("Verified feature status", text)

    def test_license_is_mit(self):
        text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("MIT License", text)
        self.assertIn("Lavish Gangwar", text)


if __name__ == "__main__":
    unittest.main()
