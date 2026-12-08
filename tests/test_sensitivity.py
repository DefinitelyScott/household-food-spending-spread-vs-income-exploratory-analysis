"""The alternative specifications are built the way their labels say."""

from __future__ import annotations

import pandas as pd

from engel_spread.sensitivity import sensitivity_table, specifications, worst_fitting_rows


def test_first_row_is_the_primary_specification(households: pd.DataFrame, full_results) -> None:
    table = sensitivity_table(households, 5)
    primary = table.iloc[0]
    assert "primary" in primary["specification"]
    assert primary["households"] == 235
    assert primary["elasticity"] == full_results["elasticity"]["estimate"]
    assert primary["fan_ratio_logs"] == full_results["fan_ratio_logs"]["estimate"]


def test_each_specification_drops_the_households_it_claims(households: pd.DataFrame) -> None:
    sizes = {label: len(subset) for label, subset, _ in specifications(households, 5)}
    assert sizes["exact duplicate rows removed"] == 232
    assert sizes["richest household removed"] == 234
    assert sizes["worst-fitting household removed"] == 234
    assert sizes["3 worst-fitting households removed"] == 232


def test_richest_household_is_the_one_removed(households: pd.DataFrame) -> None:
    subsets = {label: subset for label, subset, _ in specifications(households, 5)}
    remaining = subsets["richest household removed"]
    assert remaining["income"].max() < households["income"].max()


def test_worst_fitting_rows_are_nested(households: pd.DataFrame) -> None:
    one = worst_fitting_rows(households, 1)
    three = worst_fitting_rows(households, 3)
    assert len(three) == 3
    assert one[0] == three[0]


def test_changing_group_count_does_not_change_elasticity(households: pd.DataFrame) -> None:
    table = sensitivity_table(households, 5)
    same_households = table[table["households"] == 235]
    assert same_households["elasticity"].nunique() == 1
