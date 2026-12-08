"""Load and validate the household budget table."""

from __future__ import annotations

import numpy as np
import pandas as pd
from statsmodels.datasets import engel

REQUIRED_COLUMNS = ("income", "foodexp")


def validate_households(households: pd.DataFrame) -> pd.DataFrame:
    """Return a clean two-column copy, or raise ValueError saying what is wrong.

    Both columns must be present, finite and strictly positive: the analysis
    takes logarithms, so a zero or negative amount cannot be used.
    """
    missing = [name for name in REQUIRED_COLUMNS if name not in households.columns]
    if missing:
        raise ValueError(f"missing required column(s): {', '.join(missing)}")
    clean = households[list(REQUIRED_COLUMNS)].astype(float).reset_index(drop=True)
    if clean.empty:
        raise ValueError("the household table is empty")
    values = clean.to_numpy()
    if not np.isfinite(values).all():
        raise ValueError("income and foodexp must not contain missing or infinite values")
    if (values <= 0).any():
        raise ValueError("income and foodexp must be strictly positive")
    return clean


def load_households() -> pd.DataFrame:
    """Load the 235 households bundled with statsmodels (no network access).

    Columns: ``income`` and ``foodexp``, both annual amounts in Belgian francs.
    """
    return validate_households(engel.load_pandas().data)
