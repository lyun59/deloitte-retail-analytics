import numpy as np

from retail_analytics.stats import bh_qvalues, wilson_interval


def test_wilson_interval_known_value():
    lo, hi = wilson_interval(5, 10)
    assert np.isclose(lo, 0.2366, atol=1e-4) and np.isclose(hi, 0.7634, atol=1e-4)


def test_wilson_interval_stays_in_unit_range_at_the_edges():
    lo, hi = wilson_interval(np.array([0, 10]), np.array([10, 10]))
    assert lo[0] == 0 and hi[0] > 0 and lo[1] < 1 and np.isclose(hi[1], 1)


def test_bh_qvalues_by_hand():
    p = [0.01, 0.04, 0.03, 0.20]
    # sorted: 0.01, 0.03, 0.04, 0.20 -> p*m/rank = 0.04, 0.06, 0.0533, 0.20 -> running minimum from the top
    expected = [0.04, 0.04 * 4 / 3, 0.04 * 4 / 3, 0.20]
    assert np.allclose(bh_qvalues(p), expected)


def test_bh_qvalues_never_below_p():
    p = np.random.default_rng(0).uniform(size=50)
    assert np.all(bh_qvalues(p) >= p - 1e-12)
