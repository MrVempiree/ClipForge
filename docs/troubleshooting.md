# Troubleshooting

## Quick checks first

```bash
python scripts/check_environment.py   # is ffmpeg/ffprobe actually working?
python scripts/self_test.py            # does the whole pipeline work here?
```

## Common problems

### `ffmpeg: command not found`

ffmpeg is not installed or not on PATH. Install it — see
`docs/installation.md` — then re-run `check_environment.py`.

### `ffprobe failed` on a source

The file is corrupt, truncated, or in an unsupported container. Check
with `ffprobe -v error -i file` and re-export the source if needed.

### Render produces the wrong duration

Bad in/out points in the blueprint. Run
`python scripts/validate_timestamps.py blueprint.json --duration <seconds>`
and fix the blueprint. The clip must start before it ends and stay inside
the source.

### Subtitles are not visible in the output

- Check the SRT file exists next to the blueprint (render generates it
  from the blueprint's captions).
- Simplify the caption style: remove `force_style` and re-render.
- Check ffmpeg was built with libass (`ffmpeg -filters | grep subtitles`).

### No audio in the output

The source may have no audio stream — check
`python scripts/inspect_media.py source.mp4`. If the clip is intentionally
silent, that is fine; otherwise the source is the problem.

### `width != expected` after rendering

The blueprint's `output_aspect_ratio` / `output_width` does not match
what you expected. Fix the blueprint and re-render.

### Captions overlap / too fast to read

Run `python scripts/validate_captions.py captions.srt`. Fix overlapping
intervals or split long captions in the blueprint.

### Render is very slow

Long clip or high resolution. Use a lower `output_width` for the first
pass, or the `low` resource profile with a proxy. Rendering is CPU-based.

### Out of disk

Renders and frames take space. Free space, change `output_dir`, and clean
`output/` and `frames/` between runs. Never delete a user's source files.

## Still stuck?

Open a GitHub issue with: ClipForge version, `python --version`,
`ffmpeg -version`, the command you ran, and the full error output. See
`SUPPORT.md`.
