"""Re-run the headline numbers under other reasonable analysis choices."""

from __future__ import annotations

import numpy as np
import pandas as pd

from engel_spread.metrics import estimate, residuals_in_logs


def worst_fitting_rows(households: pd.DataFrame, count: int) -> pd.Index:
    """Index labels of the ``count`` households furthest from the log-log line."""
    residuals = residuals_in_logs(households["income"].to_numpy(), households["foodexp"].to_numpy())
    distance = pd.Series(np.abs(residuals), index=households.index)
    return distance.nlargest(count).index


def specifications(households: pd.DataFrame, n_groups: int) -> list[tuple[str, pd.DataFrame, int]]:
    """Each alternative as (label, households to use, number of income groups)."""
    richest = households["income"].idxmax()
    return [
        (f"{n_groups} income groups, all households (primary)", households, n_groups),
        ("3 income groups", households, 3),
        ("4 income groups", households, 4),
        ("10 income groups", households, 10),
        ("exact duplicate rows removed", households.drop_duplicates(), n_groups),
        ("richest household removed", households.drop(index=richest), n_groups),
        (
            "worst-fitting household removed",
            households.drop(index=worst_fitting_rows(households, 1)),
            n_groups,
        ),
        (
            "3 worst-fitting households removed",
            households.drop(index=worst_fitting_rows(households, 3)),
            n_groups,
        ),
    ]


def sensitivity_table(households: pd.DataFrame, n_groups: int) -> pd.DataFrame:
    """Headline numbers under each specification, one row each."""
    rows = []
    for label, subset, groups in specifications(households, n_groups):
        result = estimate(subset["income"].to_numpy(), subset["foodexp"].to_numpy(), groups)
        rows.append(
            {
                "specification": label,
                "households": len(subset),
                "elasticity": result.elasticity,
                "fan_ratio_francs": result.fan_ratio_francs,
                "fan_ratio_logs": result.fan_ratio_logs,
            }
        )
    return pd.DataFrame(rows)
