# Visual Inspection, Quality Control, and Quality Scoring

## A successful ffmpeg exit code is not proof of a good clip.

## Technical inspection (`scripts/validate_render.py`)

- File exists, non-zero size, media decodes without error
- Duration plausible vs expected; correct dimensions and aspect ratio
- Video and audio streams exist when expected; correct codec and format
- Frame rate appropriate; no obvious corruption

## Visual inspection

Where available: beginning/middle/ending frame extraction, contact sheets
(`scripts/create_contact_sheet.py`), scene-change analysis, black-frame and
freeze-frame detection, caption inspection, crop inspection, visual
continuity, face positioning. Do not rely on one thumbnail. Sample frames
around: clip opening, first major caption, major edit boundaries, speaker
changes, scene changes, ending. Use AI visual inspection when available;
when unavailable, report which checks were measurable and which require
human review.

## Audio inspection

Clipping, unwanted silence, loudness inconsistency, sudden volume jumps,
audio continuity, distortion, synchronisation, music masking. Do not claim
subjective audio quality was verified merely because audio exists.

## Quality scoring — two separate systems

**A. Editorial quality** (partly subjective): moment selection, story
completeness, context, hook, clarity, retention, originality, natural
pacing, visual suitability.

**B. Technical quality** (objective): file validity, duration, resolution,
frame rate, caption structure, audio stream, synchronisation, corruption,
rendering defects.

## Evidence labels

Every important finding is labelled:

- **VERIFIED** — supported by an actual inspection, test, or measurable result.
- **ESTIMATED** — an AI editorial judgement or approximate evaluation.
- **UNVERIFIED** — not inspected or not supported by sufficient evidence.

Never mix estimated and verified scores into one falsely precise number.

## Scorecard weights (internal evaluation, not engagement guarantees)

Moment selection 20, context preservation 15, editing and story 15, hook
and retention 10, caption accuracy and design 15, audio quality 10,
framing and composition 5, technical rendering 5, originality and
diversity 5.

Hard technical rejection gates stay separate from average scores: a clip
with corrupted output fails regardless of its editorial score; a clip with
misleading meaning is rejected regardless of its visual quality.
