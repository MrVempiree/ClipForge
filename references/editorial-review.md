# Editorial Review

How to judge a candidate clip on its merits, independently of its
discovery score. A high discovery score never overrides a failed
editorial review.

## The 10-criterion model (100 points)

Score every candidate on all ten criteria. The maxima are fixed by
`schemas/candidate.schema.json` — do not invent your own weights.

| Criterion | Max | What it asks |
| --- | --- | --- |
| Hook | 12 | Does the opening grab attention, honestly, in the first seconds? |
| Information / entertainment value | 15 | Is this worth a stranger's time? |
| Narrative completeness | 15 | Does the clip stand alone as a complete thought or story? |
| Context / clarity | 15 | Can a viewer who never saw the full video understand it? |
| Retention | 12 | Will a viewer stay to the end? |
| Payoff | 10 | Does it end with something — an answer, a punchline, a conclusion? |
| Originality | 8 | Is this distinct, not the same point made elsewhere? |
| Visual | 5 | Is the framing usable and the picture clear? |
| Audio | 3 | Is the speech intelligible? |
| Natural boundaries | 5 | Do the in/out points fall on natural pauses or breaths? |

Record the per-criterion scores and the evidence for each (transcript
quotes with timestamps, frame observations, audio notes) in the candidate
record. A score without evidence is a guess; ClipForge does not guess.
`min_editorial_score` (default 60, see `schemas/configuration.schema.json`)
is the selection floor — below it, a candidate is not selected.

## Mandatory rejection gates

A candidate is **rejected** (not revised, not selected) when any of these
holds, whatever its score:

- **It changes the speaker's meaning.** Any reordering or trimming that
  makes the speaker say something they did not say.
- **It lacks context.** A viewer without the full video cannot follow it,
  and the missing context cannot be added in the hook or a caption —
  or the boundaries cannot widen to include it.
- **It has a misleading hook.** The opening promises something the clip
  does not deliver. A misleading hook is a rejection, not a style choice.
- **It is repetitive.** It makes the same point as another selected clip
  (check `similar_to` in the candidate record).
- **It ends without a payoff.** An incomplete ending is a rejection, or
  a boundary revision if a payoff exists just outside the cut.

Irrecoverably poor audio is also a rejection: if the speech cannot be
made intelligible, no score rescues the clip.

## Review order (see `workflows/editorial-review.md`)

1. **Meaning** — read the transcript slice; verify every cut preserves
   what was actually said.
2. **Context** — judge it as a cold viewer. Widen boundaries or add
   context before rejecting.
3. **Hook** — honest or not? Misleading means rejected.
4. **Payoff** — does it end with something?
5. **Repetition** — meaningfully different from the other selections?
6. **Audio / visual** — intelligible and workable?
7. **Decision** — selected, revise (with specific changes), or rejected
   (with reasons in `rejection_reasons`).

A clip with misleading meaning is rejected regardless of its visual
quality. Record the decision and its evidence in the candidate record;
a rejected candidate stays in the record so the same moment is not
re-discovered and re-selected later.
