# Video Understanding

1. **Transcription** — run the best available provider (Whisper-compatible
   preferred). Capture word timestamps where available, language, speaker
   turns, punctuation. Mark low-confidence passages; never fabricate text.
   If no provider is available, ask the user for a transcript.
2. **Scene analysis** — detect scene changes / camera cuts (PySceneDetect
   when available; otherwise fixed-interval sampling). Extract targeted
   frames with `scripts/extract_frames.py` and build contact sheets with
   `scripts/create_contact_sheet.py`.
3. **Audio analysis** — noise, hum, clipping, silence, loudness variation,
   reverberation, overlap, music. Record findings; they drive audio
   enhancement choices.
4. **Context mapping** — main topic, speaker intent, argument structure,
   story progression, dependencies, conclusion. Write a short understanding
   summary: what the video is about, who speaks, how it is structured,
   which parts depend on earlier context.
5. **Record evidence** — keep the transcript, scene list, audio notes, and
   understanding summary with the run's outputs. Every later decision
   (candidate scores, blueprint context) must cite this evidence.

Outcome: transcript + scene list + audio notes + understanding summary.
