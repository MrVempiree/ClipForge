# Clip Discovery, Selection, and Editorial Scoring

## Discovery stages

Do not rely on one prompt or one score. Layered discovery:

- **A. Full-source understanding** — content, speakers, narrative.
- **B. Moment detection** — potential valuable moments across the source.
- **C. Candidate segmentation** — possible begin/end boundaries.
- **D. Story analysis** — hook, context, development, payoff.
- **E. Quality evaluation** — evidence-backed scoring.
- **F. Similarity / redundancy analysis** — remove near-duplicates.
- **G. Editorial selection** — only the strongest moments are produced.

Candidate signals: hook potential, information value, story completeness,
surprise, humour, genuine emotion, relatability, practical value, debate,
insight, clear payoff, visual potential, speech energy.

Supported content types: podcast highlights, personal stories, strong
opinions, educational explanations, expert advice, funny exchanges,
emotional stories, unusual experiences, debate moments, lessons,
demonstrations, motivational content, Q&A. Never force a source into a
category it does not contain.

## Scoring model (100 points)

| Criterion | Weight |
|---|---:|
| Hook potential | 12 |
| Information or entertainment value | 15 |
| Narrative completeness | 15 |
| Context and clarity | 15 |
| Retention potential | 12 |
| Payoff | 10 |
| Originality | 8 |
| Visual potential | 5 |
| Audio suitability | 3 |
| Natural clip boundaries | 5 |

Weights are initial design assumptions; document recalibrations. Every
score needs evidence (transcript quote + timestamp, frame observation,
audio note) and a confidence (low/medium/high). The candidate schema is
`schemas/candidate.schema.json`. Default selection threshold: total ≥ 60
(configurable via `min_editorial_score`).

## Mandatory rejection gates

Reject or revise a candidate when:

- It changes the speaker's meaning.
- Necessary context is missing.
- The hook is misleading.
- The content repeats another selected candidate.
- The ending is incomplete / no meaningful conclusion exists.
- The transcript is too uncertain to trust.
- It depends on visuals that are unavailable.
- The audio is irrecoverably poor.
- The proposed boundaries are inaccurate.
- It adds little value compared with another candidate.

## Diversity and quantity

Avoid ten slightly different clips about the same idea. Use semantic
similarity and topic overlap where available; favour diversity of insight,
story, and subject without sacrificing quality. No mandatory clip count —
zero clips is a valid result when nothing deserves publication.
