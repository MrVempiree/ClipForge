# Rendering

The rendering path is real and testable — see `scripts/render_clip.py`.
Do not write a rendering document that only describes what an imaginary
renderer should do.

## Pipeline

```
validate blueprint -> trim -> crop/scale -> burn subtitles ->
audio filters -> MP4/H.264/AAC out -> inspect output
```

1. **Validate** — blueprint timestamps checked against the source duration
   (`scripts/validate_timestamps.py`); captions validated
   (`scripts/validate_captions.py`).
2. **Trim** — `-ss` before `-i` for fast, accurate seeking; `-t` for the
   clip duration.
3. **Crop/scale** — center-crop to the target aspect, then scale to the
   target width; `setsar=1`; optional conservative punch-in; optional
   `eq`/`unsharp`; `fps` normalisation; `format=yuv420p`.
4. **Subtitles** — burned in with the `subtitles` filter from a generated
   SRT, with optional `force_style` (font size, colour, outline, bold).
   A sidecar SRT/VTT is kept with the output.
5. **Audio** — conservative chain from the blueprint: high-pass,
   loudnorm (optional), volume, fades.
6. **Output** — MP4, libx264 (preset medium, CRF 20), AAC 128k,
   `+faststart` for streaming. No automatic upscaling to claim 1080p —
   the blueprint's `output_width` decides, and the default 1080 width
   only applies when the source supports it.
7. **Inspect** — the rendered file is probed immediately; wrong dimensions
   or duration fail the render.

## Safety

- Argument arrays only, never `shell=True`.
- Input paths validated; numeric blueprint values range-checked.
- Never overwrite an output file without `--force` / explicit permission.
- Command failures are captured with useful logs (no secrets in logs).
- If a requested effect needs an optional dependency, document it instead
  of pretending it worked.

## Defaults

See `schemas/configuration.schema.json`: 9:16, 1080 wide, 30 fps, H.264/AAC,
max clip 180 s, max 2 repair attempts. All configurable per blueprint.
