"""Set up a bike or replace its read-only key."""

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow
from homeassistant.const import CONF_API_KEY
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import DOMAIN, CannotConnect, InvalidAuth, fetch

SCHEMA = vol.Schema(
    {
        vol.Required(CONF_API_KEY): TextSelector(
            TextSelectorConfig(type=TextSelectorType.PASSWORD)
        )
    }
)


class StarkVargFlow(ConfigFlow, domain=DOMAIN):
    """One entry per VIN."""

    async def async_step_user(self, user_input=None):
        return await self._key_form("user", user_input)

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        return await self._key_form("reauth_confirm", user_input)

    async def async_step_reconfigure(self, user_input=None):
        return await self._key_form("reconfigure", user_input)

    async def _key_form(self, step, user_input):
        errors = {}
        if user_input is not None:
            key = user_input[CONF_API_KEY].strip()
            if key.lower().startswith("bearer "):
                key = key[7:].strip()
            try:
                if not key or not key.isprintable() or " " in key:
                    raise InvalidAuth
                data = await fetch(async_get_clientsession(self.hass), key)
            except InvalidAuth:
                errors["base"] = "invalid_auth"
            except CannotConnect:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(data["vin"])
                if step == "user":
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(
                        title=data.get("bike") or "Stark Varg", data={CONF_API_KEY: key}
                    )
                entry = (
                    self._get_reauth_entry()
                    if step == "reauth_confirm"
                    else self._get_reconfigure_entry()
                )
                self._abort_if_unique_id_mismatch()
                return self.async_update_reload_and_abort(
                    entry,
                    data_updates={CONF_API_KEY: key},
                    reason="reauth_successful"
                    if step == "reauth_confirm"
                    else "reconfigure_successful",
                )
        return self.async_show_form(step_id=step, data_schema=SCHEMA, errors=errors)
