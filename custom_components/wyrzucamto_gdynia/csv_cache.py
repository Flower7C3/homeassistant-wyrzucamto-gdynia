"""Shared CSV download and parse cache (one index per HA instance)."""

from __future__ import annotations

import asyncio
from datetime import datetime
from typing import Any

from aiohttp import ClientSession
from homeassistant.core import HomeAssistant
from homeassistant.helpers import update_coordinator
from homeassistant.util import dt as dt_util

from .const import CSV_URL, DOMAIN, UPDATE_INTERVAL
from .schedule_csv import CsvScheduleIndex

_SHARED_KEY = "_shared"
_CACHE_INDEX = "csv_index"
_CACHE_AT = "csv_index_at"


def _shared(hass: HomeAssistant) -> dict[str, Any]:
    store = hass.data.setdefault(DOMAIN, {})
    return store.setdefault(_SHARED_KEY, {})


async def async_get_csv_index(
    hass: HomeAssistant,
    session: ClientSession,
    *,
    force: bool = False,
) -> CsvScheduleIndex:
    """Return cached index or download and parse the public export."""
    shared = _shared(hass)
    cached = shared.get(_CACHE_INDEX)
    loaded_at: datetime | None = shared.get(_CACHE_AT)
    now = dt_util.utcnow()

    if (
        not force
        and isinstance(cached, CsvScheduleIndex)
        and loaded_at is not None
        and now - loaded_at < UPDATE_INTERVAL
    ):
        return cached

    try:
        async with session.get(CSV_URL, timeout=120) as resp:
            if resp.status >= 400:
                raise update_coordinator.UpdateFailed(f"HTTP {resp.status}")
            text = await resp.text()
    except asyncio.CancelledError:
        raise
    except Exception as err:  # noqa: BLE001
        raise update_coordinator.UpdateFailed(
            f"Nie można pobrać harmonogramu: {err}"
        ) from err

    try:
        index = await hass.async_add_executor_job(CsvScheduleIndex.from_text, text)
    except asyncio.CancelledError:
        raise

    shared[_CACHE_INDEX] = index
    shared[_CACHE_AT] = now
    return index