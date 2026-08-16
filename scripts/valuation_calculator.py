#!/usr/bin/env python3
"""Deterministic valuation calculator: quick EPS/Exit-PE, FCFF DCF, equity-side
models (FCFE / dividend discount / residual income), and Graham asset-value floors.

Read a JSON object from a file path or stdin and emit JSON. All monetary inputs
within a scenario must use the same currency and unit. Rates use decimals.

Match the cash-flow claimholder to the discount rate:
  FCFF            -> WACC             -> enterprise value  (dcf_scenarios)
  FCFE / dividends-> cost of equity   -> equity value      (equity_scenarios)
  future share px -> cost of equity   -> equity value      (quick_scenarios)
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Iterable


class ValuationError(ValueError):
    """Raised for inconsistent or invalid valuation inputs."""


# The skill's documented default is a five-year explicit forecast. Applied only
# when neither `years` nor any list input defines the horizon; always echoed back
# through `years_source` so the report can disclose it.
DEFAULT_YEARS = 5


# --------------------------------------------------------------------------- #
# input coercion
# --------------------------------------------------------------------------- #


def _require(data: dict[str, Any], key: str, label: str) -> Any:
    if not isinstance(data, dict):
        raise ValuationError(f"{label} must be a JSON object")
    if key not in data or data[key] is None:
        raise ValuationError(f"{label}.{key} is required")
    return data[key]


def _number(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValuationError(f"{label} must be a finite number")
    result = float(value)
    if not math.isfinite(result):
        raise ValuationError(f"{label} must be a finite number")
    return result


def _rate(value: Any, label: str, *, greater_than_minus_one: bool = True) -> float:
    result = _number(value, label)
    if greater_than_minus_one and result <= -1:
        raise ValuationError(f"{label} must be greater than -1")
    return result


def _positive_rate(value: Any, label: str) -> float:
    result = _rate(value, label)
    if result <= 0:
        raise ValuationError(f"{label} must be greater than 0")
    return result


def _positive(value: Any, label: str) -> float:
    result = _number(value, label)
    if result <= 0:
        raise ValuationError(f"{label} must be greater than 0")
    return result


def _nonnegative(value: Any, label: str) -> float:
    result = _number(value, label)
    if result < 0:
        raise ValuationError(f"{label} must be at least 0")
    return result


def _integer(value: Any, label: str) -> int:
    result = _positive(value, label)
    if result != int(result):
        raise ValuationError(f"{label} must be a positive integer")
    return int(result)


def _number_list(value: Any, label: str, *, length: int | None = None) -> list[float]:
    if not isinstance(value, list) or not value:
        raise ValuationError(f"{label} must be a non-empty array")
    if length is not None and len(value) != length:
        raise ValuationError(f"{label} must contain exactly {length} values")
    return [_number(item, f"{label}[{index}]") for index, item in enumerate(value)]


def _rate_list(value: Any, label: str, *, length: int | None = None) -> list[float]:
    if not isinstance(value, list) or not value:
        raise ValuationError(f"{label} must be a non-empty array")
    if length is not None and len(value) != length:
        raise ValuationError(f"{label} must contain exactly {length} rates")
    return [_rate(item, f"{label}[{index}]") for index, item in enumerate(value)]


def _growth_path(value: Any, years: int, label: str) -> list[float]:
    if isinstance(value, list):
        return _rate_list(value, label, length=years)
    rate = _rate(value, label)
    return [rate] * years


def _annual_dividends(value: Any, years: int, label: str) -> list[float]:
    if value is None:
        return [0.0] * years
    if not isinstance(value, list) or len(value) != years:
        raise ValuationError(f"{label} must contain exactly {years} values")
    return [_nonnegative(item, f"{label}[{index}]") for index, item in enumerate(value)]


def _resolve_years(data: dict[str, Any], label: str, *keys: str) -> tuple[int, str]:
    """Resolve the explicit horizon: `years` input, else a list length, else 5.

    Every model resolves the horizon the same way so that a scalar growth rate
    behaves identically in the quick model and the DCF.
    """
    if data.get("years") is not None:
        years = _integer(data["years"], f"{label}.years")
        source = "years input"
    else:
        years = None
        source = ""
        for key in keys:
            candidate = data.get(key)
            if isinstance(candidate, list):
                years = len(candidate)
                source = f"inferred from {key} length"
                break
        if years is None:
            years = DEFAULT_YEARS
            source = f"skill default ({DEFAULT_YEARS}-year explicit forecast)"
    for key in keys:
        candidate = data.get(key)
        if isinstance(candidate, list) and len(candidate) != years:
            raise ValuationError(f"{label}.{key} must contain exactly {years} values")
    return years, source


def _margin_of_safety(data: dict[str, Any], label: str) -> float:
    margin = _rate(data.get("margin_of_safety", 0), f"{label}.margin_of_safety")
    if not 0 <= margin < 1:
        raise ValuationError(f"{label}.margin_of_safety must be between 0 and 1")
    return margin


def _convention(data: dict[str, Any], label: str) -> str:
    convention = str(data.get("discounting_convention", "year_end"))
    if convention not in {"year_end", "mid_year"}:
        raise ValuationError(f"{label}.discounting_convention must be year_end or mid_year")
    return convention


# --------------------------------------------------------------------------- #
# discounting
# --------------------------------------------------------------------------- #


def _discount_factors(rates: list[float], convention: str) -> tuple[list[float], float]:
    """Per-year cumulative discount factors, plus the full year-N year-end factor.

    Terminal value is always discounted at the year-end factor: a perpetuity that
    starts at the end of the explicit period is valued as of that date.
    """
    factors: list[float] = []
    cumulative = 1.0
    for rate in rates:
        if convention == "mid_year":
            factors.append(cumulative * ((1 + rate) ** 0.5))
        cumulative *= 1 + rate
        if convention == "year_end":
            factors.append(cumulative)
    return factors, cumulative


def _npv(rate: float, cash_flows: Iterable[float]) -> float:
    return sum(cash_flow / ((1 + rate) ** period) for period, cash_flow in enumerate(cash_flows))


def _irr(cash_flows: list[float]) -> float | None:
    if not cash_flows or cash_flows[0] >= 0 or not any(value > 0 for value in cash_flows[1:]):
        return None

    low = -0.999999
    high = 1.0
    low_value = _npv(low, cash_flows)
    high_value = _npv(high, cash_flows)
    while low_value * high_value > 0 and high < 1_000_000:
        high *= 2
        high_value = _npv(high, cash_flows)
    if low_value * high_value > 0:
        return None

    for _ in range(200):
        midpoint = (low + high) / 2
        value = _npv(midpoint, cash_flows)
        if abs(value) < 1e-12:
            return midpoint
        if low_value * value <= 0:
            high = midpoint
        else:
            low = midpoint
            low_value = value
    return (low + high) / 2


def _equity_present_value(rate: float, dividends: list[float], terminal_price: float) -> float:
    return sum(
        dividend / ((1 + rate) ** year)
        for year, dividend in enumerate(dividends, start=1)
    ) + terminal_price / ((1 + rate) ** len(dividends))


def _implied_eps_cagr(
    current_price: float,
    current_eps: float,
    exit_pe: float,
    dividends: list[float],
    discount_rate: float,
) -> float | None:
    """EPS CAGR the current price requires, holding dividends and Exit PE fixed."""
    dividend_pv = sum(
        dividend / ((1 + discount_rate) ** year)
        for year, dividend in enumerate(dividends, start=1)
    )
    years = len(dividends)
    terminal_price_required = (current_price - dividend_pv) * ((1 + discount_rate) ** years)
    terminal_eps_required = terminal_price_required / exit_pe
    if current_eps <= 0 or terminal_eps_required <= 0:
        return None
    return (terminal_eps_required / current_eps) ** (1 / years) - 1


def _safe_ratio(numerator: float, denominator: float) -> float | None:
    if denominator == 0:
        return None
    return numerator / denominator


def _round_tree(value: Any) -> Any:
    if isinstance(value, float):
        return round(value, 10)
    if isinstance(value, list):
        return [_round_tree(item) for item in value]
    if isinstance(value, dict):
        return {key: _round_tree(item) for key, item in value.items()}
    return value


# --------------------------------------------------------------------------- #
# capital costs
# --------------------------------------------------------------------------- #


def calculate_cost_of_equity(data: dict[str, Any], label: str) -> dict[str, float]:
    risk_free = _rate(_require(data, "risk_free_rate", label), f"{label}.risk_free_rate")
    beta = _nonnegative(_require(data, "beta", label), f"{label}.beta")
    equity_risk_premium = _nonnegative(
        _require(data, "equity_risk_premium", label), f"{label}.equity_risk_premium"
    )
    country_risk_premium = _nonnegative(
        data.get("country_risk_premium", 0), f"{label}.country_risk_premium"
    )
    country_risk_exposure = _nonnegative(
        data.get("country_risk_exposure", 1), f"{label}.country_risk_exposure"
    )
    additional_premium = _rate(
        data.get("additional_equity_premium", 0), f"{label}.additional_equity_premium"
    )
    cost_of_equity = (
        risk_free
        + beta * equity_risk_premium
        + country_risk_exposure * country_risk_premium
        + additional_premium
    )
    return {
        "risk_free_rate": risk_free,
        "beta": beta,
        "equity_risk_premium": equity_risk_premium,
        "country_risk_premium": country_risk_premium,
        "country_risk_exposure": country_risk_exposure,
        "additional_equity_premium": additional_premium,
        "cost_of_equity": cost_of_equity,
    }


def calculate_wacc(data: dict[str, Any], label: str = "wacc") -> dict[str, float]:
    equity_build = calculate_cost_of_equity(data, label)
    cost_of_equity = equity_build["cost_of_equity"]
    pre_tax_debt_cost = _nonnegative(
        _require(data, "pre_tax_cost_of_debt", label), f"{label}.pre_tax_cost_of_debt"
    )
    marginal_tax_rate = _rate(
        _require(data, "marginal_tax_rate", label), f"{label}.marginal_tax_rate"
    )
    if not 0 <= marginal_tax_rate <= 1:
        raise ValuationError(f"{label}.marginal_tax_rate must be between 0 and 1")
    equity_weight = _nonnegative(_require(data, "equity_weight", label), f"{label}.equity_weight")
    debt_weight = _nonnegative(_require(data, "debt_weight", label), f"{label}.debt_weight")
    total_weight = equity_weight + debt_weight
    if total_weight <= 0:
        raise ValuationError(f"{label} equity and debt weights must sum to more than 0")
    equity_weight /= total_weight
    debt_weight /= total_weight

    after_tax_debt_cost = pre_tax_debt_cost * (1 - marginal_tax_rate)
    wacc = equity_weight * cost_of_equity + debt_weight * after_tax_debt_cost
    return {
        **equity_build,
        "pre_tax_cost_of_debt": pre_tax_debt_cost,
        "marginal_tax_rate": marginal_tax_rate,
        "after_tax_cost_of_debt": after_tax_debt_cost,
        "normalized_equity_weight": equity_weight,
        "normalized_debt_weight": debt_weight,
        "wacc": wacc,
    }


def _resolve_wacc(value: Any, label: str) -> tuple[float, dict[str, float] | None]:
    if isinstance(value, dict):
        build = calculate_wacc(value, label)
        rate = build["wacc"]
    else:
        rate = _rate(value, label)
        build = None
    if rate <= 0:
        raise ValuationError(f"{label} must be greater than 0")
    return rate, build


def _resolve_cost_of_equity(value: Any, label: str) -> tuple[float, dict[str, float] | None]:
    if isinstance(value, dict):
        build = calculate_cost_of_equity(value, label)
        rate = build["cost_of_equity"]
    else:
        rate = _rate(value, label)
        build = None
    if rate <= 0:
        raise ValuationError(f"{label} must be greater than 0")
    return rate, build


# --------------------------------------------------------------------------- #
# quick EPS / Exit-PE model
# --------------------------------------------------------------------------- #


def calculate_quick_scenario(data: dict[str, Any], default_current_price: Any = None) -> dict[str, Any]:
    name = str(data.get("name", "scenario"))
    label = f"quick.{name}"
    years, years_source = _resolve_years(data, label, "eps_growth_rates", "annual_dividends")

    current_eps_raw = data.get("current_eps")
    current_eps = None if current_eps_raw is None else _number(current_eps_raw, f"{label}.current_eps")
    terminal_eps_raw = data.get("terminal_eps")

    growth_rates: list[float] | None = None
    if terminal_eps_raw is not None:
        # Direct year-N EPS. Required for turnarounds and cyclicals whose trailing
        # EPS is negative or unrepresentative, where compounding a base is invalid.
        future_eps = _positive(terminal_eps_raw, f"{label}.terminal_eps")
        if data.get("eps_growth_rates") is not None:
            growth_rates = _growth_path(data["eps_growth_rates"], years, f"{label}.eps_growth_rates")
        eps_path = None
    else:
        if current_eps is None:
            raise ValuationError(f"{label} requires current_eps or terminal_eps")
        if current_eps <= 0:
            raise ValuationError(
                f"{label}.current_eps must be greater than 0; supply terminal_eps instead "
                "when trailing EPS is negative or unrepresentative"
            )
        growth_rates = _growth_path(
            _require(data, "eps_growth_rates", label), years, f"{label}.eps_growth_rates"
        )
        future_eps = current_eps
        eps_path = []
        for rate in growth_rates:
            future_eps *= 1 + rate
            eps_path.append(future_eps)

    exit_pe = _positive(_require(data, "exit_pe", label), f"{label}.exit_pe")

    legacy_required_return = data.get("required_return")
    if "equity_discount_rate" in data:
        equity_discount_rate = _positive_rate(
            data["equity_discount_rate"], f"{label}.equity_discount_rate"
        )
        legacy_required_return_used = False
    elif legacy_required_return is not None:
        equity_discount_rate = _positive_rate(legacy_required_return, f"{label}.required_return")
        legacy_required_return_used = True
    else:
        raise ValuationError(f"{label} requires equity_discount_rate")

    investor_hurdle_raw = data.get("investor_hurdle_rate")
    if investor_hurdle_raw is not None:
        investor_hurdle_rate = _positive_rate(investor_hurdle_raw, f"{label}.investor_hurdle_rate")
    elif legacy_required_return_used:
        investor_hurdle_rate = equity_discount_rate
    else:
        investor_hurdle_rate = None

    margin_of_safety = _margin_of_safety(data, label)
    dividends = _annual_dividends(data.get("annual_dividends"), years, f"{label}.annual_dividends")

    terminal_price = future_eps * exit_pe
    market_fair_value_today = _equity_present_value(equity_discount_rate, dividends, terminal_price)
    market_margin_price = market_fair_value_today * (1 - margin_of_safety)
    investor_maximum_price = None
    investor_margin_price = None
    if investor_hurdle_rate is not None:
        investor_maximum_price = _equity_present_value(investor_hurdle_rate, dividends, terminal_price)
        investor_margin_price = investor_maximum_price * (1 - margin_of_safety)

    current_price_raw = data.get("current_price", default_current_price)
    current_price = None if current_price_raw is None else _positive(current_price_raw, f"{label}.current_price")
    expected_irr = None
    expected_irr_spread_over_equity_rate = None
    expected_irr_spread_over_hurdle = None
    upside_to_market_fair_value = None
    upside_to_investor_maximum = None
    implied_eps_cagr_at_equity_rate = None
    implied_eps_cagr_at_hurdle = None
    if current_price is not None:
        cash_flows = [-current_price] + dividends[:]
        cash_flows[-1] += terminal_price
        expected_irr = _irr(cash_flows)
        if expected_irr is not None:
            expected_irr_spread_over_equity_rate = expected_irr - equity_discount_rate
            if investor_hurdle_rate is not None:
                expected_irr_spread_over_hurdle = expected_irr - investor_hurdle_rate
        upside_to_market_fair_value = market_fair_value_today / current_price - 1
        if current_eps is not None and current_eps > 0:
            implied_eps_cagr_at_equity_rate = _implied_eps_cagr(
                current_price, current_eps, exit_pe, dividends, equity_discount_rate
            )
            if investor_hurdle_rate is not None:
                implied_eps_cagr_at_hurdle = _implied_eps_cagr(
                    current_price, current_eps, exit_pe, dividends, investor_hurdle_rate
                )
        if investor_maximum_price is not None:
            upside_to_investor_maximum = investor_maximum_price / current_price - 1

    sensitivity = _quick_sensitivity(data, label, current_eps, future_eps, years, dividends,
                                     equity_discount_rate, terminal_eps_raw is not None)

    return {
        "name": name,
        "years": years,
        "years_source": years_source,
        "current_eps": current_eps,
        "eps_growth_rates": growth_rates,
        "eps_path": eps_path,
        "future_eps": future_eps,
        "future_eps_source": "terminal_eps input" if terminal_eps_raw is not None else "compounded from current_eps",
        "exit_pe": exit_pe,
        "terminal_price": terminal_price,
        "annual_dividends": dividends,
        "equity_discount_rate": equity_discount_rate,
        "investor_hurdle_rate": investor_hurdle_rate,
        "legacy_required_return_used": legacy_required_return_used,
        "market_fair_value_today": market_fair_value_today,
        "investor_maximum_price": investor_maximum_price,
        "margin_of_safety": margin_of_safety,
        "market_margin_of_safety_price": market_margin_price,
        "investor_margin_of_safety_price": investor_margin_price,
        "current_price": current_price,
        "expected_irr": expected_irr,
        "expected_irr_spread_over_equity_rate": expected_irr_spread_over_equity_rate,
        "expected_irr_spread_over_hurdle": expected_irr_spread_over_hurdle,
        "upside_to_market_fair_value": upside_to_market_fair_value,
        "upside_to_investor_maximum": upside_to_investor_maximum,
        "current_price_implied_eps_cagr_at_equity_rate": implied_eps_cagr_at_equity_rate,
        "current_price_implied_eps_cagr_at_hurdle": implied_eps_cagr_at_hurdle,
        "sensitivity": sensitivity,
        # Compatibility aliases for callers using the original schema.
        "required_return": equity_discount_rate,
        "fair_value_today": market_fair_value_today,
        "margin_of_safety_price": market_margin_price,
        "upside_to_fair_value": upside_to_market_fair_value,
        "current_price_implied_eps_cagr": implied_eps_cagr_at_equity_rate,
    }


def _quick_sensitivity(
    data: dict[str, Any],
    label: str,
    current_eps: float | None,
    future_eps: float,
    years: int,
    dividends: list[float],
    equity_discount_rate: float,
    terminal_eps_supplied: bool,
) -> dict[str, Any] | None:
    """EPS-growth x Exit-PE grid of fair value today, per report-template section 5."""
    growth_axis = data.get("sensitivity_eps_growth_rates")
    pe_axis = data.get("sensitivity_exit_pes")
    if growth_axis is None and pe_axis is None:
        return None
    if pe_axis is None:
        raise ValuationError(f"{label}.sensitivity_exit_pes must be a non-empty array")
    exit_pes = [_positive(item, f"{label}.sensitivity_exit_pes") for item in _number_list(pe_axis, f"{label}.sensitivity_exit_pes")]

    if growth_axis is None:
        rows = [{"eps_growth_rate": None, "future_eps": future_eps, "fair_value_today": [
            _equity_present_value(equity_discount_rate, dividends, future_eps * pe) for pe in exit_pes
        ]}]
        note = "single row: Exit PE varied against the scenario's year-N EPS"
    else:
        if current_eps is None or current_eps <= 0 or terminal_eps_supplied:
            raise ValuationError(
                f"{label}.sensitivity_eps_growth_rates requires a positive current_eps and no terminal_eps override"
            )
        growth_rates = _rate_list(growth_axis, f"{label}.sensitivity_eps_growth_rates")
        rows = []
        for growth in growth_rates:
            grid_eps = current_eps * ((1 + growth) ** years)
            rows.append({
                "eps_growth_rate": growth,
                "future_eps": grid_eps,
                "fair_value_today": [
                    _equity_present_value(equity_discount_rate, dividends, grid_eps * pe)
                    for pe in exit_pes
                ],
            })
        note = "each row applies one constant EPS CAGR from current_eps; dividends held at the scenario path"
    return {
        "exit_pes": exit_pes,
        "rows": rows,
        "equity_discount_rate": equity_discount_rate,
        "note": note,
    }


# --------------------------------------------------------------------------- #
# FCFF DCF
# --------------------------------------------------------------------------- #


def calculate_dcf_scenario(data: dict[str, Any], default_current_price: Any = None) -> dict[str, Any]:
    name = str(data.get("name", "scenario"))
    label = f"dcf.{name}"
    convention = _convention(data, label)

    years, years_source = _resolve_years(data, label, "fcff_path", "fcff_growth_rates")

    explicit_path = data.get("fcff_path")
    if explicit_path is not None:
        # Explicit per-year FCFF. Required for cyclical troughs, ramp-ups, and any
        # path that cannot be produced by compounding a single positive base.
        fcff_path = _number_list(explicit_path, f"{label}.fcff_path", length=years)
        base_fcff = None if data.get("base_fcff") is None else _number(data["base_fcff"], f"{label}.base_fcff")
        growth_rates = None
        if base_fcff is not None and base_fcff > 0:
            growth_rates = []
            previous = base_fcff
            for value in fcff_path:
                growth_rates.append(value / previous - 1 if previous > 0 else None)
                previous = value
    else:
        base_fcff = _positive(_require(data, "base_fcff", label), f"{label}.base_fcff")
        growth_rates = _growth_path(
            _require(data, "fcff_growth_rates", label), years, f"{label}.fcff_growth_rates"
        )
        fcff_path = []
        fcff = base_fcff
        for growth_rate in growth_rates:
            fcff *= 1 + growth_rate
            fcff_path.append(fcff)

    wacc, wacc_build = _resolve_wacc(_require(data, "wacc", label), f"{label}.wacc")
    wacc_path_raw = data.get("wacc_path")
    if wacc_path_raw is None:
        wacc_path = [wacc] * years
        wacc_input_overridden_by_path = False
    else:
        wacc_path = [
            _positive_rate(value, f"{label}.wacc_path[{index}]")
            for index, value in enumerate(_rate_list(wacc_path_raw, f"{label}.wacc_path", length=years))
        ]
        wacc_input_overridden_by_path = any(rate != wacc for rate in wacc_path)

    terminal_wacc_raw = data.get("terminal_wacc")
    if terminal_wacc_raw is None:
        terminal_wacc = wacc_path[-1]
        terminal_wacc_build = None
    else:
        terminal_wacc, terminal_wacc_build = _resolve_wacc(terminal_wacc_raw, f"{label}.terminal_wacc")

    margin_of_safety = _margin_of_safety(data, label)

    discount_factors, year_n_factor = _discount_factors(wacc_path, convention)
    discounted_fcff = [value / factor for value, factor in zip(fcff_path, discount_factors)]

    terminal_method = str(data.get("terminal_method", "perpetuity_growth"))
    terminal_implied_reinvestment_rate = None
    terminal_wacc_minus_growth = None
    terminal_growth = None
    if terminal_method == "perpetuity_growth":
        terminal_growth = _rate(_require(data, "terminal_growth", label), f"{label}.terminal_growth")
        if terminal_wacc <= terminal_growth:
            raise ValuationError(f"{label}.terminal_wacc must be greater than terminal_growth")
        if fcff_path[-1] <= 0:
            raise ValuationError(
                f"{label} perpetuity growth requires a positive year-{years} FCFF; "
                "extend the explicit period or supply a normalized mid-cycle path"
            )
        terminal_wacc_minus_growth = terminal_wacc - terminal_growth
        terminal_roic_raw = data.get("terminal_roic")
        terminal_roic = None
        if terminal_roic_raw is not None:
            terminal_roic = _positive(terminal_roic_raw, f"{label}.terminal_roic")
            terminal_implied_reinvestment_rate = terminal_growth / terminal_roic
        terminal_value = fcff_path[-1] * (1 + terminal_growth) / (terminal_wacc - terminal_growth)
        terminal_assumption = {"terminal_growth": terminal_growth, "terminal_roic": terminal_roic}
    elif terminal_method == "exit_multiple":
        exit_multiple = _positive(
            _require(data, "terminal_exit_multiple", label), f"{label}.terminal_exit_multiple"
        )
        metric_raw = data.get("terminal_metric")
        terminal_metric = fcff_path[-1] if metric_raw is None else _number(metric_raw, f"{label}.terminal_metric")
        terminal_value = terminal_metric * exit_multiple
        terminal_assumption = {
            "terminal_exit_multiple": exit_multiple,
            "terminal_metric": terminal_metric,
        }
    else:
        raise ValuationError(f"{label}.terminal_method must be perpetuity_growth or exit_multiple")

    discounted_terminal_value = terminal_value / year_n_factor
    enterprise_value = sum(discounted_fcff) + discounted_terminal_value
    cash = _nonnegative(data.get("excess_cash", 0), f"{label}.excess_cash")
    non_operating_assets = _nonnegative(data.get("non_operating_assets", 0), f"{label}.non_operating_assets")
    debt = _nonnegative(data.get("debt", 0), f"{label}.debt")
    minority_interest = _nonnegative(data.get("minority_interest", 0), f"{label}.minority_interest")
    other_senior_claims = _nonnegative(data.get("other_senior_claims", 0), f"{label}.other_senior_claims")
    bridge_adjustment = cash + non_operating_assets - debt - minority_interest - other_senior_claims
    equity_value = enterprise_value + bridge_adjustment
    shares = _positive(_require(data, "diluted_shares", label), f"{label}.diluted_shares")
    value_per_share = equity_value / shares
    margin_price = value_per_share * (1 - margin_of_safety)
    terminal_value_share = _safe_ratio(discounted_terminal_value, enterprise_value)

    current_price_raw = data.get("current_price", default_current_price)
    current_price = None if current_price_raw is None else _positive(current_price_raw, f"{label}.current_price")
    upside_to_value = None if current_price is None else value_per_share / current_price - 1

    sensitivity = _dcf_sensitivity(
        data=data,
        label=label,
        fcff_path=fcff_path,
        years=years,
        convention=convention,
        bridge_adjustment=bridge_adjustment,
        shares=shares,
        terminal_method=terminal_method,
        base_value_per_share=value_per_share,
        wacc_path=wacc_path,
        terminal_wacc=terminal_wacc,
        terminal_growth=terminal_growth,
    )

    return {
        "name": name,
        "years": years,
        "years_source": years_source,
        "discounting_convention": convention,
        "base_fcff": base_fcff,
        "fcff_growth_rates": growth_rates,
        "fcff_path": fcff_path,
        "fcff_path_source": "explicit fcff_path input" if explicit_path is not None else "compounded from base_fcff",
        "discount_factors": discount_factors,
        "discounted_fcff": discounted_fcff,
        "wacc": wacc,
        "wacc_build": wacc_build,
        "wacc_path": wacc_path,
        "wacc_input_overridden_by_path": wacc_input_overridden_by_path,
        "wacc_used_for_discounting": wacc_path,
        "terminal_wacc": terminal_wacc,
        "terminal_wacc_build": terminal_wacc_build,
        "terminal_method": terminal_method,
        **terminal_assumption,
        "terminal_implied_reinvestment_rate": terminal_implied_reinvestment_rate,
        "terminal_wacc_minus_growth": terminal_wacc_minus_growth,
        "terminal_value_at_year_n": terminal_value,
        "discounted_terminal_value": discounted_terminal_value,
        "terminal_value_share_of_ev": terminal_value_share,
        "enterprise_value": enterprise_value,
        "equity_bridge_adjustment": bridge_adjustment,
        "equity_value": equity_value,
        "diluted_shares": shares,
        "value_per_share": value_per_share,
        "margin_of_safety": margin_of_safety,
        "margin_of_safety_price": margin_price,
        "current_price": current_price,
        "upside_to_value": upside_to_value,
        "sensitivity": sensitivity,
    }


def _dcf_sensitivity(
    *,
    data: dict[str, Any],
    label: str,
    fcff_path: list[float],
    years: int,
    convention: str,
    bridge_adjustment: float,
    shares: float,
    terminal_method: str,
    base_value_per_share: float,
    wacc_path: list[float],
    terminal_wacc: float,
    terminal_growth: float | None,
) -> dict[str, Any] | None:
    sensitivity_waccs = data.get("sensitivity_waccs")
    sensitivity_growths = data.get("sensitivity_terminal_growths")
    if sensitivity_waccs is None and sensitivity_growths is None:
        return None
    if terminal_method != "perpetuity_growth":
        raise ValuationError(f"{label} sensitivity grid requires perpetuity_growth terminal method")
    if not isinstance(sensitivity_waccs, list) or not sensitivity_waccs:
        raise ValuationError(f"{label}.sensitivity_waccs must be a non-empty array")
    if not isinstance(sensitivity_growths, list) or not sensitivity_growths:
        raise ValuationError(f"{label}.sensitivity_terminal_growths must be a non-empty array")

    growths = [_rate(item, f"{label}.sensitivity_terminal_growths") for item in sensitivity_growths]
    rows = []
    for row_wacc_raw in sensitivity_waccs:
        row_wacc = _positive_rate(row_wacc_raw, f"{label}.sensitivity_waccs")
        row_factors, row_year_n_factor = _discount_factors([row_wacc] * years, convention)
        row_discounted_fcff = sum(value / factor for value, factor in zip(fcff_path, row_factors))
        values = []
        for grid_growth in growths:
            if row_wacc <= grid_growth or fcff_path[-1] <= 0:
                values.append(None)
                continue
            grid_terminal = fcff_path[-1] * (1 + grid_growth) / (row_wacc - grid_growth)
            grid_ev = row_discounted_fcff + grid_terminal / row_year_n_factor
            values.append((grid_ev + bridge_adjustment) / shares)
        rows.append({"wacc": row_wacc, "value_per_share": values})

    # The grid applies one flat WACC to every explicit year AND to the terminal
    # denominator. When the scenario uses a WACC path or a distinct terminal WACC,
    # no grid cell reproduces the headline value; say so instead of letting the
    # reader assume the centre cell is the base case.
    flat_path = all(rate == wacc_path[0] for rate in wacc_path)
    base_reproduced = (
        flat_path
        and terminal_wacc == wacc_path[0]
        and any(abs(rate - wacc_path[0]) < 1e-12 for rate in (row["wacc"] for row in rows))
        and terminal_growth is not None
        and any(abs(growth - terminal_growth) < 1e-12 for growth in growths)
    )
    return {
        "terminal_growths": growths,
        "rows": rows,
        "base_value_per_share": base_value_per_share,
        "base_case_reproduced_in_grid": base_reproduced,
        "note": (
            "each row applies one flat WACC to all explicit years and to the terminal denominator"
            + (
                ""
                if base_reproduced
                else "; the scenario uses a WACC path and/or a distinct terminal WACC, so no cell "
                "equals base_value_per_share - read the grid as relative sensitivity only"
            )
        ),
    }


# --------------------------------------------------------------------------- #
# equity-side models: FCFE, dividend discount, residual income
# --------------------------------------------------------------------------- #


def calculate_equity_scenario(data: dict[str, Any], default_current_price: Any = None) -> dict[str, Any]:
    """Discount equity cash flows at the cost of equity.

    Use for banks, insurers, and any business where debt is an operating input and
    an FCFF/WACC bridge is not meaningful.
    """
    name = str(data.get("name", "scenario"))
    label = f"equity.{name}"
    method = str(data.get("method", "fcfe"))
    if method not in {"fcfe", "dividend", "residual_income"}:
        raise ValuationError(f"{label}.method must be fcfe, dividend, or residual_income")
    convention = _convention(data, label)

    cost_of_equity, cost_of_equity_build = _resolve_cost_of_equity(
        _require(data, "cost_of_equity", label), f"{label}.cost_of_equity"
    )
    terminal_cost_raw = data.get("terminal_cost_of_equity")
    if terminal_cost_raw is None:
        terminal_cost_of_equity, terminal_cost_build = cost_of_equity, None
    else:
        terminal_cost_of_equity, terminal_cost_build = _resolve_cost_of_equity(
            terminal_cost_raw, f"{label}.terminal_cost_of_equity"
        )

    margin_of_safety = _margin_of_safety(data, label)
    shares_raw = data.get("diluted_shares")
    shares = None if shares_raw is None else _positive(shares_raw, f"{label}.diluted_shares")

    book_value_path = None
    net_income_path = None
    residual_income_path = None
    beginning_book_value = None

    if method == "residual_income":
        years, years_source = _resolve_years(data, label, "net_income_path", "dividend_path")
        beginning_book_value = _positive(
            _require(data, "beginning_book_value", label), f"{label}.beginning_book_value"
        )
        net_income_path = _number_list(
            _require(data, "net_income_path", label), f"{label}.net_income_path", length=years
        )
        dividend_path = (
            [0.0] * years
            if data.get("dividend_path") is None
            else _number_list(data["dividend_path"], f"{label}.dividend_path", length=years)
        )
        residual_income_path = []
        book_value_path = []
        book_value = beginning_book_value
        for net_income, dividend in zip(net_income_path, dividend_path):
            residual_income_path.append(net_income - cost_of_equity * book_value)
            book_value = book_value + net_income - dividend
            book_value_path.append(book_value)
        cash_flows = residual_income_path
        cash_flow_label = "residual_income_path"
    else:
        key = "fcfe_path" if method == "fcfe" else "dividend_path"
        years, years_source = _resolve_years(data, label, key)
        cash_flows = _number_list(_require(data, key, label), f"{label}.{key}", length=years)
        cash_flow_label = key

    discount_factors, year_n_factor = _discount_factors([cost_of_equity] * years, convention)
    discounted_cash_flows = [value / factor for value, factor in zip(cash_flows, discount_factors)]

    terminal_method = str(data.get("terminal_method", "perpetuity_growth"))
    terminal_growth = None
    terminal_value = 0.0
    terminal_assumption: dict[str, Any] = {}
    if terminal_method == "none":
        terminal_assumption = {"terminal_note": "terminal value set to zero (excess returns fade away)"}
    elif terminal_method == "perpetuity_growth":
        terminal_growth = _rate(_require(data, "terminal_growth", label), f"{label}.terminal_growth")
        if terminal_cost_of_equity <= terminal_growth:
            raise ValuationError(
                f"{label}.terminal_cost_of_equity must be greater than terminal_growth"
            )
        if method == "residual_income":
            terminal_ri_raw = data.get("terminal_residual_income")
            terminal_roe_raw = data.get("terminal_sustainable_roe", data.get("sustainable_roe"))
            if terminal_ri_raw is not None:
                terminal_cash_flow = _number(
                    terminal_ri_raw, f"{label}.terminal_residual_income"
                )
                terminal_basis = "supplied year-N+1 terminal residual income"
            elif terminal_roe_raw is not None:
                terminal_roe = _rate(terminal_roe_raw, f"{label}.terminal_sustainable_roe")
                if terminal_growth > 0 and terminal_roe <= 0:
                    raise ValuationError(
                        f"{label}.terminal_sustainable_roe must be positive when terminal_growth is positive"
                    )
                implied_retention = 0.0 if terminal_roe == 0 else terminal_growth / terminal_roe
                if not 0 <= implied_retention <= 1:
                    raise ValuationError(
                        f"{label} terminal_growth / terminal_sustainable_roe must be between 0 and 1"
                    )
                terminal_cash_flow = (
                    terminal_roe - terminal_cost_of_equity
                ) * book_value_path[-1]
                terminal_basis = "rebuilt from ending book value and mature ROE"
                terminal_assumption.update(
                    {
                        "terminal_sustainable_roe": terminal_roe,
                        "terminal_implied_retention_rate": implied_retention,
                    }
                )
            elif abs(terminal_cost_of_equity - cost_of_equity) > 1e-12:
                raise ValuationError(
                    f"{label} changing terminal_cost_of_equity for residual_income requires "
                    "terminal_sustainable_roe or terminal_residual_income"
                )
            else:
                terminal_cash_flow = cash_flows[-1] * (1 + terminal_growth)
                terminal_basis = "last explicit residual income grown at terminal growth"
            if terminal_cash_flow <= 0:
                raise ValuationError(
                    f"{label} perpetuity growth requires positive year-N+1 terminal residual income; "
                    "use terminal_method 'none' when excess returns fade to zero"
                )
            terminal_value = terminal_cash_flow / (terminal_cost_of_equity - terminal_growth)
            terminal_assumption.update(
                {
                    "terminal_growth": terminal_growth,
                    "terminal_residual_income_year_n_plus_1": terminal_cash_flow,
                    "terminal_residual_income_basis": terminal_basis,
                }
            )
        else:
            if cash_flows[-1] <= 0:
                raise ValuationError(
                    f"{label} perpetuity growth requires a positive year-{years} {cash_flow_label} value; "
                    "extend the explicit period, normalize the path, or use terminal_method 'none'"
                )
            terminal_value = cash_flows[-1] * (1 + terminal_growth) / (
                terminal_cost_of_equity - terminal_growth
            )
            terminal_assumption = {"terminal_growth": terminal_growth}
    elif terminal_method == "exit_multiple":
        exit_multiple = _positive(
            _require(data, "terminal_exit_multiple", label), f"{label}.terminal_exit_multiple"
        )
        metric_raw = data.get("terminal_metric")
        terminal_metric = cash_flows[-1] if metric_raw is None else _number(metric_raw, f"{label}.terminal_metric")
        terminal_value = terminal_metric * exit_multiple
        terminal_assumption = {"terminal_exit_multiple": exit_multiple, "terminal_metric": terminal_metric}
    else:
        raise ValuationError(
            f"{label}.terminal_method must be perpetuity_growth, exit_multiple, or none"
        )

    discounted_terminal_value = terminal_value / year_n_factor
    present_value_of_flows = sum(discounted_cash_flows)
    if method == "residual_income":
        equity_value = beginning_book_value + present_value_of_flows + discounted_terminal_value
    else:
        equity_value = present_value_of_flows + discounted_terminal_value

    value_per_share = equity_value if shares is None else equity_value / shares
    per_share_basis = "inputs already per share" if shares is None else "equity value divided by diluted shares"
    margin_price = value_per_share * (1 - margin_of_safety)

    current_price_raw = data.get("current_price", default_current_price)
    current_price = None if current_price_raw is None else _positive(current_price_raw, f"{label}.current_price")
    upside_to_value = None if current_price is None else value_per_share / current_price - 1

    justified_pb = _justified_pb(data, label, terminal_cost_of_equity, terminal_growth, current_price)

    return {
        "name": name,
        "method": method,
        "years": years,
        "years_source": years_source,
        "discounting_convention": convention,
        "cost_of_equity": cost_of_equity,
        "cost_of_equity_build": cost_of_equity_build,
        "terminal_cost_of_equity": terminal_cost_of_equity,
        "terminal_cost_of_equity_build": terminal_cost_build,
        "cash_flow_basis": cash_flow_label,
        "cash_flows": cash_flows,
        "net_income_path": net_income_path,
        "beginning_book_value": beginning_book_value,
        "book_value_path": book_value_path,
        "discount_factors": discount_factors,
        "discounted_cash_flows": discounted_cash_flows,
        "present_value_of_explicit_flows": present_value_of_flows,
        "terminal_method": terminal_method,
        **terminal_assumption,
        "terminal_value_at_year_n": terminal_value,
        "discounted_terminal_value": discounted_terminal_value,
        "terminal_value_share_of_equity_value": _safe_ratio(discounted_terminal_value, equity_value),
        "equity_value": equity_value,
        "diluted_shares": shares,
        "per_share_basis": per_share_basis,
        "value_per_share": value_per_share,
        "margin_of_safety": margin_of_safety,
        "margin_of_safety_price": margin_price,
        "current_price": current_price,
        "upside_to_value": upside_to_value,
        "justified_pb_check": justified_pb,
    }


def _justified_pb(
    data: dict[str, Any],
    label: str,
    terminal_cost_of_equity: float,
    terminal_growth: float | None,
    current_price: float | None,
) -> dict[str, Any] | None:
    """Justified P/B = (sustainable ROE - g) / (cost of equity - g).

    The standard sanity check for banks and insurers: a franchise earning its cost
    of equity is worth book, no more.
    """
    sustainable_roe_raw = data.get("sustainable_roe")
    book_value_per_share_raw = data.get("book_value_per_share")
    if sustainable_roe_raw is None and book_value_per_share_raw is None:
        return None
    sustainable_roe = _rate(_require(data, "sustainable_roe", label), f"{label}.sustainable_roe")
    book_value_per_share = _positive(
        _require(data, "book_value_per_share", label), f"{label}.book_value_per_share"
    )
    growth = terminal_growth if data.get("pb_growth") is None else _rate(data["pb_growth"], f"{label}.pb_growth")
    if growth is None:
        raise ValuationError(f"{label}.pb_growth is required for the justified P/B check")
    if terminal_cost_of_equity <= growth:
        raise ValuationError(f"{label} justified P/B requires cost of equity above growth")
    justified = (sustainable_roe - growth) / (terminal_cost_of_equity - growth)
    implied_value = justified * book_value_per_share
    return {
        "sustainable_roe": sustainable_roe,
        "growth": growth,
        "cost_of_equity": terminal_cost_of_equity,
        "justified_pb": justified,
        "book_value_per_share": book_value_per_share,
        "implied_value_per_share": implied_value,
        "current_pb": None if current_price is None else current_price / book_value_per_share,
        "upside_to_implied_value": None if current_price is None else implied_value / current_price - 1,
    }


# --------------------------------------------------------------------------- #
# Graham asset-value floors
# --------------------------------------------------------------------------- #


def calculate_asset_value_check(data: dict[str, Any], default_current_price: Any = None) -> dict[str, Any]:
    """Asset-side floors: NCAV, net-net working capital, tangible book.

    These are floors and cross-checks, not going-concern values. A price below NCAV
    says what the balance sheet is worth in liquidation, not that the business is good.
    """
    name = str(data.get("name", "asset_check"))
    label = f"asset.{name}"
    shares = _positive(_require(data, "diluted_shares", label), f"{label}.diluted_shares")
    total_liabilities = _nonnegative(
        _require(data, "total_liabilities", label), f"{label}.total_liabilities"
    )
    preferred_equity = _nonnegative(data.get("preferred_equity", 0), f"{label}.preferred_equity")
    minority_interest = _nonnegative(data.get("minority_interest", 0), f"{label}.minority_interest")
    senior_claims = total_liabilities + preferred_equity + minority_interest

    result: dict[str, Any] = {
        "name": name,
        "diluted_shares": shares,
        "total_liabilities": total_liabilities,
        "preferred_equity": preferred_equity,
        "minority_interest": minority_interest,
        "senior_claims": senior_claims,
    }

    current_assets_raw = data.get("current_assets")
    if current_assets_raw is not None:
        current_assets = _nonnegative(current_assets_raw, f"{label}.current_assets")
        ncav = current_assets - senior_claims
        result["current_assets"] = current_assets
        result["net_current_asset_value"] = ncav
        result["ncav_per_share"] = ncav / shares

    cash_raw = data.get("cash_and_equivalents")
    if cash_raw is not None:
        cash = _nonnegative(cash_raw, f"{label}.cash_and_equivalents")
        receivables = _nonnegative(data.get("receivables", 0), f"{label}.receivables")
        inventory = _nonnegative(data.get("inventory", 0), f"{label}.inventory")
        # Graham's haircuts: receivables at 75%, inventory at 50%.
        nnwc = cash + 0.75 * receivables + 0.5 * inventory - senior_claims
        result["net_net_working_capital"] = nnwc
        result["nnwc_per_share"] = nnwc / shares
        result["graham_two_thirds_nnwc_price"] = (nnwc / shares) * (2 / 3)

    parent_common_equity_raw = data.get("common_equity_attributable_to_parent")
    total_equity_raw = data.get("total_equity")
    if parent_common_equity_raw is not None or total_equity_raw is not None:
        if parent_common_equity_raw is not None:
            common_equity = _number(
                parent_common_equity_raw, f"{label}.common_equity_attributable_to_parent"
            )
            equity_basis = "common equity attributable to parent supplied directly"
        else:
            total_equity = _number(total_equity_raw, f"{label}.total_equity")
            common_equity = total_equity - preferred_equity - minority_interest
            result["total_equity"] = total_equity
            equity_basis = "consolidated total equity less preferred equity and minority interest"
        intangibles = _nonnegative(
            data.get("intangibles_and_goodwill", 0), f"{label}.intangibles_and_goodwill"
        )
        result["common_equity_attributable_to_parent"] = common_equity
        result["equity_basis"] = equity_basis
        result["book_value_per_share"] = common_equity / shares
        result["tangible_book_value_per_share"] = (common_equity - intangibles) / shares

    current_price_raw = data.get("current_price", default_current_price)
    if current_price_raw is not None:
        current_price = _positive(current_price_raw, f"{label}.current_price")
        result["current_price"] = current_price
        for source, target in (
            ("ncav_per_share", "price_to_ncav"),
            ("nnwc_per_share", "price_to_nnwc"),
            ("book_value_per_share", "price_to_book"),
            ("tangible_book_value_per_share", "price_to_tangible_book"),
        ):
            value = result.get(source)
            if value is not None:
                result[target] = None if value <= 0 else current_price / value

    result["interpretation"] = (
        "Asset floors bound downside in liquidation or breakup; they do not establish "
        "going-concern value. Verify asset quality, off-balance-sheet claims, and lease "
        "obligations before treating any floor as protection."
    )
    return result


# --------------------------------------------------------------------------- #
# entry point
# --------------------------------------------------------------------------- #


def calculate(payload: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValuationError("input must be a JSON object")
    default_current_price = payload.get("current_price")
    if default_current_price is not None:
        default_current_price = _positive(default_current_price, "current_price")

    sections = {
        "quick_scenarios": calculate_quick_scenario,
        "dcf_scenarios": calculate_dcf_scenario,
        "equity_scenarios": calculate_equity_scenario,
        "asset_value_checks": calculate_asset_value_check,
    }
    for key in sections:
        if not isinstance(payload.get(key, []), list):
            raise ValuationError(f"{key} must be an array")
    if not any(payload.get(key) for key in sections):
        raise ValuationError(
            "provide at least one quick, DCF, equity, or asset-value scenario"
        )

    result: dict[str, Any] = {
        key: [handler(item, default_current_price) for item in payload.get(key, [])]
        for key, handler in sections.items()
    }
    result["conventions"] = {
        "currency": payload.get("currency"),
        "unit": payload.get("unit"),
        "as_of": payload.get("as_of"),
        "rates": "decimal",
        "units": "all monetary values within a scenario must use one consistent currency and unit",
        "timing": (
            "explicit cash flows at year end by default; set discounting_convention to "
            "mid_year for half-year discounting. Terminal value is always discounted at "
            "the year-N year-end factor."
        ),
        "claimholder_matching": {
            "quick_scenarios": "future share price and dividends discounted at the cost of equity",
            "dcf_scenarios": "FCFF discounted at WACC to enterprise value",
            "equity_scenarios": "FCFE / dividends / residual income discounted at the cost of equity",
            "asset_value_checks": "balance-sheet floors, undiscounted",
        },
    }
    return _round_tree(result)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", help="JSON input file; omit or use - to read stdin")
    parser.add_argument("--pretty", action="store_true", help="pretty-print JSON output")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        if args.input and args.input != "-":
            payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
        else:
            payload = json.load(sys.stdin)
        result = calculate(payload)
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ArithmeticError, ValuationError) as error:
        message = f"missing input: {error}" if isinstance(error, KeyError) else str(error)
        print(json.dumps({"error": message}, ensure_ascii=False), file=sys.stderr)
        return 2

    json.dump(result, sys.stdout, ensure_ascii=False, indent=2 if args.pretty else None)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
