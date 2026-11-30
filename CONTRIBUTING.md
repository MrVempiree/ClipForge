# Contributing to ClipForge

Thank you for considering a contribution. ClipForge is a quality-first
project: a small, correct change beats a large, untested one.

## How to contribute

1. **Open an issue first** for anything non-trivial (new feature, new
   preset, new provider integration). Describe the problem, the proposed
   change, and how you will test it.
2. **Fork** the repository and create a branch from `main`
   (`git checkout -b fix/short-description` or `feature/short-description`).
3. **Make the smallest change that solves the problem.** Do not bundle
   unrelated changes.
4. **Follow the code standards below.**
5. **Test.** Run the self-test and the unit suite before submitting:
   ```bash
   python scripts/self_test.py
   python -m unittest discover -s tests -v
   ```
   New behaviour needs a test. A fix needs a regression test where practical.
6. **Update the docs** if behaviour, configuration, or compatibility changes.
7. **Open a pull request** against `main` with a clear description, the
   tests you ran, and their results.

## Code standards

- Python 3.9+ compatible, standard library only for `scripts/` unless a new
  dependency is justified in the PR and documented in `docs/dependencies.md`.
- Safe subprocess usage: argument arrays only, never `shell=True`, never
  string-concatenated commands. Validate paths and numeric inputs.
- No secrets, tokens, or credentials in code, tests, or examples.
- No fake claims: do not mark a capability as implemented because a document
  describes it. Label capabilities honestly (implemented-and-tested,
  environment-dependent, documented-not-implemented, unsupported).
- Keep files focused and small; combine docs rather than creating empty ones.
- Follow the existing style: 4-space indent, `snake_case` functions,
  docstrings on public functions, type hints where they help.

## Presets and schemas

- New presets must be valid JSON matching the relevant schema and must be
  exercised by at least one test.
- Schema changes are breaking changes: bump the minor version, document the
  change in `CHANGELOG.md`, and keep a migration note.

## Reporting security issues

Do **not** open a public issue for a vulnerability. See `SECURITY.md`.

## Code of conduct

By participating you agree to follow `CODE_OF_CONDUCT.md`. Be respectful,
assume good intent, and keep discussion on the work.
