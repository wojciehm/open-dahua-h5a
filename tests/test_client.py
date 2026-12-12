"""Unit tests for high-level OpenDahuaClient methods."""

from __future__ import annotations

import copy
import importlib
import importlib.util
from pathlib import Path
import sys
from typing import Any
import pytest

from open_dahua import DahuaH5AClient, OpenDahuaClient


class FakeProtocol:
    """In-memory fake protocol recording RPC calls."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, Any, int | None]] = []
        self.device_type = "DH-H5A"
        self.failures: dict[str, Exception] = {}
        self.coax_status = {"Speaker": "Off", "WhiteLight": "Off"}
        self.configs: dict[str, Any] = {
            "General": {"MachineName": "Sypialnia"},
            "AELensMask": [{"Enable": True, "Status": False}],
            "SmartMotionDetect": [
                {
                    "Enable": True,
                    "ObjectTypes": {"Human": True, "Animal": False},
                    "SmartTrack": False,
                    "Sensitivity": "Middle",
                }
            ],
            "MotionDetect": [{"Enable": True}],
            "AudioDetect": [
                {"Enable": True, "AnomalyDetect": True, "AnomalySensitive": 50}
            ],
            "LightGlobal": [{"Enable": True}],
            "Lighting": [[{"Mode": "Auto", "Correction": 50, "Sensitive": 3}]],
            "VideoInDayNight": [[{"Mode": "Brightness", "Delay": 2, "Sensitivity": 2}]],
            "VideoInOptions": [
                {"Mirror": False, "Flip": False, "NightOptions": {"Mirror": False, "Flip": False}}
            ],
            "VideoImageControl": [{"Mirror": False, "Flip": False, "Rotate90": 0}],
            "AudioInputVolume": [85],
            "AudioOutputVolume": [80],
            "AudioInDenoise": [{"enable": False}],
            "Encode": [
                {
                    "MainFormat": [{"AudioEnable": True}],
                    "ExtraFormat": [{"AudioEnable": True}],
                }
            ],
            "Sound": {
                "AlarmSound": "/usr/data/audiofiles/siren/alarm.wav",
                "AlarmSoundDuration": 10,
                "AlarmSoundVolume": 100,
            },
        }

    async def connect(self) -> int:
        return 1001

    async def close(self) -> None:
        return None

    async def rpc(
        self,
        method: str,
        params: Any = None,
        *,
        object_id: int | None = None,
        raise_on_error: bool = False,
    ) -> dict[str, Any]:
        self.calls.append((method, params, object_id))
        if method in self.failures:
            raise self.failures[method]
        if method == "magicBox.getDeviceType":
            return {"result": True, "params": {"type": self.device_type}}
        if method == "configManager.getConfig":
            name = params["name"]
            return {"result": True, "params": {"table": copy.deepcopy(self.configs.get(name))}}
        if method == "configManager.setConfig":
            name = params["name"]
            self.configs[name] = params["table"]
            return {"result": True, "params": {}}
        if method == "ptz.factory.instance":
            return {"result": 2, "params": None}
        if method == "speak.factory.instance":
            return {"result": 3, "params": None}
        if method == "ptz.getStatus":
            return {
                "result": True,
                "params": {
                    "status": {
                        "Postion": [12.5, 4.0, 1.0],
                        "MoveStatus": "Idle",
                        "PanTiltStatus": "Idle",
                        "Action": "Unknown",
                        "PresetID": 1,
                    }
                },
            }
        if method == "ptz.getPresets":
            return {
                "result": True,
                "params": {"presets": [{"Index": 1, "Name": "Sypialnia", "Position": [0, 0, 0]}]},
            }
        if method == "CoaxialControlIO.getStatus":
            return {"result": True, "params": {"status": self.coax_status}}
        if method == "speak.getStatus":
            return {"result": True, "params": {"Info": {"Status": 0, "PlayTimeLeft": 0}}}
        if method == "storage.getDeviceAllInfo":
            return {
                "result": True,
                "params": {
                    "info": [
                        {
                            "State": "Normal",
                            "Detail": [
                                {
                                    "Path": "/mnt/sd",
                                    "TotalBytes": 62534975488.0,
                                    "UsedBytes": 57407406080.0,
                                    "FreeBytes": 5127569408.0,
                                    "IsError": False,
                                    "HealthDataFlag": 1,
                                    "LifePercent": 96.0,
                                }
                            ],
                        }
                    ]
                },
            }
        if method == "eventManager.getEventIndexes":
            code = params["code"]
            return {
                "result": True,
                "params": {"indexes": [0]} if code == "SmartMotionHuman" else {},
            }
        return {"result": True, "params": {}}


@pytest.mark.asyncio
async def test_client_controls_and_full_state() -> None:
    """Verify privacy mask, AI toggles, night vision, PTZ, and full state aggregation."""
    client = DahuaH5AClient("192.0.2.10", "admin", "test_only_pass")
    fake = FakeProtocol()
    client.protocol = fake  # type: ignore[assignment]

    # Privacy Mode
    assert await client.get_privacy_mode() is False
    await client.set_privacy_mode(True)
    assert await client.get_privacy_mode() is True

    # Smart Motion & Pet Detection & Smart Track
    await client.set_pet_detection(True)
    await client.set_smart_track(True)
    await client.set_smart_sensitivity("High")
    scfg = await client.get_smart_motion_config()
    assert scfg["ObjectTypes"]["Animal"] is True
    assert scfg["SmartTrack"] is True
    assert scfg["Sensitivity"] == "High"

    # Night vision presets
    await client.set_night_vision("night")
    nv = await client.get_night_vision()
    assert nv == {"ir_mode": "Manual", "day_night_mode": "BlackWhite"}

    # PTZ step & preset
    await client.ptz_step("left", speed=5, duration=0.05)
    await client.ptz_goto_preset(1)

    # Full state aggregation
    state = await client.get_full_state()
    assert state.privacy_mode is True
    assert state.pet_detection is True
    assert state.smart_track is True
    assert state.human_active is True
    assert state.motion_active is False
    assert state.ptz.pan == 12.5
    assert len(state.presets) == 1
    assert state.presets[0].name == "Sypialnia"
    assert state.storage.present is True
    assert state.storage.used_percent == 91.8


@pytest.fixture(params=["standalone", "homeassistant"])
def camera_api(request: pytest.FixtureRequest) -> Any:
    """Exercise both shipped clients without importing Home Assistant itself."""
    if request.param == "standalone":
        return importlib.import_module("open_dahua")
    module_name = "_test_dahua_ha_api"
    if module_name not in sys.modules:
        api_dir = Path(__file__).resolve().parents[1] / "custom_components" / "dahua_h5a" / "api"
        spec = importlib.util.spec_from_file_location(
            module_name, api_dir / "__init__.py", submodule_search_locations=[str(api_dir)]
        )
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
    return sys.modules[module_name]


def make_client(camera_api: Any, model: str = "DH-H4A") -> tuple[Any, FakeProtocol]:
    client = camera_api.DahuaH5AClient("192.0.2.10", "admin", "test_only_pass")
    fake = FakeProtocol()
    fake.device_type = model
    client.protocol = fake
    return client, fake


@pytest.mark.asyncio
async def test_h4a_human_switch_uses_enable_and_preserves_filters(camera_api: Any) -> None:
    client, fake = make_client(camera_api)
    fake.configs["SmartMotionDetect"][0]["FutureSetting"] = {"preserve": True}
    original = copy.deepcopy(fake.configs["SmartMotionDetect"])

    await client.set_human_detection(False)
    assert fake.configs["SmartMotionDetect"][0]["Enable"] is False
    assert (await client.get_full_state()).human_detection is False
    await client.set_human_detection(True)
    assert (await client.get_full_state()).human_detection is True
    assert fake.configs["SmartMotionDetect"] == original
    assert sum(method == "magicBox.getDeviceType" for method, _, _ in fake.calls) == 1


@pytest.mark.asyncio
async def test_h5a_keeps_object_type_switch_behavior(camera_api: Any) -> None:
    client, fake = make_client(camera_api, "DH-H5A")
    await client.set_human_detection(False)
    config = fake.configs["SmartMotionDetect"][0]
    assert config["Enable"] is True
    assert config["ObjectTypes"]["Human"] is False
    await client.set_human_detection(True)
    assert fake.configs["SmartMotionDetect"][0]["ObjectTypes"]["Human"] is True


@pytest.mark.asyncio
async def test_device_info_primes_h4a_model_cache(camera_api: Any) -> None:
    client, fake = make_client(camera_api)
    info = await client.get_device_info()
    assert info.device_type == "DH-H4A"
    await client.set_human_detection(False)
    assert sum(method == "magicBox.getDeviceType" for method, _, _ in fake.calls) == 1
    assert fake.configs["SmartMotionDetect"][0]["ObjectTypes"]["Human"] is True


@pytest.mark.asyncio
async def test_human_state_respects_disabled_smart_motion(camera_api: Any) -> None:
    client, fake = make_client(camera_api, "DH-H5A")
    fake.configs["SmartMotionDetect"][0]["Enable"] = False
    assert (await client.get_full_state()).human_detection is False


@pytest.mark.asyncio
@pytest.mark.parametrize("speaker_method", ["speak.factory.instance", "speak.getStatus"])
async def test_missing_optional_rpcs_do_not_block_polling(camera_api: Any, speaker_method: str) -> None:
    client, fake = make_client(camera_api)
    fake.coax_status = {"Speaker": "On", "WhiteLight": "On"}
    for method in (speaker_method, "ptz.getPresets"):
        fake.failures[method] = camera_api.DahuaRpcError(
            method, {"code": 268632064, "message": "InterfaceNotFound"}
        )

    for _ in range(2):
        state = await client.get_full_state()
        assert state.motion_detection is True
        assert state.human_detection is True
        assert state.siren_active is True
        assert state.white_light_active is True
        assert state.presets == []

    for method in fake.failures:
        assert sum(name == method for name, _, _ in fake.calls) == 1

    # A new connection must probe again, rather than keep stale capability results.
    await client.connect()
    await client.get_full_state()
    for method in fake.failures:
        assert sum(name == method for name, _, _ in fake.calls) == 2


@pytest.mark.asyncio
@pytest.mark.parametrize("method", ["speak.factory.instance", "speak.getStatus", "ptz.getPresets"])
@pytest.mark.parametrize("error_kind", ["auth", "permission", "connection", "malformed"])
async def test_optional_rpc_fallbacks_preserve_other_errors(
    camera_api: Any, method: str, error_kind: str
) -> None:
    client, fake = make_client(camera_api)
    if error_kind == "auth":
        error = camera_api.DahuaAuthError("Authentication failed")
    elif error_kind == "permission":
        error = camera_api.DahuaRpcError(method, {"code": 268894210, "message": "PermissionDenied"})
    elif error_kind == "malformed":
        error = camera_api.DahuaRpcError(method, "unrecognised error payload")
    else:
        error = camera_api.DahuaConnectionError("Connection lost")
    fake.failures[method] = error
    with pytest.raises(type(error)) as raised:
        await client.get_full_state()
    assert raised.value is error


@pytest.mark.asyncio
async def test_motion_switch_preserves_existing_schedule(camera_api: Any) -> None:
    client, fake = make_client(camera_api)
    schedule = [["1 07:00:00-17:00:00"], ["0 00:00:00-23:59:59"]]
    fake.configs["MotionDetect"][0]["EventHandler"] = {"TimeSection": copy.deepcopy(schedule)}
    await client.set_motion_detection(False)
    assert fake.configs["MotionDetect"][0]["Enable"] is False
    await client.set_motion_detection(True)
    assert fake.configs["MotionDetect"][0]["EventHandler"]["TimeSection"] == schedule


@pytest.mark.asyncio
async def test_unserved_config_table_falls_back_to_defaults(camera_api: Any) -> None:
    client, fake = make_client(camera_api)
    fake.failures["configManager.getConfig"] = camera_api.DahuaRpcError(
        "configManager.getConfig", {"code": 268632064, "message": "InterfaceNotFound"}
    )
    state = await client._safe("x", client.get_config("Lighting"), {"fallback": True})
    assert state == {"fallback": True}


@pytest.mark.asyncio
async def test_safe_never_swallows_auth_errors(camera_api: Any) -> None:
    client, fake = make_client(camera_api)
    error = camera_api.DahuaAuthError("Authentication failed")
    fake.failures["configManager.getConfig"] = error
    with pytest.raises(camera_api.DahuaAuthError) as raised:
        await client._safe("x", client.get_config("Lighting"), None)
    assert raised.value is error


@pytest.mark.asyncio
async def test_white_light_is_reported_read_only(camera_api: Any) -> None:
    client, fake = make_client(camera_api)
    fake.coax_status = {"Speaker": "Off", "WhiteLight": "On"}
    state = await client.get_full_state()
    assert state.white_light_supported is True
    assert state.white_light_active is True
    fake.coax_status = {"Speaker": "Off"}
    state = await client.get_full_state()
    assert state.white_light_supported is False


@pytest.mark.asyncio
async def test_lighting_link_roundtrip_preserves_other_handler_keys(camera_api: Any) -> None:
    client, fake = make_client(camera_api)
    assert (await client.get_full_state()).lighting_link_supported is False
    handler = fake.configs["MotionDetect"][0].setdefault("EventHandler", {})
    handler["TimeSection"] = [["1 00:00:00-23:59:59"]]
    handler["LightingLink"] = {"Enable": False, "LightDuration": 30}
    state = await client.get_full_state()
    assert state.lighting_link_supported is True
    assert state.lighting_link_enabled is False
    assert state.lighting_link_duration == 30
    await client.set_lighting_link(enabled=True, duration=45)
    saved = fake.configs["MotionDetect"][0]["EventHandler"]
    assert saved["LightingLink"] == {"Enable": True, "LightDuration": 45}
    assert saved["TimeSection"] == [["1 00:00:00-23:59:59"]]


@pytest.mark.asyncio
async def test_set_lighting_link_requires_supported_model(camera_api: Any) -> None:
    client, _ = make_client(camera_api)
    with pytest.raises(camera_api.DahuaH5AError):
        await client.set_lighting_link(enabled=True)


@pytest.mark.asyncio
async def test_call_rpc_returns_raw_response(camera_api: Any) -> None:
    client, fake = make_client(camera_api)
    resp = await client.call_rpc("magicBox.getDeviceType")
    assert resp["params"]["type"] == fake.device_type


def make_detection_controller(camera_api: Any, fake_client: Any, saved: Any = None) -> tuple[Any, list]:
    module = importlib.import_module(camera_api.__name__ + ".detection")
    persisted = []

    async def save(data: dict) -> None:
        persisted.append(copy.deepcopy(data))

    return module.DetectionController(fake_client, save, saved), persisted


def add_detection_schedule(fake: FakeProtocol) -> None:
    fake.configs["MotionDetect"][0]["EventHandler"] = {
        "TimeSection": [["1 07:00:00-17:00:00", "0 00:00:00-23:59:59"] for _ in range(7)],
        "RecordEnable": True,
    }


@pytest.mark.asyncio
async def test_absent_tracking_field_is_unavailable_and_never_written(camera_api: Any) -> None:
    client, fake = make_client(camera_api)
    del fake.configs["SmartMotionDetect"][0]["SmartTrack"]
    await client.get_smart_motion_config()
    assert client.smart_tracking_supported is False
    with pytest.raises(camera_api.DahuaH5AError, match="local SmartTrack control"):
        await client.set_smart_track(True)
    assert not any(method == "configManager.setConfig" for method, _, _ in fake.calls)
    await client.connect()
    assert client.smart_tracking_supported is None


@pytest.mark.asyncio
async def test_manual_modes_override_and_restore_saved_plan(camera_api: Any) -> None:
    client, fake = make_client(camera_api)
    add_detection_schedule(fake)
    original = copy.deepcopy(fake.configs)
    controller, persisted = make_detection_controller(camera_api, client)
    await controller.refresh()
    assert controller.mode == "scheduled"
    assert len(persisted) == 1

    await controller.set_mode("on")
    assert controller.mode == "on"
    assert fake.configs["MotionDetect"][0]["EventHandler"]["TimeSection"] == [
        ["1 00:00:00-23:59:59", "0 00:00:00-23:59:59"] for _ in range(7)
    ]
    await controller.set_mode("off")
    assert controller.mode == "off"
    assert fake.configs["MotionDetect"][0]["Enable"] is False
    assert fake.configs["SmartMotionDetect"][0]["Enable"] is False
    await controller.set_mode("scheduled")
    assert controller.mode == "scheduled"
    assert fake.configs == original


@pytest.mark.asyncio
async def test_saved_plan_survives_controller_restart(camera_api: Any) -> None:
    client, fake = make_client(camera_api)
    add_detection_schedule(fake)
    original = copy.deepcopy(fake.configs)
    controller, persisted = make_detection_controller(camera_api, client)
    await controller.set_mode("on")
    replacement, _ = make_detection_controller(camera_api, client, persisted[0])
    await replacement.refresh()
    assert replacement.mode == "on"
    await replacement.set_mode("scheduled")
    assert fake.configs == original


@pytest.mark.asyncio
async def test_backup_failure_prevents_camera_writes(camera_api: Any) -> None:
    client, fake = make_client(camera_api)
    add_detection_schedule(fake)
    module = importlib.import_module(camera_api.__name__ + ".detection")

    async def fail_save(data: dict) -> None:
        raise OSError("Storage is unavailable")

    controller = module.DetectionController(client, fail_save)
    with pytest.raises(OSError):
        await controller.set_mode("on")
    assert not any(method == "configManager.setConfig" for method, _, _ in fake.calls)


@pytest.mark.asyncio
async def test_unknown_schedule_prevents_camera_writes(camera_api: Any) -> None:
    client, fake = make_client(camera_api)
    controller, _ = make_detection_controller(camera_api, client)
    with pytest.raises(camera_api.DahuaH5AError):
        await controller.set_mode("on")
    assert not any(method == "configManager.setConfig" for method, _, _ in fake.calls)


@pytest.mark.asyncio
@pytest.mark.parametrize("auth_failure", [False, True])
async def test_partial_mode_write_rolls_back_except_after_auth_rejection(
    camera_api: Any, auth_failure: bool
) -> None:
    client, fake = make_client(camera_api)
    add_detection_schedule(fake)
    fake.configs["SmartMotionDetect"][0]["Enable"] = False
    original = copy.deepcopy(fake.configs)
    original_rpc = fake.rpc
    failed = False
    error = camera_api.DahuaAuthError("Auth rejected") if auth_failure else camera_api.DahuaRpcError(
        "configManager.setConfig", {"code": 268894210, "message": "PermissionDenied"}
    )

    async def rpc(method: str, params: Any = None, **kwargs: Any) -> dict:
        nonlocal failed
        if method == "configManager.setConfig" and params["name"] == "SmartMotionDetect" and not failed:
            failed = True
            fake.calls.append((method, params, None))
            raise error
        return await original_rpc(method, params, **kwargs)

    fake.rpc = rpc
    controller, _ = make_detection_controller(camera_api, client)
    with pytest.raises(type(error)) as raised:
        await controller.set_mode("on")
    assert raised.value is error
    if auth_failure:
        writes = [params["name"] for method, params, _ in fake.calls if method == "configManager.setConfig"]
        assert writes == ["MotionDetect", "SmartMotionDetect"]
    else:
        assert fake.configs == original
