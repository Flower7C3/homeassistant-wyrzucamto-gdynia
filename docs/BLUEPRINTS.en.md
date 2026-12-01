# Notification blueprints (Wyrzucamto Gdynia)

[Polski](BLUEPRINTS.md)

Blueprint files ship with the integration at:

`custom_components/wyrzucamto_gdynia/blueprints/automation/`

After the integration is installed, Home Assistant discovers them automatically — no manual YAML copy is required.

## Prerequisites and integration install

1. **Home Assistant** ≥ 2024.1.0 (see [`manifest.json`](../custom_components/wyrzucamto_gdynia/manifest.json)).
2. Install **Wyrzucamto Gdynia**:
   - **HACS** — [install HACS](https://hacs.xyz/docs/setup/download), add a [custom repository](https://hacs.xyz/docs/faq/custom_repositories/) (**Integration** category), repo: `Flower7C3/homeassistant-wyrzucamto-gdynia`.
   - [![Open in HACS on your instance](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Flower7C3&repository=homeassistant-wyrzucamto-gdynia&category=integration)
   - **Manual** — copy [`custom_components/wyrzucamto_gdynia`](../custom_components/wyrzucamto_gdynia) to `config/custom_components/` ([README](../README.md#install)).
3. Configure your pickup address (**Settings → Devices & services → Wyrzucamto Gdynia**).
4. Restart HA after first install; after HACS updates, **Reload** the integration is often enough.

Schedule data: [UM Gdynia CSV export](https://waste.um.gdynia.pl/api/v1/schedule/export-csv) (same format as [wyrzucamto.pl/harmonogramy](https://wyrzucamto.pl/harmonogramy/)).

## Importing a blueprint in Home Assistant

1. **Settings → Automations & scenes → Create automation → Import blueprint** ([docs](https://www.home-assistant.io/docs/blueprint/importing/)).
2. Search for **“Wyrzucamto”**.
3. Fill in inputs (fraction sensor or Wyrzucamto device).
4. Save the automation.

After upgrading the integration: **Developer tools → YAML → Blueprints** → refresh the blueprint, or delete the old automation and re-import (existing automations keep their frozen YAML).

## Blueprint list

| File | Name in HA | When it runs |
|------|------------|--------------|
| [wyrzucamto_dzis_wywoz.yaml](https://github.com/Flower7C3/homeassistant-wyrzucamto-gdynia/blob/main/custom_components/wyrzucamto_gdynia/blueprints/automation/wyrzucamto_dzis_wywoz.yaml) | Wyrzucamto — dziś wywoz | Fraction sensor = **0** days |
| [wyrzucamto_jutro_wywoz.yaml](https://github.com/Flower7C3/homeassistant-wyrzucamto-gdynia/blob/main/custom_components/wyrzucamto_gdynia/blueprints/automation/wyrzucamto_jutro_wywoz.yaml) | Wyrzucamto — jutro wywóz | Fraction sensor = **1** day |
| [wyrzucamto_prog_dni.yaml](https://github.com/Flower7C3/homeassistant-wyrzucamto-gdynia/blob/main/custom_components/wyrzucamto_gdynia/blueprints/automation/wyrzucamto_prog_dni.yaml) | Wyrzucamto — wywóz za N dni lub mniej | Days until pickup ≤ **N** (configurable) |
| [wyrzucamto_podsumowanie_wieczor.yaml](https://github.com/Flower7C3/homeassistant-wyrzucamto-gdynia/blob/main/custom_components/wyrzucamto_gdynia/blueprints/automation/wyrzucamto_podsumowanie_wieczor.yaml) | Wyrzucamto — podsumowanie wywozów na jutro | At a **set time** (default 20:00) — tomorrow’s fractions for one device |
| [wyrzucamto_podsumowanie_rano.yaml](https://github.com/Flower7C3/homeassistant-wyrzucamto-gdynia/blob/main/custom_components/wyrzucamto_gdynia/blueprints/automation/wyrzucamto_podsumowanie_rano.yaml) | Wyrzucamto — podsumowanie wywozów na dziś | At a **set time** (default 07:00) — today’s fractions for one device |

Each YAML header includes `source_url` pointing to the same GitHub path (handy for “Download blueprint” in the UI).

## Details and inputs

### Today / Tomorrow (per fraction)

- **Input:** one integration sensor (e.g. paper, glass).
- **Action:** `persistent_notification` plus optional **Mobile notification** (`notify.mobile_app_*`).
- **Use case:** one automation per fraction you care about most.

### Pickup within N days

- **Input:** sensor + **day threshold** (0–14).
- **Use case:** “in 2 days” reminders; import multiple copies with different thresholds and sensors.

### Morning / evening summary

- **Input:** **Wyrzucamto device** (full address — all 6 sensors), **time**, optional mobile notification.
- One list instead of six separate automations.
- Notification body links to [wyrzucamto.pl/harmonogramy](https://wyrzucamto.pl/harmonogramy/).

## Phone alerts

In the blueprint, expand **Mobile notification (optional)** and add e.g. `notify.mobile_app_<your_phone>`.

Without it, only the persistent panel notification is sent.

## Tips

- Sensors show **days until** the next pickup. Attribute `fraction` is the human-readable fraction name.
- Template errors like `'frakcja_sensor' is undefined` mean you need a newer integration build and a **fresh** automation from the blueprint.
- Issues: [GitHub Issues](https://github.com/Flower7C3/homeassistant-wyrzucamto-gdynia/issues).