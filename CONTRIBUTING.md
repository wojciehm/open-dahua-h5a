# Contributing to Open Dahua (Local NetSDK)

Thank you for helping improve local, cloud-free control for modern HTTP-less Dahua and Imou cameras!

---

## Development Setup

```bash
git clone https://github.com/wojciehm/open-dahua-h5a.git
cd open-dahua-h5a
uv venv .venv
uv pip install --python .venv/bin/python -e ".[dev]"
.venv/bin/pytest -v
```

Both components (`open_dahua/` for standalone Python/CLI and `custom_components/dahua_h5a/api/` for Home Assistant) have **zero third-party runtime dependencies** (stdlib `asyncio` only). Please keep both copies of the core protocol/client modules in sync when modifying API methods.

---

## Safety Invariants (Required for All PRs)

1. **Never swallow `DahuaAuthError`:**  
   Dahua firmware locks the camera account after repeated failed logins. Any graceful fallback wrapper (such as ignoring unsupported `configManager.getConfig` tables on fixed-lens models) **must** re-raise `DahuaAuthError` untouched so `DahuaH5ACoordinator` immediately raises `ConfigEntryAuthFailed` and stops background polling.
2. **No unsafe or unverified writes exposed as switches:**  
   Some Dahua config tables advertise capabilities (`getCaps`) that are cloud-only no-ops locally (e.g. `CoaxialControlIO.control` on cloud-deterrence bullet models) or corrupt NVRAM blocks when written via JSON-RPC (e.g. `LightGlobal` on `DH-H5A` `V2.860.0000000.26.R`). Only expose writable entities (`switch`, `number`, `select`) that have been verified safe and reversible on real hardware; use read-only `binary_sensor` / `sensor` entities otherwise.
3. **Never commit secrets or raw binary flash dumps:**  
   Redact serial numbers, passwords, RTSP URLs, and never attach raw `exportPackConfig` `.bin` files (which contain encrypted device credentials and Wi-Fi PSKs).

---

## Adding Support for a New Camera Model

1. Probe your camera with the CLI:
   ```bash
   odh --host <CAMERA_IP> --username admin --password '<PASSWORD>' info
   odh --host <CAMERA_IP> --username admin --password '<PASSWORD>' status
   ```
2. Copy [`docs/cameras/_TEMPLATE.md`](docs/cameras/_TEMPLATE.md) to `docs/cameras/<model-slug>.md` and document every verified feature, RPC table, and firmware quirk.
3. Add a `512×512` transparent `.webp` thumbnail (`< 30 KB`) under `assets/<model-slug>-camera.webp` and add a row to the table in [`README.md`](README.md).
4. Run `.venv/bin/pytest -v` and open a Pull Request.

---

## Contributing UI Translations

1. Copy `custom_components/dahua_h5a/translations/en.json` to `custom_components/dahua_h5a/translations/<lang>.json` (using a valid BCP-47 / ISO 639-1 language tag recognized by Home Assistant `hassfest`).
2. Keep all JSON keys and `{host}` placeholders identical to `custom_components/dahua_h5a/strings.json`.
3. Run `.venv/bin/pytest -v`—`tests/test_ha_component.py` automatically verifies key and placeholder parity across every translation file.
