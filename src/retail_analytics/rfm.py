"""RFM segmentation: recency, frequency and monetary value per customer, scored 1-5 with 5 = best."""

from __future__ import annotations

import pandas as pd

# The widely copied 125-code segment table the team used. Every code is R*100 + F*10 + M,
# and it assumes 5 is the best score on all three axes, i.e. R = 5 is the most RECENT
# quintile. This version lists 231, 241 and 251 under both "About To Sleep" and
# "Hibernating Customers"; built in this order, the later entry wins, which is what the
# team's table shows (its one customer with code 231 is labelled Hibernating Customers).
SEGMENT_CODES: dict[str, list[int]] = {
    "Champions": [555, 554, 544, 545, 454, 455, 445],
    "Loyal": [543, 444, 435, 355, 354, 345, 344, 335],
    "Potential Loyalist": [553, 551, 552, 541, 542, 533, 532, 531, 452, 451, 442, 441, 431, 453, 433, 432, 423, 353, 352, 351, 342, 341, 333, 323],
    "New Customers": [512, 511, 422, 421, 412, 411, 311],
    "Promising": [525, 524, 523, 522, 521, 515, 514, 513, 425, 424, 413, 414, 415, 315, 314, 313],
    "Need Attention": [535, 534, 443, 434, 343, 334, 325, 324],
    "About To Sleep": [331, 321, 312, 221, 213, 231, 241, 251],
    "At Risk": [255, 254, 245, 244, 253, 252, 243, 242, 235, 234, 225, 224, 153, 152, 145, 143, 142, 135, 134, 133, 125, 124],
    "Cannot Lose Them": [155, 154, 144, 214, 215, 115, 114, 113],
    "Hibernating Customers": [332, 322, 231, 241, 251, 233, 232, 223, 222, 132, 123, 122, 212, 211],
    "Lost Customers": [111, 112, 121, 131, 141, 151],
}
CODE_TO_SEGMENT: dict[int, str] = {code: seg for seg, codes in SEGMENT_CODES.items() for code in codes}
SEGMENTS = list(SEGMENT_CODES)  # roughly from best to worst

# The eight customer types of the KPI workbook, keyed by (recent, frequent, valuable): a
# common RFM scheme that splits each axis in two instead of scoring it 1-5.
TYPE_RULES: dict[str, tuple[bool, bool, bool]] = {
    "Key Value": (True, True, True),
    "Key Development": (True, False, True),
    "Key Retention": (False, True, True),
    "Key Win-Back": (False, False, True),
    "General Value": (True, True, False),
    "General Development": (True, False, False),
    "General Retention": (False, True, False),
    "General Win-Back": (False, False, False),
}


def rfm_values(orders: pd.DataFrame, as_of: str | pd.Timestamp) -> pd.DataFrame:
    """Raw RFM inputs per customer.

    ``recency_days`` counts days from the customer's last order to ``as_of``;
    ``orders`` counts distinct OrderIDs and ``lines`` counts order lines; ``monetary`` is total sales.
    """
    g = orders.groupby("CustomerID")
    out = pd.DataFrame(
        {
            "last_order": g["OrderDate"].max(),
            "orders": g["OrderID"].nunique(),
            "lines": g.size(),
            "monetary": g["Sales"].sum(),
        }
    )
    out["recency_days"] = (pd.Timestamp(as_of) - out["last_order"]).dt.days
    return out


def quintile_score(x: pd.Series, higher_is_better: bool = True) -> pd.Series:
    """Score 1-5 by value quintiles (``pd.qcut``, tied values share a score); 5 = best."""
    labels = [1, 2, 3, 4, 5] if higher_is_better else [5, 4, 3, 2, 1]
    return pd.qcut(x, 5, labels=labels).astype(int)


def segment(codes: pd.Series) -> pd.Series:
    return codes.map(CODE_TO_SEGMENT)


def rfm_segments(orders: pd.DataFrame, as_of: str | pd.Timestamp) -> pd.DataFrame:
    """Customer-level RFM with recency scored so that 5 = most recent and frequency counted in orders."""
    out = rfm_values(orders, as_of)
    out["R"] = quintile_score(out["recency_days"], higher_is_better=False)
    out["F"] = quintile_score(out["orders"])
    out["M"] = quintile_score(out["monetary"])
    out["code"] = out["R"] * 100 + out["F"] * 10 + out["M"]
    out["segment"] = segment(out["code"])
    return out


def median_split_types(values: pd.DataFrame) -> pd.Series:
    """One of the eight types per customer, each axis split at the median CUSTOMER.

    ``values`` comes from ``rfm_values``. Recent: fewer days since the last order than the
    median customer. Frequent and valuable: at least the median number of orders and of sales.
    """
    recent = values["recency_days"] < values["recency_days"].median()
    frequent = values["orders"] >= values["orders"].median()
    valuable = values["monetary"] >= values["monetary"].median()
    lookup = {rule: name for name, rule in TYPE_RULES.items()}
    keys = zip(recent, frequent, valuable)
    return pd.Series([lookup[k] for k in keys], index=values.index, name="customer_type")
