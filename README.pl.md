# Wyrzucamto Gdynia

Niestandardowa integracja Home Assistant — harmonogram selektywnej zbiórki w **Gdyni** (eksport [UM Gdynia](https://waste.um.gdynia.pl/api/v1/schedule/export-csv), jak [wyrzucamto.pl/harmonogramy](https://wyrzucamto.pl/harmonogramy/)).

Ostatni test na Home Assistant **2026.11.x**. Minimum **2024.1.0** (`manifest.json`).

[English](README.md) · **Blueprinty:** [docs/BLUEPRINTS.md](docs/BLUEPRINTS.md)

## Encje

| Encja | Opis |
|-------|------|
| **6× sensor** | Dni do najbliższego wywozu (BIO kuchnia, resztki, papier, metale/tworzywa, szkło, BIO zielone) |
| **Kalendarz** (wybór) | Integracji / istniejący encja / wyłączony |

Wielkogabarytowe i popiół nie mają stałego harmonogramu w eksporcie („po zgłoszeniu”) — nie są tworzone jako encje.

## Instalacja

### HACS (zalecane)

1. Zainstaluj [HACS](https://hacs.xyz/docs/setup/download), jeśli go nie masz.
2. Dodaj repozytorium jako [niestandardowe](https://hacs.xyz/docs/faq/custom_repositories/) (kategoria: **Integracja**): `https://github.com/Flower7C3/homeassistant-wyrzucamto-gdynia`
3. W HACS → Integracje zainstaluj **Wyrzucamto Gdynia**.
4. Uruchom ponownie Home Assistant.

[![Otwórz instancję HA i repozytorium w HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Flower7C3&repository=homeassistant-wyrzucamto-gdynia&category=integration)

### Ręcznie

Skopiuj `custom_components/wyrzucamto_gdynia` do `config/custom_components/` i zrestartuj HA.

## Konfiguracja

**Ustawienia → Urządzenia i usługi → Wyrzucamto Gdynia**

1. Opcjonalnie wybierz dzielnicę.
2. Wpisz początek nazwy ulicy (jak wyszukiwarka na wyrzucamto.pl).
3. Wybierz numer, typ zabudowy (J / W) i tryb kalendarza.

**Rekonfiguracja** — ulica, numer, typ zabudowy i kalendarz. **Opcje** — tylko tryb kalendarza.

Kalendarz: **integracji** / **istniejący** (sync ~180 dni) / **wyłączony**.

Odświeżanie: co 24 h. Po zmianie adresu lub kalendarza: **Wczytaj ponownie** (w polskim UI nie ma przycisku „Przeładuj”).

## Wdrożenie z monorepo `t630`

W katalogu repozytorium:

```bash
make deploy        # → opt/homeassistant/config/custom_components/wyrzucamto_gdynia/
make deploy-t630   # rsync na t630
make release       # bump manifest + commit + tag git (RELEASE=patch|minor|major)
make publish       # git push main + tag
```

## Blueprinty

Szablony w `custom_components/wyrzucamto_gdynia/blueprints/automation/` (dziś / jutro / próg dni / podsumowanie wieczorne).

## Ikona

Grafiki w `brand/` i `icon.png` — zasoby [wyrzucamto.pl](https://wyrzucamto.pl/) (GCK + logotyp na `#15203c`).

## Licencja

MIT — `LICENSE`