# Dahua `DH-H4A` (Hero A1)

<p align="center">
  <img src="../../assets/dahua-h4a-camera.webp" alt="Dahua DH-H4A (Hero A1) Indoor 4MP Wi-Fi Pan/Tilt Camera" width="200" />
</p>

- **Support Tier:** **Tier 2 — Community Tested: detection controls and state polling**
- **Form Factor:** Indoor 4MP Wi-Fi pan/tilt camera
- **Tested Firmware:** `2.840.0000000.9.R` (`BuildDate: 2025-05-15`)
- **Tested Home Assistant:** `2026.11.3`, with integration `0.3.0` and these compatibility fixes
- **Tested By:** [`@Cooper-Dale`](https://github.com/Cooper-Dale)
- **Open TCP Ports:** `80` (TCP connection accepted, HTTP requests timed out), `554` (RTSP), `37777` (NetSDK DVR2 + JSON-RPC), `8086` (HTTP Digest challenge observed; authenticated CGI commands were not verified)

## Verified features

| Feature | Verification | RPC / configuration |
| :--- | :--- | :--- |
| Authentication and device identity | Successful local login and model/firmware reads | NetSDK on TCP `37777`, `magicBox.*` |
| Full state polling | Repeated polling succeeds after the optional-RPC fallbacks below | `get_full_state()` |
| Motion detection switch | Disabled and re-enabled through Home Assistant; manual override tested on hardware outside the armed periods | `MotionDetect[0].Enable` and `EventHandler.TimeSection` |
| AI human detection switch | Disabled and re-enabled, with state read back and the original table restored | `SmartMotionDetect[0].Enable` |
| Saved detection schedule | Forced all-day detection, then restored the original motion and smart-detection tables exactly | `DetectionController` and `MotionDetect[0].EventHandler.TimeSection` |
| RTSP live video | Existing RTSP connection and Home Assistant camera view work | RTSP on TCP `554` |
| MicroSD telemetry | Status and capacity/usage values readable in Home Assistant | `storage.getDeviceAllInfo` |
| Motion events | Two physical walk tests delivered `VideoMotion` `Start` and `Stop` outside the original armed periods with detection forced on | `eventManager.attach` |

Other controls exposed by the integration, including siren playback, pet detection,
privacy mode, PTZ movement, presets, and audio settings, were not verified on this
camera. Their presence as entities should not be read as a compatibility claim.

## Firmware quirks

### Optional RPCs must not block setup

`speak.factory.instance` and `ptz.getPresets` return:

```json
{"code": 268632064, "message": "InterfaceNotFound"}
```

Previously, either response stopped `get_full_state()` and left the integration
retrying setup. The client now treats only this specific error as an absent
optional interface. It keeps the independent `CoaxialControlIO` status, returns
an empty preset list, and avoids retrying the absent RPC on every poll. A new
connection probes again. Authentication, connection, permission, and other RPC
errors still propagate.

`eventManager.getSupportEventDetailList` also returned `InterfaceNotFound` on
the tested firmware. This does not prevent `eventManager.attach` from accepting
a subscription.

### Human detection uses the parent Enable flag

The tested camera reports this table:

```json
[
  {
    "Enable": true,
    "Sensitivity": "Middle",
    "ObjectTypes": {"Human": true, "Vehicle": false, "Animal": false}
  }
]
```

Writing `ObjectTypes.Human = false` timed out, including when accompanied by
`Enable = false`. Changing only `Enable` was acknowledged immediately and
confirmed by reading the configuration back. For the exact reported model
`DH-H4A`, `set_human_detection()` therefore changes `Enable` while preserving
the object filter and other settings. Other models retain the existing
`ObjectTypes.Human` control path.

The reported human-detection switch state now requires both `Enable` and
`ObjectTypes.Human` to be true.

### Manual detection overrides and saved armed periods

On this model, enabling `MotionDetect.Enable` alone does not bypass the armed
periods. Home Assistant therefore provides a **Detection mode** select:

- **Scheduled** restores the saved armed periods and original motion/smart Enable flags.
- **Forced on** enables motion and smart detection and sets all seven days to all-day detection.
- **Off** disables both detection engines.

Turning the motion switch on selects **Forced on**; turning it off selects
**Off**. Turning human detection on also selects **Forced on**. Turning human
detection off disables the smart engine while retaining basic motion detection.
The standalone client's low-level `set_motion_detection()` still changes only
the Enable flag; callers can use `DetectionController` for the override behavior.

Home Assistant saves the original plan in its local storage before the first
override. The saved plan survives integration and Home Assistant restarts.
Returning to **Scheduled** restores only the schedule and Enable flags; current
sensitivity, object filters and recording settings are preserved. The saved plan
is the one first read by this installation; changes to armed periods made later
in DMSS do not replace that backup automatically.

The hardware test temporarily enabled all-day detection, received actual motion
events and restored both full configuration tables exactly. The user also
confirmed physical automatic tracking while tracking was enabled in DMSS.
After deploying the integration, the Home Assistant mode select was tested
through **Off**, the motion switch's **Forced on** outside the armed periods,
and back to **Scheduled**. Camera readback confirmed each transition, and the
mode and motion/human/pet switch states updated in Home Assistant.
Separate human-event delivery and local control of automatic tracking remain
unverified; the standard `SmartMotionDetect.SmartTrack` field is absent. The
automatic-tracking switch is therefore unavailable in Home Assistant and the
client refuses to insert that missing field. Use DMSS to change tracking until
a working local command has been identified and verified.

Further investigation on the same firmware did not establish a local tracking
control. A direct IP entry in DMSS did not expose the tracking option. A
camera-only capture during an on/off/on test contained local PTCP media and
capability queries plus encrypted cloud traffic, but no local tracking write.
Static inspection of DMSS Android 2.6.20 identified DMS `GetSmartTrack` and
`SetSmartTrack` requests using `GET` / `POST /device/{deviceId}/smart-track` and
an integer `Enable` value. No DMSS account credentials or cloud calls were used
by this integration.

Read-only probes of `devIntelliTracker.listMethod` and
`devIntelliTracker.factory.instance` returned `InterfaceNotFound`.
`IntelliTrackScene` and `LeSmartTrack` configuration reads also failed with an
explicit channel 0. Reading the discovered `smart-track` URI through local
HTTP port 8086 returned HTTP 500 after Digest authentication. These results
do not prove that no local command exists; they leave standalone local
tracking control unverified. No tracking writes were made during these probes.
