# ClipForge

**Quality-first AI agent skill for intelligent long-form to short-form video clipping, professional editing, captions, audio enhancement and automated quality control.**

Turn a long video into the best possible Shorts — not the most Shorts. ClipForge behaves like a professional AI video editor, content analyst, story editor and quality-control specialist working together. It understands the whole source, finds genuinely valuable moments, rejects weak and repetitive candidates, edits with a validated blueprint, renders with real ffmpeg, inspects the output, repairs defects, and delivers only clips that pass the quality gates.

> **Quality over quantity.** If the original video has no strong moments, ClipForge produces fewer clips — or none — and says so. It never invents interesting moments.

## The problem it solves

Automatic clip generators optimise for volume: they cut at every pause, slap on captions, and ship ten near-identical clips. The result looks automated and performs badly. ClipForge optimises for the opposite: fewer clips, each one a complete story with a real hook, real context, a real payoff, clean framing, accurate captions, and natural audio.

## What you get

- **A complete agent skill** (`SKILL.md`) with activation conditions, a full workflow, mandatory editorial rules, tool selection, and quality gates — portable to any environment that loads `SKILL.md` with YAML frontmatter.
- **A real rendering pipeline** (`scripts/render_clip.py`): validate blueprint → trim → crop/scale → burn subtitles → audio filters → MP4/H.264/AAC → inspect output. No mock rendering.
- **9 runnable Python utilities** (stdlib only, no extra packages): environment check, media inspection, frame extraction, contact sheets, timestamp validation, caption validation, rendering, render validation, self-test.
- **Validated data formats**: 5 JSON Schemas (editing blueprint, candidate, clip report, quality report, configuration).
- **8 presets**: 5 editing styles (clean-podcast, cinematic-storytelling, educational-dynamic, entertainment, debate-interview) and 3 caption designs (clean-minimal, modern, cinematic).
- **Worked examples** for podcast, education, interview, and storytelling, plus a sample blueprint.
- **Honest capability reporting**: every claim labelled VERIFIED / ESTIMATED / UNVERIFIED. Nothing is claimed that was not measured.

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

## Quick start

```bash
# 1. Check your environment
python scripts/check_environment.py

# 2. Inspect a source video
python scripts/inspect_media.py input.mp4

# 3. Run the full self-test (renders a real synthetic clip)
python scripts/self_test.py

# 4. Run the unit suite
python -m unittest discover -s tests -v
```

Requirements: Python 3.9+ and ffmpeg + ffprobe on your PATH. No other packages are needed — the scripts use only the standard library.

## Usage

1. Give the agent a video (local file, upload, or direct media URL) and say what you want, e.g. *"Turn this long video into the best possible Shorts. Use professional editing, modern captions, clean audio and excellent framing. I care about quality, not quantity."*
2. The agent runs the workflow in `workflows/complete-workflow.md`: capability check → source validation → media inspection → understanding → candidate discovery → editorial review → blueprint → production → QC → repair → delivery.
3. You receive rendered MP4 clips, each with a `clip-report.json` and a `quality-report.json`.

Detailed usage: `docs/usage.md`. Configuration: `docs/configuration.md` and `schemas/configuration.schema.json`.

## Architecture

```
SKILL.md                 Core instructions, activation, workflow, rules
references/              Deep guidance, loaded progressively when needed
workflows/               Step-by-step procedures for each stage
schemas/                 JSON Schemas for blueprint, candidate, reports, config
scripts/                 Runnable utilities (stdlib only)
presets/                 Editing styles + caption designs (JSON)
examples/                Worked examples + sample blueprint
tests/                   Unit + integration tests (unittest)
docs/                    Installation, usage, compatibility, troubleshooting
```

Progressive disclosure: the core `SKILL.md` explains what to do and when to load each reference. Detailed rules load only when required.

## Outputs

Per clip: `clip-01.mp4` (1080×1920 H.264/AAC by default), `clip-01.clip-report.json`, `clip-01.quality-report.json`, optional `clip-01.srt` / `.vtt`. Per run: a summary of candidates considered, rejected (with reasons), selected, rendered, repaired, and delivered.

## Testing

`python scripts/self_test.py` reports passed / failed / skipped per category and, when ffmpeg is present, generates a synthetic video, renders a real clip from a sample blueprint, and validates the output. It does **not** prove transcription, content understanding, or AI clip discovery work — those need a real source and a provider, and the report says so.

## Limitations

- ClipForge contains no AI model and no video engine of its own; it orchestrates ffmpeg, transcription, and vision tools that must exist in the environment.
- Transcription accuracy, speaker diarization, face tracking, and visual understanding depend on the provider available to the agent.
- Rendering quality depends on the source; ClipForge cannot recover detail that is not in the source.
- See `docs/limitations.md` and `docs/troubleshooting.md`.

## Privacy

Your media stays local unless you authorise an external provider. Never upload private media to a transcription or vision service without the user's explicit authorisation. Generated media, transcripts, and logs are git-ignored by default. See `references/privacy-and-security.md` and `SECURITY.md`.

## Contributing

See `CONTRIBUTING.md`. Issues and pull requests are welcome; please run `python scripts/self_test.py` and `python -m unittest discover -s tests` before submitting.

## Licence

MIT — see `LICENSE`. Copyright (c) 2026 Lavish Gangwar.

## Author

ClipForge by **Lavish Gangwar** — GitHub [@MrVempiree](https://github.com/MrVempiree), mrvempiree@gmail.com.
