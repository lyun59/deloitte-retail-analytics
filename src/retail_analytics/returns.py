"""Returns: which orders come back, tested with permutations that hold order size fixed.

Bigger orders are returned far more often (each line seems to carry its own small chance of
a return, and the whole order is then flagged), so any comparison of groups whose orders
differ in size needs to hold size fixed. The tests below shuffle the returned flag only among
orders with the same number of lines.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .stats import bh_qvalues, wilson_interval


def order_table(orders: pd.DataFrame) -> pd.DataFrame:
    """One row per order: number of lines, returned flag and the order-level attributes."""
    out = orders.groupby("OrderID", sort=False).agg(
        lines=("OrderID", "size"),
        returned=("Returned", "first"),
        Region=("Region", "first"),
        ShipMode=("ShipMode", "first"),
        Segment=("Segment", "first"),
    )
    out["size"] = out["lines"].clip(upper=6)  # strata: 1, 2, ..., 5, 6+ lines
    return out


def rate_by_size(orders: pd.DataFrame) -> pd.DataFrame:
    t = order_table(orders)
    g = t.groupby("size")["returned"].agg(["sum", "size"])
    g["rate"] = g["sum"] / g["size"]
    g["lo"], g["hi"] = wilson_interval(g["sum"], g["size"])
    g.index = [f"{i}" if i < 6 else "6+" for i in g.index]
    return g.rename(columns={"sum": "returned", "size": "orders"})


def _shuffler(strata: np.ndarray, rng: np.random.Generator):
    groups = [np.flatnonzero(strata == s) for s in np.unique(strata)]

    def shuffle(flags: np.ndarray) -> np.ndarray:
        out = flags.copy()
        for idx in groups:
            out[idx] = flags[idx][rng.permutation(len(idx))]
        return out

    return shuffle


def subcategory_test(orders: pd.DataFrame, n_perm: int = 4000, seed: int = 0) -> pd.DataFrame:
    """Share of each sub-category's lines that were returned, against its permutation null.

    ``expected``/``lo``/``hi`` are the mean and 95% range of that share when the returned flags
    are reshuffled among orders of the same size; ``p`` is two-sided, ``q`` BH-adjusted.
    """
    t = order_table(orders)
    rng = np.random.default_rng(seed)
    shuffle = _shuffler(t["size"].to_numpy(), rng)
    pos = pd.Series(np.arange(len(t)), index=t.index)[orders["OrderID"]].to_numpy()
    codes, subs = pd.factorize(orders["SubCategory"], sort=True)
    counts = np.bincount(codes, minlength=len(subs))
    flags = t["returned"].to_numpy()

    def share(f: np.ndarray) -> np.ndarray:
        return np.bincount(codes, weights=f[pos].astype(float), minlength=len(subs)) / counts

    observed = share(flags)
    null = np.array([share(shuffle(flags)) for _ in range(n_perm)])
    centre = null.mean(axis=0)
    p = (np.sum(np.abs(null - centre) >= np.abs(observed - centre) - 1e-12, axis=0) + 1) / (n_perm + 1)
    out = pd.DataFrame(
        {"lines": counts, "observed": observed, "expected": centre, "lo": np.quantile(null, 0.025, axis=0), "hi": np.quantile(null, 0.975, axis=0), "p": p},
        index=pd.Index(subs, name="SubCategory"),
    )
    out["q"] = bh_qvalues(out["p"])
    return out


def _chi2(flags: np.ndarray, groups: np.ndarray) -> float:
    ct = pd.crosstab(groups, flags).to_numpy(dtype=float)
    expected = ct.sum(axis=1, keepdims=True) * ct.sum(axis=0, keepdims=True) / ct.sum()
    return float(((ct - expected) ** 2 / expected).sum())


def factor_test(orders: pd.DataFrame, column: str, n_perm: int = 2000, seed: int = 0) -> tuple[pd.DataFrame, float]:
    """Return rate by an order-level factor, and the size-stratified permutation p-value of its chi-square."""
    t = order_table(orders)
    rng = np.random.default_rng(seed)
    shuffle = _shuffler(t["size"].to_numpy(), rng)
    flags, groups = t["returned"].to_numpy(), t[column].to_numpy()
    observed = _chi2(flags, groups)
    p = (sum(_chi2(shuffle(flags), groups) >= observed for _ in range(n_perm)) + 1) / (n_perm + 1)
    g = t.groupby(column)["returned"].agg(["sum", "size"])
    g["rate"] = g["sum"] / g["size"]
    return g.rename(columns={"sum": "returned", "size": "orders"}), float(p)
