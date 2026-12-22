"""Store KPIs, each defined on the unit it describes: orders are distinct OrderIDs, not order lines."""

from __future__ import annotations

import pandas as pd

from .stats import wilson_interval


def kpi_table(orders: pd.DataFrame, traffic: pd.DataFrame, budget: pd.DataFrame, by: str = "Year") -> pd.DataFrame:
    """One row per year (or other grouping column of ``orders``).

    - ``orders``: distinct OrderIDs; ``lines``: rows of the order table.
    - ``aov``: sales per order. ``sales_per_customer``: sales per distinct customer, the
      quantity the dashboards called CLV.
    - ``return_rate``: share of orders with a returned line.
    - ``conversion``: orders per site visit, from the traffic table.
    - ``achievement``: sales over the year's budget (the budget is a sales target: sales
      run between 0.9 and 1.2 times it in ordinary years).
    """
    g = orders.groupby(by)
    order_level = orders.drop_duplicates("OrderID")
    out = pd.DataFrame(
        {
            "lines": g.size(),
            "orders": g["OrderID"].nunique(),
            "customers": g["CustomerID"].nunique(),
            "sales": g["Sales"].sum(),
            "profit": g["Profit"].sum(),
            "returned_orders": order_level.groupby(by)["Returned"].sum(),
        }
    )
    out["margin"] = out["profit"] / out["sales"]
    out["aov"] = out["sales"] / out["orders"]
    out["sales_per_customer"] = out["sales"] / out["customers"]
    out["return_rate"] = out["returned_orders"] / out["orders"]
    out["return_lo"], out["return_hi"] = wilson_interval(out["returned_orders"], out["orders"])
    if by == "Year":
        visits = traffic.groupby(traffic["Date"].dt.year)["Traffic"].sum()
        out["traffic"] = visits.reindex(out.index)
        out["conversion"] = out["orders"] / out["traffic"]
        out["budget"] = budget.set_index("Year")["Budget"].reindex(out.index)
        out["achievement"] = out["sales"] / out["budget"]
    return out


def totals(orders: pd.DataFrame, traffic: pd.DataFrame) -> pd.Series:
    """Whole-period KPIs, the numbers the dashboards' headline tiles should have shown."""
    n_orders = orders["OrderID"].nunique()
    n_customers = orders["CustomerID"].nunique()
    returned = orders.drop_duplicates("OrderID")["Returned"].sum()
    return pd.Series(
        {
            "lines": len(orders),
            "orders": n_orders,
            "customers": n_customers,
            "sales": orders["Sales"].sum(),
            "profit": orders["Profit"].sum(),
            "margin": orders["Profit"].sum() / orders["Sales"].sum(),
            "aov": orders["Sales"].sum() / n_orders,
            "orders_per_customer": n_orders / n_customers,
            "sales_per_customer": orders["Sales"].sum() / n_customers,
            "return_rate": returned / n_orders,
            "conversion": n_orders / traffic["Traffic"].sum(),
        }
    )


def discount_profile(orders: pd.DataFrame) -> pd.DataFrame:
    """Sales, profit and margin at each discount level offered."""
    g = orders.groupby("Discount")
    out = pd.DataFrame({"lines": g.size(), "sales": g["Sales"].sum(), "profit": g["Profit"].sum()})
    out["margin"] = out["profit"] / out["sales"]
    out["share_of_lines"] = out["lines"] / out["lines"].sum()
    out["loss_making_lines"] = g["Profit"].apply(lambda s: (s < 0).mean())
    return out
