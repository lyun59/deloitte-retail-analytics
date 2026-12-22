import itertools

import pandas as pd

from retail_analytics import rfm


def test_segment_table_covers_every_code():
    codes = [r * 100 + f * 10 + m for r, f, m in itertools.product(range(1, 6), repeat=3)]
    assert set(codes) <= set(rfm.CODE_TO_SEGMENT)
    assert rfm.CODE_TO_SEGMENT[555] == "Champions"
    assert rfm.CODE_TO_SEGMENT[111] == "Lost Customers"
    assert rfm.CODE_TO_SEGMENT[231] == "Hibernating Customers"  # listed twice; the later entry wins, as in the team's table


def test_quintile_score_direction():
    x = pd.Series(range(10))
    assert rfm.quintile_score(x).tolist() == [1, 1, 2, 2, 3, 3, 4, 4, 5, 5]
    assert rfm.quintile_score(x, higher_is_better=False).tolist() == [5, 5, 4, 4, 3, 3, 2, 2, 1, 1]


def test_rfm_values_count_orders_and_lines(toy_orders):
    v = rfm.rfm_values(toy_orders, "2024-12-31")
    assert v.loc["A", "orders"] == 2 and v.loc["A", "lines"] == 3
    assert v.loc["A", "recency_days"] == 11
    assert v.loc["C", "monetary"] == 6.0


def test_corrected_recency_scores_recent_customers_high(orders):
    seg = rfm.rfm_segments(orders, "2025-01-05")
    assert seg.groupby("R")["recency_days"].median().is_monotonic_decreasing
    assert seg.loc[seg["segment"] == "Champions", "recency_days"].median() < seg.loc[seg["segment"] == "Lost Customers", "recency_days"].median()


def test_median_split_types(toy_orders):
    v = rfm.rfm_values(toy_orders, "2024-12-31")
    types = rfm.median_split_types(v)
    # A: most recent, 2 orders (median 2) and 60 in sales (median 60): recent, frequent, valuable
    assert types["A"] == "Key Value"
    # C: oldest, 2 orders, 6 in sales: not recent, frequent, not valuable
    assert types["C"] == "General Retention"
    assert set(types) <= set(rfm.TYPE_RULES)
