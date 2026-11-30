# Installation

## Requirements

- **Python 3.9+** — check with `python --version`.
- **ffmpeg and ffprobe** — required for inspection, rendering, and
  validation. Check with `ffmpeg -version` and `ffprobe -version`.
- No other packages are needed: `scripts/` use only the Python standard
  library.

## Installing ffmpeg

| Platform | Command |
|---|---|
| Ubuntu / Debian | `sudo apt install ffmpeg` |
| macOS (Homebrew) | `brew install ffmpeg` |
| Windows (winget) | `winget install Gyan.FFmpeg` |
| Windows (chocolatey) | `choco install ffmpeg` |

After installing, confirm both tools are on your PATH and actually work:

```bash
python scripts/check_environment.py
```

It must report `Core ready: YES`. If not, it tells you what is missing.

## Installing the skill

**As an agent skill** — copy the `clipforge/` folder into your agent's
skills directory (the exact location depends on your agent environment;
see `docs/compatibility.md`). The skill loads from `SKILL.md`.

**As a local tool** — clone the repository and run the scripts directly:

```bash
git clone https://github.com/MrVempiree/ClipForge.git
cd ClipForge
python scripts/self_test.py
```

## Optional dependencies

| Capability | Tool | Required? |
|---|---|---|
| Transcription | Whisper / faster-whisper | No — user-supplied transcript works |
| Scene detection | PySceneDetect | No — interval sampling fallback |
| Frame analysis | OpenCV | No — ffmpeg frames + review |
| Vision | Any vision model | No — human review fallback |

Detect before installing: `check_environment.py` reports what is present.
Never install a heavy optional dependency for a job that does not need it.
