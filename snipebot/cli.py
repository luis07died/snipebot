from __future__ import annotations

import argparse

from snipebot.client import VintedClient, VintedClientError
from snipebot.stats import calculate_sold_stats, popularity_score


def _format_price(value: float | None, currency: str) -> str:
    if value is None:
        return "n/a"
    return f"{value:.2f} {currency}"


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="snipebot",
        description="Sucht beliebte Vinted-Artikel und zeigt letzte Verkaufspreis-Statistiken.",
    )
    parser.add_argument("query", help="Suchbegriff, z. B. 'hoodie' oder 'sneaker'.")
    parser.add_argument("--brand", help="Marke (z. B. Nike, Adidas, Carhartt).")
    parser.add_argument("--max-price", type=float, default=None, help="Maximalpreis.")
    parser.add_argument("--per-page", type=int, default=10, help="Anzahl gefundener Artikel.")
    parser.add_argument(
        "--sold-lookups",
        type=int,
        default=5,
        help="Für wie viele Top-Artikel Verkaufsstatistiken geholt werden.",
    )
    parser.add_argument("--currency", default="EUR", help="Währungsanzeige im Output.")

    args = parser.parse_args()
    client = VintedClient()

    try:
        brand_id = None
        brand_label = "Alle Marken"
        if args.brand:
            brand_id, resolved_brand = client.resolve_brand(args.brand)
            brand_label = f"{resolved_brand} (ID: {brand_id})"

        items = client.search_items(
            query=args.query,
            brand_id=brand_id,
            per_page=args.per_page,
            price_to=args.max_price,
        )
        if not items:
            print("Keine Artikel gefunden.")
            return 0

        ranked = sorted(items, key=popularity_score, reverse=True)
        print(f"Snipebot Ergebnisse für '{args.query}' | Marke: {brand_label}")
        print("-" * 90)

        for idx, item in enumerate(ranked, start=1):
            title = item.get("title", "<ohne Titel>")
            price = item.get("price", {}).get("amount") or item.get("price_numeric")
            try:
                current_price = float(price)
            except (TypeError, ValueError):
                current_price = None

            score = popularity_score(item)
            print(
                f"{idx:>2}. {title[:55]:55} | Preis: {_format_price(current_price, args.currency):>12} | Score: {score:>6}"
            )

            if idx <= args.sold_lookups:
                sold_prices = client.search_sold_prices(
                    query=title,
                    brand_id=brand_id,
                    per_page=20,
                )
                stats = calculate_sold_stats(sold_prices)
                if stats is None:
                    print("    Verkaufsstatistik: keine verwertbaren Verkäufe gefunden.")
                else:
                    margin = None
                    if current_price is not None:
                        margin = round(stats.median - current_price, 2)
                    margin_text = _format_price(margin, args.currency) if margin is not None else "n/a"
                    print(
                        "    Verkaufsstatistik: "
                        f"n={stats.count}, avg={_format_price(stats.average, args.currency)}, "
                        f"median={_format_price(stats.median, args.currency)}, "
                        f"min={_format_price(stats.minimum, args.currency)}, "
                        f"max={_format_price(stats.maximum, args.currency)}, "
                        f"Potenzial(median-Preis)={margin_text}"
                    )

        return 0
    except VintedClientError as exc:
        print(f"Fehler: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
