"""Config flow for Gdynia waste schedule."""

from __future__ import annotations

import unicodedata
from typing import Any

import voluptuous as vol
from aiohttp import ClientError
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import (
    BUILDING_MULTI,
    BUILDING_SINGLE,
    CALENDAR_MODE_BUILTIN,
    CALENDAR_MODE_EXTERNAL,
    CALENDAR_MODE_NONE,
    CONF_BUILDING_TYPE,
    CONF_CALENDAR_ENTITY,
    CONF_CALENDAR_MODE,
    CONF_DISTRICT,
    CONF_NUMBER_LABEL,
    CONF_ROW_INDEX,
    CONF_STREET,
    CONFIG_ENTRY_VERSION,
    CSV_URL,
    DOMAIN,
    PORTAL_URL,
    calendar_mode_from_entry_data,
)
from .schedule_csv import CsvScheduleIndex


def _norm(text: str) -> str:
    return unicodedata.normalize("NFKD", text).casefold()


async def _load_csv(hass) -> CsvScheduleIndex:
    cache = hass.data.setdefault(DOMAIN, {}).get("csv_index")
    if isinstance(cache, CsvScheduleIndex):
        return cache
    session = async_get_clientsession(hass)
    async with session.get(CSV_URL, timeout=120) as resp:
        if resp.status >= 400:
            raise ClientError(f"HTTP {resp.status}")
        text = await resp.text()
    index = await hass.async_add_executor_job(CsvScheduleIndex.from_text, text)
    hass.data[DOMAIN]["csv_index"] = index
    return index


def _calendar_mode_selector() -> SelectSelector:
    return SelectSelector(
        SelectSelectorConfig(
            options=[
                SelectOptionDict(value=CALENDAR_MODE_NONE, label="Bez kalendarza"),
                SelectOptionDict(
                    value=CALENDAR_MODE_BUILTIN,
                    label="Kalendarz integracji (w HA)",
                ),
                SelectOptionDict(
                    value=CALENDAR_MODE_EXTERNAL,
                    label="Istniejący kalendarz",
                ),
            ],
            mode=SelectSelectorMode.LIST,
        )
    )


class WyrzucamtoGdyniaConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle config flow."""

    VERSION = CONFIG_ENTRY_VERSION

    def __init__(self) -> None:
        self._index: CsvScheduleIndex | None = None
        self._district: str | None = None
        self._street: str | None = None

    def _reconfigure_entry(self) -> config_entries.ConfigEntry | None:
        if self.context.get("source") != config_entries.SOURCE_RECONFIGURE:
            return None
        return self._get_reconfigure_entry()

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Zmiana adresu, typu zabudowy i kalendarza bez usuwania wpisu."""
        return await self.async_step_user(user_input)

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        errors: dict[str, str] = {}

        try:
            self._index = await _load_csv(self.hass)
        except (ClientError, TimeoutError, OSError):
            errors["base"] = "cannot_connect"

        if user_input is not None and not errors:
            district = (user_input.get(CONF_DISTRICT) or "").strip() or None
            street_query = (user_input.get(CONF_STREET) or "").strip()
            matches = self._index.street_choices(district, street_query)  # type: ignore[union-attr]

            if len(matches) == 1:
                self._district = district
                self._street = matches[0]
                return await self.async_step_address()
            if len(matches) > 1 and street_query in matches:
                self._district = district
                self._street = street_query
                return await self.async_step_address()
            if len(matches) > 1:
                errors[CONF_STREET] = "ambiguous_street"
            else:
                errors[CONF_STREET] = "street_not_found"

        districts = [""] + (self._index.districts if self._index else [])
        schema = vol.Schema(
            {
                vol.Optional(CONF_DISTRICT, default=""): vol.In(districts),
                vol.Required(CONF_STREET): str,
            }
        )
        reconfigure = self._reconfigure_entry()
        if reconfigure is not None:
            schema = self.add_suggested_values_to_schema(
                schema,
                {
                    CONF_DISTRICT: reconfigure.data.get(CONF_DISTRICT, ""),
                    CONF_STREET: reconfigure.data.get(CONF_STREET, ""),
                },
            )
        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
            description_placeholders={"portal": PORTAL_URL},
        )

    def _calendar_entity_field(self) -> vol.Any:
        calendar_states = sorted(
            [
                (state.entity_id, state.name or state.entity_id)
                for state in self.hass.states.async_all()
                if state.entity_id.startswith("calendar.")
            ],
            key=lambda item: _norm(item[1]),
        )
        options = {eid: label for eid, label in calendar_states}
        field: vol.Any = vol.In(options) if options else str
        return field

    async def async_step_address(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        assert self._index is not None and self._street is not None
        errors: dict[str, str] = {}
        numbers = self._index.numbers_for_street(self._street, self._district)

        if not numbers:
            return self.async_abort(reason="street_not_found")

        if user_input is not None:
            row_idx_raw = user_input[CONF_ROW_INDEX]
            try:
                row_idx = int(row_idx_raw)
            except (TypeError, ValueError):
                row_idx = -1
            building = user_input[CONF_BUILDING_TYPE]
            calendar_mode = (
                user_input.get(CONF_CALENDAR_MODE) or CALENDAR_MODE_BUILTIN
            ).strip()
            calendar_entity = (
                (user_input.get(CONF_CALENDAR_ENTITY) or "").strip() or None
            )

            valid_rows = {n[1] for n in numbers}
            if row_idx not in valid_rows:
                errors["base"] = "invalid_address"
            allowed = self._index.building_types_for_row(row_idx)
            if building not in allowed:
                errors[CONF_BUILDING_TYPE] = "invalid_building"
            if calendar_mode not in (
                CALENDAR_MODE_NONE,
                CALENDAR_MODE_BUILTIN,
                CALENDAR_MODE_EXTERNAL,
            ):
                errors["base"] = "invalid_address"
            if calendar_mode == CALENDAR_MODE_EXTERNAL and not calendar_entity:
                errors[CONF_CALENDAR_ENTITY] = "calendar_required"

            if not errors:
                label = next(n[0] for n in numbers if n[1] == row_idx)
                unique = f"{self._district or ''}|{self._street}|{row_idx}|{building}"
                title = f"{self._street} {label}".strip()
                data: dict[str, Any] = {
                    CONF_DISTRICT: self._district or "",
                    CONF_STREET: self._street,
                    CONF_ROW_INDEX: row_idx,
                    CONF_NUMBER_LABEL: label,
                    CONF_BUILDING_TYPE: building,
                    CONF_CALENDAR_MODE: calendar_mode,
                }
                if calendar_mode == CALENDAR_MODE_EXTERNAL and calendar_entity:
                    data[CONF_CALENDAR_ENTITY] = calendar_entity

                reconfigure = self._reconfigure_entry()
                if reconfigure is not None:
                    for entry in self.hass.config_entries.async_entries(DOMAIN):
                        if (
                            entry.entry_id != reconfigure.entry_id
                            and entry.unique_id == unique
                        ):
                            errors["base"] = "already_configured"
                            break
                    if not errors:
                        return self.async_update_reload_and_abort(
                            reconfigure,
                            title=title,
                            data=data,
                            unique_id=unique,
                        )
                else:
                    await self.async_set_unique_id(unique)
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(title=title, data=data)

        number_options = {str(idx): label for label, idx in numbers}
        default_row = str(numbers[0][1])
        row_for_types = int(default_row)
        if user_input:
            row_for_types = int(user_input.get(CONF_ROW_INDEX, default_row))
        building_types = self._index.building_types_for_row(row_for_types)
        building_labels = {
            BUILDING_SINGLE: "Jednorodzinna (do 4 lokali)",
            BUILDING_MULTI: "Wielorodzinna (5+ lokali)",
        }
        building_options = {
            bt: building_labels[bt] for bt in building_types if bt in building_labels
        }

        schema = vol.Schema(
            {
                vol.Required(CONF_ROW_INDEX, default=default_row): vol.In(
                    number_options
                ),
                vol.Required(
                    CONF_BUILDING_TYPE,
                    default=building_types[0] if building_types else BUILDING_SINGLE,
                ): vol.In(
                    building_options
                    or {BUILDING_SINGLE: building_labels[BUILDING_SINGLE]}
                ),
                vol.Required(
                    CONF_CALENDAR_MODE, default=CALENDAR_MODE_BUILTIN
                ): _calendar_mode_selector(),
                vol.Optional(CONF_CALENDAR_ENTITY): self._calendar_entity_field(),
            }
        )
        reconfigure = self._reconfigure_entry()
        if reconfigure is not None:
            row_default = str(reconfigure.data.get(CONF_ROW_INDEX, default_row))
            if row_default in number_options:
                default_row = row_default
            schema = self.add_suggested_values_to_schema(
                schema,
                {
                    CONF_ROW_INDEX: str(
                        reconfigure.data.get(CONF_ROW_INDEX, default_row)
                    ),
                    CONF_BUILDING_TYPE: reconfigure.data.get(
                        CONF_BUILDING_TYPE,
                        building_types[0] if building_types else BUILDING_SINGLE,
                    ),
                    CONF_CALENDAR_MODE: calendar_mode_from_entry_data(
                        reconfigure.data
                    ),
                    CONF_CALENDAR_ENTITY: reconfigure.data.get(CONF_CALENDAR_ENTITY),
                },
            )
        return self.async_show_form(
            step_id="address",
            data_schema=schema,
            description_placeholders={
                "street": self._street,
                "district": self._district or "—",
            },
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        return WyrzucamtoGdyniaOptionsFlow(config_entry)


class WyrzucamtoGdyniaOptionsFlow(config_entries.OptionsFlow):
    """Options flow."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        self._entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        if user_input is not None:
            calendar_mode = user_input[CONF_CALENDAR_MODE]
            calendar_entity = (
                (user_input.get(CONF_CALENDAR_ENTITY) or "").strip() or None
            )
            if calendar_mode == CALENDAR_MODE_EXTERNAL and not calendar_entity:
                schema = self._schema(calendar_mode, calendar_entity)
                return self.async_show_form(
                    step_id="init",
                    data_schema=schema,
                    errors={CONF_CALENDAR_ENTITY: "calendar_required"},
                )

            new_data = dict(self._entry.data)
            new_data[CONF_CALENDAR_MODE] = calendar_mode
            new_data.pop(CONF_CALENDAR_ENTITY, None)
            if calendar_mode == CALENDAR_MODE_EXTERNAL and calendar_entity:
                new_data[CONF_CALENDAR_ENTITY] = calendar_entity
            self.hass.config_entries.async_update_entry(self._entry, data=new_data)
            await self.hass.config_entries.async_reload(self._entry.entry_id)
            return self.async_create_entry(title="", data={})

        mode = calendar_mode_from_entry_data(self._entry.data)
        entity = self._entry.data.get(CONF_CALENDAR_ENTITY)
        return self.async_show_form(
            step_id="init",
            data_schema=self._schema(mode, entity),
        )

    def _schema(
        self, mode: str, entity: str | None
    ) -> vol.Schema:
        calendar_states = sorted(
            [
                (state.entity_id, state.name or state.entity_id)
                for state in self.hass.states.async_all()
                if state.entity_id.startswith("calendar.")
            ],
            key=lambda item: _norm(item[1]),
        )
        options = {eid: label for eid, label in calendar_states}
        entity_field: vol.Any = vol.In(options) if options else str

        return vol.Schema(
            {
                vol.Required(CONF_CALENDAR_MODE, default=mode): _calendar_mode_selector(),
                vol.Optional(
                    CONF_CALENDAR_ENTITY, default=entity or vol.UNDEFINED
                ): entity_field,
            }
        )