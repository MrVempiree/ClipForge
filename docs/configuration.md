# Configuration

Configuration is defined by `schemas/configuration.schema.json`. All
fields are optional; defaults are the conservative, quality-first choices.

## Run configuration

| Field | Default | Meaning |
|---|---|---|
| `default_aspect_ratio` | `9:16` | Output aspect for new clips |
| `default_output_width` | `1080` | Output width in pixels |
| `default_output_fps` | `30` | Output frame rate |
| `default_style_preset` | — | Style when none is chosen from content |
| `default_caption_preset` | — | Caption design when none is chosen |
| `max_clip_seconds` | `180` | Longest clip allowed |
| `max_clips_per_source` | `5` | Most clips per source video |
| `min_editorial_score` | `60` | Minimum total score to select a candidate |
| `max_repair_attempts` | `2` | Repair retries per clip |
| `overwrite_outputs` | `false` | Never overwrite without permission |
| `output_dir` | `output` | Where renders and reports go |
| `resource_profile` | `balanced` | `low` / `balanced` / `high-quality` |

Audio defaults: high-pass 80 Hz, loudnorm off, target −16 LUFS when on.
Transcription defaults: provider `none`, word timestamps on, language
auto-detect (BCP-47 code when set).

## Style presets (`presets/`)

| Style | Best for |
|---|---|
| clean-podcast | Conversation, clean typography, speaker-aware framing |
| cinematic-storytelling | Narrative pacing, controlled visuals, selective music |
| educational-dynamic | Clear explanations, visual emphasis, structured captions |
| entertainment | Comedic timing, preserved reactions, selective effects |
| debate-interview | Fair context, speaker identity, balanced composition |

## Caption presets (`presets/`)

| Design | Best for |
|---|---|
| clean-minimal-captions | Speech-heavy clips (default) |
| modern-captions | Energetic, fast-paced clips (word-pop highlight) |
| cinematic-captions | Storytelling, restrained motion |

Pick presets from the content, never one preset for everything. A preset
is a starting point — the blueprint may override any field, and the
override is recorded in the clip report.
