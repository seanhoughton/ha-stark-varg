"""Battery, charging and usage sensors."""

import json

from homeassistant.components.sensor import SensorDeviceClass as Device
from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
)
from homeassistant.components.sensor import SensorStateClass as State
from homeassistant.util.dt import parse_datetime

from .entity import VargEntity


def sensor(key, name, unit=None, kind=None, state=None):
    return SensorEntityDescription(
        key=key,
        name=name,
        native_unit_of_measurement=unit,
        device_class=kind,
        state_class=state,
    )


TEXT_FIELDS = {"next_schedule", "fault", "charger"}

SENSORS = (
    sensor("next_schedule", "Next schedule"),
    sensor("fault", "Fault"),
    sensor("dead_cells", "Dead cells"),
    sensor("charger", "Charger"),
    sensor("phone_battery", "Phone battery", "%", Device.BATTERY, State.MEASUREMENT),
    sensor("soc", "Charge", "%", Device.BATTERY, State.MEASUREMENT),
    sensor("power_w", "Charging power", "W", Device.POWER, State.MEASUREMENT),
    sensor("limit_pct", "Charge limit", "%"),
    sensor("charge_eta_min", "Until charging ends", "min", Device.DURATION),
    sensor("set_power_w", "Power setting", "W", Device.POWER),
    sensor("cell_delta_mv", "Cell imbalance", "mV", Device.VOLTAGE, State.MEASUREMENT),
    sensor("pack_v", "Battery voltage", "V", Device.VOLTAGE, State.MEASUREMENT),
    sensor(
        "temp_min_c", "Battery temp min", "°C", Device.TEMPERATURE, State.MEASUREMENT
    ),
    sensor(
        "temp_max_c", "Battery temp max", "°C", Device.TEMPERATURE, State.MEASUREMENT
    ),
    sensor("odometer_km", "Mileage", "km", Device.DISTANCE, State.TOTAL_INCREASING),
    sensor(
        "engine_hours", "Engine hours", "h", Device.DURATION, State.TOTAL_INCREASING
    ),
    sensor(
        "engine_hours_stark", "Stark engine hours", "h", Device.DURATION, State.TOTAL
    ),
    sensor("charge_done_at", "Charging completion", kind=Device.TIMESTAMP),
    sensor("updated", "Updated", kind=Device.TIMESTAMP),
)


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(VargSensor(entry.runtime_data, desc) for desc in SENSORS)


class VargSensor(VargEntity, SensorEntity):
    @property
    def native_value(self):
        value = self.value
        if self.entity_description.key in TEXT_FIELDS:
            if value is None:
                return None
            # Preserve unrecognized structured reports without exceeding HA's state limit.
            text = (
                value
                if isinstance(value, str)
                else json.dumps(value, ensure_ascii=False, sort_keys=True)
            )
            return text if len(text) <= 255 else text[:254] + "…"
        if self.device_class == Device.TIMESTAMP:
            if not isinstance(value, str):
                return None
            parsed = parse_datetime(value, raise_on_error=False)
            return parsed if parsed and parsed.tzinfo else None
        return value if type(value) in (float, int) else None
