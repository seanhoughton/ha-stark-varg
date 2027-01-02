"""Register bundled views without modifying stored dashboards."""

import logging
from pathlib import Path

from homeassistant.components import frontend
from homeassistant.components.http import StaticPathConfig
from homeassistant.components.lovelace.const import LOVELACE_DATA
from homeassistant.components.lovelace.dashboard import LovelaceConfig
from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.json import json_bytes, json_fragment
from homeassistant.loader import async_get_integration

from .api import DOMAIN

_LOGGER = logging.getLogger(__name__)
PATH = "varg-garage"
ROOT = Path(__file__).parent
URL = "/stark_varg/garage.js"


async def async_install(hass):
    """Serve one versioned frontend module per HA process."""
    if (
        LOVELACE_DATA not in hass.data
        or frontend.DATA_EXTRA_MODULE_URL not in hass.data
    ):
        return
    integration = await async_get_integration(hass, DOMAIN)
    await hass.http.async_register_static_paths(
        [
            StaticPathConfig(URL, str(ROOT / "www" / "garage.js"), False),
            StaticPathConfig(
                "/stark_varg/varg-pro.png", str(ROOT / "www" / "varg-pro.png"), False
            ),
        ]
    )
    frontend.add_extra_js_url(hass, f"{URL}?v={integration.version}")


class BikeDashboard(LovelaceConfig):
    """Read-only strategy, limited to opted-in devices and display settings."""

    mode = "yaml"

    def __init__(self, hass, path, config):
        super().__init__(hass, path, config)
        self.bikes = {}

    async def async_get_info(self):
        return {"mode": self.mode, "views": len(self.bikes)}

    async def async_load(self, force):
        return {
            "strategy": {"type": f"custom:{self.url_path}", "bikes": self.bikes.copy()}
        }

    async def async_json(self, force):
        return json_fragment(json_bytes(await self.async_load(force)))


@callback
def async_show(hass, entry):
    """Share each sidebar panel across participating bikes."""
    data = hass.data.get(LOVELACE_DATA)
    if not data or frontend.DATA_EXTRA_MODULE_URL not in hass.data:
        return
    device = dr.async_get(hass).async_get_device(
        identifiers={(DOMAIN, entry.unique_id)}
    )
    if not device:
        return
    if entry.options.get("garage", True):
        _show(hass, entry, device.id, PATH, "Varg Garage", {})
    if entry.options.get("pro"):
        settings = {
            k: entry.options[k]
            for k in ("garage_temperature", "label", "image", "accent")
            if k in entry.options
        }
        _show(hass, entry, device.id, "varg-pro", "Varg Pro", settings)


@callback
def _show(hass, entry, device_id, path, title, settings):
    dashboards = hass.data[LOVELACE_DATA].dashboards
    dashboard = dashboards.get(path)
    if not isinstance(dashboard, BikeDashboard):
        if path in dashboards or path in hass.data.get(frontend.DATA_PANELS, {}):
            _LOGGER.warning("Skipping %s because its path is in use", title)
            return
        config = {
            "title": title,
            "mode": "yaml",
            "show_in_sidebar": True,
            "icon": "mdi:motorbike-electric",
            "require_admin": False,
        }
        dashboard = BikeDashboard(hass, path, config)
        dashboards[path] = dashboard
        frontend.async_register_built_in_panel(
            hass,
            "lovelace",
            frontend_url_path=path,
            sidebar_title=title,
            sidebar_icon=config["icon"],
            config={"mode": "yaml"},
        )
    dashboard.bikes[device_id] = settings

    @callback
    def remove():
        dashboard.bikes.pop(device_id, None)
        if not dashboard.bikes and dashboards.get(path) is dashboard:
            dashboards.pop(path)
            frontend.async_remove_panel(hass, path)

    entry.async_on_unload(remove)
