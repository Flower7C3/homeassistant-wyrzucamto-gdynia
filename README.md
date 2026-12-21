# Wyrzucamto Gdynia

Home Assistant custom integration for selective waste pickup in **Gdynia** — data from the public [city CSV export](https://waste.um.gdynia.pl/api/v1/schedule/export-csv), same source as [wyrzucamto.pl/harmonogramy](https://wyrzucamto.pl/harmonogramy/).

Last tested on Home Assistant **2026.11.x**. Minimum **2024.1.0** (see `manifest.json`).

[Polski](README.pl.md)

## Entities

| Entity | Description |
|--------|-------------|
| **6× sensor** | Days until next pickup (kitchen bio, residual, paper, metal/plastic, glass, green bio) |
| **Calendar** (optional) | Integration calendar / existing entity / off |

Bulky waste and ash are “on request” in the export — no dedicated entities.

## Install

### HACS (recommended)

1. [Install HACS](https://hacs.xyz/docs/setup/download) if needed.
2. Add this repository as a [custom repository](https://hacs.xyz/docs/faq/custom_repositories/) (category: **Integration**).
3. Install **Wyrzucamto Gdynia** from HACS → Integrations.
4. Restart Home Assistant.

[![Open your Home Assistant instance and open a repository inside the HACS integration.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Flower7C3&repository=homeassistant-wyrzucamto-gdynia&category=integration)

### Manual

Copy `custom_components/wyrzucamto_gdynia` into your Home Assistant `config/custom_components/` directory, then restart.

## Setup

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=wyrzucamto_gdynia)

**Settings → Devices & services → Add integration** → *Wyrzucamto Gdynia*.

1. Optionally pick a district.
2. Type the start of the street name (like the wyrzucamto.pl search).
3. Pick house number, building type (J / W), and calendar mode.

**Reconfigure** — street, number, building type, calendar. **Options** — calendar mode only.

Calendar: **built-in** / **existing** (sync ~180 days ahead) / **off**.

Data refresh: every 24 h. After changes, reload the integration (Polish UI: **Wczytaj ponownie**).

## Automations

Import from **Settings → Automations → Create automation → Import blueprint** (search “Wyrzucamto”). Blueprints ship with the integration.

**Full guide, YAML links, and install steps:** [docs/BLUEPRINTS.en.md](docs/BLUEPRINTS.en.md)

| Blueprint | When |
|-----------|------|
| Today pickup | Fraction sensor = **0** days |
| Tomorrow | **1** day |
| Day threshold | Pickup within **N** days |
| Evening summary | Default **20:00** — all fractions due tomorrow (device) |
| Morning summary | Default **07:00** — all fractions due today (device) |

Use `notify.mobile_app_*` in the blueprint’s notification action for phone alerts.

## Data sources

| Source | Role |
|--------|------|
| [UM Gdynia schedule export (CSV)](https://waste.um.gdynia.pl/api/v1/schedule/export-csv) | Official pickup data used by this integration |
| [wyrzucamto.pl — harmonogramy](https://wyrzucamto.pl/harmonogramy/) | Public portal with the same export format (search UX reference) |

This project is **not affiliated** with UM Gdynia or the operators of wyrzucamto.pl. Issues and updates: [GitHub](https://github.com/Flower7C3/homeassistant-wyrzucamto-gdynia).

## License

[MIT](LICENSE)