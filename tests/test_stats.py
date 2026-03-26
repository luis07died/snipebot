from snipebot.stats import calculate_sold_stats, popularity_score


def test_calculate_sold_stats():
    stats = calculate_sold_stats([10.0, 20.0, 30.0])
    assert stats is not None
    assert stats.count == 3
    assert stats.average == 20.0
    assert stats.median == 20.0
    assert stats.minimum == 10.0
    assert stats.maximum == 30.0


def test_calculate_sold_stats_empty():
    assert calculate_sold_stats([]) is None
    assert calculate_sold_stats([0, -1]) is None


def test_popularity_score():
    item = {
        "favourite_count": 10,
        "view_count": 100,
        "user": {"positive_feedback_count": 50},
    }
    assert popularity_score(item) == 37.5
