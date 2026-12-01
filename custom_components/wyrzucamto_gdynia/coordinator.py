"""Coordinator fetching and caching the Gdynia schedule CSV."""

from __future__ import annotations

import logging
from typing import Any

from aiohttp import ClientSession
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    CONF_BUILDING_TYPE,
    CONF_DISTRICT,
    CONF_ROW_INDEX,
    CONF_STREET,
    CSV_URL,
    DOMAIN,
    UPDATE_INTERVAL,
)
from .schedule_csv import CsvScheduleIndex, street_display

_LOGGER = logging.getLogger(__name__)


class WyrzucamtoGdyniaCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Downloads CSV and exposes schedule for the configured address."""

    def __init__(
        self,
        hass: HomeAssistant,
        session: ClientSession,
        entry: ConfigEntry,
    ) -> None:
        self._session = session
        self._entry = entry
        self._csv_index: CsvScheduleIndex | None = None
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )

    @property
    def csv_index(self) -> CsvScheduleIndex | None:
        return self._csv_index

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            async with self._session.get(CSV_URL, timeout=120) as resp:
                if resp.status >= 400:
                    raise UpdateFailed(f"HTTP {resp.status}")
                text = await resp.text()
        except Exception as err:  # pylint: disable=broad-except
            raise UpdateFailed(f"Nie można pobrać harmonogramu: {err}") from err

        index = await self.hass.async_add_executor_job(CsvScheduleIndex.from_text, text)
        self._csv_index = index

        data = self._entry.data
        street = data[CONF_STREET]
        district = data.get(CONF_DISTRICT) or None
        row_idx = int(data[CONF_ROW_INDEX])
        building = data[CONF_BUILDING_TYPE]

        rows = index.rows_for_street(street, district)
        if row_idx not in rows:
            raise UpdateFailed("Adres nie występuje w aktualnym pliku CSV.")

        row = index._split_row(row_idx)
        fractions = index.fraction_dates(row_idx, building)

        from .const import CSV_COL_DISTRICT  # noqa: PLC0415
        from .schedule_csv import col  # noqa: PLC0415

        return {
            "year": index.year,
            "address": street_display(row),
            "district": col(row, CSV_COL_DISTRICT),
            "fractions": fractions,
        }