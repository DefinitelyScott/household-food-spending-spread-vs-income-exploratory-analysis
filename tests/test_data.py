"""The bundled table is what the README says it is, and bad input is rejected."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from engel_spread.data import validate_households


def test_bundled_table_shape_and_columns(households: pd.DataFrame) -> None:
    assert list(households.columns) == ["income", "foodexp"]
    assert len(households) == 235


def test_bundled_table_is_positive_and_food_never_exceeds_income(households: pd.DataFrame) -> None:
    assert (households > 0).all().all()
    assert (households["foodexp"] <= households["income"]).all()


def test_bundled_table_has_three_exact_duplicate_rows(households: pd.DataFrame) -> None:
    assert int(households.duplicated().sum()) == 3


def test_missing_column_is_rejected() -> None:
    with pytest.raises(ValueError, match="foodexp"):
        validate_households(pd.DataFrame({"income": [1.0, 2.0]}))


@pytest.mark.parametrize("bad_value", [0.0, -5.0, np.nan, np.inf])
def test_unusable_amounts_are_rejected(bad_value: float) -> None:
    table = pd.DataFrame({"income": [500.0, bad_value], "foodexp": [300.0, 350.0]})
    with pytest.raises(ValueError):
        validate_households(table)


def test_empty_table_is_rejected() -> None:
    with pytest.raises(ValueError, match="empty"):
        validate_households(pd.DataFrame({"income": [], "foodexp": []}))


def test_extra_columns_are_dropped_and_index_reset() -> None:
    table = pd.DataFrame(
        {"income": [500, 900], "foodexp": [300, 500], "note": ["a", "b"]}, index=[7, 9]
    )
    clean = validate_households(table)
    assert list(clean.columns) == ["income", "foodexp"]
    assert list(clean.index) == [0, 1]
    assert clean["income"].dtype == float
