# Source Validation

1. Receive the source: local path, uploaded file, or URL.
2. Classify it (`references/source-ingestion.md`):
   direct media URL, official API, accessible authorised source,
   auth-required, unsupported platform, restricted/private, invalid,
   user-upload required.
3. For a URL, check reachability and content type without downloading the
   whole file first (HEAD request where possible).
4. Respect copyright, platform terms, and privacy. Never bypass DRM,
   paywalls, or access controls. Never upload private media externally
   without explicit user authorisation.
5. Download / copy the source to the working directory. Verify the file
   is non-empty and readable.
6. Run `scripts/inspect_media.py` and record the media report.
7. If validation fails, stop and report: what failed, why, and the
   alternative (local file upload, authorised access). Never retry a
   forbidden source.

Outcome: a validated source file + media report, or a clear explanation
of why the source cannot be used.
