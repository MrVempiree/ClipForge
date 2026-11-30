# Final Inspection

1. **Technical validation** — `python scripts/validate_render.py clip.mp4
   --expected-duration <s> --expected-width <w> --expected-height <h>
   --expect-audio`. All hard gates must pass: file non-empty, decodes
   cleanly, correct dimensions/aspect, correct duration, audio present,
   correct codecs. Any failure blocks delivery.
2. **Visual inspection** — extract frames at the opening, first major
   caption, major edit boundaries, speaker changes, and ending
   (`scripts/extract_frames.py`); build a contact sheet
   (`scripts/create_contact_sheet.py`). Check: cut-off faces, headroom,
   subject drift, captions covering the subject, cropped-out objects,
   unsafe margins, unnatural crop movement.
3. **Audio inspection** — clipping, silence, loudness jumps, continuity,
   sync, music masking. Label subjective judgements ESTIMATED unless a
   measurement supports them.
4. **Editorial review** — watch/read the clip once: meaning preserved?
   Hook honest? Payoff present? If not, reject or send back to repair.
5. **Quality report** — write `schemas/quality-report.schema.json`:
   technical checks, visual/audio findings, editorial review, defects,
   verdict (approved / approved-with-notes / rejected).

A clip is delivered only when the quality report says approved (or
approved-with-notes, with the notes included in the delivery).
