# ClipForge by MrVempiree — Long-Form Video to Short-Form Clips

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)
![Tests: 49/49](https://img.shields.io/badge/tests-49%2F49%20passing-brightgreen.svg)
![Self-test: 20/20](https://img.shields.io/badge/self--test-20%2F20%20passing-brightgreen.svg)
![ffmpeg](https://img.shields.io/badge/rendering-real%20ffmpeg-orange.svg)

ClipForge by **Lavish Gangwar** — Cybersecurity Engineer · GitHub [@MrVempiree](https://github.com/MrVempiree) · [Portfolio](https://mrvempiree.github.io/portfolio/) · mrvempiree@gmail.com

**Quality-first AI agent skill for intelligent long-form to short-form video clipping, professional editing, captions, audio enhancement and automated quality control.**

Turn a long video into the **best** possible Shorts — not the **most** Shorts. ClipForge behaves like a professional AI video editor, content analyst, story editor and quality-control specialist working together. It understands the whole source, finds genuinely valuable moments, rejects weak and repetitive candidates, edits with a validated blueprint, renders with real ffmpeg, inspects the output, repairs defects, and delivers only clips that pass the quality gates.

> **Quality over quantity.** If the original video has no strong moments, ClipForge produces fewer clips — or none — and says so. It never invents interesting moments.

---

## Table of contents

- [What is ClipForge?](#what-is-clipforge)
- [Why ClipForge?](#why-clipforge)
- [Features](#features)
- [How it works](#how-it-works)
- [Quick start](#quick-start)
- [Usage](#usage)
- [Presets](#presets)
- [Scripts](#scripts)
- [Schemas and outputs](#schemas-and-outputs)
- [Testing](#testing)
- [Project structure](#project-structure)
- [Requirements](#requirements)
- [Limitations](#limitations)
- [Privacy and security](#privacy-and-security)
- [Contributing](#contributing)
- [Licence](#licence)

---

## What is ClipForge?

ClipForge is an **AI agent skill**: a complete, portable instruction + tooling pack that teaches an AI agent (Claude Code, or any agent that loads `SKILL.md`) how to convert a long-form video — a podcast, interview, webinar, talk, or lecture — into short vertical clips for Shorts, Reels and TikTok.

It is **not** a video editor app and **not** an AI model. It is a professional workflow plus real, runnable tooling:

- a **skill definition** (`SKILL.md`) with activation conditions, an 11-stage workflow, mandatory editorial rules and quality gates;
- a **real rendering pipeline** (`scripts/render_clip.py`) built on ffmpeg: validate blueprint → trim → crop/scale → burn subtitles → audio filters → MP4/H.264/AAC;
- **9 runnable Python utilities** (standard library only — no extra packages to install);
- **5 JSON Schemas** that validate every blueprint, candidate, report and config before anything renders;
- **8 presets** (5 editing styles + 3 caption designs);
- **8 step-by-step workflows**, **16 reference guides**, **5 worked examples** and **7 docs pages**.

The deliverable for every run is one or more rendered vertical clips (1080×1920 by default), each backed by an editing blueprint, a clip report and a quality report.

## Why ClipForge?

Automatic clip generators optimise for **volume**: they cut at every pause, slap on captions, and ship ten near-identical clips. The result looks automated and performs badly.

ClipForge optimises for the opposite:

- **Fewer clips, each one a complete story** — a real hook, real context, a real payoff.
- **Editorial scoring, not random cuts** — every candidate is scored on a 100-point model (Hook 12, Information/entertainment value 15, Narrative completeness 15, Context/clarity 15, Retention 12, Payoff 10, Originality 8, Visual 5, Audio 3, Natural boundaries 5) and must pass mandatory **rejection gates**. A candidate that changes the speaker’s meaning, lacks context, has a misleading hook, is repetitive, or ends without a payoff is rejected.
- **Real rendering, not a mock** — clips are rendered with ffmpeg and then inspected frame by frame. A clip with corrupted output or misleading meaning fails regardless of its editorial score.
- **Bounded self-repair** — when a defect is found, ClipForge classifies it, changes a parameter, re-renders and re-inspects (max 2 repair attempts per clip). It never repeats a failed render unchanged.
- **Honest reporting** — every claim is labelled **VERIFIED** (measured), **ESTIMATED** (editorial judgement) or **UNVERIFIED** (not inspected). Nothing is claimed that was not measured.

## Features

- 🎬 **Intelligent clip discovery** — layered discovery: full-source understanding → moments → segmentation → story analysis → quality evaluation → redundancy removal → editorial selection.
- ✂️ **Validated editing blueprints** — one JSON blueprint per clip (source in/out points, hook, context, main point, payoff, style, aspect ratio, crop keyframes, caption intervals, audio filters, render parameters), validated against a schema before rendering.
- 🖼️ **Smart framing** — 9:16 / 16:9 / 1:1, speaker-aware crop keyframes, safe-area aware.
- 💬 **Caption engine** — 3 caption designs, word-level timing support, SRT/VTT validation before burn-in.
- 🔊 **Audio enhancement** — loudness normalisation, noise handling and filters via ffmpeg, configured per blueprint.
- ✅ **Quality control + self-repair** — technical validation (ffprobe), frame inspection (beginning / middle / end + edit boundaries), audio checks, editorial review, bounded repair.
- 🔒 **Privacy-first** — media stays local unless you explicitly authorise an external provider. No DRM/paywall bypass, ever.
- 🧪 **Tested for real** — self-test renders an actual synthetic clip end-to-end; unit suite covers the pipeline. See [Testing](#testing).

## Verified feature status

| Capability | Status |
|---|---|
| Media inspection (ffprobe) | Implemented and tested |
| Editing blueprint validation | Implemented and tested |
| Timestamp validation | Implemented and tested |
| Caption validation (SRT/VTT) | Implemented and tested |
| Frame extraction + contact sheets | Implemented and tested |
| Real ffmpeg rendering (trim/crop/scale/subtitles/audio) | Implemented and tested (synthetic end-to-end) |
| Render validation (ffprobe-based) | Implemented and tested |
| Self-test runner | Implemented and tested |
| Editorial scoring + rejection gates | Implemented as workflow rules (editorial judgement, ESTIMATED) |
| Transcription (Whisper etc.) | Environment-dependent — detected, not bundled |
| Speaker diarization, face tracking, AI vision | Environment-dependent — orchestrated when available, not bundled |
| Real-source content understanding | Requires an authorised source video + transcription/vision provider; not demonstrated in this environment |

See `docs/limitations.md` for the full honest list.

## How it works

The agent runs an 11-stage pipeline (full detail in `workflows/complete-workflow.md` — no stage may be skipped to save time):

```text
1.  Capability check        What tools exist? (ffmpeg, transcription, vision)
2.  Source validation       Is the source allowed? (local file / URL / API)
3.  Media inspection        Duration, resolution, codecs, damage (ffprobe)
4.  Full-source understanding  Transcription, scenes, audio, topics
5.  Candidate discovery     Layered discovery of candidate moments
6.  Editorial review        100-point scoring + mandatory rejection gates
7.  Editing blueprint       One validated JSON blueprint per selected clip
8.  Production              Real ffmpeg render (trim → crop → captions → audio)
9.  Quality control         Technical + frame + audio + editorial inspection
10. Self-repair (bounded)   Classify defect → fix parameter → re-render (max 2)
11. Delivery                Clip + clip-report.json + quality-report.json
```

## Quick start

```bash
# 1. Check your environment (Python, ffmpeg, ffprobe, providers)
python scripts/check_environment.py

# 2. Inspect a source video
python scripts/inspect_media.py input.mp4

# 3. Run the full self-test (renders a real synthetic clip end-to-end)
python scripts/self_test.py

# 4. Run the unit suite
python -m unittest discover -s tests -v
```

Requirements: **Python 3.9+** and **ffmpeg + ffprobe** on your PATH. No other packages are needed — the scripts use only the Python standard library. See `docs/installation.md` and `docs/dependencies.md`.

## Usage

### With an AI agent (recommended)

Give the agent a video (local file, upload, or direct media URL) and say what you want, for example:

> *"Turn this long video into the best possible Shorts. Use professional editing, modern captions, clean audio and excellent framing. I care about quality, not quantity."*

The agent runs the workflow in `workflows/complete-workflow.md`: capability check → source validation → media inspection → understanding → candidate discovery → editorial review → blueprint → production → QC → repair → delivery.

You receive rendered MP4 clips, each with a `clip-report.json` and a `quality-report.json`.

Detailed usage: `docs/usage.md`. Configuration: `docs/configuration.md` and `schemas/configuration.schema.json`.

### With the scripts directly

```bash
# Inspect media
python scripts/inspect_media.py input.mp4

# Extract frames for review (scene-aware sampling)
python scripts/extract_frames.py input.mp4 --out frames/

# Build a contact sheet from the frames
python scripts/create_contact_sheet.py frames/ --out sheet.jpg

# Validate a blueprint’s timestamps before rendering
python scripts/validate_timestamps.py blueprint.json

# Validate captions (SRT/VTT) before burn-in
python scripts/validate_captions.py captions.srt

# Render a clip from a validated blueprint
python scripts/render_clip.py --blueprint blueprint.json --source input.mp4 --out clip-01.mp4

# Validate the rendered clip
python scripts/validate_render.py clip-01.mp4
```

## Presets

**Editing styles** (`presets/*.json`):

| Preset | Best for |
|---|---|
| `clean-podcast` | Podcasts, talks — calm, minimal cuts |
| `cinematic-storytelling` | Stories, narratives — dramatic pacing |
| `educational-dynamic` | Tutorials, explainers — energetic, clear |
| `entertainment` | Fun, fast clips — punchy edits |
| `debate-interview` | Interviews, debates — speaker-focused framing |

**Caption designs:**

| Preset | Look |
|---|---|
| `clean-minimal` | Small, clean, unobtrusive |
| `modern` | Bold, modern word-by-word style |
| `cinematic` | Elegant, film-style captions |

## Scripts

| Script | What it does |
|---|---|
| `check_environment.py` | Detects Python, ffmpeg/ffprobe, transcription/vision providers |
| `inspect_media.py` | Duration, resolution, codecs, frame rate, audio streams, damage |
| `extract_frames.py` | Scene-aware frame extraction for review |
| `create_contact_sheet.py` | Contact sheet from extracted frames |
| `validate_timestamps.py` | Validates blueprint timestamps (no timeline mixing) |
| `validate_captions.py` | Validates SRT/VTT captions before burn-in |
| `render_clip.py` | Real ffmpeg render: trim → crop/scale → subtitles → audio → MP4 |
| `validate_render.py` | ffprobe-based technical validation of a rendered clip |
| `self_test.py` | Full self-test incl. real synthetic end-to-end render |
| `clipforge_common.py` | Shared helpers used by the scripts above |

## Schemas and outputs

**JSON Schemas** (`schemas/`): `editing-blueprint.schema.json`, `candidate.schema.json`, `clip-report.schema.json`, `quality-report.schema.json`, `configuration.schema.json`. Every blueprint and report is validated before use.

**Per clip you get:** `clip-01.mp4` (1080×1920 H.264/AAC by default), `clip-01.clip-report.json`, `clip-01.quality-report.json`, optional `clip-01.srt` / `.vtt`. **Per run you get:** a summary of candidates considered, rejected (with reasons), selected, rendered, repaired, and delivered.

## Testing

Verified on 2026-11-30 (Linux, Python 3.12, ffmpeg 8.1.2):

| Suite | Result |
|---|---|
| `python scripts/self_test.py` | **20/20 checks passed**, including a real synthetic end-to-end render (testsrc 1280×720 30 s + sine audio → 540×960 clip, all gates pass) |
| `python -m unittest discover -s tests` | **49/49 tests passed** |

The self-test does **not** prove transcription, content understanding, or AI clip discovery work — those need a real source video and a provider, and the report says so. See `docs/limitations.md`.

## Project structure

```text
SKILL.md                 Core instructions, activation, workflow, rules
references/              Deep guidance, loaded progressively when needed
workflows/               Step-by-step procedures for each stage
schemas/                 JSON Schemas for blueprint, candidate, reports, config
scripts/                 Runnable utilities (stdlib only)
presets/                 Editing styles + caption designs (JSON)
examples/                Worked examples + sample blueprint
tests/                   Unit + integration tests (unittest)
docs/                    Installation, usage, compatibility, troubleshooting
.github/                 Issue templates + CI validation workflow
```

Progressive disclosure: the core `SKILL.md` explains what to do and when to load each reference. Detailed rules load only when required.

## Requirements

- Python 3.9+
- ffmpeg + ffprobe on your PATH (for rendering and inspection)
- Optional, detected at runtime when present: a transcription provider (e.g. Whisper-compatible), vision/face-tracking tools. Nothing is bundled or installed silently.

See `docs/dependencies.md` and `docs/compatibility.md`.

## Limitations

- ClipForge contains no AI model and no video engine of its own; it orchestrates ffmpeg, transcription, and vision tools that must exist in the environment.
- Transcription accuracy, speaker diarization, face tracking, and visual understanding depend on the provider available to the agent.
- Rendering quality depends on the source; ClipForge cannot recover detail that is not in the source.
- Real-source content understanding has not been demonstrated without an authorised source video — it is labelled as such wherever it matters.
- Not for full-length editing, live-stream production, or bypassing DRM/paywalls.

See `docs/limitations.md` and `docs/troubleshooting.md`.

## Privacy and security

Your media stays local unless you authorise an external provider. Never upload private media to a transcription or vision service without the user’s explicit authorisation. Generated media, transcripts, and logs are git-ignored by default. See `references/privacy-and-security.md` and `SECURITY.md`.

To report a security issue privately, see `SECURITY.md` — **do not open a public issue for a vulnerability.**

## Contributing

See `CONTRIBUTING.md`. Issues and pull requests are welcome; please run `python scripts/self_test.py` and `python -m unittest discover -s tests` before submitting. By participating you agree to the `CODE_OF_CONDUCT.md`.

## Licence

MIT — see `LICENSE`. Copyright (c) 2026 Lavish Gangwar.
