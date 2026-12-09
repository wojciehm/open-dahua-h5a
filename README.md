# Open Dahua — Local NetSDK (Home Assistant HACS Integration, `open-dahua` Python Library & `odh` CLI)

<p align="center">
  <a href="https://github.com/wojciehm/open-dahua-h5a/releases"><img src="https://img.shields.io/github/v/release/wojciehm/open-dahua-h5a?style=for-the-badge&logo=github" alt="GitHub Release" /></a>
  <a href="https://github.com/wojciehm/open-dahua-h5a/releases"><img src="https://img.shields.io/github/downloads/wojciehm/open-dahua-h5a/total?style=for-the-badge&logo=github&label=Downloads" alt="GitHub Downloads" /></a>
  <a href="https://analytics.home-assistant.io/#integrations"><img src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fanalytics.home-assistant.io%2Fcustom_integrations.json&query=%24.dahua_h5a.total&style=for-the-badge&logo=homeassistant&label=Active%20Installs&color=41BDF5" alt="Active Home Assistant Installations" /></a>
  <a href="https://github.com/wojciehm/open-dahua-h5a/actions/workflows/validate.yaml"><img src="https://img.shields.io/github/actions/workflow/status/wojciehm/open-dahua-h5a/validate.yaml?branch=main&style=for-the-badge&logo=homeassistant&label=HACS%20%26%20Hassfest" alt="HACS & Hassfest Validation" /></a>
  <a href="https://github.com/hacs/integration"><img src="https://img.shields.io/badge/HACS-Default-41BDF5.svg?style=for-the-badge&logo=homeassistantcommunitystore" alt="HACS Default" /></a>
  <a href="https://www.home-assistant.io/"><img src="https://img.shields.io/badge/Home%20Assistant-2024.11%2B-41BDF5.svg?style=for-the-badge&logo=homeassistant" alt="Home Assistant 2024.11+" /></a>
  <img src="https://img.shields.io/badge/IoT%20Class-local__push-00B050.svg?style=for-the-badge" alt="IoT Class: local_push" />
  <a href="#supported-languages--community-translations"><img src="https://img.shields.io/badge/Languages-12-8A2BE2.svg?style=for-the-badge" alt="12 Supported Languages" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/wojciehm/open-dahua-h5a?style=for-the-badge" alt="MIT License" /></a>
</p>

Clean-room, dependency-free **Home Assistant Integration (`Open Dahua`)**, **async Python library (`open_dahua`)**, and **CLI (`odh`)** for 100% local control of modern HTTP-less **Dahua** and **Imou** cameras over **TCP Port `37777` (NetSDK DVR2 `0xa0` + Embedded JSON-RPC `0xf6`)** and **RTSP Port `554`**.

> **Legal & Interoperability Notice (EU Directive 2009/24/EC Art. 6 & § 69e UrhG) & Disclaimer (Use at Your Own Risk):**  
> This clean-room open-source project was created **solely for interoperability**—enabling legal owners of Dahua / Imou NetSDK cameras to integrate their own hardware with open-source smart home systems (**Home Assistant**) on a local network, in accordance with **Article 6 of EU Directive 2009/24/EC** and **§ 69e of the German Copyright Act (UrhG)**.  
> - **Use at your own risk (`AS IS`, No Warranty):** This software communicates directly with the camera's internal NetSDK configuration tables and flash NVRAM over TCP Port `37777`. It is provided **"AS IS"** without warranty of any kind. You use this integration and CLI entirely at your own risk; the authors are not responsible for any configuration corruption, hardware/firmware quirks, or device issues.  
> - **No circumvention of security or access controls:** Valid administrator credentials (`username` and `password`) for the device are strictly required.  
> - **Zero vendor code:** This repository contains **no** proprietary Dahua SDK libraries, binary blobs, or firmware files—only an independent Python `asyncio` implementation built from scratch by **Google Antigravity (Gemini 4 Argon High)**.  
> - **No affiliation:** Not affiliated with, endorsed by, or supported by Dahua Technology.

---

## Supported Cameras & Per-Model Feature Docs

Modern consumer/IoT Dahua and Imou cameras disable the legacy Port `80` HTTP `/cgi-bin/*.cgi` Web API (`SupportWebService: false`) and expose local control exclusively via **TCP Port `37777`**. Each supported or community-tested model has its own dedicated feature matrix, RPC table mapping, and firmware quirk documentation in [`docs/cameras/`](docs/cameras/):

