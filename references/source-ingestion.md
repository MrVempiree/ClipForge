# Source Ingestion and Media Validation

## Source classes

Classify every source before touching it:

1. **Direct media URL** — a URL that returns media bytes (mp4, mov, webm…).
2. **Official API source** — an authorised API (e.g. a platform's own API).
3. **Accessible authorised source** — public page with an authorised download.
4. **Authentication-required source** — needs a login the user must provide.
5. **Unsupported platform URL** — a platform ClipForge cannot ingest
   (e.g. a watch page with no authorised download path).
6. **Restricted or private source** — private, paywalled, or DRM-protected.
7. **Invalid source** — unreachable, wrong type, or corrupt.
8. **User-upload alternative required** — ask the user to upload the file.

## Rules

- Respect source permissions, copyright, privacy, and platform terms.
- Never bypass DRM, paywalls, account restrictions, or access controls.
- Providing a link does not grant permission to access restricted media.
- Never upload private media to an external AI provider without the user's
  explicit authorisation.
- When access fails, explain why in plain language and offer the local-file
  or authorised-access alternative. Never retry a forbidden source.

## Media inspection

Run `scripts/inspect_media.py` before any expensive processing. Inspect:

- Duration, file size, container, codec
- Resolution, aspect ratio, frame rate, pixel format
- Audio streams: codec, channels, sample rate
- Missing or damaged streams, variable frame rate

Reject invalid metadata before planning. Warnings that block planning:

- No video stream, or zero duration → stop, explain, ask for another source.
- No audio stream → captions/audio work is limited; note it in the report.
- Possible VFR (avg fps ≠ r_frame fps) → normalise with an `fps` filter
  before frame-accurate edits.

The inspection output is a machine-readable media report (JSON). Keep it
with the run's outputs.
