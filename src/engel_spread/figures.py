"""The three figures embedded in the README."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # write files without needing a display

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from engel_spread.metrics import fit_line  # noqa: E402

POINT_COLOUR = "#4c72b0"
LINE_COLOUR = "#222222"
FRANCS_COLOUR = "#c44e52"
LOGS_COLOUR = "#4c72b0"
DPI = 150
INCOME_TICKS = [400, 700, 1000, 2000, 4000]
FOOD_TICKS = [250, 500, 1000, 2000]


def group_labels(n_groups: int) -> list[str]:
    """Axis labels for income groups, e.g. ['poorest', '2', '3', '4', 'richest']."""
    middle = [str(position) for position in range(2, n_groups)]
    return ["poorest", *middle, "richest"]


def _use_franc_ticks(axis: plt.Axes, ticks: list[int], which: str) -> None:
    """Label a log axis with ordinary franc amounts instead of powers of ten."""
    setter = axis.set_xticks if which == "x" else axis.set_yticks
    setter(ticks, [str(tick) for tick in ticks])
    setter([], minor=True)


def _save(figure: plt.Figure, path: Path) -> Path:
    figure.tight_layout()
    figure.savefig(path, dpi=DPI)
    plt.close(figure)
    return path


def plot_francs_and_logs(households: pd.DataFrame, path: Path) -> Path:
    """Same households twice: plain franc axes on the left, log axes on the right."""
    income = households["income"].to_numpy()
    foodexp = households["foodexp"].to_numpy()
    grid = np.linspace(income.min(), income.max(), 200)
    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 4.6))

    slope, intercept = fit_line(income, foodexp)
    left.scatter(income, foodexp, s=14, alpha=0.6, color=POINT_COLOUR)
    left.plot(grid, slope * grid + intercept, color=LINE_COLOUR, linewidth=1.5)
    left.set_title("In francs: the scatter fans out")

    log_slope, log_intercept = fit_line(np.log(income), np.log(foodexp))
    right.scatter(income, foodexp, s=14, alpha=0.6, color=POINT_COLOUR)
    right.plot(grid, np.exp(log_intercept) * grid**log_slope, color=LINE_COLOUR, linewidth=1.5)
    right.set_xscale("log")
    right.set_yscale("log")
    _use_franc_ticks(right, INCOME_TICKS, "x")
    _use_franc_ticks(right, FOOD_TICKS, "y")
    right.set_title("Same data on log axes: most of the fan is gone")

    for axis in (left, right):
        axis.set_xlabel("Annual household income (Belgian francs)")
        axis.set_ylabel("Annual food spending (Belgian francs)")
    return _save(figure, path)


def plot_relative_spread(groups: pd.DataFrame, path: Path) -> Path:
    """Spread within each income group, relative to the poorest group, both scales."""
    labels = group_labels(len(groups))
    positions = np.arange(len(groups))
    figure, axis = plt.subplots(figsize=(7, 4.6))
    series = [
        ("spread_francs", "Measured in francs", FRANCS_COLOUR, "o"),
        ("spread_logs", "Measured in logs (percentage terms)", LOGS_COLOUR, "s"),
    ]
    for column, label, colour, marker in series:
        relative = groups[column] / groups[column].iloc[0]
        axis.plot(positions, relative, marker=marker, color=colour, label=label)
    axis.axhline(1.0, color="grey", linewidth=1, linestyle="--")
    axis.set_xticks(positions, labels)
    axis.set_xlabel("Income group")
    axis.set_ylabel("Spread around the fitted line\n(poorest group = 1)")
    axis.set_title("How much more scattered are richer households?")
    axis.legend(frameon=False)
    return _save(figure, path)


def plot_food_share(households: pd.DataFrame, groups: pd.DataFrame, path: Path) -> Path:
    """Food's share of income for every household, with income-group averages."""
    share = households["foodexp"] / households["income"]
    figure, axis = plt.subplots(figsize=(7, 4.6))
    axis.scatter(households["income"], share, s=14, alpha=0.45, color=POINT_COLOUR)
    axis.plot(
        groups["median_income"],
        groups["mean_food_share"],
        marker="o",
        color=LINE_COLOUR,
        label="Income-group average",
    )
    axis.set_xscale("log")
    _use_franc_ticks(axis, INCOME_TICKS, "x")
    axis.set_xlabel("Annual household income (Belgian francs, log scale)")
    axis.set_ylabel("Share of income spent on food")
    axis.set_title("Engel's law: the food share falls as income rises")
    axis.legend(frameon=False)
    return _save(figure, path)
