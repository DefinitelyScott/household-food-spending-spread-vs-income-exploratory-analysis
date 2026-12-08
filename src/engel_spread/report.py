"""Run the whole analysis, write its outputs, and format the printed summary."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from engel_spread import N_GROUPS, SEED
from engel_spread.data import load_households
from engel_spread.figures import plot_food_share, plot_francs_and_logs, plot_relative_spread
from engel_spread.metrics import (
    estimate,
    group_table,
    residuals_in_francs,
    residuals_in_logs,
    spearman,
)
from engel_spread.resampling import bootstrap_intervals, permutation_p_value
from engel_spread.sensitivity import sensitivity_table

N_RESAMPLES = 5000
N_PERMUTATIONS = 10000


def _trend(residuals: np.ndarray, income: np.ndarray, n_permutations: int) -> dict[str, float]:
    """Does the size of a household's residual rise with its income?"""
    size = np.abs(residuals)
    return {
        "rho": spearman(size, income),
        "p_value": permutation_p_value(size, income, n_permutations, SEED),
    }


def run_analysis(
    output_dir: Path,
    n_resamples: int = N_RESAMPLES,
    n_permutations: int = N_PERMUTATIONS,
) -> dict[str, Any]:
    """Compute every reported number, save figures and tables, return the numbers."""
    output_dir.mkdir(parents=True, exist_ok=True)
    households = load_households()
    income = households["income"].to_numpy()
    foodexp = households["foodexp"].to_numpy()

    point = estimate(income, foodexp, N_GROUPS)
    intervals = bootstrap_intervals(income, foodexp, N_GROUPS, n_resamples, SEED)
    groups = group_table(households, N_GROUPS)
    sensitivity = sensitivity_table(households, N_GROUPS)

    def with_interval(name: str) -> dict[str, float]:
        interval = intervals[name]
        return {"estimate": getattr(point, name), "low": interval.low, "high": interval.high}

    results: dict[str, Any] = {
        "n_households": len(households),
        "n_groups": N_GROUPS,
        "seed": SEED,
        "n_resamples": n_resamples,
        "n_permutations": n_permutations,
        "exact_duplicate_rows": int(households.duplicated().sum()),
        "elasticity": with_interval("elasticity"),
        "fan_ratio_francs": with_interval("fan_ratio_francs"),
        "fan_ratio_logs": with_interval("fan_ratio_logs"),
        "trend_francs": _trend(residuals_in_francs(income, foodexp), income, n_permutations),
        "trend_logs": _trend(residuals_in_logs(income, foodexp), income, n_permutations),
        "income_groups": groups.to_dict(orient="records"),
        "sensitivity": sensitivity.to_dict(orient="records"),
    }

    plot_francs_and_logs(households, output_dir / "fig1_francs_vs_logs.png")
    plot_relative_spread(groups, output_dir / "fig2_spread_by_income_group.png")
    plot_food_share(households, groups, output_dir / "fig3_food_share.png")
    groups.to_csv(output_dir / "income_groups.csv", index=False)
    sensitivity.to_csv(output_dir / "sensitivity.csv", index=False)
    (output_dir / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    return results


def _with_interval(value: dict[str, float]) -> str:
    interval = f"{value['low']:.3f} to {value['high']:.3f}"
    return f"{value['estimate']:.3f} (95% bootstrap interval {interval})"


def format_summary(results: dict[str, Any]) -> str:
    """Plain-text summary of the numbers the README reports."""
    groups = results["income_groups"]
    lines = [
        f"Households: {results['n_households']} "
        f"({results['exact_duplicate_rows']} exact duplicate rows, kept)",
        "",
        f"Income elasticity of food spending: {_with_interval(results['elasticity'])}",
        f"Food share of income, poorest group: {groups[0]['mean_food_share']:.3f}",
        f"Food share of income, richest group: {groups[-1]['mean_food_share']:.3f}",
        "",
        "Fan ratio (spread in richest group / spread in poorest group)",
        f"  in francs: {_with_interval(results['fan_ratio_francs'])}",
        f"  in logs:   {_with_interval(results['fan_ratio_logs'])}",
        "",
        "Does residual size rise with income? (Spearman rho, permutation p)",
        f"  in francs: rho = {results['trend_francs']['rho']:+.3f}, "
        f"p = {results['trend_francs']['p_value']:.4f}",
        f"  in logs:   rho = {results['trend_logs']['rho']:+.3f}, "
        f"p = {results['trend_logs']['p_value']:.4f}",
        "",
        "Sensitivity (households, elasticity, fan ratio in francs, fan ratio in logs)",
    ]
    for row in results["sensitivity"]:
        lines.append(
            f"  {row['specification']:<44} {row['households']:>4} "
            f"{row['elasticity']:.3f} {row['fan_ratio_francs']:.2f} {row['fan_ratio_logs']:.2f}"
        )
    return "\n".join(lines)
