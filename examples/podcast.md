# Example — Podcast Highlights

**Source:** a 52-minute podcast episode, two hosts, 16:9, 1080p, clean audio.

**Request:** "Turn this into the best possible Shorts. Quality, not quantity."

**What happened:**

1. Capability check: ffmpeg/ffprobe tested OK; Whisper available.
2. Transcription with word timestamps; 3 scene changes (intro, main
   discussion, outro); audio clean, no enhancement needed beyond a
   high-pass at 80 Hz.
3. Discovery found 14 candidates; editorial review rejected 9 (4
   repetitive, 3 missing context, 2 no payoff). 5 selected.
4. Style: `clean-podcast`, captions `clean-minimal-captions`,
   speaker-follow crop to 9:16.
5. Renders passed technical QC; one clip needed a repair (face drift at
   a speaker change — switched that segment to a static crop).

**Delivered:** 5 clips (28–54 s each), each with a clip report and a
quality report. The strongest clip (score 87/100): the host's story about
a failed launch — hook, context, payoff all inside 41 seconds.

**Blueprint:** see `sample-blueprint.json` — the same shape, with a
12-second excerpt from this episode's opening.
