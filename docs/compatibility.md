# Compatibility

## Verified

- **Any agent environment with Python 3.9+ and ffmpeg/ffprobe on the
  command line.** Tested on Linux (ffmpeg 8.1.2, Python 3.12) with
  `python scripts/self_test.py` — including a real synthetic end-to-end
  render. Scripts use only the Python standard library, so there is
  nothing else to install.

## Best-effort / unverified

- **Claude Code and other skill-loading environments** that support a
  `SKILL.md` with YAML frontmatter. ClipForge follows that shared
  convention (name + description frontmatter, progressive reference
  loading), but no Claude-specific integration was executed in this
  environment. Compatibility is therefore **best-effort, not verified**.
  Do not claim more.
- **Google Antigravity and similar environments** — same status: the
  skill is written to the common convention, not tested there.

## Platform notes

- ffmpeg/ffprobe are required; the skill detects them and reports
  honestly when they are missing.
- Transcription, diarization, face tracking, and vision depend on the
  providers available in the agent's environment. The skill detects and
  reports them; it does not bundle them.
- No GPU is required. Rendering is CPU-based through ffmpeg.

## Installation per environment

Copy the `clipforge/` folder into the environment's skills directory
(the location varies by agent; consult that agent's documentation), or
clone the repository and run the scripts directly — see
`docs/installation.md`.
