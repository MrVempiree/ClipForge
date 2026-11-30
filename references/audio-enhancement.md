# Audio Enhancement

## Analysis first

Identify before processing: background noise, hum, clicks and pops,
distortion, clipping, reverberation, loudness inconsistencies, speaker
overlap, music interference. The analysis drives the chain — never apply
the same aggressive chain to every source.

## Processing options (ffmpeg filters, conservative by default)

- Noise reduction / voice isolation (only when noise is actually present)
- High-pass filter when appropriate (default 80 Hz removes rumble)
- Equalization, compression, loudness management (`loudnorm`, default
  target −16 LUFS for short-form speech), peak management
- Music ducking under speech, fade-in / fade-out, sync correction

Use an adaptive chain. Do not apply aggressive filters to every source.

## Preserve the natural voice

- Preserve identity. Avoid metallic artifacts, excessive denoising,
  unnatural compression, cutting natural speech, unnecessary pitch changes.
- **Never replace original speech with a synthetic voice.** Synthetic
  voice replacement is not enhancement and must never be presented as such.

## Audio validation

Inspect: speech intelligibility, peak levels, loudness, clipping, sudden
level changes, music balance, audio continuity, synchronisation. Use
configurable platform-oriented loudness settings instead of one universal
target. Do not claim subjective audio quality was verified merely because
an audio stream exists — label it ESTIMATED unless a listening check or
loudness measurement supports it.
