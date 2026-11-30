# Privacy and Security

## Media privacy

- User media stays local unless the user explicitly authorises an external
  provider (transcription, vision, enhancement).
- Never upload private media to an external service without that
  authorisation. When in doubt, ask.
- Generated media, transcripts, frames, contact sheets, and logs are
  git-ignored by default (see `.gitignore`). Never commit them.
- Do not retain private user media longer than the run needs; clean up
  temp files after delivery.

## Secrets and credentials

- Never hardcode credentials, API keys, tokens, or passwords — in code,
  tests, examples, or documentation.
- Never request secrets in a public chat. Credentials are checked for
  presence only ("configured" vs "not configured"); their values are never
  printed or logged.
- Never expose a GitHub token or any other credential in logs or reports.

## Safe execution

- Subprocess calls use argument arrays only (`shell=True` is forbidden).
- Input paths are resolved and validated; untrusted filenames never reach
  a shell.
- Numeric blueprint values are range-checked before use.
- Archive extraction (if ever added) must guard against path traversal.
- Do not trust arbitrary URL or filename inputs; classify sources first
  (see `references/source-ingestion.md`).
- Rendering is bounded by the blueprint's duration; no unbounded processing.

## Dependency hygiene

- `scripts/` use only the Python standard library.
- External tools are detected at runtime, never bundled, never installed
  silently. Check licences before recommending a new dependency.

## Reporting vulnerabilities

See `SECURITY.md`. Report privately to mrvempiree@gmail.com; do not open
a public issue for a security problem.
