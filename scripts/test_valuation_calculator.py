#!/usr/bin/env python3
"""Regression tests for valuation_calculator.py.

Run: python3 scripts/test_valuation_calculator.py
No third-party dependencies. Exit code 0 means every check passed.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from valuation_calculator import ValuationError, calculate  # noqa: E402

FAILURES: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        FAILURES.append(message)


def close(actual: float | None, expected: float, tolerance: float = 1e-6) -> bool:
    return actual is not None and abs(actual - expected) <= tolerance


def raises(payload: dict, fragment: str, message: str) -> None:
    try:
        calculate(payload)
    except ValuationError as error:
        check(fragment in str(error), f"{message}: expected '{fragment}' in '{error}'")
    else:
        FAILURES.append(f"{message}: expected ValuationError")


# --------------------------------------------------------------------------- #
# 1. backward compatibility with the documented example
# --------------------------------------------------------------------------- #

DOC_EXAMPLE = {
    "current_price": 100,
    "quick_scenarios": [{
        "name": "base",
        "current_eps": 4,
        "years": 5,
        "eps_growth_rates": 0.10,
        "exit_pe": 22,
        "annual_dividends": [1, 1.1, 1.2, 1.3, 1.4],
        "equity_discount_rate": 0.09,
        "investor_hurdle_rate": 0.11,
        "margin_of_safety": 0.15,
    }],
    "dcf_scenarios": [{
        "name": "base",
        "base_fcff": 100,
        "fcff_growth_rates": [0.08, 0.08, 0.07, 0.06, 0.05],
        "wacc": 0.09,
        "wacc_path": [0.095, 0.093, 0.091, 0.09, 0.09],
        "terminal_wacc": 0.085,
        "terminal_method": "perpetuity_growth",
        "terminal_growth": 0.025,
        "terminal_roic": 0.10,
        "excess_cash": 50,
        "debt": 100,
        "diluted_shares": 10,
        "margin_of_safety": 0.15,
        "sensitivity_waccs": [0.08, 0.09, 0.10],
        "sensitivity_terminal_growths": [0.02, 0.025, 0.03],
    }],
}

doc = calculate(DOC_EXAMPLE)
quick = doc["quick_scenarios"][0]
dcf = doc["dcf_scenarios"][0]

check(close(quick["future_eps"], 6.44204), "quick future EPS unchanged")
check(close(quick["market_fair_value_today"], 96.7122038079, 1e-6), "quick fair value unchanged")
check(close(quick["investor_maximum_price"], 88.4651156156, 1e-6), "quick hurdle price unchanged")
check(close(quick["expected_irr"], 0.0825971218, 1e-8), "quick IRR unchanged")
check(close(dcf["value_per_share"], 195.3790540524, 1e-6), "DCF value per share unchanged")
check(close(dcf["terminal_value_share_of_ev"], 0.7633693495, 1e-8), "terminal share unchanged")
check(close(dcf["terminal_implied_reinvestment_rate"], 0.25), "implied reinvestment = g / ROIC")

# --------------------------------------------------------------------------- #
# 2. top-level current_price now reaches every section
# --------------------------------------------------------------------------- #

check(dcf["current_price"] == 100, "top-level current_price reaches DCF")
check(dcf["upside_to_value"] is not None, "DCF upside computed from top-level price")
check(quick["current_price"] == 100, "top-level current_price reaches quick model")

# --------------------------------------------------------------------------- #
# 3. sensitivity grid honesty about the base case
# --------------------------------------------------------------------------- #

check(
    dcf["sensitivity"]["base_case_reproduced_in_grid"] is False,
    "WACC path + distinct terminal WACC means no grid cell equals the base value",
)
check(
    close(dcf["sensitivity"]["base_value_per_share"], dcf["value_per_share"]),
    "grid reports the base value for comparison",
)
check(
    "relative sensitivity only" in dcf["sensitivity"]["note"],
    "grid note warns the centre cell is not the base case",
)

flat = calculate({
    "dcf_scenarios": [{
        "base_fcff": 100,
        "fcff_growth_rates": 0.05,
        "wacc": 0.09,
        "terminal_growth": 0.02,
        "diluted_shares": 10,
        "sensitivity_waccs": [0.08, 0.09, 0.10],
        "sensitivity_terminal_growths": [0.02, 0.025],
    }],
})["dcf_scenarios"][0]
check(flat["sensitivity"]["base_case_reproduced_in_grid"] is True, "flat WACC reproduces base in grid")
centre = flat["sensitivity"]["rows"][1]["value_per_share"][0]
check(close(centre, flat["value_per_share"], 1e-6), "reproduced grid cell equals base value")

# --------------------------------------------------------------------------- #
# 4. explicit FCFF path supports troughs and ramp-ups
# --------------------------------------------------------------------------- #

trough = calculate({
    "current_price": 20,
    "dcf_scenarios": [{
        "name": "mid_cycle",
        "fcff_path": [-30, -5, 40, 80, 95],
        "wacc": 0.10,
        "terminal_growth": 0.02,
        "diluted_shares": 10,
        "excess_cash": 10,
        "debt": 200,
    }],
})["dcf_scenarios"][0]
check(trough["years"] == 5, "years inferred from explicit FCFF path")
check(trough["fcff_path"][0] == -30, "negative early FCFF accepted")
check(trough["value_per_share"] is not None, "trough scenario produces a value")
check(trough["fcff_path_source"] == "explicit fcff_path input", "FCFF path source labelled")

raises(
    {"dcf_scenarios": [{
        "fcff_path": [10, 5, -2],
        "wacc": 0.10,
        "terminal_growth": 0.02,
        "diluted_shares": 10,
    }]},
    "requires a positive year-3 FCFF",
    "perpetuity growth on a negative terminal FCFF is rejected",
)

# --------------------------------------------------------------------------- #
# 5. terminal EPS entry for loss-making or unrepresentative trailing EPS
# --------------------------------------------------------------------------- #

turnaround = calculate({
    "quick_scenarios": [{
        "name": "turnaround",
        "current_eps": -1.5,
        "terminal_eps": 3.0,
        "years": 5,
        "exit_pe": 15,
        "equity_discount_rate": 0.11,
        "current_price": 20,
    }],
})["quick_scenarios"][0]
check(close(turnaround["terminal_price"], 45.0), "terminal EPS drives the year-N price")
check(turnaround["current_price_implied_eps_cagr_at_equity_rate"] is None,
      "implied EPS CAGR suppressed when trailing EPS is negative")
check(turnaround["future_eps_source"] == "terminal_eps input", "EPS source labelled")
check(turnaround["eps_path"] is None, "no compounded EPS path when terminal EPS is supplied")

raises(
    {"quick_scenarios": [{"current_eps": -1, "years": 5, "eps_growth_rates": 0.1,
                          "exit_pe": 20, "equity_discount_rate": 0.09}]},
    "supply terminal_eps instead",
    "negative trailing EPS error explains the workaround",
)

# --------------------------------------------------------------------------- #
# 6. years inference and mid-year discounting
# --------------------------------------------------------------------------- #

inferred = calculate({
    "quick_scenarios": [{
        "current_eps": 4,
        "eps_growth_rates": [0.1, 0.1, 0.1],
        "exit_pe": 20,
        "equity_discount_rate": 0.09,
    }],
})["quick_scenarios"][0]
check(inferred["years"] == 3, "quick model infers years from the growth-rate list")

year_end = calculate({"dcf_scenarios": [{
    "base_fcff": 100, "fcff_growth_rates": 0.05, "wacc": 0.09,
    "terminal_growth": 0.02, "diluted_shares": 10,
}]})["dcf_scenarios"][0]
mid_year = calculate({"dcf_scenarios": [{
    "base_fcff": 100, "fcff_growth_rates": 0.05, "wacc": 0.09,
    "terminal_growth": 0.02, "diluted_shares": 10,
    "discounting_convention": "mid_year",
}]})["dcf_scenarios"][0]
check(mid_year["value_per_share"] > year_end["value_per_share"],
      "mid-year discounting raises the value of explicit flows")
check(close(mid_year["discounted_terminal_value"], year_end["discounted_terminal_value"], 1e-6),
      "terminal value uses the year-N year-end factor under both conventions")
check(mid_year["discounting_convention"] == "mid_year", "convention echoed in output")

# --------------------------------------------------------------------------- #
# 7. equity-side models
# --------------------------------------------------------------------------- #

# A perpetuity of 5 discounted at 10% with zero growth is worth 50.
ddm = calculate({"equity_scenarios": [{
    "method": "dividend",
    "dividend_path": [5, 5, 5],
    "cost_of_equity": 0.10,
    "terminal_growth": 0.0,
}]})["equity_scenarios"][0]
check(close(ddm["equity_value"], 50.0, 1e-9), "flat dividend perpetuity values at CF / Ke")
check(ddm["value_per_share"] == ddm["equity_value"], "per-share basis passes through when shares omitted")

# Residual income: earning exactly the cost of equity is worth book value.
ri = calculate({"equity_scenarios": [{
    "method": "residual_income",
    "beginning_book_value": 100,
    "net_income_path": [10, 10, 10],
    "dividend_path": [10, 10, 10],
    "cost_of_equity": 0.10,
    "terminal_method": "none",
    "diluted_shares": 10,
}]})["equity_scenarios"][0]
check(close(ri["equity_value"], 100.0, 1e-9), "ROE equal to cost of equity is worth book value")
check(all(abs(value) < 1e-9 for value in ri["cash_flows"]), "residual income is zero at ROE = Ke")
check(close(ri["value_per_share"], 10.0, 1e-9), "residual income divides by diluted shares")

# Retained earnings compound book value.
ri_retained = calculate({"equity_scenarios": [{
    "method": "residual_income",
    "beginning_book_value": 100,
    "net_income_path": [15, 15, 15],
    "cost_of_equity": 0.10,
    "terminal_method": "none",
}]})["equity_scenarios"][0]
check(close(ri_retained["book_value_path"][0], 115.0), "book value accretes retained income")
check(close(ri_retained["cash_flows"][0], 5.0), "first-year residual income = 15 - 10% x 100")
check(ri_retained["equity_value"] > 100, "excess returns add value above book")

# Justified P/B: ROE equal to cost of equity justifies exactly 1x book.
pb = calculate({"equity_scenarios": [{
    "method": "fcfe",
    "fcfe_path": [5, 5],
    "cost_of_equity": 0.10,
    "terminal_growth": 0.03,
    "sustainable_roe": 0.10,
    "book_value_per_share": 20,
    "current_price": 30,
}]})["equity_scenarios"][0]["justified_pb_check"]
check(close(pb["justified_pb"], 1.0, 1e-9), "ROE = Ke justifies 1x book")
check(close(pb["implied_value_per_share"], 20.0, 1e-9), "justified P/B implies book value")
check(close(pb["current_pb"], 1.5), "current P/B computed from price and book")

raises(
    {"equity_scenarios": [{
        "method": "fcfe", "fcfe_path": [5, 5], "cost_of_equity": 0.10, "terminal_growth": 0.12,
    }]},
    "terminal_cost_of_equity must be greater than terminal_growth",
    "growth above cost of equity is rejected on the equity side too",
)

# When the mature cost of equity changes, terminal residual income must be
# rebuilt from mature ROE and ending book value, not grown from RI measured at
# the explicit-period cost of equity.
ri_terminal = calculate({"equity_scenarios": [{
    "method": "residual_income",
    "beginning_book_value": 100,
    "net_income_path": [15],
    "dividend_path": [5],
    "cost_of_equity": 0.10,
    "terminal_cost_of_equity": 0.08,
    "terminal_growth": 0.02,
    "terminal_sustainable_roe": 0.12,
}]})["equity_scenarios"][0]
check(close(ri_terminal["book_value_path"][-1], 110.0), "RI terminal test ending book value")
check(
    close(ri_terminal["terminal_residual_income_year_n_plus_1"], 4.4),
    "terminal RI is mature (ROE - terminal Ke) x ending book",
)
check(close(ri_terminal["terminal_value_at_year_n"], 4.4 / 0.06), "RI terminal value uses mature RI")

raises(
    {"equity_scenarios": [{
        "method": "residual_income",
        "beginning_book_value": 100,
        "net_income_path": [15],
        "cost_of_equity": 0.10,
        "terminal_cost_of_equity": 0.08,
        "terminal_growth": 0.02,
    }]},
    "requires terminal_sustainable_roe or terminal_residual_income",
    "RI rejects a changed terminal Ke without a mature-state RI basis",
)

# --------------------------------------------------------------------------- #
# 8. Graham asset-value floors
# --------------------------------------------------------------------------- #

asset = calculate({
    "current_price": 6,
    "asset_value_checks": [{
        "diluted_shares": 10,
        "current_assets": 200,
        "total_liabilities": 120,
        "cash_and_equivalents": 60,
        "receivables": 80,
        "inventory": 40,
        "total_equity": 150,
        "intangibles_and_goodwill": 50,
    }],
})["asset_value_checks"][0]
check(close(asset["ncav_per_share"], 8.0), "NCAV per share = (200 - 120) / 10")
# 60 + 0.75 x 80 + 0.5 x 40 - 120 = 20
check(close(asset["nnwc_per_share"], 2.0), "NNWC applies Graham's receivable and inventory haircuts")
check(close(asset["graham_two_thirds_nnwc_price"], 2.0 * 2 / 3), "two-thirds NNWC threshold")
check(close(asset["book_value_per_share"], 15.0), "book value per share")
check(close(asset["tangible_book_value_per_share"], 10.0), "tangible book excludes intangibles")
check(close(asset["price_to_ncav"], 0.75), "price / NCAV computed")
check(close(asset["price_to_tangible_book"], 0.6), "price / tangible book computed")

# Consolidated total equity includes non-controlling interests; common book
# value attributable to the parent must exclude them.
asset_with_nci = calculate({"asset_value_checks": [{
    "diluted_shares": 10,
    "total_liabilities": 50,
    "total_equity": 100,
    "minority_interest": 20,
    "intangibles_and_goodwill": 10,
}]})["asset_value_checks"][0]
check(close(asset_with_nci["book_value_per_share"], 8.0), "book value excludes minority interest")
check(
    close(asset_with_nci["tangible_book_value_per_share"], 7.0),
    "tangible book excludes minority interest and intangibles",
)

asset_parent_equity = calculate({"asset_value_checks": [{
    "diluted_shares": 10,
    "total_liabilities": 50,
    "common_equity_attributable_to_parent": 80,
    "minority_interest": 20,
}]})["asset_value_checks"][0]
check(close(asset_parent_equity["book_value_per_share"], 8.0), "parent common equity is not double-subtracted")

# --------------------------------------------------------------------------- #
# 9. error handling
# --------------------------------------------------------------------------- #

raises(
    {"dcf_scenarios": [{
        "base_fcff": 100, "fcff_growth_rates": 0.05, "terminal_growth": 0.02, "diluted_shares": 10,
        "wacc": {"risk_free_rate": 0.04, "beta": 1.0, "equity_risk_premium": 0.05,
                 "pre_tax_cost_of_debt": 0.05, "marginal_tax_rate": 0.25},
    }]},
    "dcf.scenario.wacc.equity_weight is required",
    "missing WACC input names the full field path",
)
raises({}, "provide at least one", "empty payload is rejected")
raises(
    {"dcf_scenarios": [{"base_fcff": 100, "fcff_growth_rates": 0.05, "wacc": 0.09,
                        "terminal_growth": 0.09, "diluted_shares": 10}]},
    "terminal_wacc must be greater than terminal_growth",
    "terminal growth at WACC is rejected",
)
# A scalar growth rate with no horizon resolves to the skill's documented 5-year
# default in every model, and says so.
quick_default = calculate({"quick_scenarios": [{
    "current_eps": 4, "eps_growth_rates": 0.1, "exit_pe": 20, "equity_discount_rate": 0.09,
}]})["quick_scenarios"][0]
dcf_default = calculate({"dcf_scenarios": [{
    "base_fcff": 100, "fcff_growth_rates": 0.05, "wacc": 0.09,
    "terminal_growth": 0.02, "diluted_shares": 10,
}]})["dcf_scenarios"][0]
check(quick_default["years"] == 5 and dcf_default["years"] == 5,
      "quick and DCF resolve a scalar growth rate to the same default horizon")
check("skill default" in quick_default["years_source"], "quick discloses the defaulted horizon")
check("skill default" in dcf_default["years_source"], "DCF discloses the defaulted horizon")
raises(
    {"quick_scenarios": [{"current_eps": 4, "years": 5, "eps_growth_rates": [0.1, 0.1],
                          "exit_pe": 20, "equity_discount_rate": 0.09}]},
    "must contain exactly 5 values",
    "a list that contradicts years is rejected",
)

# A zero enterprise value must not raise ZeroDivisionError.
zero_ev = calculate({"dcf_scenarios": [{
    "fcff_path": [0.0, 0.0, 0.0],
    "wacc": 0.10,
    "terminal_method": "exit_multiple",
    "terminal_exit_multiple": 10,
    "diluted_shares": 10,
}]})["dcf_scenarios"][0]
check(zero_ev["terminal_value_share_of_ev"] is None, "zero enterprise value reports null, not a crash")

# --------------------------------------------------------------------------- #

if FAILURES:
    print(f"FAILED {len(FAILURES)} check(s):")
    for failure in FAILURES:
        print(f"  - {failure}")
    raise SystemExit(1)
print("all checks passed")
