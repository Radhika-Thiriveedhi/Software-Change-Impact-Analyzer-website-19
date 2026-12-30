# ImpactScope Security Controls

- **HTTP Response Headers:** `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy`, and `Cross-Origin-Opener-Policy: same-origin`.
- **CSRF Protection:** Constant-time token verification (`utils/security.py`) enforced on state-changing requests when `WTF_CSRF_ENABLED` is enabled.
- **Archive Safety:** `utils/zip_extractor.py` checks uncompressed size caps, file counts, and blocks `..`/absolute/drive-prefixed paths.

## DOM & Export Safety

All frontend JavaScript operates with zero `.innerHTML` usage, and `sanitize_csv_cell` escapes leading formula characters.
