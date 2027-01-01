"""Diagnostics without credentials, bike identifiers or telemetry values."""


async def async_get_config_entry_diagnostics(hass, entry):
    coordinator = entry.runtime_data
    return {
        "last_update_success": coordinator.last_update_success,
        "fields_present": sorted(
            key for key, value in coordinator.data.items() if value is not None
        ),
    }
