# Architecture and Capability Detection

## Architecture

ClipForge is a skill, not an application. Three layers:

- **A. The skill** (`SKILL.md`, `references/`, `workflows/`) — instructions,
  reasoning, editorial decisions, quality standards. This is the product.
- **B. Supporting utilities** (`scripts/`) — concrete, testable tasks:
  media inspection, frame extraction, timestamp/caption validation, real
  ffmpeg rendering, render validation, self-test. Stdlib-only Python.
- **C. External capabilities** — transcription providers, vision models,
  enhancement services. Detected and orchestrated when available; never
  bundled, never assumed.

Progressive disclosure: `SKILL.md` explains what to do and when to load each
reference. Detailed rules load only when required. Never load the whole
reference tree into a single turn.

## Capability detection

Before executing, run `scripts/check_environment.py` and record a capability
report. For each capability, distinguish:

| Label | Meaning |
|---|---|
| Available | Present on PATH / importable |
| Installed | Present but not yet executed |
| Configured | Credentials/settings present (never log them) |
| Tested | Actually executed and produced correct output |
| Unavailable | Not present |
| Optional | Nice to have, not required |
| Requires external credentials | Needs user-provided keys |

**Rules:**

- Installation is never proof of functionality. ffmpeg is only "tested"
  after it renders one synthetic frame; ffprobe only after it probes a file.
- Do not assume shell access, a GPU, paid API access, or unlimited disk.
- Do not assume all tools can process large files — check duration and size
  first, use proxies for long sources.
- CPU count, memory, and free disk go in the capability report; pick a
  resource profile (`low` / `balanced` / `high-quality`) from actual
  resources, not from optimism.

## Tool selection

| Need | Preferred | Fallback |
|---|---|---|
| Media inspection | ffprobe | ffmpeg `-i` parse (lossy, last resort) |
| Rendering | ffmpeg | Report unsupported — never fake it |
| Transcription | Whisper-compatible | User-supplied transcript |
| Scene detection | PySceneDetect | Fixed-interval sampling + contact sheet |
| Frame analysis | OpenCV / vision model | ffmpeg frame extraction + human review |
| Subtitles | ASS/SRT burn-in | SRT/VTT sidecar only |
| Audio | ffmpeg filters | Report as unprocessed |

Prefer stable, well-supported tools. Do not introduce overlapping
dependencies for the same simple function. If a preferred method is
unavailable: compatible tool → another validated method → lower-resource
workflow → ask the user for input → clearly report the capability as
unsupported. Never fabricate successful processing.
