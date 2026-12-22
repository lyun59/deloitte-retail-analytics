"""Re-run the team's dashboard logic as submitted and measure each problem.

Writes reports/results/audit.json and prints a summary. Every number quoted in the README's
audit section comes from here.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from retail_analytics import basket, data, kpis, legacy, rfm

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "results"
TODAY = pd.Timestamp("2026-12-22")  # the date this audit was run, for the TODAY() example


def r(x, nd=4):
    return round(float(x), nd)


def main() -> None:
    o = data.load_orders()
    traffic, budget = data.load_traffic(), data.load_budget()
    team = data.load_team_rfm().set_index("CustomerID")
    res: dict = {}

    # ---------------------------------------------------------------- 1. data provenance
    src = data.line_source(o)
    post = o["Year"] >= 2018
    repeats = data.repeats_a_classic_line(o)
    by_year = o.groupby("Year").agg(lines=("OrderID", "size"), orders=("OrderID", "nunique"), sales=("Sales", "sum"), profit=("Profit", "sum"))
    ach = by_year["sales"] / budget.set_index("Year")["Budget"]
    replay_years = {y: r(by_year.loc[y, "sales"] - by_year.loc[y - 4, "sales"], 2) for y in (2018, 2019, 2020)}
    res["provenance"] = {
        "lines": len(o),
        "lines_by_source": src.value_counts().to_dict(),
        "post2017_lines": int(post.sum()),
        "post2017_identical_to_classic_line": int(repeats[post].sum()),
        "post2017_identical_share": r(repeats[post].mean()),
        "sales_2018_2020_minus_four_years_earlier": replay_years,
        "sales_2017": r(by_year.loc[2017, "sales"], 2),
        "sales_2021": r(by_year.loc[2021, "sales"], 2),
        "sales_2021_minus_2017": r(by_year.loc[2021, "sales"] - by_year.loc[2017, "sales"], 2),
        "lines_2021_minus_2017": int(by_year.loc[2021, "lines"] - by_year.loc[2017, "lines"]),
        "budget_2021": r(budget.set_index("Year").loc[2021, "Budget"], 2),
        "budget_2022": r(budget.set_index("Year").loc[2022, "Budget"], 2),
        "achievement_by_year": {int(y): r(v, 3) for y, v in ach.items()},
        "budget_repeats": {
            "2019=2015": bool(budget.Budget[budget.Year == 2019].item() == budget.Budget[budget.Year == 2015].item()),
            "2020=2016": bool(budget.Budget[budget.Year == 2020].item() == budget.Budget[budget.Year == 2016].item()),
            "2021=2017": bool(budget.Budget[budget.Year == 2021].item() == budget.Budget[budget.Year == 2017].item()),
        },
    }
    t = kpis.kpi_table(o, traffic, budget)
    daily = o.drop_duplicates("OrderID").groupby("OrderDate").size()
    tr = traffic.set_index("Date")["Traffic"]
    res["traffic"] = {
        "conversion_min": r(t["conversion"].min()),
        "conversion_max": r(t["conversion"].max()),
        "visits_per_order_overall": r(traffic["Traffic"].sum() / o["OrderID"].nunique(), 1),
        "corr_daily_orders_traffic": r(np.corrcoef(daily, tr.reindex(daily.index))[0, 1], 3),
    }

    # ---------------------------------------------------------------- 2. the team's RFM table
    rebuilt = legacy.team_rfm_table(o)
    cols = ["R", "F", "R_", "F_", "M_", "RFM", "Group"]
    same = ((rebuilt[cols] == team[cols]).all(axis=1) & np.isclose(rebuilt["M"], team["M"])).sum()
    med = team.groupby("Group")["R"].median()
    vals = rfm.rfm_values(o, legacy.TEAM_AS_OF)
    # Fix 1: score recency the right way round (fewer days = 5), keep F in lines
    r_fixed = rfm.quintile_score(vals["recency_days"], higher_is_better=False)
    code_r = r_fixed * 100 + team["F_"] * 10 + team["M_"]
    seg_r = rfm.segment(code_r)
    # Fix 2: also count frequency in orders
    fixed = rfm.rfm_segments(o, legacy.TEAM_AS_OF)
    lost = team[team["Group"] == "Lost Customers"]
    champs = team[team["Group"] == "Champions"]
    res["team_rfm"] = {
        "customers": len(team),
        "reproduced": int(same),
        "recipe": "R = days from last order to 2025-01-05; F = order lines; M = sales; each scored pd.qcut(x, 5, labels=[1..5]) ascending",
        "median_recency_by_team_segment": {k: r(v, 1) for k, v in med.sort_values().items()},
        "overall_median_recency": r(team["R"].median(), 1),
        "lost_customers": len(lost),
        "lost_max_recency_days": int(lost["R"].max()),
        "champions": len(champs),
        "champions_min_recency_days": int(champs["R"].min()),
        "segment_changes_fixing_recency_only": int((seg_r != team["Group"]).sum()),
        "segment_changes_fixing_recency_and_frequency": int((fixed["segment"] != team["Group"]).sum()),
        "lines_per_order": r(o.shape[0] / o["OrderID"].nunique(), 3),
        "corr_F_lines_vs_orders": r(np.corrcoef(vals["lines"], vals["orders"])[0, 1], 3),
    }
    switch = pd.crosstab(team["Group"], fixed["segment"])
    switch.to_csv(OUT / "team_vs_corrected_segments.csv")

    # ---------------------------------------------------------------- 3. KPI workbook (Tableau RFM, KPIs)
    ct = legacy.tableau_customer_type(o)
    types_per_customer = ct.groupby("CustomerID")["CustomerType"].nunique()
    per_cust = ct.drop_duplicates("CustomerID")
    last = o.groupby("CustomerID")["OrderDate"].max()
    mixed = legacy.days_since_last_mixed_units(last)
    res["kpi_workbook"] = {
        "customers_in_two_types": int((types_per_customer > 1).sum()),
        "customers_in_two_types_share": r((types_per_customer > 1).mean()),
        "pie_line_shares": {k: r(v, 3) for k, v in ct["CustomerType"].value_counts(normalize=True).items()},
        "customer_share_per_F_score": {k: r(v, 3) for k, v in per_cust["F_Score"].value_counts(normalize=True).sort_index().items()},
        "customer_share_per_M_score": {k: r(v, 3) for k, v in per_cust["M_Score"].value_counts(normalize=True).sort_index().items()},
        "segment_invariant_to_today": bool(
            (legacy.tableau_customer_type(o, legacy.WORKBOOK_SAVED)["CustomerType"] == legacy.tableau_customer_type(o, TODAY)["CustomerType"]).all()
        ),
        "R_of_most_recent_order_on_audit_date": int((TODAY - o["OrderDate"].max()).days),
        "clv_as_built": r(legacy.clv(o), 2),
        "sales_per_customer": r(o["Sales"].sum() / o["CustomerID"].nunique(), 2),
        "budget_efficiency_pct_by_year": {int(y): r(v, 2) for y, v in legacy.budget_efficiency(o, budget).items()},
        "days_since_last_negative_values": int((mixed < 0).sum()),
        "days_since_last_customers": len(mixed),
        "no_discount_ratio_overall": r(legacy.no_discount_ratio(o.assign(all="all"), by="all").item()),
        "orders_all_full_price_share": r(o.groupby("OrderID")["Discount"].max().eq(0).mean()),
        "full_price_to_discounted_orders": r(o.groupby("OrderID")["Discount"].max().eq(0).sum() / o.groupby("OrderID")["Discount"].max().gt(0).sum()),
        "return_rate_kpi_workbook": r(o.drop_duplicates("OrderID")["Returned"].mean()),
        "max_quantity_per_line": int(o["Quantity"].max()),
        "high_volume_no_discount_lines": int(((o["Discount"] == 0) & (o["Quantity"] > 50)).sum()),
    }

    # ---------------------------------------------------------------- 4. Home / Product / Basket workbook
    rr = legacy.final_return_rate(o)
    f_hist = legacy.line_weighted_histogram(o, team.reset_index(), "F")
    top_f = f_hist[f_hist.index >= team.loc[team["F_"] == 5, "F"].min()]
    rpr = legacy.return_profit_rate(o)
    neg = rpr[rpr["profit"] < 0]
    res["final_workbook"] = {
        "return_rate_cells": len(rr),
        "return_rate_min": r(rr.min()),
        "return_rate_max": r(rr.max()),
        "true_return_rate": r(o.drop_duplicates("OrderID")["Returned"].mean()),
        "returned_orders": int(o.drop_duplicates("OrderID")["Returned"].sum()),
        "order_tile_counts_lines": len(o),
        "distinct_orders": int(o["OrderID"].nunique()),
        "top_F_quintile_customer_share": r(top_f["customers"].sum() / f_hist["customers"].sum()),
        "top_F_quintile_bar_share": r(top_f["lines"].sum() / f_hist["lines"].sum()),
        "negative_profit_subcategories": {
            k: {"profit": r(v.profit, 2), "returned_profit": r(v.returned_profit, 2), "rate": r(v.return_profit_rate)} for k, v in neg.iterrows()
        },
    }

    # ---------------------------------------------------------------- 5. basket heatmap vs lift
    cooc = legacy.basket_cooccurrence(o)
    diag = pd.Series(np.diag(cooc.reindex(index=cooc.columns).to_numpy()), index=cooc.columns)
    single = o.groupby("OrderID")["SubCategory"].nunique().eq(1)
    classic = o[o["Year"].isin(data.CLASSIC_YEARS)]
    b_all, b_classic = basket.baskets(o), basket.baskets(classic)
    pairs_all, pairs_classic = basket.pair_table(b_all), basket.pair_table(b_classic)
    top = pairs_classic.head(10)
    res["basket"] = {
        "orders_all": len(b_all),
        "orders_classic": len(b_classic),
        "single_subcategory_orders_share": r(single.mean()),
        "largest_diagonal_cell": {"subcategory": diag.idxmax(), "orders": int(diag.max())},
        "pairs": len(pairs_classic),
        "pairs_q_below_0_05_classic": int((pairs_classic["q"] < 0.05).sum()),
        "pairs_p_below_0_05_classic": int((pairs_classic["p"] < 0.05).sum()),
        "pairs_q_below_0_05_all_copies": int((pairs_all["q"] < 0.05).sum()),
        "lift_range_classic": [r(pairs_classic["lift"].min(), 3), r(pairs_classic["lift"].max(), 3)],
        "top10_by_count_classic": [
            {"pair": f"{a} + {b}", "orders": int(n), "lift": r(lift, 3), "q": r(q, 3)}
            for a, b, n, lift, q in top[["a", "b", "n_ab", "lift", "q"]].itertuples(index=False)
        ],
        "corr_count_vs_lift_classic": r(np.corrcoef(pairs_classic["n_ab"], pairs_classic["lift"])[0, 1], 3),
        "corr_count_vs_popularity_product_classic": r(np.corrcoef(pairs_classic["n_ab"], pairs_classic["n_a"] * pairs_classic["n_b"])[0, 1], 3),
    }
    pairs_classic.to_csv(OUT / "basket_pairs_2014_2017.csv", index=False, float_format="%.6g")

    (OUT / "audit.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    main()
