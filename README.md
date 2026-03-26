# Snipebot für Vinted

Ein einfacher CLI-Bot, der:

- beliebte Artikel auf Vinted sucht,
- nach Marke filtert,
- für Top-Treffer die zuletzt gefundenen Verkaufspreise abruft,
- und pro Stück eine Statistik ausgibt (Anzahl, Durchschnitt, Median, Min/Max, Preis-Potenzial).

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Beispiel

```bash
snipebot "hoodie" --brand "Nike" --max-price 45 --per-page 12 --sold-lookups 6
```

## Hinweise

- Der Bot nutzt öffentliche Vinted-Endpunkte (`/api/v2/catalog/items`, `/api/v2/catalog/brands`).
- APIs können sich ändern; wenn Vinted die Felder ändert, muss der Bot angepasst werden.
- Bitte beachte immer die Nutzungsbedingungen der Plattform.
