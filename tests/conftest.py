"""Shared fixtures."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from engel_spread.data import load_households
from engel_spread.report import run_analysis

REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def households() -> pd.DataFrame:
    return load_households()


@pytest.fixture(scope="session")
def full_results(tmp_path_factory: pytest.TempPathFactory) -> dict:
    """The analysis exactly as `python analysis.py` runs it (default settings)."""
    return run_analysis(tmp_path_factory.mktemp("outputs"))


def make_households(noise: str, n: int = 2000, true_elasticity: float = 0.8) -> pd.DataFrame:
    """Synthetic households with a known answer.

    noise="proportional": food = income**elasticity * exp(e). Spread is constant
        in logs, so the fan should exist in francs and vanish in logs.
    noise="additive": food = 0.6 * income + e. Spread is constant in francs.
    """
    rng = np.random.default_rng(0)
    income = np.exp(rng.uniform(np.log(400), np.log(4000), size=n))
    if noise == "proportional":
        foodexp = income**true_elasticity * np.exp(rng.normal(0, 0.1, size=n))
    elif noise == "additive":
        foodexp = 0.6 * income + rng.normal(0, 30, size=n)
    else:
        raise ValueError(noise)
    return pd.DataFrame({"income": income, "foodexp": foodexp})
