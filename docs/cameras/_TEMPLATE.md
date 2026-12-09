# `<Vendor> <Model>` (`<Short Marketing Name>`)

<!--
HOW TO ADD A NEW CAMERA MODEL:
1. Copy this file to `docs/cameras/<model-slug>.md` (lowercase, e.g. `dh-p5ae-pv.md` or `imou-ranger-rc.md`).
2. Place a 512x512 transparent `.webp` product image in `assets/<model-slug>-camera.webp` (recommended < 30 KB).
3. Probe your camera with the CLI:
     odh --host <IP> --username admin --password '<PASS>' info
     odh --host <IP> --username admin --password '<PASS>' status
4. Fill out the sections below with verified features and any firmware quirks.
5. Add one row to the "Supported Cameras & Community Compatibility Matrix" table in `README.md` linking to `docs/cameras/<model-slug>.md`.
6. Run `.venv/bin/pytest -v` and open a Pull Request!
-->

<p align="center">
  <img src="../../assets/<model-slug>-camera.webp" alt="<Vendor> <Model>" width="200" />
</p>

- **Support Tier:** **Tier 2 — Community Verified**
- **Form Factor:** *(e.g. Indoor Pan/Tilt Wi-Fi 6 / Outdoor Turret / Bullet)*
- **Tested Firmware:** `V2.xxx.xxxxxxx.xx.R` (`BuildDate: YYYY-MM-DD`)
- **Open TCP Ports:** `80` *(ONVIF / closed / silent)*, `554` *(RTSP)*, `37777` *(NetSDK DVR2 `0xa0` + JSON-RPC `0xf6`)*
- **Tested By:** [`@your-github-handle`](https://github.com/your-github-handle)

---

## Supported Camera Features (`<Model>`)

Use:
- `✅` — Verified working (read & write)
- `📖 Read-Only` — State readable, write unsupported or unsafe on this firmware
- `❌` — Advertised or expected, but non-functional over local Port `37777`
- `➖ N/A` — Hardware does not have this physical feature (e.g. no PTZ on fixed bullet camera)

| Feature | Status | HA Entities & CLI (`odh`) | Port `37777` RPC / Config Table |
| :--- | :---: | :--- | :--- |
| **RTSP Live Stream & Snapshots** | ✅ | `camera.<cam>`<br/><sub>CLI: `odh snapshot -o snap.jpg`</sub> | `rtsp://<host>:554` (`/cam/realmonitor`, `subtype=0\|1`) |
| **Privacy Mode (Lens Mask)** | ✅ / ➖ | `switch.<cam>_privacy_mode`<br/><sub>CLI: `odh privacy [on\|off]`</sub> | `AELensMask` (`Status: true/false`) |
| **AI Human Detection** | ✅ | `switch.<cam>_human_detection`<br/><sub>CLI: `odh human-detect [on\|off]`</sub> | `SmartMotionDetect` (`ObjectTypes.Human`) |
| **AI Pet / Vehicle Detection** | ✅ | `switch.<cam>_pet_detection`<br/><sub>CLI: `odh pet-detect [on\|off]`</sub> | `SmartMotionDetect` (`ObjectTypes.Animal` / `Vehicle`) |
| **Smart Auto-Tracking (PTZ)** | ✅ / ➖ | `switch.<cam>_smart_tracking`<br/><sub>CLI: `odh smart-track [on\|off]`</sub> | `SmartMotionDetect` (`SmartTrack`) |
| **Motion Detection** | ✅ | `switch.<cam>_motion_detection`<br/><sub>CLI: `odh motion-detect [on\|off]`</sub> | `MotionDetect` + `SmartMotionDetect` |
| **Sound / Baby Cry Detection** | ✅ / ➖ | `switch.<cam>_audio_detection`<br/><sub>CLI: `odh audio-detect [on\|off]`</sub> | `AudioDetect` |
| **Night Vision & Illumination** | ✅ | `select.<cam>_night_vision_mode`<br/><sub>CLI: `odh night-vision [auto\|night\|day]`</sub> | `Lighting` / `Lighting_V2` + `VideoInDayNight` |
| **Image Flip & Mirror** | ✅ | `switch.<cam>_flip`, `switch.<cam>_mirror`<br/><sub>CLI: `odh flip`, `odh mirror`</sub> | `VideoInOptions` + `VideoImageControl` |
| **Mic / Speaker Volume** | ✅ | `number.<cam>_microphone_volume`, `number.<cam>_speaker_volume`<br/><sub>CLI: `odh volume`</sub> | `AudioInputVolume`, `AudioOutputVolume`, `Encode` |
| **Built-in Siren** | ✅ | `button.<cam>_siren`<br/><sub>CLI: `odh siren`</sub> | `speak.startPlay` / `CoaxialControlIO` |
| **PTZ & Presets** | ✅ / ➖ | `button.<cam>_ptz_*`, `select.<cam>_ptz_preset`<br/><sub>CLI: `odh ptz ...`</sub> | `ptz.factory.instance` -> `ptz.*` |
| **MicroSD Telemetry** | ✅ | `sensor.<cam>_sd_*`<br/><sub>CLI: `odh storage`</sub> | `storage.getDeviceAllInfo` |
| **Real-Time Events** | ✅ | Push `binary_sensor.*` & `dahua_h5a_event`<br/><sub>CLI: `odh events`</sub> | `eventManager.attach` -> `client.notifyEventStream` |

---

## Known Firmware Quirks & Notes (`<Model>`)

- Document any unsupported config tables (e.g. `error 268959743`), read-only registers, or NVRAM/flash side effects discovered during testing so Home Assistant only exposes safe, working entities for this model.
