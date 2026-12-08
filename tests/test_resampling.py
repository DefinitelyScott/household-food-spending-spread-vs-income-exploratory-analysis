"""Bootstrap intervals and the permutation test."""

from __future__ import annotations

import numpy as np
import pytest
from conftest import make_households

from engel_spread.metrics import estimate
from engel_spread.resampling import bootstrap_intervals, permutation_p_value


def _arrays(noise: str, n: int = 300) -> tuple[np.ndarray, np.ndarray]:
    table = make_households(noise, n=n)
    return table["income"].to_numpy(), table["foodexp"].to_numpy()


def test_bootstrap_is_deterministic_for_a_seed_and_changes_with_it() -> None:
    income, foodexp = _arrays("proportional")
    first = bootstrap_intervals(income, foodexp, 5, n_resamples=200, seed=1)
    again = bootstrap_intervals(income, foodexp, 5, n_resamples=200, seed=1)
    other = bootstrap_intervals(income, foodexp, 5, n_resamples=200, seed=2)
    assert first == again
    assert first != other


def test_bootstrap_intervals_bracket_the_point_estimates() -> None:
    income, foodexp = _arrays("proportional")
    point = estimate(income, foodexp, 5)
    intervals = bootstrap_intervals(income, foodexp, 5, n_resamples=400, seed=1)
    assert set(intervals) == {"elasticity", "fan_ratio_francs", "fan_ratio_logs"}
    for name, interval in intervals.items():
        assert interval.low < getattr(point, name) < interval.high


def test_bootstrap_interval_covers_the_known_truth() -> None:
    income, foodexp = _arrays("proportional")
    intervals = bootstrap_intervals(income, foodexp, 5, n_resamples=400, seed=1)
    assert intervals["elasticity"].low < 0.8 < intervals["elasticity"].high
    assert intervals["fan_ratio_logs"].low < 1.0 < intervals["fan_ratio_logs"].high


def test_wider_level_gives_wider_interval() -> None:
    income, foodexp = _arrays("proportional")
    narrow = bootstrap_intervals(income, foodexp, 5, 300, seed=1, level=0.5)["elasticity"]
    wide = bootstrap_intervals(income, foodexp, 5, 300, seed=1, level=0.95)["elasticity"]
    assert wide.low < narrow.low < narrow.high < wide.high


@pytest.mark.parametrize(("n_resamples", "level"), [(0, 0.95), (100, 0.0), (100, 1.0)])
def test_bootstrap_rejects_bad_settings(n_resamples: int, level: float) -> None:
    income, foodexp = _arrays("proportional", n=50)
    with pytest.raises(ValueError):
        bootstrap_intervals(income, foodexp, 5, n_resamples, seed=1, level=level)


def test_permutation_p_is_small_for_a_real_link_and_large_for_noise() -> None:
    rng = np.random.default_rng(3)
    x = rng.normal(size=200)
    linked = x + rng.normal(scale=0.5, size=200)
    unrelated = rng.normal(size=200)
    assert permutation_p_value(x, linked, 999, seed=1) == pytest.approx(1 / 1000)
    assert permutation_p_value(x, unrelated, 999, seed=1) > 0.05


def test_permutation_p_is_two_sided() -> None:
    rng = np.random.default_rng(3)
    x = rng.normal(size=200)
    y = x + rng.normal(scale=0.5, size=200)
    assert permutation_p_value(x, -y, 999, seed=1) == permutation_p_value(x, y, 999, seed=1)


def test_permutation_rejects_zero_permutations() -> None:
    with pytest.raises(ValueError):
        permutation_p_value(np.arange(5.0), np.arange(5.0), 0, seed=1)
