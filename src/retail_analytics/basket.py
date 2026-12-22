"""Market-basket statistics for pairs of sub-categories bought in the same order."""

from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact

from .stats import bh_qvalues


def baskets(orders: pd.DataFrame, item: str = "SubCategory") -> pd.DataFrame:
    """Boolean matrix: one row per order, one column per item, True if the order contains it."""
    pairs = orders[["OrderID", item]].drop_duplicates()
    return pd.crosstab(pairs["OrderID"], pairs[item]).astype(bool)


def pair_table(b: pd.DataFrame) -> pd.DataFrame:
    """Support, confidence and lift for every pair of items, with a two-sided Fisher exact test.

    Lift is P(A and B) / (P(A) P(B)): 1 means the two are bought together exactly as often as
    independent choices would be. ``q`` is the Benjamini-Hochberg adjusted p-value over all pairs.
    """
    n = len(b)
    x = b.to_numpy()
    counts = x.sum(axis=0)
    rows = []
    for i, j in combinations(range(x.shape[1]), 2):
        n_ab = int(np.sum(x[:, i] & x[:, j]))
        n_a, n_b = int(counts[i]), int(counts[j])
        table = [[n_ab, n_a - n_ab], [n_b - n_ab, n - n_a - n_b + n_ab]]
        _, p = fisher_exact(table)
        rows.append(
            {
                "a": b.columns[i],
                "b": b.columns[j],
                "n_a": n_a,
                "n_b": n_b,
                "n_ab": n_ab,
                "support": n_ab / n,
                "confidence_a_to_b": n_ab / n_a,
                "confidence_b_to_a": n_ab / n_b,
                "lift": n_ab * n / (n_a * n_b),
                "p": p,
            }
        )
    out = pd.DataFrame(rows)
    out["q"] = bh_qvalues(out["p"])
    return out.sort_values("n_ab", ascending=False, ignore_index=True)


def lift_matrix(pairs: pd.DataFrame, items: list[str]) -> pd.DataFrame:
    """Symmetric item x item matrix of lift (diagonal left empty)."""
    m = pd.DataFrame(np.nan, index=items, columns=items)
    for row in pairs.itertuples():
        m.loc[row.a, row.b] = m.loc[row.b, row.a] = row.lift
    return m
