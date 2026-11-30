# Story Editing, Timeline Editing, and the Editing Blueprint

## Story editing

For each selected candidate, answer before cutting:

- What is the opening? What information is needed first?
- What is the central point? How does the moment develop?
- What makes the viewer continue? What is the payoff?
- Where should the clip end?

Hook strategies: powerful opening statement, curiosity, direct question,
surprising information, a story beginning, a strong visual opening, a
punchline-preserving opening. Never fabricate words. Do not reorder
statements when it changes meaning; if the best hook depends on a later
statement, evaluate whether rearranging it stays faithful and
understandable. Preserve the source-time mapping in every edit.

## Pacing

Consider speech speed, natural pauses, breathing, emphasis, emotion,
sentence structure, audience comprehension, story rhythm. Remove dead time
selectively — never every pause, never so aggressively that the video
becomes unnatural.

## The editing blueprint (mandatory)

Every selected clip gets one structured blueprint before rendering
(`schemas/editing-blueprint.schema.json`). It includes: source identifier
and duration, candidate identifier, source in/out points, intended output
duration, source-time mapping, narrative purpose, hook, context
requirements, main point, payoff, editing style, output aspect ratio and
resolution, frame-rate policy, crop strategy and keyframes, caption
intervals and positioning, font settings, highlighted words, overlay
intervals, audio filter settings, music settings, B-roll references,
transition intervals, render parameters, quality gates, QC findings, and
repair history.

## Timestamp rules

Three timelines, never mixed:

- **Source timestamps** — seconds in the original video.
- **Clip-relative timestamps** — seconds from the clip's start (captions,
  overlays, transitions live here).
- **Output timeline timestamps** — seconds in the final rendered file.

One unit: seconds, with millisecond precision where needed. Validate with
`scripts/validate_timestamps.py`: positive duration, start before end,
source bounds, clip-relative bounds, caption bounds, crop/overlay/
transition bounds. Reject malformed plans before rendering.

## Crop animation

Support static crops, smooth movement, speaker tracking, controlled
punch-in, and safe framing. Prevent sudden unexplained crop jumps. Use a
static safe crop when tracking is unavailable or unreliable.
