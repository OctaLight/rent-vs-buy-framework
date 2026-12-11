"""Cross-language parity test: browser JS engine vs Python engine.

Runs tests/parity/emit.js, which extracts the actual simulate()/breakeven()
functions from index.html, and compares their metrics against model.py for a
shared set of scenarios in tests/parity/scenarios.json.  This guards the
"single source of truth" claim in CHANGELOG: if someone edits one engine
without the other, this test fails.

Requires Node.js. Skipped gracefully when Node is unavailable.
"""

import json
import os
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from model import make_params, simulate, break_even  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
EMIT = os.path.join(HERE, "parity", "emit.js")
SCENARIOS = os.path.join(HERE, "parity", "scenarios.json")

NUMERIC_KEYS = ["monthly_payment", "buyer_net", "renter_net", "portfolio",
                "house_value", "cashflow_year", "g_star"]


def _js_results():
    if shutil.which("node") is None:
        pytest.skip("Node.js not available")
    proc = subprocess.run(["node", EMIT], capture_output=True, text=True, cwd=ROOT)
    assert proc.returncode == 0, f"emit.js failed: {proc.stderr}"
    return {row["name"]: row for row in json.loads(proc.stdout)}


def test_js_python_parity():
    scenarios = json.load(open(SCENARIOS, encoding="utf-8"))
    js = _js_results()
    for s in scenarios:
        name, params = s["name"], s["params"]
        basis = s.get("basis", "net")
        p = make_params(**params)
        r = simulate(p, p.house_growth)
        py = {
            "basis": basis,
            "monthly_payment": r["monthly_payment"],
            "buyer_net": r["buyer_net"],
            "renter_net": r["renter_net"],
            "portfolio": r["portfolio"],
            "house_value": r["house_value"],
            "cashflow_year": r["cashflow_year"],
            "g_star": break_even(p, basis),
            "portfolio_negative": r["portfolio_negative"],
        }
        j = js[name]
        assert j["basis"] == py["basis"], f"{name}: basis mismatch"
        assert j["portfolio_negative"] == py["portfolio_negative"], \
            f"{name}: portfolio_negative mismatch"
        for key in NUMERIC_KEYS:
            assert abs(j[key] - py[key]) < 0.01, \
                f"{name}.{key}: JS={j[key]:.4f} vs PY={py[key]:.4f}"


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
