# Clip Production

1. **Blueprint** — write one editing blueprint per selected clip
   (`schemas/editing-blueprint.schema.json`): source in/out, hook,
   context, main point, payoff, style preset, aspect ratio, crop
   keyframes, caption intervals, audio filters, render parameters.
2. **Validate** — `python scripts/validate_timestamps.py blueprint.json
   --duration <source seconds>` and
   `python scripts/validate_captions.py` on the generated SRT. Fix
   errors before rendering; never render an invalid blueprint.
3. **Style** — pick the preset from the content
   (`references/visual-enhancement.md`): clean-podcast,
   cinematic-storytelling, educational-dynamic, entertainment,
   debate-interview, tutorial-demonstration, news-commentary. Pick the
   caption design from `presets/`.
4. **Render** — `python scripts/render_clip.py <source> blueprint.json
   --out output/clip-01.mp4`. The pipeline: trim → crop/scale → burn
   subtitles → audio filters → MP4/H.264/AAC → inspect output.
   Never overwrite an existing file without `--force` / permission.
5. **Record** — write the clip report (`schemas/clip-report.schema.json`):
   output file, dimensions, duration, editorial score, evidence labels,
   shortcuts taken, repair history.

Outcome: rendered clip(s) + clip report(s).
