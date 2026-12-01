# Blueprinty powiadomień (Wyrzucamto Gdynia)

[English](BLUEPRINTS.en.md)

Szablony leżą w integracji:

`custom_components/wyrzucamto_gdynia/blueprints/automation/`

Po instalacji integracji Home Assistant wykrywa je automatycznie — nie trzeba kopiować plików YAML ręcznie.

## Wymagania i instalacja integracji

1. **Home Assistant** ≥ 2024.1.0 ([`manifest.json`](../custom_components/wyrzucamto_gdynia/manifest.json)).
2. Zainstaluj integrację **Wyrzucamto Gdynia**:
   - **HACS** — [pobierz HACS](https://hacs.xyz/docs/setup/download), dodaj [repozytorium niestandardowe](https://hacs.xyz/docs/faq/custom_repositories/) (kategoria *Integracja*), repozytorium: `Flower7C3/homeassistant-wyrzucamto-gdynia`.
   - [![Otwórz w HACS na swojej instancji](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Flower7C3&repository=homeassistant-wyrzucamto-gdynia&category=integration)
   - **Ręcznie** — skopiuj katalog [`custom_components/wyrzucamto_gdynia`](../custom_components/wyrzucamto_gdynia) do `config/custom_components/` (instrukcja: [README.pl.md](../README.pl.md#instalacja)).
3. Skonfiguruj adres odbioru (**Ustawienia → Urządzenia i usługi → Wyrzucamto Gdynia**).
4. Uruchom ponownie HA po pierwszej instalacji; po aktualizacji z HACS wystarczy często **Wczytaj ponownie** integrację.

Harmonogram: [eksport CSV UM Gdynia](https://waste.um.gdynia.pl/api/v1/schedule/export-csv) (ten sam format co [wyrzucamto.pl/harmonogramy](https://wyrzucamto.pl/harmonogramy/)).

## Import blueprintu w Home Assistant

1. **Ustawienia → Automatyzacje i sceny → Utwórz automatyzację → Importuj blueprint** ([dokumentacja](https://www.home-assistant.io/docs/blueprint/importing/)).
2. Wyszukaj **„Wyrzucamto”**.
3. Uzupełnij pola (sensor frakcji lub urządzenie integracji).
4. Zapisz automatyzację.

Po aktualizacji integracji: **Narzędzia deweloperskie → YAML → Blueprinty** → odśwież blueprint lub usuń starą automatyzację i zaimportuj ponownie (stara automatyzacja nie przeładuje YAML samoistnie).

## Lista blueprintów

| Plik | Nazwa w HA | Kiedy działa |
|------|------------|--------------|
| [wyrzucamto_dzis_wywoz.yaml](https://github.com/Flower7C3/homeassistant-wyrzucamto-gdynia/blob/main/custom_components/wyrzucamto_gdynia/blueprints/automation/wyrzucamto_dzis_wywoz.yaml) | Wyrzucamto — dziś wywoz | Sensor frakcji = **0** dni |
| [wyrzucamto_jutro_wywoz.yaml](https://github.com/Flower7C3/homeassistant-wyrzucamto-gdynia/blob/main/custom_components/wyrzucamto_gdynia/blueprints/automation/wyrzucamto_jutro_wywoz.yaml) | Wyrzucamto — jutro wywóz | Sensor frakcji = **1** dzień |
| [wyrzucamto_prog_dni.yaml](https://github.com/Flower7C3/homeassistant-wyrzucamto-gdynia/blob/main/custom_components/wyrzucamto_gdynia/blueprints/automation/wyrzucamto_prog_dni.yaml) | Wyrzucamto — wywóz za N dni lub mniej | Dni do wywozu ≤ **N** (konfigurowalne) |
| [wyrzucamto_podsumowanie_wieczor.yaml](https://github.com/Flower7C3/homeassistant-wyrzucamto-gdynia/blob/main/custom_components/wyrzucamto_gdynia/blueprints/automation/wyrzucamto_podsumowanie_wieczor.yaml) | Wyrzucamto — podsumowanie wywozów na jutro | O **ustalonej godzinie** (domyślnie 20:00) — lista frakcji z jutrzejszym wywozem na jednym urządzeniu |
| [wyrzucamto_podsumowanie_rano.yaml](https://github.com/Flower7C3/homeassistant-wyrzucamto-gdynia/blob/main/custom_components/wyrzucamto_gdynia/blueprints/automation/wyrzucamto_podsumowanie_rano.yaml) | Wyrzucamto — podsumowanie wywozów na dziś | O **ustalonej godzinie** (domyślnie 07:00) — lista frakcji z dzisiejszym wywozem |

Każdy plik ma w nagłówku `source_url` — ten sam link co w tabeli (wygodne przy „Pobierz blueprint” w UI).

## Opisy i pola konfiguracyjne

### Dziś wywoz / Jutro wywóz

- **Wejście:** jeden sensor z integracji (np. Papier, Szkło).
- **Akcja:** `persistent_notification` + opcjonalnie **Powiadomienie mobilne** (`notify.mobile_app_*`).
- **Zastosowanie:** osobna automatyzacja na frakcję, na którą zależy Ci najbardziej.

### Wywóz za N dni lub mniej

- **Wejście:** sensor + **próg dni** (0–14).
- **Zastosowanie:** przypomnienie „za 2 dni” itp.; możesz zaimportować wiele kopii z różnymi progami i sensorami.

### Podsumowanie na jutro / na dziś

- **Wejście:** **urządzenie Wyrzucamto** (cały adres — wszystkie 6 sensorów), **godzina**, opcjonalne powiadomienie mobilne.
- Jedna lista frakcji zamiast sześciu osobnych automatyzacji.
- W treści powiadomienia link do [wyrzucamto.pl/harmonogramy](https://wyrzucamto.pl/harmonogramy/).

## Powiadomienia na telefon

W blueprintcie rozwiń **Powiadomienie mobilne (opcjonalnie)** i dodaj akcję, np.:

- `notify.mobile_app_<twoj_telefon>`
- tytuł i treść według preferencji (nazwy frakcji są już w zmiennych automatyzacji przy pojedynczych sensorach).

Bez tego pola działa tylko powiadomienie trwałe w panelu HA.

## Wskazówki

- Sensory pokazują **dni do następnego** wywozu (`native_unit_of_measurement`: `d`). Atrybut `fraction` to czytelna nazwa frakcji.
- Przy błędzie szablonu typu `'frakcja_sensor' is undefined` zaktualizuj integrację i **ponownie utwórz** automatyzację z blueprintu (starsze wersje odwoływały się do inputów bezpośrednio w Jinja).
- Problemy i pomysły: [GitHub Issues](https://github.com/Flower7C3/homeassistant-wyrzucamto-gdynia/issues).