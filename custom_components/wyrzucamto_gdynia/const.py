"""Constants for Gdynia waste collection (Wyrzucamto / UM Gdynia)."""

from __future__ import annotations

from datetime import timedelta

DOMAIN = "wyrzucamto_gdynia"

CSV_URL = "https://waste.um.gdynia.pl/api/v1/schedule/export-csv"
DOCS_URL = "https://github.com/Flower7C3/homeassistant-wyrzucamto-gdynia"
ISSUES_URL = "https://github.com/Flower7C3/homeassistant-wyrzucamto-gdynia/issues"
PORTAL_URL = "https://wyrzucamto.pl/harmonogramy/"

UPDATE_INTERVAL = timedelta(hours=24)

CONF_DISTRICT = "district"
CONF_STREET = "street"
CONF_ROW_INDEX = "row_index"
CONF_NUMBER_LABEL = "number_label"
CONF_BUILDING_TYPE = "building_type"
CONF_CALENDAR_MODE = "calendar_mode"
CONF_CALENDAR_ENTITY = "calendar_entity"

CALENDAR_MODE_NONE = "none"
CALENDAR_MODE_BUILTIN = "builtin"
CALENDAR_MODE_EXTERNAL = "external"

CONFIG_ENTRY_VERSION = 2

BUILDING_MULTI = "W"
BUILDING_SINGLE = "J"

# CSV layout (same as wyrzucamto.pl/harmonogramy)
CSV_START_ROW = 5
CSV_COL_DISTRICT = 0
CSV_COL_STREET_PART1 = 1
CSV_COL_STREET_PART2 = 2
CSV_COL_NUMBER = 3
CSV_OFFSET_MULTI = 10
CSV_OFFSET_SINGLE = 106

FRACTION_BIO_KITCHEN = "bio_kitchen"
FRACTION_MIXED = "mixed"
FRACTION_PAPER = "paper"
FRACTION_PLASTIC = "plastic"
FRACTION_GLASS = "glass"
FRACTION_BIO_GREEN = "bio_green"

SCHEDULED_FRACTIONS: tuple[tuple[str, int, str], ...] = (
    (FRACTION_BIO_KITCHEN, 0, "BIO – kuchenne"),
    (FRACTION_MIXED, 1, "Pozostałości po segregacji"),
    (FRACTION_PAPER, 2, "Papier"),
    (FRACTION_PLASTIC, 3, "Metale i tworzywa sztuczne"),
    (FRACTION_GLASS, 4, "Szkło"),
    (FRACTION_BIO_GREEN, 5, "BIO – zielone"),
)

FRACTION_ICONS: dict[str, str] = {
    FRACTION_BIO_KITCHEN: "mdi:compost",
    FRACTION_MIXED: "mdi:trash-can-outline",
    FRACTION_PAPER: "mdi:newspaper-variant-outline",
    FRACTION_PLASTIC: "mdi:recycle-variant",
    FRACTION_GLASS: "mdi:glass-fragile",
    FRACTION_BIO_GREEN: "mdi:leaf",
}

ICON_CALENDAR = "mdi:calendar-clock"

EXTERNAL_CALENDAR_SYNC_DAYS = 180


def calendar_mode_from_entry_data(data: dict) -> str:
    mode = data.get(CONF_CALENDAR_MODE)
    if mode in (CALENDAR_MODE_NONE, CALENDAR_MODE_BUILTIN, CALENDAR_MODE_EXTERNAL):
        return mode
    if data.get("calendar") is True:
        return CALENDAR_MODE_BUILTIN
    return CALENDAR_MODE_NONE