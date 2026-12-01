# Wyrzucamto Gdynia (Home Assistant)

Integracja pobiera harmonogram selektywnej zbiórki z publicznego eksportu [UM Gdynia](https://waste.um.gdynia.pl/api/v1/schedule/export-csv) — te same dane, które wykorzystuje [wyrzucamto.pl/harmonogramy](https://wyrzucamto.pl/harmonogramy/).

**English:** [README.en.md](README.en.md) · **Blueprinty:** [docs/BLUEPRINTS.md](docs/BLUEPRINTS.md)

## Encje

| Encja | Opis |
|-------|------|
| **6× sensor** | Dni do najbliższego wywozu (BIO kuchnia, resztki, papier, metale/tworzywa, szkło, BIO zielone) |
| **Kalendarz** (wybór) | Integracji / istniejący encja / wyłączony |

Wielkogabarytowe i popiół nie mają stałego harmonogramu w eksporcie („po zgłoszeniu”) — nie są tworzone jako encje.

## Instalacja

### HACS

1. Niestandardowe repozytorium (Integration): `https://github.com/Flower7C3/wyrzucamto_gdynia`
2. Zainstaluj **Wyrzucamto Gdynia**, restart HA.

### Ręcznie

Skopiuj `custom_components/wyrzucamto_gdynia` do `config/custom_components/`.

## Konfiguracja

**Ustawienia → Integracje → Wyrzucamto Gdynia**

1. Opcjonalnie wybierz dzielnicę.
2. Wpisz początek nazwy ulicy (jak wyszukiwarka na wyrzucamto.pl).
3. Wybierz numer, typ zabudowy (J / W) i tryb kalendarza.

**Rekonfiguracja** — ulica, numer, typ zabudowy i kalendarz. **Opcje** — tylko tryb kalendarza.

Kalendarz: **integracji** / **istniejący** (sync ~180 dni) / **wyłączony**.

Odświeżanie danych: co 24 h (cache eksportu UM Gdynia).

Po zmianie adresu lub kalendarza: **Ustawienia → Urządzenia i usługi → integracja → Wczytaj ponownie** (w polskim UI nie ma przycisku „Przeładuj”).

## Wdrożenie z monorepo `t630`

```bash
rsync -a --delete --exclude __pycache__ \
  github/wyrzucamto_gdynia/custom_components/wyrzucamto_gdynia/ \
  opt/homeassistant/config/custom_components/wyrzucamto_gdynia/
```

## Blueprinty powiadomień

Szablony w `blueprints/automation/` (dziś / jutro / próg dni / podsumowanie wieczorne). Opis: [docs/BLUEPRINTS.md](docs/BLUEPRINTS.md).

## Ikona

Grafiki w `custom_components/wyrzucamto_gdynia/brand/` (oraz `icon.png` w katalogu integracji) pochodzą z oficjalnych zasobów [wyrzucamto.pl](https://wyrzucamto.pl/) (znak GCK + logotyp na tle `#15203c` jak na portalu).

## Licencja

MIT — `LICENSE`