"""Optional calendar with all scheduled pickups."""

from __future__ import annotations

import datetime as dt
from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import DOMAIN, ICON_CALENDAR, PORTAL_URL, SCHEDULED_FRACTIONS
from .coordinator import WyrzucamtoGdyniaCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: WyrzucamtoGdyniaCoordinator = hass.data[DOMAIN][entry.entry_id][
        "coordinator"
    ]
    async_add_entities([WyrzucamtoGdyniaCalendar(coordinator, entry)])


class WyrzucamtoGdyniaCalendar(CoordinatorEntity, CalendarEntity):
    """Calendar entity merging all fractions."""

    _attr_has_entity_name = True
    _attr_translation_key = "schedule"
    _attr_icon = ICON_CALENDAR

    def __init__(
        self,
        coordinator: WyrzucamtoGdyniaCoordinator,
        entry: ConfigEntry,
    ) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_calendar"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            configuration_url=PORTAL_URL,
        )

    async def async_get_events(
        self, hass: HomeAssistant, start_date: dt.datetime, end_date: dt.datetime
    ) -> list[CalendarEvent]:
        data = self.coordinator.data
        if not data:
            return []
        start = start_date.date()
        end = end_date.date()
        events: list[CalendarEvent] = []
        title_by_id = {fid: title for fid, _, title in SCHEDULED_FRACTIONS}

        for fraction_id, dates in data["fractions"].items():
            title = title_by_id.get(fraction_id, fraction_id)
            for day in dates:
                if day < start or day >= end:
                    continue
                events.append(
                    CalendarEvent(
                        summary=title,
                        start=day,
                        end=day + dt.timedelta(days=1),
                        description=title,
                        uid=f"{self._entry.entry_id}_{fraction_id}_{day.isoformat()}",
                    )
                )
        events.sort(key=lambda e: (e.start, e.summary or ""))
        return events

    @property
    def event(self) -> CalendarEvent | None:
        data = self.coordinator.data
        if not data:
            return None
        today = dt_util.now().date()
        title_by_id = {fid: title for fid, _, title in SCHEDULED_FRACTIONS}
        best: tuple[dt.date, str] | None = None

        for fraction_id, dates in data["fractions"].items():
            for day in dates:
                if day < today:
                    continue
                title = title_by_id.get(fraction_id, fraction_id)
                if best is None or day < best[0]:
                    best = (day, title)
                break

        if best is None:
            return None
        day, title = best
        return CalendarEvent(
            summary=title,
            start=day,
            end=day + dt.timedelta(days=1),
            uid=f"{self._entry.entry_id}_next",
        )