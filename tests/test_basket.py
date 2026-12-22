import numpy as np

from retail_analytics import basket


def test_pair_table_by_hand(toy_orders):
    b = basket.baskets(toy_orders)
    assert b.shape == (6, 3)  # six orders, three sub-categories
    pairs = basket.pair_table(b).set_index(["a", "b"])
    row = pairs.loc[("Binders", "Paper")]
    # Binders in O1, O3, O6; Paper in O1, O2, O5; both in O1 only
    assert (row.n_a, row.n_b, row.n_ab) == (3, 3, 1)
    assert np.isclose(row.lift, 1 * 6 / (3 * 3))
    assert np.isclose(row.confidence_a_to_b, 1 / 3)
    assert 0 < row.p <= 1 and row.q >= row.p


def test_lift_matrix_is_symmetric(toy_orders):
    pairs = basket.pair_table(basket.baskets(toy_orders))
    m = basket.lift_matrix(pairs, ["Binders", "Paper", "Phones"])
    assert np.allclose(m.to_numpy(), m.to_numpy().T, equal_nan=True)


def test_classic_basket_findings(classic):
    pairs = basket.pair_table(basket.baskets(classic))
    assert len(pairs) == 136
    assert (pairs.head(10)["lift"] < 1).all()  # the most frequent pairs are below chance
    significant = pairs[pairs["q"] < 0.05]
    assert len(significant) == 1 and set(significant[["a", "b"]].iloc[0]) == {"Art", "Binders"}
