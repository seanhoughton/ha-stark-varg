"""Register the bundled Varg Garage without modifying stored dashboards."""

import logging
from pathlib import Path

from homeassistant.components import frontend
from homeassistant.components.http import StaticPathConfig
from homeassistant.components.lovelace.const import LOVELACE_DATA
from homeassistant.components.lovelace.dashboard import LovelaceYAML
from homeassistant.core import callback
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
        [StaticPathConfig(URL, str(ROOT / "www" / "garage.js"), False)]
    )
    frontend.add_extra_js_url(hass, f"{URL}?v={integration.version}")


@callback
def async_show(hass, entry):
    """Share a dashboard across bikes and remove only the panel we created."""
    data = hass.data.get(LOVELACE_DATA)
    if not data or frontend.DATA_EXTRA_MODULE_URL not in hass.data:
        return
    owners = hass.data.setdefault("stark_varg_garage", set())
    if not owners:
        if PATH in data.dashboards or PATH in hass.data.get(frontend.DATA_PANELS, {}):
            _LOGGER.warning(
                "The Varg Garage path is in use. Skipping automatic dashboard"
            )
            return
        config = {
            "title": "Varg Garage",
            "mode": "yaml",
            "show_in_sidebar": True,
            "icon": "mdi:motorbike-electric",
            "require_admin": False,
            "filename": str(ROOT / "garage.yaml"),
        }
        dashboard = LovelaceYAML(hass, PATH, config)
        frontend.async_register_built_in_panel(
            hass,
            "lovelace",
            frontend_url_path=PATH,
            sidebar_title=config["title"],
            sidebar_icon=config["icon"],
            config={"mode": "yaml"},
        )
        data.dashboards[PATH] = dashboard
        hass.data["stark_varg_dashboard"] = dashboard
    owners.add(entry.entry_id)

    @callback
    def remove():
        owners.discard(entry.entry_id)
        if not owners and data.dashboards.get(PATH) is hass.data.pop(
            "stark_varg_dashboard", None
        ):
            data.dashboards.pop(PATH, None)
            frontend.async_remove_panel(hass, PATH)

    entry.async_on_unload(remove)
