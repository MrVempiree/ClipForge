"""Static structure tests: required files exist and none are empty."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED = [
    "SKILL.md", "README.md", "LICENSE", "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md", "SECURITY.md", "SUPPORT.md", "CHANGELOG.md",
    ".gitignore", ".editorconfig",
    "schemas/editing-blueprint.schema.json",
    "schemas/candidate.schema.json",
    "schemas/clip-report.schema.json",
    "schemas/quality-report.schema.json",
    "schemas/configuration.schema.json",
    "scripts/clipforge_common.py",
    "scripts/check_environment.py", "scripts/inspect_media.py",
    "scripts/extract_frames.py", "scripts/create_contact_sheet.py",
    "scripts/validate_timestamps.py", "scripts/validate_captions.py",
    "scripts/render_clip.py", "scripts/validate_render.py",
    "scripts/self_test.py",
    "presets/clean-podcast.json", "presets/cinematic-storytelling.json",
    "presets/educational-dynamic.json", "presets/entertainment.json",
    "presets/debate-interview.json",
    "presets/clean-minimal-captions.json", "presets/modern-captions.json",
    "presets/cinematic-captions.json",
    "references/capability-detection.md",
    "references/transcription.md",
    "references/editorial-review.md",
    "examples/sample-blueprint.json",
    "examples/podcast.md", "examples/education.md",
    "examples/interview.md", "examples/storytelling.md",
    "tests/README.md",
    ".github/workflows/validate.yml",
]


class TestStructure(unittest.TestCase):
    def test_required_files_exist(self):
        missing = [f for f in REQUIRED if not (ROOT / f).exists()]
        self.assertEqual(missing, [], f"missing files: {missing}")

    def test_no_empty_required_files(self):
        empty = [f for f in REQUIRED
                 if (ROOT / f).exists() and (ROOT / f).stat().st_size == 0]
        self.assertEqual(empty, [], f"empty files: {empty}")

    def test_no_generated_media_committed(self):
        media = [p for p in ROOT.rglob("*")
                 if p.is_file() and p.suffix.lower() in
                 (".mp4", ".mov", ".mkv", ".wav", ".mp3")]
        self.assertEqual(media, [], f"generated media in repo: {media}")

    def test_workflows_and_references_present(self):
        self.assertTrue((ROOT / "workflows").is_dir())
        self.assertTrue((ROOT / "references").is_dir())
        self.assertGreaterEqual(
            len(list((ROOT / "workflows").glob("*.md"))), 8)
        self.assertGreaterEqual(
            len(list((ROOT / "references").glob("*.md"))), 10)

    def test_skill_referenced_files_exist(self):
        # Regression: SKILL.md used to reference three files that did not
        # exist (references/capability-detection.md, transcription.md,
        # editorial-review.md), and the old >=10-files count could not
        # catch it. Every references/*.md named in SKILL.md must exist
        # on disk — and the three named above are asserted explicitly.
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        referenced = sorted(set(re.findall(r"references/[A-Za-z0-9_.\-]+\.md", skill)))
        self.assertGreater(len(referenced), 0, "SKILL.md names no reference files")
        missing = [f for f in referenced if not (ROOT / f).exists()]
        self.assertEqual(missing, [], f"files referenced by SKILL.md are missing: {missing}")
        for name in (
            "references/capability-detection.md",
            "references/transcription.md",
            "references/editorial-review.md",
        ):
            path = ROOT / name
            self.assertTrue(path.is_file(), f"{name} is missing")
            self.assertGreater(path.stat().st_size, 0, f"{name} is empty")


if __name__ == "__main__":
    unittest.main()
