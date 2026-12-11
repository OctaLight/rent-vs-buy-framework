"""Regression tests for the fixes in v1.0.2.

Covers: CLI --years int parsing, dynamic break-even bracket (no 30% cap),
parameter validation, negative-portfolio flag, and year-15 label when the
horizon is shorter than 15 years.
"""

import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from model import make_params, simulate, break_even, validate_params  # noqa: E402


# ---------------------------------------------------------------------------
# P0-1: CLI --years must be parsed as int (no TypeError from range())
# ---------------------------------------------------------------------------
def test_cli_years_override_no_crash():
    result = subprocess.run(
        [sys.executable, "rent_vs_buy_model.py", "--years", "25"],
        capture_output=True, text=True, cwd=ROOT,
    )
    assert result.returncode == 0, result.stderr
    assert "年限 X = 25 年" in result.stdout
    assert "TypeError" not in result.stderr


# ---------------------------------------------------------------------------
# P0-2: break_even bracket expands, g* is not clipped at 30%
# ---------------------------------------------------------------------------
def test_break_even_not_capped_at_30():
    g40 = break_even(make_params(invest_return=40.0), "net")
    g50 = break_even(make_params(invest_return=50.0), "net")
    assert g40 > 30.0, f"g* clipped at 30%: {g40:.3f}"
    assert g50 > g40, "g* should keep rising with investment return"
    # Internally consistent: buyer and renter tie at the found g*.
    p = make_params(invest_return=40.0)
    r = simulate(p, g40)
    assert abs(r["buyer_net"] - r["renter_net"]) < 1.0


def test_break_even_low_boundary_expands():
    # A very low investment return should push g* below the original -10% floor.
    g = break_even(make_params(invest_return=-50.0, rent0=200.0), "net")
    assert g < -10.0, f"lower bracket did not expand: {g:.3f}"


# ---------------------------------------------------------------------------
# P1-2: parameter validation
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("kwargs", [
    {"price": 0.0},
    {"down_pct": 150.0},
    {"down_pct": -5.0},
    {"years": 0},
    {"loan_rate": -1.0},
    {"invest_tax": 120.0},
    {"rent_growth": -150.0},
])
def test_invalid_params_raise(kwargs):
    with pytest.raises(ValueError):
        make_params(**kwargs)


def test_cli_rejects_invalid_param():
    result = subprocess.run(
        [sys.executable, "rent_vs_buy_model.py", "--down_pct", "150"],
        capture_output=True, text=True, cwd=ROOT,
    )
    assert result.returncode != 0
    assert "down_pct" in (result.stderr + result.stdout)


def test_validate_params_accepts_default():
    validate_params(make_params())  # no exception


# ---------------------------------------------------------------------------
# P1-3: year-15 label uses actual horizon when years < 15
# ---------------------------------------------------------------------------
def test_cashflow_year_label_short_horizon():
    r = simulate(make_params(years=10), 2.0)
    assert r["cashflow_year"] == 10
    r2 = simulate(make_params(years=30), 2.0)
    assert r2["cashflow_year"] == 15


# ---------------------------------------------------------------------------
# P1-5: negative portfolio is flagged with a shortfall
# ---------------------------------------------------------------------------
def test_negative_portfolio_flagged():
    r = simulate(make_params(invest_return=0.1, rent0=100.0), 0.0)
    assert r["portfolio_negative"] is True
    assert r["shortfall"] > 0.0


def test_normal_portfolio_not_flagged():
    r = simulate(make_params(), 3.0)
    assert r["portfolio_negative"] is False
    assert r["shortfall"] == 0.0
