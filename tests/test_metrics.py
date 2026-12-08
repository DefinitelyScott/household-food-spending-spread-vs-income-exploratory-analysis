"""Core measurements, checked against hand calculations and synthetic data."""

from __future__ import annotations

import numpy as np
import pytest
from conftest import make_households

from engel_spread.metrics import (
    elasticity,
    estimate,
    fan_ratio,
    fit_line,
    group_table,
    income_groups,
    line_residuals,
    spearman,
    spread_by_group,
)


def test_fit_line_recovers_an_exact_line() -> None:
    x = np.array([1.0, 2.0, 3.0, 4.0])
    slope, intercept = fit_line(x, 3.0 * x - 2.0)
    assert slope == pytest.approx(3.0)
    assert intercept == pytest.approx(-2.0)


def test_fit_line_rejects_constant_x_and_mismatched_lengths() -> None:
    with pytest.raises(ValueError, match="different x"):
        fit_line(np.array([2.0, 2.0, 2.0]), np.array([1.0, 2.0, 3.0]))
    with pytest.raises(ValueError, match="same length"):
        fit_line(np.array([1.0, 2.0]), np.array([1.0, 2.0, 3.0]))


def test_residuals_sum_to_zero_and_are_uncorrelated_with_x() -> None:
    rng = np.random.default_rng(1)
    x = rng.normal(size=50)
    y = 2 * x + rng.normal(size=50)
    residuals = line_residuals(x, y)
    assert residuals.sum() == pytest.approx(0.0, abs=1e-9)
    assert np.dot(residuals, x - x.mean()) == pytest.approx(0.0, abs=1e-9)


def test_elasticity_recovers_an_exact_power_law() -> None:
    income = np.array([400.0, 800.0, 1600.0, 3200.0])
    assert elasticity(income, 2.0 * income**0.7) == pytest.approx(0.7)


def test_elasticity_does_not_depend_on_currency_units() -> None:
    table = make_households("proportional", n=300)
    income, foodexp = table["income"].to_numpy(), table["foodexp"].to_numpy()
    assert elasticity(income * 100, foodexp * 100) == pytest.approx(elasticity(income, foodexp))


def test_income_groups_are_equal_sized_and_ordered_by_income() -> None:
    income = np.array([50.0, 10.0, 40.0, 20.0, 60.0, 30.0])
    assert income_groups(income, 3).tolist() == [2, 0, 1, 0, 2, 1]


def test_income_groups_sizes_differ_by_at_most_one() -> None:
    labels = income_groups(np.arange(23, dtype=float), 5)
    sizes = np.bincount(labels)
    assert sizes.sum() == 23
    assert sizes.max() - sizes.min() <= 1


def test_income_groups_reject_too_few_groups_or_households() -> None:
    with pytest.raises(ValueError, match="at least 2"):
        income_groups(np.arange(10, dtype=float), 1)
    with pytest.raises(ValueError, match="two households per group"):
        income_groups(np.arange(5, dtype=float), 3)


def test_spread_and_fan_ratio_match_a_hand_calculation() -> None:
    residuals = np.array([-1.0, 1.0, -3.0, 3.0])
    groups = np.array([0, 0, 1, 1])
    assert spread_by_group(residuals, groups) == pytest.approx([np.sqrt(2), np.sqrt(18)])
    assert fan_ratio(residuals, groups) == pytest.approx(3.0)


def test_fan_ratio_rejects_zero_spread_in_poorest_group() -> None:
    with pytest.raises(ValueError, match="zero spread"):
        fan_ratio(np.array([0.0, 0.0, 1.0, 2.0]), np.array([0, 0, 1, 1]))


def test_proportional_noise_fans_out_in_francs_but_not_in_logs() -> None:
    table = make_households("proportional")
    result = estimate(table["income"].to_numpy(), table["foodexp"].to_numpy(), n_groups=5)
    assert result.elasticity == pytest.approx(0.8, abs=0.02)
    assert result.fan_ratio_francs > 2.5
    assert result.fan_ratio_logs == pytest.approx(1.0, abs=0.15)


def test_additive_noise_does_not_fan_out_in_francs_and_narrows_in_logs() -> None:
    table = make_households("additive")
    result = estimate(table["income"].to_numpy(), table["foodexp"].to_numpy(), n_groups=5)
    assert result.fan_ratio_francs == pytest.approx(1.0, abs=0.15)
    assert result.fan_ratio_logs < 0.5


def test_spearman_known_values() -> None:
    a = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    assert spearman(a, a**3) == pytest.approx(1.0)
    assert spearman(a, -a) == pytest.approx(-1.0)
    # Hand calculation: d = (0, 1, -1, 1, -1), rho = 1 - 6 * 4 / (5 * 24) = 0.8
    assert spearman(a, np.array([1.0, 3.0, 2.0, 5.0, 4.0])) == pytest.approx(0.8)


def test_spearman_rejects_constant_input() -> None:
    with pytest.raises(ValueError, match="constant"):
        spearman(np.array([1.0, 1.0, 1.0]), np.array([1.0, 2.0, 3.0]))


def test_group_table_is_consistent_with_the_households(households) -> None:
    table = group_table(households, 5)
    assert table["households"].tolist() == [47, 47, 47, 47, 47]
    assert table["median_income"].is_monotonic_increasing
    assert ((table["mean_food_share"] > 0) & (table["mean_food_share"] < 1)).all()
