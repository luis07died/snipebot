from __future__ import annotations

from dataclasses import dataclass
from statistics import mean, median


@dataclass(slots=True)
class SoldStats:
    count: int
    average: float
    median: float
    minimum: float
    maximum: float


def calculate_sold_stats(prices: list[float]) -> SoldStats | None:
    cleaned = [p for p in prices if p > 0]
    if not cleaned:
        return None

    return SoldStats(
        count=len(cleaned),
        average=round(mean(cleaned), 2),
        median=round(median(cleaned), 2),
        minimum=round(min(cleaned), 2),
        maximum=round(max(cleaned), 2),
    )


def popularity_score(item: dict) -> float:
    """Berechnet einen einfachen Beliebtheits-Score für ein Item."""
    favourites = float(item.get("favourite_count") or 0)
    view_count = float(item.get("view_count") or 0)
    user_feedback = float(item.get("user", {}).get("positive_feedback_count") or 0)
    return round((favourites * 2.0) + (view_count * 0.15) + (user_feedback * 0.05), 2)
