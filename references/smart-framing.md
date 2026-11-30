# Smart Framing

Supported outputs: 9:16 vertical (default 1080×1920), 16:9 horizontal,
1:1 square, configurable dimensions. The default is not a mandatory
assumption — pick the aspect the destination needs.

## Framing capabilities

- Main subject detection, face tracking, active-speaker analysis
- Headroom, eye-line, positioning, motion tracking
- Multi-person layouts, landscape-to-portrait reframing
- Background fills, split screens, picture-in-picture

## Smart crop decisions

Choose between: static crop, speaker-following crop, multi-person
framing, blurred background fill, split screen, alternative composition.
Never force a portrait crop when it damages the scene. When in doubt,
prefer a safe, stable, centered composition.

## Framing validation

Inspect actual output frames for:

- Cut-off faces, missing headroom, subject drifting out of frame
- Captions covering the subject, important objects cropped out
- Unsafe platform UI margins, unnatural crop movement

Use `scripts/extract_frames.py` at the clip opening, first major caption,
major edit boundaries, speaker changes, and ending. If automatic framing
is uncertain, prefer a safe stable composition and note it in the quality
report (ESTIMATED, not VERIFIED).
