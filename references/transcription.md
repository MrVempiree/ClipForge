# Transcription

How ClipForge turns spoken audio into a timestamped transcript that the
rest of the workflow can trust. ClipForge contains no transcription model
of its own — it orchestrates a provider the user has, or uses a transcript
the user supplies.

## Providers

Configured under `transcription` in `schemas/configuration.schema.json`:

- **`whisper`** — the OpenAI Whisper CLI (local).
- **`faster-whisper`** — the faster-whisper Python package (local).
- **`whisper-api`** — a hosted Whisper-compatible API. This uploads
  audio to a third party: only with the user's explicit authorisation,
  and never for private media without it.
- **`user-supplied`** — the user provides a transcript (file or text).
- **`none`** (default) — no provider. Ask the user for a transcript;
  do not invent one and do not proceed as if transcription happened.

Which provider is available is a capability question first: run
`scripts/check_environment.py` and read its report (see
`references/capability-detection.md`). Whisper CLI / faster-whisper
show up there as optional tools/modules.

## What a good transcript captures

- **Word timestamps where available** (`word_timestamps: true`, the
  default). Word timings are what let candidate discovery cut on exact
  speech boundaries and let captions sync to the spoken word.
- **Language** — a BCP-47 code (`en`, `hi`, `es`, …); empty means
  auto-detect. Record the detected language; do not guess it later.
- **Speaker turns** — who is speaking, when a speaker changes.
  Diarization quality depends on the provider; label it ESTIMATED
  unless verified.
- **Punctuation and sentence boundaries** — needed for caption grouping
  and for reading a candidate's meaning (see
  `references/editorial-review.md`).

## Rules

- **Never fabricate transcript text.** If a passage is low-confidence,
  mark it low-confidence and keep the provider's wording; do not smooth
  it into something the speaker did not say.
- **Never claim exact accuracy without a reference transcript or
  verification.** A transcript is evidence, not ground truth, until
  checked against the audio.
- **Word timestamps are preferred, not guaranteed.** If the provider
  cannot give them, fall back to phrase/sentence timings and say so in
  the run's evidence — caption sync and cut precision both depend on it.
- **No provider, no transcript, no guessing.** If no provider is
  available and the user cannot supply a transcript, stop the
  understanding stage and say so. Candidate discovery without a
  transcript is guesswork, and ClipForge does not guess.
- **Keep the transcript with the run's outputs**, alongside the scene
  list, audio notes, and understanding summary. Every later decision —
  candidate scores, blueprint context, hook wording — must cite it.
