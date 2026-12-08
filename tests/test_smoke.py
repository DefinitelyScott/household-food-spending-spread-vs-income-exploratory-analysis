"""End to end: the command a reviewer runs works and writes what it promises."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from conftest import REPO_ROOT

EXPECTED_FILES = [
    "fig1_francs_vs_logs.png",
    "fig2_spread_by_income_group.png",
    "fig3_food_share.png",
    "income_groups.csv",
    "sensitivity.csv",
    "results.json",
]


def test_analysis_script_runs_and_writes_outputs(tmp_path: Path) -> None:
    completed = subprocess.run(
        [sys.executable, str(REPO_ROOT / "analysis.py"), "--output-dir", str(tmp_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    assert "Income elasticity of food spending" in completed.stdout
    for name in EXPECTED_FILES:
        assert (tmp_path / name).stat().st_size > 0, name
    results = json.loads((tmp_path / "results.json").read_text())
    assert results["n_households"] == 235
