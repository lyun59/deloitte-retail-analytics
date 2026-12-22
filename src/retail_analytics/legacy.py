"""The team's calculations as submitted (January 2025), ported from the Tableau workbooks and Customer.csv.

Each function mirrors one calculated field or view; its docstring quotes the formula, translated.
Nothing here is a recommendation: ``kpis``, ``rfm`` and ``basket`` hold the corrected versions.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .rfm import CODE_TO_SEGMENT, TYPE_RULES, rfm_values

# Customer.csv was built on 5 January 2025; the KPI workbook was last saved on 8 January 2025.
TEAM_AS_OF = pd.Timestamp("2025-01-05")
WORKBOOK_SAVED = pd.Timestamp("2025-01-08")

# The eight "Customer Type" labels of the KPI workbook (originally in Chinese), in formula order.
CUSTOMER_TYPES = list(TYPE_RULES)


# --------------------------------------------------------------------------------------------
# Customer.csv: the RFM table behind the Home dashboard
# --------------------------------------------------------------------------------------------
def team_rfm_table(orders: pd.DataFrame, as_of: pd.Timestamp = TEAM_AS_OF) -> pd.DataFrame:
    """Rebuild Customer.csv: R = days since the last order, F = order LINES, M = sales.

    All three are scored with ``pd.qcut(x, 5, labels=[1, 2, 3, 4, 5])`` in ascending order, so
    R = 5 marks the customers who bought LONGEST ago. The segment table then reads R = 5 as the
    most recent quintile.
    """
    v = rfm_values(orders, as_of)
    out = pd.DataFrame(index=v.index)
    out["R"] = v["recency_days"]
    out["F"] = v["lines"]
    out["M"] = v["monetary"]
    for col in ["R", "F", "M"]:
        out[f"{col}_"] = pd.qcut(out[col], 5, labels=[1, 2, 3, 4, 5]).astype(int)
    out["RFM"] = out["R_"] * 100 + out["F_"] * 10 + out["M_"]
    out["Group"] = out["RFM"].map(CODE_TO_SEGMENT)
    return out


# --------------------------------------------------------------------------------------------
# KPI and customer workbook (dashboards/kpi_and_customer_dashboards.twbx)
# --------------------------------------------------------------------------------------------
def tableau_percentile(values: pd.Series, q: float) -> float:
    """Tableau's PERCENTILE, taken as linear interpolation between order statistics."""
    return float(np.percentile(values.to_numpy(dtype=float), q * 100))


def tableau_customer_type(orders: pd.DataFrame, today: pd.Timestamp = WORKBOOK_SAVED) -> pd.DataFrame:
    """Row-level RFM of the KPI workbook, evaluated on every order line.

    - F = {FIXED [CustomerID]: COUNTD([OrderID])};  M = {FIXED [CustomerID]: SUM([Sales])}
    - Last Order Date = {FIXED [OrderID]: MAX([OrderDate])}, i.e. the date of the line's own order
    - R = DATEDIFF('day', [Last Order Date], TODAY())
    - R/F/M Score: quintile cut-offs from table-scoped {PERCENTILE(x, 0.8)} etc. over all lines,
      '1' = best for F and M, '5' = oldest for R
    - R/F/M Median = {MEDIAN(x)} over all lines; Customer Type = eight-way split on the medians
    """
    df = orders[["OrderID", "CustomerID", "OrderDate", "Sales"]].copy()
    g = df.groupby("CustomerID")
    df["F"] = g["OrderID"].transform("nunique")
    df["M"] = g["Sales"].transform("sum")
    df["LastOrderDate"] = df.groupby("OrderID")["OrderDate"].transform("max")
    df["R"] = (today - df["LastOrderDate"]).dt.days

    def score(x: pd.Series, labels: list[str]) -> pd.Series:
        cuts = [tableau_percentile(x, q) for q in (0.8, 0.6, 0.4, 0.2)]
        return pd.Series(np.select([x >= c for c in cuts], labels[:4], default=labels[4]), index=x.index)

    df["F_Score"] = score(df["F"], ["1", "2", "3", "4", "5"])
    df["M_Score"] = score(df["M"], ["1", "2", "3", "4", "5"])
    df["R_Score"] = score(df["R"], ["5", "4", "3", "2", "1"])

    r_med, f_med, m_med = df["R"].median(), df["F"].median(), df["M"].median()
    recent, frequent, valuable = df["R"] < r_med, df["F"] >= f_med, df["M"] >= m_med
    conditions = [
        recent & frequent & valuable,
        recent & ~frequent & valuable,
        ~recent & frequent & valuable,
        ~recent & (df["F"] <= f_med) & valuable,
        recent & frequent & ~valuable,
        recent & ~frequent & ~valuable,
        ~recent & frequent & ~valuable,
        ~recent & ~frequent & ~valuable,
    ]
    df["CustomerType"] = np.select(conditions, CUSTOMER_TYPES, default="")
    return df