| &nbsp;&nbsp;&nbsp;&nbsp;Camera&nbsp;&nbsp;&nbsp;&nbsp; | &nbsp;&nbsp;&nbsp;Model&nbsp;&amp;&nbsp;Series&nbsp;&nbsp;&nbsp; | Support&nbsp;Status | Verified Local Capabilities |
| :---: | :--- | :--- | :--- |
| <img src="assets/dahua-h5a-camera.webp" alt="Dahua DH-H5A" width="84" /> | [**Dahua `DH-H5A`**](docs/cameras/dh-h5a.md)<br/><sub>`IPC-H5A` · Hero 5MP Wi-Fi 6 PTZ</sub> | **Tier 1 — Reference**<br/><sub>Tested by [@wojciehm](https://github.com/wojciehm)</sub> | 31 HA entities: PTZ + Presets, Privacy Shutter (`AELensMask`), AI Human/Pet/Cry, Auto-Tracking, Night Vision, Siren, MicroSD, 5MP H.265 RTSP |
| <img src="assets/dahua-h4a-camera.webp" alt="Dahua DH-H4A" width="84" /> | [**Dahua `DH-H4A`**](docs/cameras/dh-h4a.md)<br/><sub>Hero A1 · 4MP Wi-Fi Pan/Tilt</sub> | **Tier 2 — Verified** ([PR #2](https://github.com/wojciehm/open-dahua-h5a/pull/2))<br/><sub>Tested by [@Cooper-Dale](https://github.com/Cooper-Dale)</sub> | Motion events, manual detection override & saved schedule restoration (`DetectionController`), AI Human detection, full state polling, RTSP, MicroSD |
| <img src="assets/dahua-f3d-pv-camera.webp" alt="Dahua DH-F3D-PV" width="84" /> | [**Dahua `DH-F3D-PV`**](docs/cameras/dh-f3d-pv.md)<br/><sub>Outdoor 3MP Deterrence Bullet</sub> | **Tier 2 — Field Tested** ([#1](https://github.com/wojciehm/open-dahua-h5a/issues/1))<br/><sub>Tested by [@alexanderwohlrab1982-a11y](https://github.com/alexanderwohlrab1982-a11y)</sub> | Port `37777` NetSDK + RTSP, AI Human/Vehicle, `speak.startPlay` Siren, `LightingLink` local deterrence floodlight on motion |
| <kbd>&nbsp;+&nbsp;</kbd> | [**Add Your Model**](docs/cameras/_TEMPLATE.md)<br/><sub>Hero · Picoo · Ranger · Turret</sub> | **PRs Welcome**<br/><sub>Community Hardware</sub> | Copy [`docs/cameras/_TEMPLATE.md`](docs/cameras/_TEMPLATE.md), probe your camera with `odh info` / `odh status`, and submit a PR! |

---

## Why Port `37777` Instead of HTTP Port `80`?

On modern consumer/IoT Dahua cameras (such as **Dahua `DH-H5A`**, **`DH-H4A`**, **`DH-F3D-PV`**, Hero, and Picoo series), firmware explicitly disables the legacy HTTP Web UI and `/cgi-bin/*.cgi` API (`"DeviceWebCaps": {"SupportLocalWebSource": false, "SupportWebService": false}`). Port `80` only runs a minimal `gSOAP/2.8` ONVIF endpoint (or does not respond to HTTP at all), while **Port `37777`** exposes the complete JSON-RPC control plane encapsulated inside 32-byte DVR2 binary frames (`0xa0` login + `0xf6` JSON-RPC).

See [`docs/PROTOCOL_SPEC.md`](docs/PROTOCOL_SPEC.md) for the full byte-level specification, including the `DH_Superencipherment` Base62 password hash and `0xf6` frame reassembly rules.

> **Have a classic Dahua IPC camera, VTO doorbell, or NVR/XVR with a Port `80`/`443` Web UI?**  
> Devices that serve the standard HTTP `/cgi-bin/*.cgi` API are best supported by the established [**`rroller/dahua`**](https://github.com/rroller/dahua) Home Assistant integration. Use **Open Dahua (Local NetSDK)** specifically for newer HTTP-less Dahua & Imou cameras that only expose control over TCP Port `37777`.

---

## Home Assistant Integration (HACS — Multi-Camera UI Workflow)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=wojciehm&repository=open-dahua-h5a&category=integration)

The repository is available in the **HACS Default Store** (`custom_components/dahua_h5a` + `hacs.json`) with a full UI `ConfigFlow`, automatic re-authentication (`async_step_reauth`), and multi-camera support (no YAML required):

1. Open **HACS** in Home Assistant and search for **Open Dahua (Local NetSDK)** *(or click the **Open in HACS** button above)*.
2. Click **Download** and restart Home Assistant.
3. Go to **Settings -> Devices & Services -> Add Integration** and search for **Open Dahua (Local NetSDK)**.
4. Enter your camera's **IP / Hostname**, **NetSDK Port (`37777`)**, **RTSP Port (`554`)**, **Username (`admin`)**, and **Password**.
5. Repeat **Add Integration** for as many cameras as you have—each camera is uniquely identified by its hardware serial number (`magicBox.getSerialNo`) and maintains its own isolated TCP `37777` connection and real-time event stream.

![Open Dahua Live Device View in Home Assistant](assets/dahua-h5a-home-assistant-live-device.webp)

> **Per-camera entity lists, RPC tables & firmware quirks:**  
> Every camera model exposes different NetSDK tables and hardware capabilities. Check your model's dedicated page under [`docs/cameras/`](docs/cameras/) (for example [`docs/cameras/dh-h5a.md`](docs/cameras/dh-h5a.md) for the 31 entities and `LightGlobal` LED notes on `DH-H5A`, [`docs/cameras/dh-h4a.md`](docs/cameras/dh-h4a.md) for `DH-H4A` detection mode overrides, or [`docs/cameras/dh-f3d-pv.md`](docs/cameras/dh-f3d-pv.md) for `DH-F3D-PV`).

---

## Standalone Python Library & CLI Installation

```bash
uv venv .venv
uv pip install --python .venv/bin/python -e ".[dev]"
```

---

## CLI Usage (`odh`)

```bash
# Hardware, firmware, and RTSP URLs
odh info

# Complete camera state (privacy, AI, LED, night vision, volumes, PTZ, MicroSD, active alarms)
odh status

# Toggle Privacy Mode (on models with AELensMask shutter, e.g. DH-H5A)
odh privacy on
odh privacy off

# Toggle AI Human / Pet Detection & Auto-Tracking
odh human-detect on
odh pet-detect on
odh smart-track on

# Night Vision Mode
odh night-vision auto

# PTZ Control & Presets (on PTZ models)
odh presets
odh ptz left --speed 4 --duration 0.35
odh ptz preset --index 1

# Capture JPEG Snapshot via RTSP
odh snapshot -o snapshot.jpg

# Subscribe to real-time motion / human / pet / cry events
odh events
```

---

## Python Async API Usage (`open_dahua`)

```python
import asyncio
from open_dahua import OpenDahuaClient


async def main() -> None:
    async with OpenDahuaClient(
        host="172.16.60.46",
        username="admin",
        password="...",
    ) as cam:
        info = await cam.get_device_info()
        print(f"Connected to {info.device_type} ({info.machine_name}) FW {info.software_version}")

        state = await cam.get_full_state()
        print("Privacy Mode:", state.privacy_mode)
        print("PTZ Position:", state.ptz.pan, state.ptz.tilt)
        print("SD Card Used %:", state.storage.used_percent)


asyncio.run(main())
```

---

## Contributing a New Camera Model

1. Copy [`docs/cameras/_TEMPLATE.md`](docs/cameras/_TEMPLATE.md) to `docs/cameras/<model-slug>.md` and add a `512×512` `.webp` thumbnail in `assets/<model-slug>-camera.webp`.
2. Probe your camera over Port `37777` using `odh info` and `odh status`, documenting which RPC tables work (`✅`), are read-only (`📖`), or are not present on your hardware (`➖ N/A`).
3. Ensure unsupported tables degrade gracefully without breaking `DahuaAuthError` (`ConfigEntryAuthFailed` lockout protection) or existing Tier-1 models.
4. Add your camera to the table in `README.md`, run `.venv/bin/pytest -v`, and open a Pull Request!

---

## Supported Languages & Community Translations

The Home Assistant integration includes native UI translations (`custom_components/dahua_h5a/translations/`) for **12 languages**:

- 🇬🇧 English (`en.json`)
- 🇵🇱 Polski (`pl.json`)
- 🇩🇪 Deutsch (`de.json`)
- 🇪🇸 Español (`es.json`)
- 🇫🇷 Français (`fr.json`)
- 🇮🇹 Italiano (`it.json`)
- 🇳🇱 Nederlands (`nl.json`)
- 🇵🇹 Português (`pt.json`)
- 🇨🇿 Čeština (`cs.json`)
- 🇺🇦 Українська (`uk.json`)
- 🇯🇵 日本語 (`ja.json`)
- 🇨🇳 简体中文 (`zh-Hans.json`)

### Contributing a New Translation
1. Copy `custom_components/dahua_h5a/translations/en.json` to `custom_components/dahua_h5a/translations/<lang>.json` (using a standard BCP-47 / ISO 639-1 language code supported by Home Assistant).
2. Translate the string values while keeping all JSON keys identical to `strings.json`.
3. Run `.venv/bin/pytest -v` to verify key parity across all translation files and open a Pull Request.

---

## Running Tests

```bash
.venv/bin/pytest -v
```

---

## Contributors & Community Acknowledgments

Thank you to everyone who has contributed code, protocol probes, firmware notes, and real-hardware testing!

<p align="center">
  <a href="https://github.com/wojciehm/open-dahua-h5a/graphs/contributors">
    <img src="https://contrib.rocks/image?repo=wojciehm/open-dahua-h5a" alt="Open Dahua Contributors" />
  </a>
</p>

- **[`@wojciehm`](https://github.com/wojciehm)** — Project creator, NetSDK Port `37777` clean-room protocol & `DH-H5A` reference implementation
- **[`@Cooper-Dale`](https://github.com/Cooper-Dale)** — `DH-H4A` (`Hero A1`) support, optional-RPC fallbacks, `DetectionController` & saved schedule overrides ([#2](https://github.com/wojciehm/open-dahua-h5a/pull/2))
- **[`@alexanderwohlrab1982-a11y`](https://github.com/alexanderwohlrab1982-a11y)** — `DH-F3D-PV` outdoor active-deterrence camera field testing & feedback ([#1](https://github.com/wojciehm/open-dahua-h5a/issues/1))
