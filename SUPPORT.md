# Support

## Getting help

- **Bugs and feature requests:** open a GitHub issue in this repository
  using the bug report or feature request template. Include the ClipForge
  version, your Python and ffmpeg versions (`python --version`,
  `ffmpeg -version`), the command you ran, and the full error output.
- **Questions about usage:** open a GitHub issue labelled `question`, or
  start a discussion if discussions are enabled.
- **Security issues:** do **not** open a public issue. See `SECURITY.md`
  and email mrvempiree@gmail.com.

## Before asking

1. Run `python scripts/check_environment.py` and include its output.
2. Run `python scripts/self_test.py` and include its summary.
3. Check `docs/troubleshooting.md` — most common failures (missing ffmpeg,
   unsupported codec, subtitle path issues) are covered there.
4. Check the existing issues to see whether your problem is already known.

## What support covers

- The skill instructions, scripts, schemas, presets, and documentation in
  this repository.
- Bugs in the rendering and validation pipeline on supported environments
  (Python 3.9+, ffmpeg/ffprobe on PATH).

## What support does not cover

- Transcription, vision, or enhancement providers (third-party services).
- Editing advice for a specific video — that is the agent's job when it runs
  the skill, not a support ticket.
- Recovery of lost or overwritten media. ClipForge never overwrites user
  files without explicit permission; keep backups of your sources.
