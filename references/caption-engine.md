# Caption Engine and Caption Design

## Transcription to captions

- Word timestamps where available; phrase timestamps; sentence
  reconstruction; punctuation; speaker labels when necessary.
- Multiple languages where supported; uncertain-word identification.
- Do not claim exact transcription accuracy without a reference transcript
  or verification.

## Caption presets (real specifications in `presets/`)

1. **Clean Minimal** (`clean-minimal-captions.json`) — white text, thin
   outline, no background. Default for speech-heavy clips.
2. **Modern Kinetic** (`modern-captions.json`) — bold, word-pop highlight.
3. **Cinematic** (`cinematic-captions.json`) — restrained, elegant, fade.
4. High-Energy, 5. Educational, 6. Podcast Professional, 7. Bold Emphasis,
   8. Minimal White — variations of the above three families; pick by
   content, not by fashion. See `docs/configuration.md` for the mapping.

Typography: font family, weight, size, color, highlight color, outline,
shadow, background, alignment, positioning, line spacing, letter spacing,
animation, word emphasis. Use legally distributable or system-provided
fonts only (e.g. DejaVu). Never bundle unlicensed commercial fonts.

## Caption intelligence

Group captions by speech pace, sentence boundaries, word count, reading
speed, screen width, content emphasis, and language. Avoid highlighting
every word — highlight selectively. Support word-level and phrase-level
animation, selective pop, controlled emphasis, and static captions. Motion
must never compromise readability.

## Positioning

Respect safe margins, subject/face position, important visual content, and
platform interface areas. Use dynamic positioning only where reliable.

## Caption quality validation

Run `scripts/validate_captions.py` on every SRT/VTT before rendering.
Checks: timing, missing/empty captions, overlaps, long lines (max 42
chars/line, 2 lines), reading speed (max 20 chars/second), tiny text, bad
line breaks, unsafe positioning hints, poor contrast, encoding problems,
text outside the frame. Export SRT and VTT where appropriate.
