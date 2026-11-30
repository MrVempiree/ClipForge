# Security Policy

## Supported versions

| Version | Supported |
|---|---|
| 1.0.x | Yes |

## Reporting a vulnerability

**Do not open a public GitHub issue for a security vulnerability.**

Report it privately by email to **mrvempiree@gmail.com** with:

- A description of the vulnerability and its impact
- Steps to reproduce (with a synthetic or non-private sample if possible)
- The affected file / version
- Any suggested fix (optional)

You will receive an acknowledgement, and the issue will be triaged. Please
allow reasonable time for a fix before any public disclosure, and do not
publish exploit details for unpatched issues.

## What this project handles — and what it must never contain

ClipForge processes video and audio files and runs local media tools. It
must never contain:

- Hardcoded credentials, API keys, tokens, or passwords
- Private media, transcripts, or user data
- Absolute paths to a developer's machine
- Unsafe subprocess usage (`shell=True`, string-concatenated commands)

## Safe execution

- All subprocess calls use argument arrays and are validated before running.
- Input paths are resolved and checked; untrusted filenames are never passed
  to a shell.
- Output files are never overwritten without explicit permission.
- Rendering is bounded by the blueprint's duration; no unbounded processing.

## Dependencies

`scripts/` use only the Python standard library. External tools (ffmpeg,
ffprobe, transcription/vision providers) are detected at runtime, never
bundled, and never installed silently by the skill.

## Privacy

Media supplied by a user stays local unless the user explicitly authorises an
external provider. Never upload private media to a transcription, vision, or
enhancement service without that authorisation. See
`references/privacy-and-security.md`.
