# Changelog

All notable changes to ClipForge are documented here. Dates are in UTC.
No history is invented — this file starts with the initial release.

## [Unreleased]

- Nothing yet.

## [1.0.0] — 2026-11-30

### Added

- Initial public release of ClipForge.
- `SKILL.md`: quality-first clipping skill with activation conditions, full
  workflow, editorial scoring (10 criteria, 100 points), mandatory rejection
  gates, progressive reference loading, evidence labels
  (VERIFIED / ESTIMATED / UNVERIFIED), and failure handling.
- Real rendering pipeline (`scripts/render_clip.py`): blueprint validation,
  trim, crop/scale, subtitle burn-in, audio filters, MP4/H.264/AAC output,
  output inspection — tested end-to-end on a synthetic video.
- 8 more runnable stdlib-only utilities: environment check, media
  inspection, frame extraction, contact-sheet creation, timestamp
  validation, caption validation, render validation, self-test runner.
- 5 JSON Schemas: editing blueprint, candidate, clip report, quality
  report, configuration.
- 8 presets: 5 editing styles and 3 caption designs.
- 8 workflows, 16 reference documents, 5 worked examples, 7 docs pages.
- Test suite (`tests/`, unittest): structure, metadata, schema, timestamp,
  caption, media-inspection, rendering, quality-gate, and failure-recovery
  tests, plus scenario documentation.
- GitHub Actions validation workflow (`.github/workflows/validate.yml`)
  and issue templates.
- MIT licence, contributing guide, code of conduct, security policy,
  support guide.

### Notes

- Transcription, diarization, face tracking, and vision analysis are
  environment-dependent capabilities: detected and orchestrated when
  available, not bundled. See `docs/limitations.md`.
