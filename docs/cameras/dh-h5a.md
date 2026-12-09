# Dahua `DH-H5A` / `IPC-H5A` (Hero Series 5MP 360° Indoor Wi-Fi 6 PTZ)

<p align="center">
  <img src="../../assets/dahua-h5a-camera.webp" alt="Dahua DH-H5A / Hero Series Indoor PT Camera" width="200" />
</p>

- **Support Tier:** **Tier 1 — 100% Verified (Reference Hardware)**
- **Form Factor:** Indoor 5MP (`2880 × 1620`) Pan/Tilt Wi-Fi 6 (`802.11ax`) Camera
- **Tested Firmware:** `V2.860.0000000.26.R` (`BuildDate: 2024-06-21`)
- **Open TCP Ports:** `80` (ONVIF `gSOAP/2.8` only — `SupportWebService: false`), `554` (RTSP H.265/H.264), `37777` (NetSDK DVR2 `0xa0` + JSON-RPC `0xf6`)
- **Capability Dump:** [`../h5a_capabilities.json`](../h5a_capabilities.json)
- **Maintainer:** [`@wojciehm`](https://github.com/wojciehm)

---

## Exposed Home Assistant Entities (`31` entities per camera)

![Dahua H5A Live Device View in Home Assistant](../../assets/dahua-h5a-home-assistant-live-device.webp)

- **Camera (`1`)**: 5MP H.265 Live Stream (`subtype=0`) or Sub Stream (`subtype=1`), RTSP JPEG Snapshots, Turn On/Off mapped to physical Privacy Shutter, plus entity services (`dahua_h5a.ptz_move`, `dahua_h5a.ptz_goto_preset`, `dahua_h5a.ptz_set_preset`, `dahua_h5a.ptz_remove_preset`, `dahua_h5a.trigger_siren`).
- **Switches (`9`)**: Privacy Mask (Hide Lens), AI Human Detection, AI Pet Detection, AI Smart Auto-Tracking, Motion Detection, Abnormal Sound / Baby Cry Detection, Stream Audio Recording, Image Mirror, Image Flip (180° Ceiling Mount).
- **Selects (`2`)**: Night Vision IR Mode (`auto` / `off` / `on`), Dynamic PTZ Preset Selector.
- **Numbers (`3`)**: Speaker Volume (`0–100%`), Microphone Sensitivity (`0–100%`), Sound Detection Sensitivity (`1–100%`).
- **Buttons (`6`)**: PTZ Up, PTZ Down, PTZ Left, PTZ Right, Trigger Siren, Calibrate PTZ.
- **Binary Sensors (`5`)**: Motion (`VideoMotion`), Person Detected (`SmartMotionHuman`), Sound / Cry Detected (`AudioMutation` / `BabyCry`), Privacy Shutter Closed, Status Indicator LED (read-only diagnostic).
- **Sensors (`5`)**: MicroSD Card Status, MicroSD Used (`%`), MicroSD Free Space (`GB`), PTZ Pan Angle, PTZ Tilt Angle.

---

## Supported Camera Features (`DH-H5A`)

| Feature | Status | HA Entities & CLI (`odh`) | Port `37777` RPC / Config Table |
| :--- | :---: | :--- | :--- |
| **Privacy Mode (Lens Mask)** | ✅ | `switch.<cam>_privacy_mode`, `binary_sensor.<cam>_privacy_active`<br/><sub>CLI: `odh privacy [on\|off]`</sub> | `AELensMask` (`Status: true/false`) |
| **AI Human Detection** | ✅ | `switch.<cam>_human_detection`, `binary_sensor.<cam>_human_detected`<br/><sub>CLI: `odh human-detect [on\|off]`</sub> | `SmartMotionDetect` (`ObjectTypes.Human`) |
| **AI Pet Detection** | ✅ | `switch.<cam>_pet_detection`<br/><sub>CLI: `odh pet-detect [on\|off]`</sub> | `SmartMotionDetect` (`ObjectTypes.Animal`) |
| **Smart Auto-Tracking** | ✅ | `switch.<cam>_smart_tracking`<br/><sub>CLI: `odh smart-track [on\|off]`</sub> | `SmartMotionDetect` (`SmartTrack`) |
| **Motion Detection** | ✅ | `switch.<cam>_motion_detection`, `binary_sensor.<cam>_motion`<br/><sub>CLI: `odh motion-detect [on\|off]`</sub> | `MotionDetect` + `SmartMotionDetect` (`Low`/`Middle`/`High`) |
| **Sound / Baby Cry Detection** | ✅ | `switch.<cam>_audio_detection`, `number.<cam>_audio_sensitivity`, `binary_sensor.<cam>_sound_detected`<br/><sub>CLI: `odh audio-detect [on\|off]`</sub> | `AudioDetect` (`Enable`, `AnomalyDetect`, `AnomalySensitive`) |
| **Front Status LED** | 📖 | `binary_sensor.<cam>_status_led` *(read-only diagnostic)*<br/><sub>CLI: `odh status` *(avoid `odh led`)*</sub> | `LightGlobal` (`Enable` — *see warning below*) |
| **Night Vision & ICR** | ✅ | `select.<cam>_night_vision_mode` (`auto` / `off` / `on`)<br/><sub>CLI: `odh night-vision [auto\|night\|day]`</sub> | `Lighting` (`Auto`/`Manual`/`Off`) + `VideoInDayNight` |
| **Image Flip & Mirror** | ✅ | `switch.<cam>_flip`, `switch.<cam>_mirror`<br/><sub>CLI: `odh flip [on\|off]`, `odh mirror [on\|off]`</sub> | `VideoInOptions` + `VideoImageControl` |
| **Mic / Speaker Volume** | ✅ | `number.<cam>_microphone_volume`, `number.<cam>_speaker_volume`, `switch.<cam>_audio_encode`<br/><sub>CLI: `odh volume [--mic N] [--speaker N]`</sub> | `AudioInputVolume`, `AudioOutputVolume`, `AudioInDenoise`, `Encode` |
| **Built-in Siren** | ✅ | `button.<cam>_siren`, `dahua_h5a.trigger_siren`<br/><sub>CLI: `odh siren [status\|on\|off]`</sub> | `CoaxialControlIO` + `speak.startPlay` + `Sound` |
| **PTZ & Presets** | ✅ | `button.<cam>_ptz_*`, `select.<cam>_ptz_preset`, `sensor.<cam>_ptz_*`, `dahua_h5a.ptz_*`<br/><sub>CLI: `odh ptz <up\|down\|left\|right\|preset>`</sub> | `ptz.factory.instance` -> `ptz.start`, `ptz.stop`, `ptz.gotoPreset`, `ptz.restartPtz` |
| **MicroSD Telemetry** | ✅ | `sensor.<cam>_sd_status`, `sensor.<cam>_sd_used_percent`, `sensor.<cam>_sd_free_gb`<br/><sub>CLI: `odh storage`</sub> | `storage.getDeviceAllInfo` |
| **Real-Time Events** | ✅ | Push `binary_sensor.*` & `dahua_h5a_event` bus events<br/><sub>CLI: `odh events`</sub> | `eventManager.attach` -> `client.notifyEventStream` & `getEventIndexes` |
| **5MP RTSP & Snapshots** | ✅ | `camera.<cam>`<br/><sub>CLI: `odh snapshot -o snap.jpg`</sub> | `rtsp://<host>:554` (`/cam/realmonitor`, `subtype=0\|1`) |
| **Binary NVRAM Backup** | ✅ | Python API (`export_pack_config` / `import_pack_config`) | `configManager.exportPackConfig` / `importPackConfig` |

---

## Known Firmware Quirks (`DH-H5A`)

> [!CAUTION]
> **Front Green Status LED (`LightGlobal` on `V2.860.0000000.26.R`):**  
> In Home Assistant, `Status Indicator LED` is intentionally exposed **only as a read-only diagnostic binary sensor** (`binary_sensor.<camera>_status_led`), with no writable switch entity.  
> On `DH-H5A` firmware `V2.860.0000000.26.R`, calling `configManager.setConfig("LightGlobal", ...)` over Port `37777` JSON-RPC (even with `{"Enable": true}`) overwrites an internal 16-byte block in the camera's encrypted flash configuration at offset `0x23760` (`4d85760d2339312ec949ed08e6d75ec7` → `37afe76e65aafaac7cecf9270520d4d6`), which **permanently turns off the front green status LED** across reboots even though `getConfig("LightGlobal")` still reports `Enable: true`.  
> Do **not** run `odh led` via CLI on `DH-H5A` unless you intend to keep the green status LED permanently off (or have backed up your `146,240`-byte binary flash configuration via `await client.export_pack_config()` / `await client.import_pack_config(pack_bytes)`).

- **Privacy Mask (`AELensMask`) & LED behavior:** Toggling Privacy Mode (`AELensMask.Status = true`) physically rotates the camera eyeball down into the housing without modifying `LightGlobal`; the green power/network status LED remains on while the lens is physically concealed.
- **PTZ Presets (`PtzPreset`):** `configManager.setConfig("PtzPreset", ...)` is read-only (`error 268959743`); presets are managed via the `ptz` component instance (`ptz.setPreset`, `ptz.gotoPreset`, `ptz.clearPreset`).
