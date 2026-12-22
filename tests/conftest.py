import pandas as pd
import pytest

from retail_analytics import data


@pytest.fixture(scope="session")
def orders() -> pd.DataFrame:
    """The delivered order table with the team's derived columns and each line's source."""
    o = data.load_orders()
    o["source"] = data.line_source(o)
    return o


@pytest.fixture(scope="session")
def classic(orders) -> pd.DataFrame:
    return orders[orders["Year"].isin(data.CLASSIC_YEARS)]


@pytest.fixture
def toy_orders() -> pd.DataFrame:
    """Six orders from three customers, small enough to check by hand."""
    rows = [
        # OrderID, CustomerID, OrderDate, SubCategory, Sales, Returned
        ("O1", "A", "2024-12-20", "Paper", 10.0, False),
        ("O1", "A", "2024-12-20", "Binders", 20.0, False),
        ("O2", "A", "2024-06-01", "Paper", 30.0, False),
        ("O3", "B", "2024-01-15", "Binders", 5.0, True),
        ("O4", "B", "2023-03-01", "Phones", 100.0, False),
        ("O5", "C", "2022-07-01", "Paper", 1.0, False),
        ("O6", "C", "2022-07-02", "Phones", 2.0, False),
        ("O6", "C", "2022-07-02", "Binders", 3.0, False),
    ]
    df = pd.DataFrame(rows, columns=["OrderID", "CustomerID", "OrderDate", "SubCategory", "Sales", "Returned"])
    df["OrderDate"] = pd.to_datetime(df["OrderDate"])
    return df
