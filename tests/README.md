# ClipForge Tests

Run the full suite from the repository root:

```bash
python -m unittest discover -s tests -v
```

Or run the one-command self-test (includes a real synthetic render):

```bash
python scripts/self_test.py
```

## Test levels

| File | Level | What it checks |
|---|---|---|
| `test_structure.py` | Static structure | Required files exist, no empty files |
| `test_metadata.py` | Metadata | SKILL.md frontmatter (name + description), README honesty |
| `test_schemas.py` | JSON Schema | All 5 schemas parse; sample blueprint satisfies its schema (subset validation, stdlib only) |
| `test_timestamps.py` | Timestamps | Valid/invalid blueprints, overlaps, bounds |
| `test_captions.py` | Captions | SRT parsing, overlaps, long lines, reading speed |
| `test_media_inspection.py` | Media inspection | ffprobe parsing on a synthetic video |
| `test_rendering.py` | Renderer integration | Real ffmpeg render of a synthetic clip + output validation |
| `test_quality_gates.py` | Quality gates | validate_render pass/fail behaviour |
| `test_failure_recovery.py` | Failure recovery | Invalid inputs fail cleanly; no silent success |
| `test_scenarios.md` | Agent workflow docs | Manual scenario checklist for the full workflow |

## Rules

- No test may claim a video was processed when none was.
- The synthetic render test uses a generated testsrc/sine video — it
  proves the rendering + validation path, not transcription or content
  understanding. The test names say so.
- Tests that need ffmpeg are skipped (not faked) when ffmpeg is absent.
- No network access in tests.
