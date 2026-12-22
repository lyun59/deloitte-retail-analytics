import numpy as np

from retail_analytics import data, kpis


def test_order_table_shape(orders):
    assert len(orders) == 30_182
    assert orders["OrderID"].nunique() == 15_091
    assert orders["CustomerID"].nunique() == 804
    assert orders["Region"].notna().all()


def test_line_sources(orders):
    counts = orders["source"].value_counts()
    assert counts["classic"] == 9_994
    assert counts["replay"] == 9_996
    assert counts["edition_2024"] == 10_192


def test_replayed_years_repeat_the_classic_years_exactly(orders):
    sales = orders.groupby("Year")["Sales"].sum()
    for year in (2018, 2019, 2020):
        assert np.isclose(sales[year], sales[year - 4])


def test_post_2017_lines_repeat_classic_lines(orders):
    post = orders["Year"] >= 2018
    share = data.repeats_a_classic_line(orders)[post].mean()
    assert share > 0.99


def test_totals(orders):
    t = kpis.totals(orders, data.load_traffic())
    assert np.isclose(t["return_rate"], 888 / 15_091)
    assert np.isclose(t["aov"], 458.61, atol=0.01)
    assert 0.009 < t["conversion"] < 0.011


def test_discount_profile(orders):
    profile = kpis.discount_profile(orders)
    assert (profile.loc[profile.index >= 0.3, "margin"] < 0).all()
    assert (profile.loc[profile.index < 0.3, "margin"] > 0).all()


def test_mall_tables_load():
    tables = data.load_mall_tables()
    assert len(tables["counters"]) == 200 and len(tables["members"]) == 10_000
