# Blueprinty (automatyzacje)

Katalog: `custom_components/wyrzucamto_gdynia/blueprints/automation/`.

| Plik | Opis |
|------|------|
| `wyrzucamto_dzis_wywoz.yaml` | Sensor frakcji = **0 dni** (dziś wywóz) |
| `wyrzucamto_jutro_wywoz.yaml` | Sensor = **1 dzień** |
| `wyrzucamto_prog_dni.yaml` | Wywóz za ≤ **N** dni (konfigurowalny próg) |
| `wyrzucamto_podsumowanie_wieczor.yaml` | O 20:00 lista frakcji z wywozem **jutro** (całe urządzenie) |

## Import

1. Zainstaluj integrację — blueprinty ładują się z jej katalogu.
2. **Ustawienia → Automatyzacje i sceny → Utwórz → Importuj blueprint**.
3. Szukaj „Wyrzucamto”.
4. Wskaż sensor frakcji (np. papier) lub urządzenie (podsumowanie wieczorne).

## Powiadomienia na telefon

W polu „Powiadomienie mobilne” dodaj akcję `notify.mobile_app_*` w edytorze blueprintu.