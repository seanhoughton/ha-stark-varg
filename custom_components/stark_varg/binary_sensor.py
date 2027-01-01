"""Charger and connectivity sensors."""

from homeassistant.components.binary_sensor import BinarySensorDeviceClass as Device
from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.components.binary_sensor import (
    BinarySensorEntityDescription as Description,
)

from .entity import VargEntity

SENSORS = (
    Description(key="charging", name="Charging", device_class=Device.BATTERY_CHARGING),
    Description(key="plugged", name="Charger plugged in", device_class=Device.PLUG),
    Description(
        key="bike_connected",
        name="Motorcycle connected",
        device_class=Device.CONNECTIVITY,
    ),
    Description(
        key="phone_online", name="Phone online", device_class=Device.CONNECTIVITY
    ),
)


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(VargBinarySensor(entry.runtime_data, desc) for desc in SENSORS)


class VargBinarySensor(VargEntity, BinarySensorEntity):
    @property
    def is_on(self):
        return self.value if isinstance(self.value, bool) else None
