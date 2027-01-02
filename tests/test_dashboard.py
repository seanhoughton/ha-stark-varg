"""Bundled resources, dashboard ownership and actual packaged YAML."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import pytest
from homeassistant.components import frontend
from homeassistant.components.lovelace.const import LOVELACE_DATA
from homeassistant.core import HomeAssistant

from custom_components.stark_varg import dashboard


@pytest.mark.asyncio
async def test_garage_lifecycle(tmp_path):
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
        first = Mock(entry_id="first")
        second = Mock(entry_id="second")
        dashboard.async_show(hass, first)
        dashboard.async_show(hass, second)
        panel = dashboards[dashboard.PATH]
        assert await panel.async_load(False) == {
            "strategy": {"type": "custom:varg-garage"}
        }
        first.async_on_unload.call_args.args[0]()
        assert dashboards[dashboard.PATH] is panel
        second.async_on_unload.call_args.args[0]()
        assert dashboard.PATH not in dashboards
        assert dashboard.PATH not in hass.data[frontend.DATA_PANELS]
        dashboards[dashboard.PATH] = existing = object()
        dashboard.async_show(hass, Mock(entry_id="third"))
        assert dashboards[dashboard.PATH] is existing
    finally:
        await hass.async_stop(force=True)
