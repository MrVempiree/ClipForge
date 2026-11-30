# Usage

## Basic use (through an agent)

Give the agent a video and a plain request:

> "Turn this long video into the best possible Shorts. Use professional
> editing, modern captions, clean audio and excellent framing. I care
> about quality, not quantity."

The agent runs `workflows/complete-workflow.md` and delivers rendered
clips, each with a clip report and a quality report.

## Direct script use

```bash
# Check the environment
python scripts/check_environment.py

# Inspect a source
python scripts/inspect_media.py input.mp4

# Extract frames for visual review
python scripts/extract_frames.py input.mp4 --out frames/ --times 0.5,12.0,29.5
python scripts/create_contact_sheet.py frames/ --out sheet.png

# Validate a blueprint and its captions
python scripts/validate_timestamps.py blueprint.json --duration 3600
python scripts/validate_captions.py captions.srt --duration 60

# Render a clip from a blueprint
python scripts/render_clip.py input.mp4 blueprint.json --out output/clip-01.mp4

# Validate the rendered clip
python scripts/validate_render.py output/clip-01.mp4 \
  --expected-duration 30 --expected-width 1080 --expected-height 1920 --expect-audio

# Run the whole self-test (synthetic end-to-end render included)
python scripts/self_test.py
```

## Outputs

Per clip: `clip-01.mp4`, `clip-01.clip-report.json`,
`clip-01.quality-report.json`, optional `clip-01.srt` / `.vtt`.
Per run: a summary of candidates considered, rejected (with reasons),
selected, rendered, repaired, and delivered.

## Tips

- Start with the default workflow; only customise style/captions when the
  content asks for it.
- Keep `max_clips_per_source` low (default 5) — fewer, better clips.
- Always read the quality report before publishing a clip.
- If a clip fails QC twice, reject the candidate instead of forcing it.
