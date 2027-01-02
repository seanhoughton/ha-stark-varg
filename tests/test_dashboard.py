"""Bundled resources, dashboard ownership and per-bike settings."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import pytest
from homeassistant.components import frontend
from homeassistant.components.lovelace.const import LOVELACE_DATA
from homeassistant.core import HomeAssistant

from custom_components.stark_varg import dashboard


@pytest.mark.asyncio
async def test_garage_lifecycle(tmp_path, monkeypatch):
    hass = HomeAssistant(str(tmp_path))
    dashboards = {}
    hass.data[LOVELACE_DATA] = SimpleNamespace(dashboards=dashboards)
    hass.data[frontend.DATA_EXTRA_MODULE_URL] = Mock()
    try:
        http = Mock(async_register_static_paths=AsyncMock())
        with (
            patch.object(HomeAssistant, "http", http),
            patch.object(
                dashboard,
                "async_get_integration",
                AsyncMock(return_value=SimpleNamespace(version="0.3.0")),
            ),
        ):
            await dashboard.async_install(hass)
        http.async_register_static_paths.assert_awaited_once()
        hass.data[frontend.DATA_EXTRA_MODULE_URL].add.assert_called_once_with(
            "/stark_varg/garage.js?v=0.3.0"
        )
        registry = Mock()
        registry.async_get_device.side_effect = lambda identifiers: SimpleNamespace(
            id=next(iter(identifiers))[1] + "-device"
        )
        monkeypatch.setattr(dashboard.dr, "async_get", lambda hass: registry)
        first = Mock(
            unique_id="first",
            options={
                "pro": True,
                "garage_temperature": "sensor.room",
                "secret": "private",
            },
        )
        second = Mock(unique_id="second", options={})
        dashboard.async_show(hass, first)
        dashboard.async_show(hass, second)
        panel = dashboards[dashboard.PATH]
        assert await panel.async_load(False) == {
            "strategy": {
                "type": "custom:varg-garage",
                "bikes": {"first-device": {}, "second-device": {}},
            }
        }
        assert (await dashboards["varg-pro"].async_load(False))["strategy"][
            "bikes"
        ] == {"first-device": {"garage_temperature": "sensor.room"}}
        for call in first.async_on_unload.call_args_list:
            call.args[0]()
        assert "varg-pro" not in dashboards
        assert panel.bikes == {"second-device": {}}
        assert dashboards[dashboard.PATH] is panel
        second.async_on_unload.call_args.args[0]()
        assert dashboard.PATH not in dashboards
        assert dashboard.PATH not in hass.data[frontend.DATA_PANELS]
        dashboards[dashboard.PATH] = existing = object()
        dashboard.async_show(hass, Mock(unique_id="third", options={}))
        assert dashboards[dashboard.PATH] is existing
    finally:
        await hass.async_stop(force=True)


@pytest.mark.asyncio
async def test_dashboard_options():
    from homeassistant.helpers import config_validation as cv
    from voluptuous_serialize import convert

    from custom_components.stark_varg.config_flow import DashboardOptions

    flow = DashboardOptions()
    with patch.object(
        DashboardOptions,
        "config_entry",
        SimpleNamespace(options={"garage_temperature": "sensor.room"}),
    ):
        form = await flow.async_step_init()
        schema = form["data_schema"]
        fields = {
            field["name"]: field
            for field in convert(schema, custom_serializer=cv.custom_serializer)
        }
        assert fields["garage_temperature"]["selector"]["entity"]["device_class"] == [
            "temperature"
        ]
        assert schema({}) == {"garage": True, "pro": False, "accent": "factory"}
        assert (await flow.async_step_init(schema({"pro": True})))["data"].get(
            "garage_temperature"
        ) is None
        assert (await flow.async_step_init(schema({"image": "https://example.org"})))[
            "errors"
        ]["image"] == "invalid_image"
