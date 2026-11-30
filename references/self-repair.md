# Self-Repair and Failure Recovery

## Bounded repair loop

```
Render -> Technical validation -> Visual inspection -> Audio inspection ->
Editorial review -> Defect classification -> Choose repair strategy ->
Re-render -> Re-inspect -> Pass or report failure
```

For each defect, record: defect type, affected timeline range, likely
cause, proposed repair, actual repair performed, validation method, result.

## Repair strategies by defect

| Defect | Likely cause | Repair |
|---|---|---|
| Wrong dimensions | Blueprint aspect/width mismatch | Fix blueprint, re-render |
| Wrong duration | Bad in/out points | Fix timestamps, re-validate, re-render |
| Captions missing/misplaced | SRT path or style error | Regenerate SRT, check filter, re-render |
| Face cut off | Crop too aggressive | Widen crop / switch to static safe crop |
| Audio too quiet/loud | Loudnorm/volume mis-set | Adjust target, re-render |
| Audio out of sync | VFR source | Normalise fps first, re-render |
| Black/frozen frames | Corrupt source segment | Shift boundaries, or reject the candidate |
| Render failure | Missing tool / bad input | Fix the cause, never retry unchanged |

## Rules

- Configurable max retry count (default 2 per clip).
- Never repair blindly. Never repeat a failed operation without changing
  the relevant parameters or addressing the cause.
- If repair fails: preserve the diagnostics, do not report the clip as
  approved, explain the limitation, offer a practical next step.

## Failure modes (whole run)

- Source inaccessible → explain, offer local-file alternative.
- Tool missing → report capability unavailable, offer lower-resource path.
- No strong moments → honest zero-clip result with the analysis.
- Render repeatedly fails → stop after the retry limit; deliver the
  diagnostics, not a broken clip.
