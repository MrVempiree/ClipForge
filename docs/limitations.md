# Limitations

Honest limits of ClipForge v1.0.0. Nothing here is a hidden failure — it
is the boundary of what the skill can promise.

## What ClipForge does not contain

- **No AI model.** ClipForge orchestrates transcription, vision, and
  enhancement tools; it does not include them. If your environment has
  no transcription provider, the skill asks you for a transcript.
- **No video engine.** Rendering is ffmpeg. If ffmpeg is missing, the
  skill reports the capability as unavailable and does not fake a render.

## What depends on the environment

- Transcription accuracy, speaker diarization, face tracking, and visual
  understanding depend on the providers available to the agent. Results
  vary by provider and by source quality.
- AI visual inspection needs a vision model; without one, inspection is
  frame-based and the report says which checks were human-review items.

## What depends on the source

- ClipForge cannot recover detail that is not in the source. Bad audio,
  bad lighting, and low resolution stay bad — enhancement is conservative.
- A source with no strong moments produces few or zero clips. That is
  correct behaviour, not a bug.
- Variable-frame-rate sources need fps normalisation before frame-accurate
  edits; the skill warns about this during inspection.

## What is not demonstrated in this environment

- Real-source content understanding and AI clip discovery were not
  executed here: no authorised real source video was available, and no
  transcription/vision provider was installed. The synthetic end-to-end
  test proves the rendering + validation path only, and the self-test
  says so.
- Claude Code / Antigravity compatibility follows the shared `SKILL.md`
  convention but was not executed in those environments (best-effort).

## Other limits

- Rendering is CPU-based; long sources take time. Use the `low` resource
  profile and proxies for very long videos.
- Caption burn-in needs a font available to ffmpeg; the default is
  DejaVu. Custom fonts must be installed on the system.
- The skill is English-first in its documentation; transcription supports
  other languages when the provider does.
