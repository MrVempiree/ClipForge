# Performance, Troubleshooting, and Compatibility

## Performance and resource management

Resource profiles (`resource_profile` in the config):

| Profile | Use when |
|---|---|
| low | Limited CPU / disk; CPU-first, proxies for analysis, sequential ops, efficient frame sampling, conservative enhancement |
| balanced | Normal machine; standard analysis resolution, standard render quality |
| high-quality | Plenty of resources; detailed visual analysis, higher-quality rendering, advanced enhancement, comprehensive QC |

Practices: cache transcription and analysis results; clean up temp files;
avoid duplicate transcription and duplicate renders; generate proxies for
long sources; enforce processing limits; safe retries. No GPU required.
Never assume unlimited memory. Do not retain private media unnecessarily.

## Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| `ffmpeg: command not found` | ffmpeg not installed / not on PATH | Install ffmpeg + ffprobe; see `docs/installation.md` |
| `ffprobe failed` | Corrupt or unsupported source | Re-export the source; check with `ffprobe -v error -i file` |
| Render produces wrong duration | Bad in/out points | Run `scripts/validate_timestamps.py` against the source duration |
| Subtitles not visible | SRT path with special chars, or style error | Check the SRT exists; simplify `force_style`; re-render |
| No audio in output | Source has no audio stream | Check `inspect_media.py`; set `expect_audio` off if intentional |
| `width != expected` | Blueprint aspect/width mismatch | Fix `output_aspect_ratio` / `output_width` in the blueprint |
| Render is slow | Long clip, high resolution | Use a proxy / lower width for the first pass; render final at full quality |
| Captions overlap | Caption intervals overlap | Run `scripts/validate_captions.py`; fix intervals in the blueprint |
| Out of disk | Large sources / many renders | Free space; render to a drive with room; clean `output/` |

## Compatibility

- **Verified:** any agent environment with Python 3.9+ and ffmpeg/ffprobe
  on the command line (tested on Linux, ffmpeg 8.1.2, Python 3.12).
  Scripts use only the Python standard library.
- **Best-effort / unverified:** Claude Code and other skill-loading
  environments that support `SKILL.md` with YAML frontmatter. The skill
  follows that shared convention, but no Claude-specific integration was
  executed in this environment. Do not claim verified compatibility beyond
  the convention.
- Transcription, vision, and enhancement providers are optional and
  environment-dependent; the skill detects and reports them.
