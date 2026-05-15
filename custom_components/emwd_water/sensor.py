import logging
from datetime import datetime

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfVolume
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CF_TO_GALLONS, CONF_METER_ID, DOMAIN
from .coordinator import EMWDCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: EMWDCoordinator = hass.data[DOMAIN][entry.entry_id]
    meter_id = entry.data[CONF_METER_ID]

    async_add_entities([
        EMWDCurrentHourSensor(coordinator, entry, meter_id),
        EMWDCurrentHourGallonsSensor(coordinator, entry, meter_id),
        EMWDDailyUsageSensor(coordinator, entry, meter_id),
        EMWDDailyUsageGallonsSensor(coordinator, entry, meter_id),
    ])


def _current_hour_index() -> int:
    return datetime.now().hour


def _latest_hour_with_data(usage: list) -> int | None:
    for i in range(len(usage) - 1, -1, -1):
        if usage[i] is not None and usage[i] > 0:
            return i
    for i in range(len(usage) - 1, -1, -1):
        if usage[i] is not None:
            return i
    return None


def _hourly_breakdown(data: dict) -> dict:
    categories = data.get("categories", [])
    usage = data.get("usage", [])
    cumulative = data.get("cumulative", [])
    breakdown = {}
    for i, cat in enumerate(categories):
        breakdown[cat] = {
            "usage_cf": usage[i] if i < len(usage) else None,
            "usage_gallons": round(usage[i] * CF_TO_GALLONS, 2) if i < len(usage) and usage[i] is not None else None,
            "cumulative_cf": cumulative[i] if i < len(cumulative) else None,
        }
    return breakdown


class EMWDBaseSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: EMWDCoordinator,
        entry: ConfigEntry,
        meter_id: str,
    ) -> None:
        super().__init__(coordinator)
        self._meter_id = meter_id
        self._attr_device_info = {
            "identifiers": {(DOMAIN, meter_id)},
            "name": f"EMWD Meter {meter_id}",
            "manufacturer": "Eastern Municipal Water District",
            "model": "Smart Meter",
        }


class EMWDCurrentHourSensor(EMWDBaseSensor):
    _attr_name = "Current Hour Usage"
    _attr_native_unit_of_measurement = "ft³"
    _attr_device_class = SensorDeviceClass.WATER
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:water"

    def __init__(self, coordinator, entry, meter_id):
        super().__init__(coordinator, entry, meter_id)
        self._attr_unique_id = f"{meter_id}_current_hour_cf"

    @property
    def native_value(self):
        if not self.coordinator.data:
            return None
        usage = self.coordinator.data.get("usage", [])
        hour = _current_hour_index()
        if hour > 0:
            hour -= 1
        if hour < len(usage):
            return usage[hour]
        return None

    @property
    def extra_state_attributes(self):
        if not self.coordinator.data:
            return {}
        return {
            "date": self.coordinator.data.get("date"),
            "hour_index": _current_hour_index() - 1,
            "meter_id": self._meter_id,
            "hourly_breakdown": _hourly_breakdown(self.coordinator.data),
        }


class EMWDCurrentHourGallonsSensor(EMWDBaseSensor):
    _attr_name = "Current Hour Usage Gallons"
    _attr_native_unit_of_measurement = UnitOfVolume.GALLONS
    _attr_device_class = SensorDeviceClass.WATER
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:water"

    def __init__(self, coordinator, entry, meter_id):
        super().__init__(coordinator, entry, meter_id)
        self._attr_unique_id = f"{meter_id}_current_hour_gal"

    @property
    def native_value(self):
        if not self.coordinator.data:
            return None
        usage = self.coordinator.data.get("usage", [])
        hour = _current_hour_index()
        if hour > 0:
            hour -= 1
        if hour < len(usage) and usage[hour] is not None:
            return round(usage[hour] * CF_TO_GALLONS, 2)
        return None


class EMWDDailyUsageSensor(EMWDBaseSensor):
    _attr_name = "Daily Usage"
    _attr_native_unit_of_measurement = "ft³"
    _attr_device_class = SensorDeviceClass.WATER
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_icon = "mdi:water-check"

    def __init__(self, coordinator, entry, meter_id):
        super().__init__(coordinator, entry, meter_id)
        self._attr_unique_id = f"{meter_id}_daily_cf"

    @property
    def native_value(self):
        if not self.coordinator.data:
            return None
        cumulative = self.coordinator.data.get("cumulative", [])
        idx = _latest_hour_with_data(self.coordinator.data.get("usage", []))
        if idx is not None and idx < len(cumulative):
            return cumulative[idx]
        return None

    @property
    def extra_state_attributes(self):
        if not self.coordinator.data:
            return {}
        cumulative = self.coordinator.data.get("cumulative", [])
        usage = self.coordinator.data.get("usage", [])
        total_cf = sum(u for u in usage if u is not None)
        return {
            "date": self.coordinator.data.get("date"),
            "total_cf": total_cf,
            "total_gallons": round(total_cf * CF_TO_GALLONS, 2),
            "meter_id": self._meter_id,
        }


class EMWDDailyUsageGallonsSensor(EMWDBaseSensor):
    _attr_name = "Daily Usage Gallons"
    _attr_native_unit_of_measurement = UnitOfVolume.GALLONS
    _attr_device_class = SensorDeviceClass.WATER
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_icon = "mdi:water-check"

    def __init__(self, coordinator, entry, meter_id):
        super().__init__(coordinator, entry, meter_id)
        self._attr_unique_id = f"{meter_id}_daily_gal"

    @property
    def native_value(self):
        if not self.coordinator.data:
            return None
        cumulative = self.coordinator.data.get("cumulative", [])
        idx = _latest_hour_with_data(self.coordinator.data.get("usage", []))
        if idx is not None and idx < len(cumulative) and cumulative[idx] is not None:
            return round(cumulative[idx] * CF_TO_GALLONS, 2)
        return None
