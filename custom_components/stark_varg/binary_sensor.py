"""Charger and connectivity sensors."""

from datetime import timedelta

from homeassistant.components.binary_sensor import BinarySensorDeviceClass as Device
from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.components.binary_sensor import (
    BinarySensorEntityDescription as Description,
)
from homeassistant.core import callback
from homeassistant.helpers.event import async_track_point_in_utc_time
from homeassistant.util import dt as dt_util

from .entity import VargEntity

SENSORS = (
    Description(
        key="control", name="Charging control available", icon="mdi:shield-key"
    ),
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
    entities = [VargBinarySensor(entry.runtime_data, desc) for desc in SENSORS]
    entities.append(
        TelemetryFresh(
            entry.runtime_data,
            Description(
                key="telemetry_fresh",
                name="Telemetry fresh",
                icon="mdi:clock-check-outline",
            ),
        )
    )
    async_add_entities(entities)


class VargBinarySensor(VargEntity, BinarySensorEntity):
    @property
    def is_on(self):
        return self.value if isinstance(self.value, bool) else None


class TelemetryFresh(VargEntity, BinarySensorEntity):
    """Track the age of the bike timestamp independently of cloud connectivity."""

    _cancel_timer = None

    @property
    def value(self):
        raw = self.coordinator.data.get("updated")
        if not isinstance(raw, str):
            return None
        stamp = dt_util.parse_datetime(raw)
        return stamp if stamp and stamp.tzinfo else None

    @property
    def is_on(self):
        stamp = self.value
        if stamp is None:
            return None
        age = dt_util.utcnow() - stamp
        return -timedelta(minutes=1) <= age <= timedelta(minutes=3)

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(self._clear_timer)
        self._schedule_boundary()

    @callback
    def _clear_timer(self):
        if self._cancel_timer:
            self._cancel_timer()
            self._cancel_timer = None

    @callback
    def _handle_coordinator_update(self):
        self._schedule_boundary()
        super()._handle_coordinator_update()

    @callback
    def _schedule_boundary(self):
        """Update even when no new reading arrives at the three-minute mark."""
        self._clear_timer()
        stamp = self.value
        if not self.available:
            return
        now = dt_util.utcnow()
        for boundary in (
            stamp - timedelta(minutes=1),
            stamp + timedelta(minutes=3, microseconds=1),
        ):
            if boundary > now:
                self._cancel_timer = async_track_point_in_utc_time(
                    self.hass, self._on_boundary, boundary
                )
                break

    @callback
    def _on_boundary(self, now):
        self._cancel_timer = None
        self._schedule_boundary()
        self.async_write_ha_state()
