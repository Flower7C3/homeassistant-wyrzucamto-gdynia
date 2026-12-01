"""Sync schedule into a user-selected calendar entity."""

from __future__ import annotations

import datetime as dt
import logging
from typing import Any

from homeassistant.components.calendar import DOMAIN as CALENDAR_DOMAIN
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.util import dt as dt_util

from .const import (
    CONF_CALENDAR_ENTITY,
    EXTERNAL_CALENDAR_SYNC_DAYS,
    SCHEDULED_FRACTIONS,
)
from .coordinator import WyrzucamtoGdyniaCoordinator

_LOGGER = logging.getLogger(__name__)


class WyrzucamtoExternalCalendarSync:
    """Push upcoming pickups to calendar.create_event."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        coordinator: WyrzucamtoGdyniaCoordinator,
    ) -> None:
        self.hass = hass
        self._entry = entry
        self._coordinator = coordinator
        self._entity_id = entry.data[CONF_CALENDAR_ENTITY]
        self._posted: set[str] = set()
        entry.async_on_unload(
            coordinator.async_add_listener(self._handle_coordinator_update)
        )
        if coordinator.data:
            hass.async_create_task(self._sync())

    @callback
    def _handle_coordinator_update(self) -> None:
        if self._coordinator.data:
            self.hass.async_create_task(self._sync())

    async def _get_events(
        self, start: dt.datetime, end: dt.datetime
    ) -> list[dict[str, Any]]:
        try:
            comp = self.hass.data.get(CALENDAR_DOMAIN)
            if not comp:
                return []
            entity = comp.get_entity(self._entity_id)
            if not entity:
                return []
            events = await entity.async_get_events(self.hass, start, end)
            normalized: list[dict[str, Any]] = []
            for ev in events:
                if isinstance(ev, dict):
                    normalized.append(ev)
                else:
                    normalized.append(
                        {
                            "summary": getattr(ev, "summary", ""),
                            "description": getattr(ev, "description", ""),
                        }
                    )
            return normalized
        except Exception:  # pylint: disable=broad-except
            _LOGGER.debug("Wyrzucamto: read calendar failed", exc_info=True)
            return []

    async def _sync(self) -> None:
        data = self._coordinator.data
        if not data or not self._entity_id:
            return

        today = dt_util.now().date()
        horizon = today + dt.timedelta(days=EXTERNAL_CALENDAR_SYNC_DAYS)
        address = data.get("address", "")
        title_by_id = {fid: title for fid, _, title in SCHEDULED_FRACTIONS}

        for fraction_id, dates in data.get("fractions", {}).items():
            label = title_by_id.get(fraction_id, fraction_id)
            for day in dates:
                if day < today or day > horizon:
                    continue
                uid = f"wyrz_{self._entry.entry_id}_{fraction_id}_{day.isoformat()}"
                if uid in self._posted:
                    continue

                summary = f"{label} — wywoz"
                description = f"{address}\nWyrzucamto Gdynia ({data.get('year')})"

                day_start = dt_util.start_of_local_day(
                    dt_util.as_local(dt.datetime.combine(day, dt.time()))
                )
                day_end = day_start + dt.timedelta(days=1)

                duplicate = False
                try:
                    existing = await self._get_events(day_start, day_end)
                    duplicate = any(
                        ev.get("summary") == summary and "Wyrzucamto" in ev.get("description", "")
                        for ev in existing
                    )
                except Exception:  # pylint: disable=broad-except
                    _LOGGER.debug("Wyrzucamto: duplicate check failed", exc_info=True)

                if duplicate:
                    self._posted.add(uid)
                    continue

                payload = {
                    "entity_id": self._entity_id,
                    "summary": summary,
                    "description": description,
                    "start_date": day_start,
                    "end_date": day_end,
                }
                try:
                    await self.hass.services.async_call(
                        "calendar", "create_event", payload, blocking=False
                    )
                    self._posted.add(uid)
                except Exception:  # pylint: disable=broad-except
                    _LOGGER.warning(
                        "Wyrzucamto: calendar.create_event failed", exc_info=True
                    )