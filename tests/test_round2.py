"""Round-2 review regressions.

Locks in the three wording/presentation fixes of v1.0.3:
  R2-1 rent-yield gauge is downgraded to a cash-flow indicator (not the verdict),
       with the true break-even rent-yield (~4.17%) documented.
  R2-2 sensitivity arrow direction is correct (invest return up -> g* up).
  R2-3 gross basis does not present the investment tax as if it were deducted.
"""

from pathlib import Path
import re

from model import make_params, break_even
from rent_vs_buy_model import report

ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------------------
# R2-1: rent-yield gauge vs g*
# ---------------------------------------------------------------------------
def test_rent_yield_equal_loan_rate_still_loses_when_flat():
    """Rent yield 3% (== loan rate) gives g* > 0: buying still loses if flat."""
    g = break_even(make_params(rent0=18.0), "net")  # 18 / 600 = 3.0%
    assert 1.5 < g < 2.5


def test_true_break_even_rent_yield_is_above_loan_rate():
    """The rent yield that makes g* == 0 is ~4.17%, not the 3% loan rate."""
    lo, hi = 10.0, 40.0
    for _ in range(60):
        mid = (lo + hi) / 2.0
        if break_even(make_params(rent0=mid), "net") > 0:
            lo = mid
        else:
            hi = mid
    crit_yield = (lo + hi) / 2.0 / 600.0 * 100.0
    assert 4.0 < crit_yield < 4.4


def test_readme_downgrades_gauge_and_documents_threshold():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "现金流指示灯" in readme
    assert "非胜负判据" in readme
    assert "4.17%" in readme
    assert "房价不涨也划算；" not in readme  # old verdict-like claim removed


def test_frontend_downgrades_gauge():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "现金流指示灯" in html
    assert "非胜负判据" in html
    assert "4.17%" in html
    assert "养赔钱货" not in html
    assert "房价不涨即" not in html


# ---------------------------------------------------------------------------
# R2-2: sensitivity direction
# ---------------------------------------------------------------------------
def test_break_even_rises_with_invest_return():
    vals = [break_even(make_params(invest_return=r), "net")
            for r in (1, 3, 5, 8, 10)]
    assert vals == sorted(vals), vals


def test_frontend_sensitivity_arrow_is_correct():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "投资年化 ↑ → g* ↑" in html
    assert "投资年化 ↑ → g* ↓" not in html


# ---------------------------------------------------------------------------
# R2-3: gross basis tax display
# ---------------------------------------------------------------------------
def test_cli_net_shows_tax_amount():
    line = [l for l in report(make_params(), "net").splitlines()
            if "投资所得税" in l][0]
    assert re.search(r"\d+\.\d+ 万", line), line


def test_cli_gross_does_not_show_tax_amount():
    line = [l for l in report(make_params(), "gross").splitlines()
            if "投资所得税" in l][0]
    assert "毛资产口径不扣投资税" in line, line
    assert "—" in line, line
    assert not re.search(r"\d+\.\d+ 万", line), line


def test_frontend_gross_tax_is_not_presented_as_deducted():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "毛资产口径不扣税" in html
    # The conditional must gate the numeric tax row on the net basis.
    assert "b==='net'?`<div class=\"row\"><span>投资所得税" in html
