"""Home Assistant charging actions for a single selected motorcycle."""

from datetime import timedelta

import voluptuous as vol
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_API_KEY
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import dt

from .api import DOMAIN
from .commands import send_command


def integer(value):
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if type(value) is not int:
        raise vol.Invalid("Use whole numbers.")
    return value


def register_actions(hass):
    busy = set()

    async def handle(call):
        device = dr.async_get(hass).async_get(call.data["device_id"])
        if device is None:
            raise ServiceValidationError("Select a Stark Varg device.")
        entries = [
            entry
            for entry in hass.config_entries.async_entries(DOMAIN)
            if entry.entry_id in device.config_entries
            and (DOMAIN, entry.unique_id) in device.identifiers
            and entry.state == ConfigEntryState.LOADED
        ]
        if len(entries) != 1:
            raise ServiceValidationError("Select one connected Stark Varg device.")
        entry = entries[0]
        coordinator = entry.runtime_data
        if entry.entry_id in busy:
            raise HomeAssistantError("A charging command is already in progress.")
        data = coordinator.data
        if not coordinator.last_update_success or data.get("control") is not True:
            raise ServiceValidationError(
                "A working VargLink charging control key is required."
            )
        stamp = data.get("updated")
        updated = dt.parse_datetime(stamp) if isinstance(stamp, str) else None
        if (
            data.get("bike_connected") is not True
            or data.get("phone_online") is not True
            or not updated
            or not updated.tzinfo
            or not -timedelta(minutes=1)
            <= dt.utcnow() - updated
            <= timedelta(minutes=3)
        ):
            raise ServiceValidationError(
                "Check bike and phone connectivity and telemetry freshness."
            )
        payload = (
            {"kind": "stop"}
            if call.service == "stop_charging"
            else {
                "kind": "set",
                "power_w": call.data["power_w"],
                "limit_pct": call.data["limit_pct"],
            }
        )
        busy.add(entry.entry_id)
        try:
            await send_command(
                async_get_clientsession(hass), entry.data[CONF_API_KEY], payload
            )
        finally:
            busy.discard(entry.entry_id)

    hass.services.async_register(
        DOMAIN,
        "set_charging",
        handle,
        schema=vol.Schema(
            {
                vol.Required("device_id"): str,
                vol.Required("power_w"): vol.All(integer, vol.Range(min=1, max=3300)),
                vol.Required("limit_pct"): vol.All(integer, vol.Range(min=1, max=100)),
            }
        ),
    )
    hass.services.async_register(
        DOMAIN,
        "stop_charging",
        handle,
        schema=vol.Schema({vol.Required("device_id"): str}),
    )
