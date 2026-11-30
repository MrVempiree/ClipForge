# Complete Workflow — Long Video to Short Clips

The default end-to-end workflow. Follow it in order; do not skip stages
to save time. Document any stage you simplify, with the reason, in the
clip report.

## 1. Capability check

Run `python scripts/check_environment.py`. Record the report. If ffmpeg or
ffprobe is missing, stop and tell the user how to install them
(`docs/installation.md`). Note optional capabilities (transcription,
vision) as available / unavailable / untested.

## 2. Source validation

Classify the source (`references/source-ingestion.md`). Local file,
upload, direct media URL, official API, auth-required, unsupported,
restricted, invalid. Respect permissions and terms. If access fails,
explain why and offer the local-file alternative.

## 3. Media inspection

Run `python scripts/inspect_media.py <source>`. Record duration, codecs,
resolution, fps, audio. Reject invalid metadata before planning.

## 4. Video understanding

Transcription (word timestamps where available), scene analysis,
audio analysis, context mapping (`references/video-analysis.md`). Use
scene-aware sampling and contact sheets — never every frame.

## 5. Candidate discovery

Layered discovery (`references/clip-discovery.md`): understanding →
moments → segmentation → story analysis → quality evaluation →
redundancy removal → editorial selection.

## 6. Editorial review

Score each candidate (10 criteria, 100 points). Apply the mandatory
rejection gates. Record rejection reasons. Select only the strongest.

## 7. Editing blueprint

One validated blueprint per selected clip
(`schemas/editing-blueprint.schema.json`). Validate timestamps
(`scripts/validate_timestamps.py`) and captions
(`scripts/validate_captions.py`).

## 8. Production

Render with `scripts/render_clip.py` (`references/rendering.md`):
trim → crop/scale → burn subtitles → audio filters → MP4/H.264/AAC.

## 9. Final inspection

Run `scripts/validate_render.py`, inspect frames (opening, first caption,
boundaries, speaker changes, ending), check audio, then editorial review
(`references/quality-control.md`).

## 10. Self-repair (bounded)

If a defect is found, classify it, change a parameter, re-render,
re-inspect. Max 2 attempts per clip by default
(`references/self-repair.md`).

## 11. Delivery

Per clip: rendered MP4, `clip-report.json`, `quality-report.json`, optional
SRT/VTT. Plus a run summary: candidates considered, rejected (with
reasons), selected, rendered, repaired, delivered — with evidence labels
(VERIFIED / ESTIMATED / UNVERIFIED).
