"""Loaders for the two project datasets and the provenance of the store's order lines."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
STORE = DATA / "superstore_tw"
MALL = DATA / "shopping_center"

# The team's Region column, which follows the National Development Council's grouping of
# Taiwan's 22 cities and counties. "Island" is the team's label for the outlying islands.
REGIONS: dict[str, list[str]] = {
    "North": ["Taipei City", "New Taipei City", "Keelung City", "Taoyuan City", "Hsinchu City", "Hsinchu County", "Yilan County"],
    "Central": ["Miaoli County", "Taichung City", "Changhua County", "Nantou County", "Yunlin County"],
    "South": ["Chiayi City", "Chiayi County", "Tainan City", "Kaohsiung City", "Pingtung County"],
    "East": ["Hualien County", "Taitung County"],
    "Island": ["Penghu County", "Kinmen County", "Lienchiang County"],
}
CITY_REGION = {city: region for region, cities in REGIONS.items() for city in cities}

CLASSIC_YEARS = range(2014, 2018)  # Tableau's classic Sample Superstore, re-dated to Taiwan
SOURCES = ["classic", "replay", "edition_2024"]
SOURCE_LABELS = {
    "classic": "Classic Sample Superstore (2014-2017)",
    "replay": "Copy of the classic years, shifted 4 years",
    "edition_2024": "2024 edition of Sample Superstore",
}


def load_orders(path: Path | None = None) -> pd.DataFrame:
    """Order lines as delivered, plus the columns the team derived: Returned, Region and Year."""
    orders = pd.read_csv(path or STORE / "orders.csv", parse_dates=["OrderDate", "ShipDate"])
    returned = set(load_returns().OrderID)
    orders["Returned"] = orders["OrderID"].isin(returned)
    orders["Region"] = orders["City"].map(CITY_REGION)
    orders["Year"] = orders["OrderDate"].dt.year
    if orders["Region"].isna().any():
        raise ValueError(f"cities without a region: {sorted(orders.loc[orders.Region.isna(), 'City'].unique())}")
    return orders


def load_returns() -> pd.DataFrame:
    """One row per returned order line: only the OrderID matters (888 distinct orders)."""
    return pd.read_csv(STORE / "returns.csv", encoding="utf-8-sig")


def load_budget() -> pd.DataFrame:
    return pd.read_csv(STORE / "budget.csv", encoding="utf-8-sig")


def load_traffic() -> pd.DataFrame:
    return pd.read_csv(STORE / "traffic.csv", encoding="utf-8-sig", parse_dates=["Date"])


def load_team_rfm() -> pd.DataFrame:
    """The customer table the team built for the Home dashboard (Customer.csv)."""
    return pd.read_csv(STORE / "customer_rfm_team.csv")


def _replay_key(orders: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "order_no": orders["OrderID"].str[-6:],
            "month_day": orders["OrderDate"].dt.strftime("%m-%d"),
            "CustomerID": orders["CustomerID"],
            "ProductID": orders["ProductID"],
            "Quantity": orders["Quantity"],
            "Discount": orders["Discount"],
            "Sales": orders["Sales"],
            "Profit": orders["Profit"],
        },
        index=orders.index,
    )


def line_source(orders: pd.DataFrame) -> pd.Series:
    """Label each order line with where it came from.

    - ``classic``: dated 2014-2017, the classic Sample Superstore re-dated to Taiwan.
    - ``replay``: dated 2018-2020, or dated 2021 and identical to a 2017 line with the same
      order number and calendar day (the copy of 2017 that lands in 2021).
    - ``edition_2024``: the remaining 2021 lines and all of 2022-2024, the 2024 edition.
    """
    year = orders["OrderDate"].dt.year
    source = pd.Series("edition_2024", index=orders.index, name="source")
    source[year.isin(CLASSIC_YEARS)] = "classic"
    source[year.between(2018, 2020)] = "replay"

    key = _replay_key(orders)
    cols = list(key.columns)
    in_2017 = key[year == 2017].drop_duplicates()
    in_2021 = key[year == 2021].reset_index()
    hits = in_2021.merge(in_2017.assign(hit=True), on=cols, how="left").set_index("index")["hit"]
    source[hits[hits.notna()].index] = "replay"
    return source


def repeats_a_classic_line(orders: pd.DataFrame) -> pd.Series:
    """True for lines identical to a 2014-2017 line on customer, product, quantity, discount, sales and profit."""
    cols = ["CustomerID", "ProductID", "Quantity", "Discount", "Sales", "Profit"]
    classic = orders.loc[orders["OrderDate"].dt.year.isin(CLASSIC_YEARS), cols].drop_duplicates()
    flagged = orders[cols].reset_index().merge(classic.assign(hit=True), on=cols, how="left").set_index("index")["hit"]
    return flagged.notna().reindex(orders.index)


def load_mall_tables() -> dict[str, pd.DataFrame]:
    """Dimension tables of the shopping-center dataset (version 1 of the project)."""
    names = ["categories", "subcategories", "floors", "vendors", "counters"]
    tables = {name: pd.read_csv(MALL / f"{name}.csv") for name in names}
    tables["members"] = pd.read_csv(MALL / "members.csv", parse_dates=["join_date"])
    return tables


def load_mall_sales() -> pd.DataFrame:
    """3,965,328 transactions, 2022-2024 (the 199 MB CSV, gzipped)."""
    return pd.read_csv(MALL / "sales.csv.gz", parse_dates=["date"])
