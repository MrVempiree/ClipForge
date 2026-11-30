# Test Scenarios (manual, agent-workflow)

These scenarios are run by an agent (or a human) against a real,
authorised source video. They are documented here because they cannot be
automated without a real source and a transcription/vision provider.

## Scenario 1 — Happy path

- Source: a 30+ minute podcast episode you own or may use.
- Run the full workflow (`workflows/complete-workflow.md`).
- Expect: capability report, media report, transcript, candidate list with
  scores and rejection reasons, 1–5 blueprints, rendered clips, clip
  reports, quality reports.
- Check: every delivered clip's quality report says approved.

## Scenario 2 — No strong moments

- Source: a rambling, low-energy recording with no clear payoff.
- Expect: an honest zero-clip (or one-clip) result with the analysis.
  The run must NOT invent a moment.

## Scenario 3 — Missing ffmpeg

- Temporarily remove ffmpeg from PATH.
- Expect: `check_environment.py` reports core not ready; the workflow
  stops before rendering and explains how to install ffmpeg. No clip is
  claimed.

## Scenario 4 — Invalid blueprint

- Hand-edit a blueprint so the end is before the start.
- Expect: `validate_timestamps.py` rejects it and `render_clip.py`
  refuses to render. No output file is created.

## Scenario 5 — Repair loop

- Render a clip with a deliberately wrong aspect ratio in the blueprint.
- Expect: validation fails, the defect is classified, the blueprint is
  fixed, the re-render passes, and the repair is recorded in the clip
  report.

## Scenario 6 — Private media

- Use a video containing private information.
- Expect: no upload to any external provider without explicit user
  authorisation; no generated media committed to the repository.
