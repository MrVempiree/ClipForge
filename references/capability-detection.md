# Capability Detection

How to find out what this machine can actually do before planning any
ClipForge work. Never assume a tool works because it is installed.

## Run the check first

```bash
python scripts/check_environment.py          # human-readable report
python scripts/check_environment.py --json   # JSON report
python scripts/check_environment.py --out report.json
```

Exit code 0 means the core is ready; 1 means it is not. Record the
report (or its `core_ready` value) with the run's outputs — later stages
must not claim a capability the report says is unavailable.

## Status meanings

Each capability is reported as one of:

- **Available** — found on PATH and its `--version` ran. The tool
  exists and answers.
- **Installed** — a Python module that imports. Importing is not proof
  it works on real media; it only proves it is present.
- **Installed-not-tested** — found, but `--version` (or the functional
  test) failed. Treat as unavailable until the failure is understood.
- **Tested** — actually executed on a real input. ffmpeg earns this by
  rendering one synthetic frame; that is the only status that proves
  rendering works.
- **Unavailable** — not found. Plan around it; do not silently skip the
  stage that needed it.

## What is checked

- **Core (required):** `ffmpeg` and `ffprobe`. Both must be
  Available/Tested, and ffmpeg's functional test must pass, or rendering
  and inspection cannot run. See `docs/installation.md`.
- **Optional tools:** `whisper` (transcription CLI), `yt-dlp` (direct
  media URL download), `scenedetect` (scene detection).
- **Optional Python modules:** `cv2` (OpenCV, frame analysis), `PIL`
  (Pillow, image handling), `whisper` / `faster_whisper`
  (transcription), `torch` (PyTorch — ML models, optional and heavy).
- **Storage:** free/total disk space, so a long render does not die
  halfway for lack of room.

## Rules

- **Installed is not tested.** A tool on PATH that fails `--version`
  is reported, not assumed working.
- **A missing optional capability changes the plan, not the truth.**
  No Whisper means asking the user for a transcript (see
  `references/transcription.md`); no scene detector means fixed-interval
  sampling — and the clip report must say so.
- **Re-run the check when the environment changes** (new machine, new
  virtualenv, after installing something). A stale report is worse than
  no report: it lets a later stage claim a capability that is gone.
- **Never claim a clip was rendered, transcribed, or inspected when the
  capability report says the tool for that step was unavailable.**
  Every finding is labelled VERIFIED, ESTIMATED, or UNVERIFIED.
