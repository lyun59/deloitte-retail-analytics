import numpy as np

from retail_analytics import returns


def test_shuffler_keeps_each_stratum_total():
    rng = np.random.default_rng(1)
    strata = np.array([1, 1, 1, 2, 2, 3, 3, 3, 3])
    flags = np.array([1, 0, 0, 1, 1, 0, 1, 0, 0], dtype=bool)
    shuffled = returns._shuffler(strata, rng)(flags)
    for s in np.unique(strata):
        assert shuffled[strata == s].sum() == flags[strata == s].sum()


def test_return_rate_rises_with_order_size(classic):
    by_size = returns.rate_by_size(classic)
    assert by_size["rate"].iloc[-1] > 3 * by_size["rate"].iloc[0]


def test_subcategory_test_shape(classic):
    out = returns.subcategory_test(classic, n_perm=200, seed=0)
    assert len(out) == 17
    assert ((out["p"] > 0) & (out["p"] <= 1)).all()
    assert (out["lo"] <= out["hi"]).all()
