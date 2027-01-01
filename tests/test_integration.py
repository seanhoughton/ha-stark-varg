"""Exercise config flows and entity setup with synthetic bike data."""

from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

import pytest
import voluptuous as vol
from homeassistant import bootstrap, loader
from homeassistant.config_entries import SOURCE_RECONFIGURE, SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import device_registry as dr

from custom_components.stark_varg.api import DOMAIN, CannotConnect, InvalidAuth

DATA = {
    "control": False,
    "next_schedule": "2027-01-01T00:00:00Z",
    "fault": "Example fault",
    "dead_cells": 0,
    "charger": "3.3 kW",
    "phone_battery": 82,
    "ok": True,
    "vin": "TEST123",
    "soc": 0,
    "charging": False,
    "bike_connected": True,
    "updated": "2026-01-01T00:00:00Z",
    "temp_min_c": None,
}


@pytest.mark.asyncio
async def test_bike(tmp_path):
    (tmp_path / "custom_components").symlink_to(
        Path("custom_components").resolve(), target_is_directory=True
    )
    hass = HomeAssistant(str(tmp_path))
    loader.async_setup(hass)
    await bootstrap.async_from_config_dict({}, hass)
    try:
        flow = hass.config_entries.flow
        with (
            patch("custom_components.stark_varg.async_get_clientsession"),
            patch("custom_components.stark_varg.config_flow.async_get_clientsession"),
            patch(
                "custom_components.stark_varg.config_flow.fetch", return_value=DATA
            ) as validate,
            patch("custom_components.stark_varg.fetch", return_value=DATA) as poll,
        ):

            async def add():
                return await flow.async_init(
                    DOMAIN,
                    context={"source": SOURCE_USER},
                    data={"api_key": "Bearer test"},
                )

            validate.side_effect = InvalidAuth
            assert (await add())["errors"] == {"base": "invalid_auth"}
            validate.side_effect = None
            entry = (await add())["result"]
            await hass.async_block_till_done()
            assert entry.data["api_key"] == "test"
            assert poll.await_count == 1
            assert hass.states.get("sensor.stark_varg_charge").state == "0"
            assert hass.states.get("binary_sensor.stark_varg_charging").state == "off"
            assert (
                hass.states.get("sensor.stark_varg_battery_temp_min").state
                == "unavailable"
            )
            assert hass.states.get("sensor.stark_varg_updated").state.startswith("2026")
            assert hass.states.is_state("sensor.stark_varg_phone_battery", "82")
            assert hass.states.is_state("sensor.stark_varg_charger", "3.3 kW")
            assert hass.states.is_state("sensor.stark_varg_dead_cells", "0")
            assert hass.states.is_state("sensor.stark_varg_fault", "Example fault")
            assert hass.states.is_state(
                "sensor.stark_varg_next_schedule", "2027-01-01T00:00:00Z"
            )
            assert hass.states.is_state(
                "binary_sensor.stark_varg_charging_control_available", "off"
            )
            expected = {
                "sensor.stark_varg_" + suffix
                for suffix in (
                    "phone_battery",
                    "charger",
                    "dead_cells",
                    "fault",
                    "next_schedule",
                    "charge",
                    "charging_power",
                    "charge_limit",
                    "until_charging_ends",
                    "power_setting",
                    "cell_imbalance",
                    "battery_voltage",
                    "battery_temp_min",
                    "battery_temp_max",
                    "mileage",
                    "engine_hours",
                    "stark_engine_hours",
                    "charging_completion",
                    "updated",
                )
            } | {
                "binary_sensor.stark_varg_" + suffix
                for suffix in (
                    "charging_control_available",
                    "charging",
                    "charger_plugged_in",
                    "motorcycle_connected",
                    "phone_online",
                    "telemetry_fresh",
                )
            }
            assert {
                eid for eid in hass.states.async_entity_ids() if ".stark_varg_" in eid
            } == expected

            fresh = "binary_sensor.stark_varg_telemetry_fresh"
            now = datetime.now(UTC)
            for seconds, state in [
                (0, "on"),
                (179, "on"),
                (181, "off"),
                (-61, "off"),
                (-59, "on"),
            ]:
                stamp = (now - timedelta(seconds=seconds)).isoformat()
                poll.return_value = {**DATA, "updated": stamp, "bike_connected": False}
                await entry.runtime_data.async_refresh()
                assert hass.states.is_state(fresh, state)
            device = dr.async_get(hass).async_get_device(
                identifiers={(DOMAIN, DATA["vin"])}
            )
            settings = {"device_id": device.id, "power_w": 1500, "limit_pct": 80}

            async def action(name="set_charging", fields=settings):
                await hass.services.async_call(DOMAIN, name, fields, blocking=True)

            with (
                patch("custom_components.stark_varg.actions.send_command") as send,
                patch("custom_components.stark_varg.actions.async_get_clientsession"),
            ):
                live = {
                    **DATA,
                    "updated": now.isoformat(),
                    "phone_online": True,
                    "control": True,
                }
                for change in [
                    {"control": False},
                    {"control": "true"},
                    {"phone_online": False},
                    {"bike_connected": False},
                    {"updated": DATA["updated"]},
                ]:
                    poll.return_value = {**live, **change}
                    await entry.runtime_data.async_refresh()
                    with pytest.raises(ServiceValidationError):
                        await action()
                send.assert_not_called()
                poll.return_value = live
                await entry.runtime_data.async_refresh()
                for bad in [
                    {"power_w": 0},
                    {"power_w": True},
                    {"power_w": 3301},
                    {"limit_pct": 101},
                    {"limit_pct": 50.5},
                ]:
                    with pytest.raises(vol.Invalid):
                        await action(fields={**settings, **bad})
                send.assert_not_called()
                await action()
                assert send.await_args.args[2] == {
                    "kind": "set",
                    "power_w": 1500,
                    "limit_pct": 80,
                }

                await action("stop_charging", {"device_id": device.id})
                assert send.await_args.args[2] == {"kind": "stop"}

            # Expiry must propagate without another API request.
            module = "custom_components.stark_varg.binary_sensor"
            with patch(f"{module}.async_track_point_in_utc_time") as schedule:
                poll.return_value = {**DATA, "updated": now.isoformat()}
                await entry.runtime_data.async_refresh()
                _, expire, deadline = schedule.call_args.args
                assert hass.states.is_state(fresh, "on")
                with patch(f"{module}.dt_util.utcnow", return_value=deadline):
                    expire(deadline)
                assert hass.states.is_state(fresh, "off")

            for invalid in [None, "broken", "2026-01-01T00:00:00"]:
                poll.return_value = {**DATA, "updated": invalid}
                await entry.runtime_data.async_refresh()
                assert hass.states.is_state(fresh, "unavailable")

            poll.side_effect = CannotConnect
            await entry.runtime_data.async_refresh()
            assert all(hass.states.is_state(eid, "unavailable") for eid in expected)
            poll.side_effect = None
            poll.return_value = {**DATA, "soc": 42, "charging": True}
            await entry.runtime_data.async_refresh()
            assert hass.states.is_state("sensor.stark_varg_charge", "42")
            assert hass.states.is_state("binary_sensor.stark_varg_charging", "on")
            assert (await add())["reason"] == "already_configured"

            async def replace():
                return await flow.async_init(
                    DOMAIN,
                    context={"source": SOURCE_RECONFIGURE, "entry_id": entry.entry_id},
                    data={"api_key": "replacement"},
                )

            validate.return_value = dict(DATA, vin="OTHER")
            assert (await replace())["reason"] == "unique_id_mismatch"
            validate.return_value = DATA
            assert (await replace())["reason"] == "reconfigure_successful"
            await hass.async_block_till_done()
            assert entry.data["api_key"] == "replacement"
            poll.side_effect = InvalidAuth
            await entry.runtime_data.async_refresh()
            await hass.async_block_till_done()
            (reauth,) = [
                item
                for item in flow.async_progress_by_handler(DOMAIN)
                if item["context"]["source"] == "reauth"
            ]
            poll.side_effect = None
            result = await flow.async_configure(
                reauth["flow_id"], {"api_key": "renewed"}
            )
            assert result["reason"] == "reauth_successful"
            await hass.async_block_till_done()
            assert entry.data["api_key"] == "renewed"
            assert hass.states.is_state("sensor.stark_varg_charge", "42")
            assert await hass.config_entries.async_unload(entry.entry_id)
    finally:
        await hass.async_stop(force=True)
