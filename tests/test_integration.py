"""Exercise config flows and entity setup with synthetic bike data."""

from pathlib import Path
from unittest.mock import patch

import pytest
from homeassistant import bootstrap, loader
from homeassistant.config_entries import SOURCE_RECONFIGURE, SOURCE_USER
from homeassistant.core import HomeAssistant

from custom_components.stark_varg.api import DOMAIN, InvalidAuth

DATA = {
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
            assert await hass.config_entries.async_unload(entry.entry_id)
    finally:
        await hass.async_stop(force=True)
