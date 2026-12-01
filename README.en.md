# Wyrzucamto Gdynia (Home Assistant)

This integration loads the selective waste collection schedule from the public [Gdynia city export](https://waste.um.gdynia.pl/api/v1/schedule/export-csv) — the same data used by [wyrzucamto.pl/harmonogramy](https://wyrzucamto.pl/harmonogramy/).

## Entities

| Entity | Description |
|--------|-------------|
| **6× sensor** | Days until next pickup (kitchen bio, residual, paper, metal/plastic, glass, green bio) |
| **Calendar** (optional) | Integration calendar / existing entity / off |

Bulky waste and ash are “on request” in the export — no dedicated entities.

## Installation

### HACS

1. Custom repository (Integration): `https://github.com/Flower7C3/wyrzucamto_gdynia`
2. Install **Wyrzucamto Gdynia**, restart Home Assistant.

### Manual

Copy `custom_components/wyrzucamto_gdynia` into `config/custom_components/`.

## Configuration

**Settings → Devices & services → Wyrzucamto Gdynia**

1. Optionally pick a district.
2. Type the start of the street name (like the wyrzucamto.pl search).
3. Pick house number, building type (J / W), and calendar mode.

**Reconfigure** — street, number, building type, calendar. **Options** — calendar mode only.

Calendar: **built-in** / **existing** (sync ~180 days ahead) / **off**.

Data refresh: every 24 h (aligned with the city export cache).

After address or calendar changes: reload the integration from the integration card (Polish UI: **Wczytaj ponownie**).

## Notification blueprints

Templates under `blueprints/automation/` (today / tomorrow / day threshold / evening summary). See [docs/BLUEPRINTS.md](docs/BLUEPRINTS.md).

## Branding

Assets in `custom_components/wyrzucamto_gdynia/brand/` (and `icon.png`) come from [wyrzucamto.pl](https://wyrzucamto.pl/) (GCK mark + wordmark on `#15203c`).

## License

MIT — see `LICENSE`.