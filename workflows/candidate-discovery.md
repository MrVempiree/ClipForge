# Candidate Discovery

1. **Full-source understanding** — use the understanding summary from
   `workflows/video-understanding.md`. Do not start from raw transcript
   text alone.
2. **Moment detection** — scan the transcript and scenes for moments with
   hook potential, information value, surprise, emotion, practical value,
   debate, or a clear payoff.
3. **Candidate segmentation** — propose begin/end boundaries from
   sentence boundaries, speaker turns, and scene cuts. Boundaries must be
   natural (a sentence start, not mid-word).
4. **Story analysis** — for each candidate: hook, context needed, main
   point, payoff. If the payoff is missing, the candidate is not ready.
5. **Quality evaluation** — score on the 10-criterion model
   (`references/clip-discovery.md`) with evidence per score and a
   confidence level. Record candidates as `schemas/candidate.schema.json`.
6. **Redundancy analysis** — compare candidates for topic/quote overlap.
   Keep the strongest of each overlapping group; record `similar_to`.
7. **Editorial selection** — apply the rejection gates, then select the
   strongest candidates up to `max_clips_per_source` (default 5). Zero
   selections is valid when nothing passes.

Outcome: a candidate list with scores, evidence, rejection reasons, and
the selected set.
