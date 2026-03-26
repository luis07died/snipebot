from __future__ import annotations

import json
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class VintedClientError(RuntimeError):
    pass


@dataclass(slots=True)
class VintedClient:
    base_url: str = "https://www.vinted.de"
    timeout_s: int = 20

    def _get(self, path: str, params: dict | None = None) -> dict:
        query = urlencode(params or {}, doseq=True)
        url = f"{self.base_url}{path}"
        if query:
            url = f"{url}?{query}"

        request = Request(
            url,
            headers={
                "Accept": "application/json",
                "User-Agent": "snipebot/0.1 (+https://example.local)",
            },
            method="GET",
        )

        try:
            with urlopen(request, timeout=self.timeout_s) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            raise VintedClientError(f"HTTP-Fehler von Vinted: {exc.code} bei {url}") from exc
        except URLError as exc:
            raise VintedClientError(f"Netzwerkfehler bei Vinted-Anfrage: {exc.reason}") from exc
        except json.JSONDecodeError as exc:
            raise VintedClientError("Unerwartetes API-Format: kein gültiges JSON.") from exc

        if not isinstance(payload, dict):
            raise VintedClientError("Unerwartetes API-Format: kein JSON-Objekt.")
        return payload

    def resolve_brand(self, brand_name: str) -> tuple[int, str]:
        data = self._get(
            "/api/v2/catalog/brands",
            params={"search_text": brand_name, "per_page": 24},
        )
        brands = data.get("brands", [])
        if not brands:
            raise VintedClientError(f"Marke '{brand_name}' wurde bei Vinted nicht gefunden.")

        exact = next(
            (b for b in brands if str(b.get("title", "")).lower() == brand_name.lower()),
            brands[0],
        )
        return int(exact["id"]), str(exact["title"])

    def search_items(
        self,
        query: str,
        brand_id: int | None,
        per_page: int = 20,
        page: int = 1,
        price_to: float | None = None,
    ) -> list[dict]:
        params = {
            "search_text": query,
            "page": page,
            "per_page": per_page,
            "order": "newest_first",
            "catalog[]": "5",
            "status[]": "1",
        }
        if brand_id is not None:
            params["brand_ids[]"] = str(brand_id)
        if price_to is not None:
            params["price_to"] = str(price_to)

        data = self._get("/api/v2/catalog/items", params=params)
        return data.get("items", [])

    def search_sold_prices(
        self,
        query: str,
        brand_id: int | None,
        per_page: int = 20,
    ) -> list[float]:
        params = {
            "search_text": query,
            "page": 1,
            "per_page": per_page,
            "catalog[]": "5",
            "status[]": "0",
        }
        if brand_id is not None:
            params["brand_ids[]"] = str(brand_id)

        data = self._get("/api/v2/catalog/items", params=params)
        prices = []
        for item in data.get("items", []):
            raw = item.get("price", {}).get("amount") or item.get("price_numeric")
            try:
                prices.append(float(raw))
            except (TypeError, ValueError):
                continue
        return prices
