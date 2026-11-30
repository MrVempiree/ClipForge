# Failure Recovery

## Defect found in inspection

1. Classify the defect (see `references/self-repair.md` for the table):
   type, affected timeline range, likely cause.
2. Choose a repair: change the relevant parameter — never repeat the
   failed render unchanged.
3. Re-render, then re-inspect fully (not just the fixed part).
4. Record the repair in the blueprint's `repair_history` and the clip
   report. Max 2 repair attempts per clip by default.
5. If repair fails: preserve diagnostics, do not approve the clip,
   explain the limitation, offer the next practical step (widen
   boundaries, change preset, reject the candidate, ask the user).

## Run-level failures

| Failure | Response |
|---|---|
| Source inaccessible | Explain why; offer local-file / authorised-access alternative |
| ffmpeg/ffprobe missing | Stop; give install instructions; do not fake rendering |
| Transcription unavailable | Ask the user for a transcript; do not invent one |
| No strong moments | Honest zero-clip result with the analysis |
| Render repeatedly fails | Stop after the retry limit; deliver diagnostics, not a broken clip |
| Disk full | Free space / change output dir; never delete user files |

## Rules

- Never delete a user's source or output to "fix" a failure.
- Never report a clip as approved when any hard gate failed.
- Keep every diagnostic: ffmpeg logs, validation output, inspection
  frames. They are the evidence for the next attempt.
