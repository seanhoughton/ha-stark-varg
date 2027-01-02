"""Shared bike identity and availability."""

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import DOMAIN


class VargEntity(CoordinatorEntity):
    """One field from the shared snapshot."""

    _attr_has_entity_name = True

    def __init__(self, coordinator, description):
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_translation_key = description.key
        data = coordinator.data
        vin = data["vin"]
        self._attr_unique_id = f"{vin}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, vin)},
            manufacturer="Stark Future",
            model=data.get("model") or "Varg",
            name="Stark Varg",
            sw_version=data.get("firmware"),
        )

    @property
    def value(self):
        return self.coordinator.data.get(self.entity_description.key)

    @property
    def available(self):
        return super().available and self.value is not None
