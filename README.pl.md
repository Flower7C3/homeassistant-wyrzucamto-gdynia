# Wyrzucamto Gdynia

Niestandardowa integracja Home Assistant — harmonogram selektywnej zbiórki w **Gdyni** (eksport [UM Gdynia](https://waste.um.gdynia.pl/api/v1/schedule/export-csv), jak [wyrzucamto.pl/harmonogramy](https://wyrzucamto.pl/harmonogramy/)).

Ostatni test na Home Assistant **2026.11.x**. Minimum **2024.1.0** (`manifest.json`).

[English](README.md)

## Encje

| Encja | Opis |
|-------|------|
| **6× sensor** | Dni do najbliższego wywozu (BIO kuchnia, resztki, papier, metale/tworzywa, szkło, BIO zielone) |
| **Kalendarz** (wybór) | Integracji / istniejący encja / wyłączony |

Wielkogabarytowe i popiół nie mają stałego harmonogramu w eksporcie („po zgłoszeniu”) — nie są tworzone jako encje.

## Instalacja

### HACS (zalecane)

1. Zainstaluj [HACS](https://hacs.xyz/docs/setup/download), jeśli go nie masz.
2. Dodaj repozytorium jako [niestandardowe](https://hacs.xyz/docs/faq/custom_repositories/) (kategoria: **Integracja**).
3. W HACS → Integracje zainstaluj **Wyrzucamto Gdynia**.
4. Uruchom ponownie Home Assistant.

[![Otwórz instancję HA i repozytorium w HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Flower7C3&repository=homeassistant-wyrzucamto-gdynia&category=integration)

### Ręcznie

Skopiuj `custom_components/wyrzucamto_gdynia` do `config/custom_components/` i zrestartuj HA.

## Konfiguracja

[![Otwórz kreator dodawania integracji na swojej instancji HA.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=wyrzucamto_gdynia)

**Ustawienia → Urządzenia i usługi → Wyrzucamto Gdynia**

1. Opcjonalnie wybierz dzielnicę.
2. Wpisz początek nazwy ulicy (jak wyszukiwarka na wyrzucamto.pl).
3. Wybierz numer, typ zabudowy (J / W) i tryb kalendarza.

**Rekonfiguracja** — ulica, numer, typ zabudowy i kalendarz. **Opcje** — tylko tryb kalendarza.

Kalendarz: **integracji** / **istniejący** (sync ~180 dni) / **wyłączony**.

Odświeżanie: co 24 h. Po zmianie adresu lub kalendarza: **Wczytaj ponownie** (w polskim UI nie ma przycisku „Przeładuj”).

## Automatyzacje

**Ustawienia → Automatyzacje → Utwórz → Importuj blueprint** (szukaj „Wyrzucamto”). Szablony są w pakiecie integracji.

**Szczegóły, linki do plików YAML i instalacja:** [docs/BLUEPRINTS.md](docs/BLUEPRINTS.md)

| Blueprint | Kiedy |
|-----------|--------|
| Dziś wywoz | Sensor frakcji = **0** dni |
| Jutro wywoz | **1** dzień |
| Próg dni | Wywóz za ≤ **N** dni |
| Podsumowanie wieczor | Domyślnie **20:00** — wywozy jutro (urządzenie) |
| Podsumowanie rano | Domyślnie **07:00** — wywozy dziś (urządzenie) |

W blueprintcie wybierz akcję `notify.mobile_app_*`, aby wysłać powiadomienie na telefon.

## Źródła danych

| Źródło | Rola |
|--------|------|
| [Eksport harmonogramu UM Gdynia (CSV)](https://waste.um.gdynia.pl/api/v1/schedule/export-csv) | Oficjalne dane wywozów używane przez integrację |
| [wyrzucamto.pl — harmonogramy](https://wyrzucamto.pl/harmonogramy/) | Portal z tym samym formatem eksportu (wzorzec wyszukiwania) |

Integracja **nie jest powiązana** z UM Gdynia ani operatorami wyrzucamto.pl. Zgłoszenia i aktualizacje: [GitHub](https://github.com/Flower7C3/homeassistant-wyrzucamto-gdynia).

## Licencja

[MIT](LICENSE)