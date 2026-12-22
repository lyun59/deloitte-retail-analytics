import numpy as np

from retail_analytics import data, legacy


def test_team_rfm_table_reproduces_customer_csv(orders):
    team = data.load_team_rfm().set_index("CustomerID")
    rebuilt = legacy.team_rfm_table(orders).reindex(team.index)
    cols = ["R", "F", "R_", "F_", "M_", "RFM", "Group"]
    assert (rebuilt[cols] == team[cols]).all().all()
    assert np.allclose(rebuilt["M"], team["M"])


def test_team_segments_run_backwards(orders):
    team = data.load_team_rfm()
    assert team.loc[team["Group"] == "Lost Customers", "R"].max() <= 32
    assert team.loc[team["Group"] == "Champions", "R"].min() >= 109


def test_final_workbook_return_rate_is_always_one(orders):
    rr = legacy.final_return_rate(orders)
    assert len(rr) == 33 and np.allclose(rr, 1.0)


def test_kpi_workbook_puts_customers_in_two_types(orders):
    ct = legacy.tableau_customer_type(orders)
    assert (ct.groupby("CustomerID")["CustomerType"].nunique() > 1).sum() == 793


def test_clv_is_sales_per_customer(orders):
    assert np.isclose(legacy.clv(orders), orders["Sales"].sum() / orders["CustomerID"].nunique())


def test_return_profit_rate_flips_sign_on_loss_makers(orders):
    rpr = legacy.return_profit_rate(orders)
    bookcases = rpr.loc["Bookcases"]
    assert bookcases["returned_profit"] > 0 and bookcases["return_profit_rate"] < 0
