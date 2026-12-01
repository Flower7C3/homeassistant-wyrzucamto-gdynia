"""Sensors: days until next collection per fraction."""

from __future__ import annotations

import datetime as dt
from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import DOMAIN, FRACTION_ICONS, PORTAL_URL, SCHEDULED_FRACTIONS
from .coordinator import WyrzucamtoGdyniaCoordinator
from .helpers import days_until, next_collection


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: WyrzucamtoGdyniaCoordinator = hass.data[DOMAIN][entry.entry_id][
        "coordinator"
    ]
    async_add_entities(
        [
            WyrzucamtoGdyniaCollectionSensor(coordinator, entry, fraction_id, title)
            for fraction_id, _, title in SCHEDULED_FRACTIONS
        ]
    )


class WyrzucamtoGdyniaCollectionSensor(CoordinatorEntity, SensorEntity):
    """Days until the next pickup for one fraction."""

    _attr_has_entity_name = True
    _attr_native_unit_of_measurement = "d"

    def __init__(
        self,
        coordinator: WyrzucamtoGdyniaCoordinator,
        entry: ConfigEntry,
        fraction_id: str,
        title: str,
    ) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._fraction_id = fraction_id
        self._title = title
        self._attr_icon = FRACTION_ICONS.get(fraction_id, "mdi:trash-can-outline")
        self._attr_unique_id = f"{entry.entry_id}_{fraction_id}"
        self._attr_name = title
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            manufacturer="UM Gdynia",
            model="Wyrzucamto",
            name=entry.title,
            configuration_url=PORTAL_URL,
        )

    @property
    def native_value(self) -> int | None:
        data = self.coordinator.data
        if not data:
            return None
        today = dt_util.now().date()
        dates: list[dt.date] = data["fractions"].get(self._fraction_id, [])
        nxt = next_collection(dates, today)
        return days_until(nxt, today)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self.coordinator.data or {}
        today = dt_util.now().date()
        dates: list[dt.date] = data.get("fractions", {}).get(self._fraction_id, [])
        nxt = next_collection(dates, today)
        upcoming = [d.isoformat() for d in dates if d >= today][:8]
        return {
            "fraction": self._title,
            "next_date": nxt.isoformat() if nxt else None,
            "schedule_year": data.get("year"),
            "upcoming_dates": upcoming,
        }