## Summary

<!-- Briefly describe what this PR changes or which camera model/feature it adds. -->

- **Related Issue:** Fixes #
- **Tested Hardware & Firmware:** <!-- e.g. Dahua DH-H4A (FW 2.840.0000000.9.R) -->

## Checklist

- [ ] Tested against real camera hardware (or covered by unit tests if doc/translation-only)
- [ ] `DahuaAuthError` is **never** swallowed by fallback handlers (`ConfigEntryAuthFailed` lockout protection remains intact)
- [ ] No non-functional or NVRAM-unsafe writes exposed as writable `switch` / `number` / `select` entities
- [ ] If adding entities or config flow steps: updated `strings.json` and `translations/*.json`
- [ ] If adding/updating a camera model: added/updated `docs/cameras/<model>.md` (from `_TEMPLATE.md`) and `README.md` matrix
- [ ] `.venv/bin/pytest -v` passes locally