def days_since_last_mixed_units(last_order: pd.Series, ref: str = "2024-12-31") -> pd.Series:
    """'Days Since Last IF THEN': days if under a year, otherwise MINUS the number of years."""
    days = (pd.Timestamp(ref) - last_order).dt.days
    return days.where(days < 365, -days / 365)


def clv(orders: pd.DataFrame) -> float:
    """CLV = AOV x Average Purchase Frequency = SUM(Sales)/COUNTD(OrderID) x COUNTD(OrderID)/COUNTD(CustomerID)."""
    aov = orders["Sales"].sum() / orders["OrderID"].nunique()
    apf = orders["OrderID"].nunique() / orders["CustomerID"].nunique()
    return aov * apf


def budget_efficiency(orders: pd.DataFrame, budget: pd.DataFrame) -> pd.Series:
    """'Budget Efficiency' = SUM([Profit]) / SUM([Budget]) * 100, per year."""
    profit = orders.groupby("Year")["Profit"].sum()
    return profit / budget.set_index("Year")["Budget"].reindex(profit.index) * 100


def no_discount_ratio(orders: pd.DataFrame, by: str = "SubCategory") -> pd.Series:
    """'No Discount to Discount Ratio' = COUNTD(IF [Discount] = 0 THEN [OrderID] END) / COUNTD([OrderID])."""
    full_price = orders[orders["Discount"] == 0].groupby(by)["OrderID"].nunique()
    allorders = orders.groupby(by)["OrderID"].nunique()
    return (full_price.reindex(allorders.index, fill_value=0) / allorders).rename("no_discount_ratio")


# --------------------------------------------------------------------------------------------
# Home / Product / Basket workbook (dashboards/home_product_basket_dashboards.twbx)
# --------------------------------------------------------------------------------------------
def basket_self_join(orders: pd.DataFrame) -> pd.DataFrame:
    """The basket relationship: Order.csv to its copy Order.csv1 on
    [OrderID] = [OrderID (Order.csv1)] AND [SubCategory] <= [SubCategory (Order.csv1)]."""
    left = orders[["OrderID", "Year", "Category", "SubCategory"]].reset_index(names="line")
    right = orders[["OrderID", "SubCategory"]].rename(columns={"SubCategory": "SubCategory1"})
    joined = left.merge(right, on="OrderID")
    return joined[joined["SubCategory"] <= joined["SubCategory1"]]


def final_return_rate(orders: pd.DataFrame, by: list[str] | None = None) -> pd.Series:
    """'Return Rate' = COUNTD([OrderID (Order.csv1)]) / COUNTD([OrderID]).

    [OrderID (Order.csv1)] belongs to the basket self-join, not to the returns, so the ratio
    counts the orders that match themselves.
    """
    by = by or ["Year", "Category"]
    joined = basket_self_join(orders)
    matched = joined.groupby(by)["OrderID"].nunique()  # COUNTD of the copy's OrderID (equal by the join key)
    total = orders.groupby(by)["OrderID"].nunique()
    return (matched / total).rename("return_rate_as_built")


def basket_cooccurrence(orders: pd.DataFrame) -> pd.DataFrame:
    """The 'Basket' heatmap: COUNTD([OrderID]) by [SubCategory] x [SubCategory (Order.csv1)]."""
    joined = basket_self_join(orders)
    return joined.groupby(["SubCategory", "SubCategory1"])["OrderID"].nunique().unstack()


def return_profit_rate(orders: pd.DataFrame, by: str = "SubCategory") -> pd.DataFrame:
    """'Return Profit Rate' = SUM(IF [Return] THEN [Profit] ELSE 0 END) / SUM([Profit])."""
    g = orders.groupby(by)
    returned = orders["Profit"].where(orders["Returned"], 0.0).groupby(orders[by]).sum()
    out = pd.DataFrame({"returned_profit": returned, "profit": g["Profit"].sum()})
    out["return_profit_rate"] = out["returned_profit"] / out["profit"]
    return out


def line_weighted_histogram(orders: pd.DataFrame, team: pd.DataFrame, column: str) -> pd.DataFrame:
    """'R/F/M Distribution': COUNT([CustomerID]) of the ORDER table by the customer's value of ``column``.

    Returns, per value, the number of order lines (what the bars show) and of customers.
    """
    lines = orders.groupby("CustomerID").size().rename("lines")
    t = team[["CustomerID", column]].set_index("CustomerID").join(lines)
    out = t.groupby(column).agg(lines=("lines", "sum"), customers=("lines", "size"))
    return out
