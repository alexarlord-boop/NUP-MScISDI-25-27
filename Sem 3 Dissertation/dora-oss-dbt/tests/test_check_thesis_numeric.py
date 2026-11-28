"""Regression tests for check_thesis.py's numeric() value parser.

D-60 context: numeric() is used by claims.yaml's `check:` blocks to compare a
claim's rendered value against a source CSV. It cannot parse bracket-range
strings like "[$-$5.55, +2.29]" -- confirmed in D-55 when a `check:` block was
mistakenly added to a CI-range claim and crashed with
`TypeError: unsupported operand type(s) for -: 'float' and 'NoneType'`.

These tests lock in that known limitation so it is never silently "fixed" in
a way that would change behavior for claims.yaml's existing CI-bracket
entries (its_lt_ci, its_cl_df_ci, its_cl_cfr_ci, its_cl_mttr_ci) without a
deliberate decision -- and separately confirm numeric() still parses every
plain-number format actually used in claims.yaml today.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from check_thesis import numeric  # noqa: E402


def test_bracket_range_is_unparseable():
    """Known limitation: brackets are not stripped, so this must stay None.

    If this ever starts returning a float, numeric() changed in a way that
    would let a `check:` block silently attach to a CI-range claim again --
    re-read D-55 in docs/DECISIONS.md before "fixing" this.
    """
    assert numeric("[$-$5.55, +2.29]") is None
    assert numeric("[$-$12.6, +81.0]") is None


def test_plain_signed_dollar_number():
    assert numeric("$-$1.628") == -1.628
    assert numeric("+34.219") == 34.219


def test_percent_and_comma_stripped():
    assert numeric("32\\% of sample, 109/341") is None  # non-numeric trailer, by design
    assert numeric("69\\%") == 69.0
    assert numeric("1,648,345") == 1648345.0


def test_plain_decimal():
    assert numeric("0.0001") == 0.0001
    assert numeric("129") == 129.0


def test_non_numeric_returns_none():
    assert numeric("ns") is None
    assert numeric("") is None
