"""The measurements: elasticity, income groups, and how spread changes with income.

Every function takes plain NumPy arrays so the bootstrap can call it thousands
of times cheaply.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Estimates:
    """The three headline numbers for one set of households."""

    elasticity: float
    fan_ratio_francs: float
    fan_ratio_logs: float


def fit_line(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """Least-squares straight line through (x, y); returns (slope, intercept)."""
    if len(x) != len(y):
        raise ValueError("x and y must have the same length")
    if len(x) < 2 or np.ptp(x) == 0:
        raise ValueError("need at least two points with different x values to fit a line")
    slope, intercept = np.polyfit(x, y, deg=1)
    return float(slope), float(intercept)


def line_residuals(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Vertical distance of each point from the least-squares line."""
    slope, intercept = fit_line(x, y)
    return y - (slope * x + intercept)


def residuals_in_francs(income: np.ndarray, foodexp: np.ndarray) -> np.ndarray:
    """Residuals from a straight line fitted to the amounts as recorded."""
    return line_residuals(income, foodexp)


def residuals_in_logs(income: np.ndarray, foodexp: np.ndarray) -> np.ndarray:
    """Residuals from a straight line fitted to log(food) against log(income).

    A log residual of 0.10 means the household spent roughly 10% more on food
    than the fitted line predicts for its income.
    """
    return line_residuals(np.log(income), np.log(foodexp))


def elasticity(income: np.ndarray, foodexp: np.ndarray) -> float:
    """Income elasticity of food spending: the slope of the log-log line.

    A value of 0.86 means a household with 10% more income spends about 8.6%
    more on food. Anything below 1 means food's share of the budget falls as
    income rises, which is Engel's law.
    """
    slope, _ = fit_line(np.log(income), np.log(foodexp))
    return slope


def income_groups(income: np.ndarray, n_groups: int) -> np.ndarray:
    """Label each household 0 (poorest) to n_groups - 1 (richest), equal-sized groups.

    Households are sorted by income and cut into consecutive blocks whose sizes
    differ by at most one. Ties are broken by original row order.
    """
    if n_groups < 2:
        raise ValueError("n_groups must be at least 2")
    if len(income) < 2 * n_groups:
        raise ValueError("need at least two households per group")
    order = np.argsort(income, kind="stable")
    labels = np.empty(len(income), dtype=int)
    for label, members in enumerate(np.array_split(order, n_groups)):
        labels[members] = label
    return labels


def spread_by_group(residuals: np.ndarray, groups: np.ndarray) -> np.ndarray:
    """Sample standard deviation of the residuals within each income group."""
    return np.array([residuals[groups == label].std(ddof=1) for label in np.unique(groups)])


def fan_ratio(residuals: np.ndarray, groups: np.ndarray) -> float:
    """Spread in the richest group divided by spread in the poorest group.

    1.0 means no fan: the rich and the poor are equally scattered around the
    line. 2.0 means the richest group is twice as scattered.
    """
    spreads = spread_by_group(residuals, groups)
    if spreads[0] == 0:
        raise ValueError("the poorest group has zero spread, so the ratio is undefined")
    return float(spreads[-1] / spreads[0])


def estimate(income: np.ndarray, foodexp: np.ndarray, n_groups: int) -> Estimates:
    """Compute the three headline numbers for one set of households."""
    groups = income_groups(income, n_groups)
    return Estimates(
        elasticity=elasticity(income, foodexp),
        fan_ratio_francs=fan_ratio(residuals_in_francs(income, foodexp), groups),
        fan_ratio_logs=fan_ratio(residuals_in_logs(income, foodexp), groups),
    )


def spearman(a: np.ndarray, b: np.ndarray) -> float:
    """Spearman rank correlation: the Pearson correlation of the two rankings."""
    rank_a = pd.Series(a).rank().to_numpy()
    rank_b = pd.Series(b).rank().to_numpy()
    if np.ptp(rank_a) == 0 or np.ptp(rank_b) == 0:
        raise ValueError("rank correlation is undefined when one input is constant")
    return float(np.corrcoef(rank_a, rank_b)[0, 1])


def group_table(households: pd.DataFrame, n_groups: int) -> pd.DataFrame:
    """One row per income group: size, typical income, food share and both spreads."""
    income = households["income"].to_numpy()
    foodexp = households["foodexp"].to_numpy()
    groups = income_groups(income, n_groups)
    labelled = households.assign(group=groups, food_share=foodexp / income)
    table = labelled.groupby("group").agg(
        households=("income", "size"),
        median_income=("income", "median"),
        mean_foodexp=("foodexp", "mean"),
        mean_food_share=("food_share", "mean"),
    )
    table["spread_francs"] = spread_by_group(residuals_in_francs(income, foodexp), groups)
    table["spread_logs"] = spread_by_group(residuals_in_logs(income, foodexp), groups)
    return table.reset_index()
