"""Regression test for analyses/its_slope_significance.csv (D-56's output).

D-60 context: this CSV is the single source of truth for the ITS slope
(beta3) significance claims registered in claims.yaml (ItsSlopeCfrP et al.)
and for the D-58 figure's slope-subplot coloring. D-56 happened precisely
because this kind of computed value had never been checked anywhere before --
this test is a cheap anchor against that exact defect class recurring here:
if `compute_its_slope_significance.py` is ever re-run and its output drifts
(wrong column, wrong row count, or CFR's headline p-value moving away from
the ~0.0001 result the paper/dissertation currently report), this test fails
loudly instead of the drift going unnoticed until someone rereads the cell.

This checks the file as currently committed, not a live re-run of the
regression (that needs the DuckDB warehouse, which may not be present in
every environment this test runs in) -- if the script is re-run and the CSV
regenerated, re-run this test and update the anchor value deliberately,
noting why in docs/DECISIONS.md, the same discipline as any other claims.yaml
provenance change.
"""
import csv
from pathlib import Path

CSV_PATH = (
    Path(__file__).resolve().parent.parent / "analyses" / "its_slope_significance.csv"
)

EXPECTED_COLUMNS = [
    "label", "col", "b3", "se_hc3_b3", "se_cl_b3", "p_hc3_b3", "p_cl_b3",
    "n_repos", "n_obs",
]
EXPECTED_OUTCOMES = {
    "df_monthly", "lt_p50_hours", "cfr_monthly", "mttr_p50_hours",
}


def _load_rows():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_file_exists():
    assert CSV_PATH.exists(), f"missing {CSV_PATH} -- re-run compute_its_slope_significance.py"


def test_columns_match_expected_shape():
    rows = _load_rows()
    assert list(rows[0].keys()) == EXPECTED_COLUMNS


def test_one_row_per_outcome():
    rows = _load_rows()
    cols = {r["col"] for r in rows}
    assert cols == EXPECTED_OUTCOMES
    assert len(rows) == 4


def test_cfr_slope_anchor_value():
    """D-56's headline finding: CFR's slope is significant under clustered SEs,
    surviving the 8-test Bonferroni threshold (alpha=0.00625, claims.yaml
    `its_slope_alpha_adj`). Anchor both directions: close to the known value,
    and decisively below the Bonferroni threshold.
    """
    rows = {r["col"]: r for r in _load_rows()}
    p_cl_cfr = float(rows["cfr_monthly"]["p_cl_b3"])
    assert abs(p_cl_cfr - 0.0001) < 0.001
    assert p_cl_cfr < 0.00625


def test_df_and_mttr_slopes_not_bonferroni_significant_clustered():
    """The other half of D-56's finding, equally load-bearing: DF/MTTR slopes
    are nominal only under HC3, not significant under the primary clustered
    spec. If this test starts failing because clustered p-values dropped
    below alpha, that is itself a result worth a new DECISIONS.md entry, not
    a reason to just update the anchor.
    """
    rows = {r["col"]: r for r in _load_rows()}
    assert float(rows["df_monthly"]["p_cl_b3"]) > 0.00625
    assert float(rows["mttr_p50_hours"]["p_cl_b3"]) > 0.00625
