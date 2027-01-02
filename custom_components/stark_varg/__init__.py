"""Stark Varg telemetry via VargLink."""

import logging
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_API_KEY, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from . import dashboard
from .actions import register_actions
from .api import DOMAIN, CannotConnect, InvalidAuth, fetch

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR]


async def async_setup(hass, config):
    register_actions(hass)
    await dashboard.async_install(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    session = async_get_clientsession(hass)

    async def update():
        try:
            data = await fetch(session, entry.data[CONF_API_KEY])
        except InvalidAuth as err:
            raise ConfigEntryAuthFailed("VargLink key rejected") from err
        except CannotConnect as err:
            raise UpdateFailed("Could not read VargLink telemetry") from err
        if data["vin"] != entry.unique_id:
            raise ConfigEntryAuthFailed("Key belongs to another bike")
        return data

    coordinator = DataUpdateCoordinator(
        hass,
        logging.getLogger(__name__),
        name=DOMAIN,
        config_entry=entry,
        update_interval=timedelta(minutes=1),
        update_method=update,
    )
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    dashboard.async_show(hass, entry)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
