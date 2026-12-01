# Wyrzucamto Gdynia

Home Assistant custom integration for selective waste pickup in **Gdynia** — data from the public [city CSV export](https://waste.um.gdynia.pl/api/v1/schedule/export-csv), same source as [wyrzucamto.pl/harmonogramy](https://wyrzucamto.pl/harmonogramy/).

Last tested on Home Assistant **2026.11.x**. Minimum **2024.1.0** (see `manifest.json`).

[Polski](README.pl.md) · **Blueprints:** [docs/BLUEPRINTS.md](docs/BLUEPRINTS.md)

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

**Settings → Devices & services → Add integration** → *Wyrzucamto Gdynia*.

1. Optionally pick a district.
2. Type the start of the street name (like the wyrzucamto.pl search).
3. Pick house number, building type (J / W), and calendar mode.

**Reconfigure** — street, number, building type, calendar. **Options** — calendar mode only.

Calendar: **built-in** / **existing** (sync ~180 days ahead) / **off**.

Data refresh: every 24 h (aligned with the city export cache). After changes, reload the integration (Polish UI: **Wczytaj ponownie**).

## Development (monorepo `t630`)

Copy to local HA config or use HACS from GitHub.

**Release (HACS):** GitHub → **Actions** → **Release** → Run workflow → choose `patch` / `minor` / `major` (bumps `manifest.json`, tag, GitHub Release).

Locally: `make release` then `make publish` (same steps).

## Notification blueprints

`custom_components/wyrzucamto_gdynia/blueprints/automation/` — today, tomorrow, day threshold, evening summary.

## Branding

Assets in `custom_components/wyrzucamto_gdynia/brand/` (and `icon.png`) from [wyrzucamto.pl](https://wyrzucamto.pl/) (GCK mark + wordmark on `#15203c`).

## License

MIT — see `LICENSE`.