"""Every number quoted in README.md must be what the code actually produces.

These tests rebuild the README's table rows and key figures from a fresh run of
the analysis and check that the exact text appears in the README. If the code,
the data or a pinned dependency changes a result, this fails until the README
is updated to match.
"""

from __future__ import annotations

from conftest import REPO_ROOT

from engel_spread.figures import group_labels

README = (REPO_ROOT / "README.md").read_text()


def test_headline_fan_ratios_and_intervals(full_results: dict) -> None:
    for key in ("fan_ratio_francs", "fan_ratio_logs"):
        value = full_results[key]
        row = f"| **{value['estimate']:.2f}** | {value['low']:.2f} to {value['high']:.2f} |"
        assert row in README, row


def test_elasticity_and_interval(full_results: dict) -> None:
    value = full_results["elasticity"]
    assert f"**{value['estimate']:.3f}**" in README
    assert f"{value['low']:.3f} to {value['high']:.3f}" in README


def test_trend_correlations_and_p_values(full_results: dict) -> None:
    logs, francs = full_results["trend_logs"], full_results["trend_francs"]
    assert f"{logs['rho']:+.3f} (permutation\n   p = {logs['p_value']:.4f})" in README
    assert f"{francs['rho']:+.3f} (p = {francs['p_value']:.4f})" in README


def test_income_group_table_rows(full_results: dict) -> None:
    groups = full_results["income_groups"]
    for label, group in zip(group_labels(len(groups)), groups, strict=True):
        row = (
            f"| {label} | {group['households']} | {group['median_income']:.0f} "
            f"| {group['mean_food_share']:.1%} | {group['spread_francs']:.1f} "
            f"| {group['spread_logs']:.3f} |"
        )
        assert row in README, row


def test_sensitivity_table_rows(full_results: dict) -> None:
    for spec in full_results["sensitivity"]:
        row = (
            f"| {spec['specification']} | {spec['households']} | {spec['elasticity']:.3f} "
            f"| {spec['fan_ratio_francs']:.2f} | {spec['fan_ratio_logs']:.2f} |"
        )
        assert row in README, row


def test_prose_claims_about_the_log_spread(full_results: dict) -> None:
    spreads = [group["spread_logs"] for group in full_results["income_groups"]]
    first_four = spreads[:-1]
    claim = (
        f"({min(first_four):.3f} to {max(first_four):.3f}) and then steps up to {spreads[-1]:.3f}"
    )
    assert claim in README


def test_prose_claims_about_the_sensitivity_range(full_results: dict) -> None:
    rows = full_results["sensitivity"]
    log_ratios = [row["fan_ratio_logs"] for row in rows]
    assert f"between {min(log_ratios):.2f} and {max(log_ratios):.2f}" in README
    smallest_gap = min(row["fan_ratio_francs"] / row["fan_ratio_logs"] for row in rows)
    assert smallest_gap >= 2.6
    assert "at least 2.6" in README
    assert f"from {rows[0]['fan_ratio_logs']:.2f} to {rows[-1]['fan_ratio_logs']:.2f}" in README


def test_prose_claims_about_income_ranges(households, full_results: dict) -> None:
    ordered = households["income"].sort_values().to_numpy()
    size = full_results["income_groups"][0]["households"]
    assert f"{ordered[-size]:,.0f} to\n  {ordered[-1]:,.0f} francs" in README
    assert f"{ordered[0]:.0f} to {ordered[size - 1]:.0f}" in README
    assert ordered[-1] / ordered[-size] > 3.9


def test_duplicate_row_count(full_results: dict) -> None:
    assert full_results["exact_duplicate_rows"] == 3
    assert "Three rows are exact duplicates" in README
