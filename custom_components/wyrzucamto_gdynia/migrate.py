"""Config entry migrations."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import (
    CALENDAR_MODE_BUILTIN,
    CALENDAR_MODE_NONE,
    CONF_CALENDAR_MODE,
    CONFIG_ENTRY_VERSION,
)


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if entry.version >= CONFIG_ENTRY_VERSION:
        return True
    if entry.version == 1:
        data = dict(entry.data)
        if CONF_CALENDAR_MODE not in data:
            if data.get("calendar") is True:
                data[CONF_CALENDAR_MODE] = CALENDAR_MODE_BUILTIN
            else:
                data[CONF_CALENDAR_MODE] = CALENDAR_MODE_NONE
            data.pop("calendar", None)
        hass.config_entries.async_update_entry(entry, data=data, version=2)
    return True