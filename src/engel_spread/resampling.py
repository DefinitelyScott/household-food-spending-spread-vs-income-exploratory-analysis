"""Uncertainty: bootstrap intervals and a permutation test. Both are seeded."""

from __future__ import annotations

from dataclasses import dataclass, fields

import numpy as np
import pandas as pd

from engel_spread.metrics import Estimates, estimate


@dataclass(frozen=True)
class Interval:
    """A lower and upper bound for an estimate."""

    low: float
    high: float


def bootstrap_intervals(
    income: np.ndarray,
    foodexp: np.ndarray,
    n_groups: int,
    n_resamples: int,
    seed: int,
    level: float = 0.95,
) -> dict[str, Interval]:
    """Percentile bootstrap interval for each field of ``Estimates``.

    Each resample draws whole households with replacement, then repeats the
    entire calculation (both line fits and the income grouping), so the interval
    reflects uncertainty in every step, not only the last one.
    """
    if n_resamples < 1:
        raise ValueError("n_resamples must be at least 1")
    if not 0 < level < 1:
        raise ValueError("level must be between 0 and 1")
    rng = np.random.default_rng(seed)
    names = [field.name for field in fields(Estimates)]
    draws = np.empty((n_resamples, len(names)))
    for row in range(n_resamples):
        picked = rng.integers(0, len(income), size=len(income))
        result = estimate(income[picked], foodexp[picked], n_groups)
        draws[row] = [getattr(result, name) for name in names]
    tail = 100 * (1 - level) / 2
    lows, highs = np.percentile(draws, [tail, 100 - tail], axis=0)
    return {
        name: Interval(float(low), float(high))
        for name, low, high in zip(names, lows, highs, strict=True)
    }


def permutation_p_value(a: np.ndarray, b: np.ndarray, n_permutations: int, seed: int) -> float:
    """Two-sided permutation p-value for the Spearman correlation of a and b.

    Shuffling one ranking breaks any real link between the two. The p-value is
    the share of shuffles whose correlation is at least as far from zero as the
    observed one. The +1 terms count the observed arrangement as one of the
    shuffles, which keeps the p-value from ever being exactly zero.
    """
    if n_permutations < 1:
        raise ValueError("n_permutations must be at least 1")
    rank_a = pd.Series(a).rank().to_numpy()
    rank_b = pd.Series(b).rank().to_numpy()
    observed = abs(np.corrcoef(rank_a, rank_b)[0, 1])
    rng = np.random.default_rng(seed)
    at_least_as_extreme = 0
    for _ in range(n_permutations):
        shuffled = abs(np.corrcoef(rank_a, rng.permutation(rank_b))[0, 1])
        if shuffled >= observed:
            at_least_as_extreme += 1
    return (at_least_as_extreme + 1) / (n_permutations + 1)
