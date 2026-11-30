# Dependencies

## Core (required)

| Dependency | Version | Purpose |
|---|---|---|
| Python | 3.9+ | All scripts |
| ffmpeg | any recent | Rendering, frame extraction, contact sheets, decode checks |
| ffprobe | ships with ffmpeg | Media inspection and render validation |

`scripts/` use **only the Python standard library** — no pip packages are
required to run the skill.

## Optional (detected at runtime, never bundled)

| Capability | Tool | Notes |
|---|---|---|
| Transcription | Whisper / faster-whisper | Word timestamps preferred |
| Scene detection | PySceneDetect | Falls back to interval sampling |
| Frame analysis | OpenCV | Falls back to ffmpeg frames + review |
| Vision | Any vision model | Falls back to human review |
| Audio enhancement | External services | ffmpeg filters are the default |

## Development (for contributors)

- `unittest` (stdlib) — the test suite: `python -m unittest discover -s tests -v`
- No linters are required, but keep the code 4-space indented and
  `shell=True`-free.

## Licence notes

- ffmpeg/ffprobe: LGPL/GPL depending on build — use your distro's build.
- Fonts: use system-provided or freely licensed fonts (e.g. DejaVu).
  Never bundle unlicensed commercial fonts.
- No dependency in this project is paid or requires an account to run the
  core pipeline.
