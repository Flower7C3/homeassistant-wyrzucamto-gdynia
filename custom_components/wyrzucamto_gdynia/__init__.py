"""Wyrzucamto Gdynia — harmonogram wywozu odpadów."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.typing import ConfigType

from .const import (
    CALENDAR_MODE_BUILTIN,
    CALENDAR_MODE_EXTERNAL,
    DOMAIN,
    calendar_mode_from_entry_data,
)
from homeassistant.helpers.update_coordinator import UpdateFailed

from .coordinator import WyrzucamtoGdyniaCoordinator
from .external_calendar import WyrzucamtoExternalCalendarSync
from .migrate import async_migrate_entry

_LOGGER = logging.getLogger(__name__)

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up component."""
    return True


def _platforms_for_entry(entry: ConfigEntry) -> list[Platform]:
    platforms: list[Platform] = [Platform.SENSOR]
    if calendar_mode_from_entry_data(entry.data) == CALENDAR_MODE_BUILTIN:
        platforms.append(Platform.CALENDAR)
    return platforms


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up from config entry."""
    await async_migrate_entry(hass, entry)
    hass.data.setdefault(DOMAIN, {})
    session = async_get_clientsession(hass)
    coordinator = WyrzucamtoGdyniaCoordinator(hass, session, entry)
    try:
        await coordinator.async_config_entry_first_refresh()
    except ConfigEntryNotReady:
        raise
    except UpdateFailed as err:
        raise ConfigEntryNotReady(str(err)) from err
    bucket = hass.data[DOMAIN][entry.entry_id] = {"coordinator": coordinator}

    if calendar_mode_from_entry_data(entry.data) == CALENDAR_MODE_EXTERNAL:
        bucket["calendar_sync"] = WyrzucamtoExternalCalendarSync(
            hass, entry, coordinator
        )

    await hass.config_entries.async_forward_entry_setups(
        entry, _platforms_for_entry(entry)
    )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload entry."""
    platforms = _platforms_for_entry(entry)
    unload_ok = await hass.config_entries.async_unload_platforms(entry, platforms)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload on option change."""
    await async_unload_entry(hass, entry)
    await async_setup_entry(hass, entry)