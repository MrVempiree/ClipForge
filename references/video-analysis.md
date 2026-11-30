# Video Understanding: Transcription, Scenes, Audio, Context

## 8.1 Transcription intelligence

Orchestrate a speech-to-text provider when available (Whisper-compatible
preferred). Capture, where the provider supports it:

- Word-level timestamps; sentence segmentation; language detection
- Speaker diarization / speaker turns; punctuation correction
- Filler words, repetitions, speech pace, pause analysis
- Important phrase extraction; vocal-energy estimation

**Honesty rules:**

- Never silently turn uncertain speech into fabricated transcript text.
- Where confidence is low, mark the passage uncertain and use the audio
  for review.
- Do not claim word-level precision if only sentence-level timestamps exist.
- Record the provider, model, and language in the clip report.

If no transcription is available, ask the user for a transcript (or a
summary with timestamps). Do not proceed to clip discovery on guessed text.

## 8.2 Visual intelligence

Analyse with scene-aware sampling, not brute force:

- Scene changes and camera cuts (PySceneDetect when available; otherwise
  fixed-interval sampling)
- Face/subject positions, speaker tracking, visual continuity
- Slides, demonstrations, screen recordings, camera movement

Use `scripts/extract_frames.py` for targeted frames (openings, boundaries,
speaker changes, endings) and `scripts/create_contact_sheet.py` to scan a
whole clip's flow at a glance. For long videos, never decode and send every
frame to a model.

## 8.3 Audio intelligence

Analyse: background noise, hum, clicks, clipping, distortion, silence,
loudness variation, reverberation, speaker overlap, music interference.
Record findings in the analysis notes; they drive the audio-enhancement
choices in `references/audio-enhancement.md`.

## 8.4 Context intelligence

Build a coherent understanding, not a sentence list:

- Main topic, speaker intent, explanation structure, story progression
- Main argument and supporting points, important dependencies, conclusion
- Whether a moment requires earlier context to make sense

A candidate that needs context the clip cannot carry is rejected or
revised — see `references/editorial-review.md`.
