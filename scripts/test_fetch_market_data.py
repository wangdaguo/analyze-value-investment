#!/usr/bin/env python3
"""Deterministic tests for quote cross-checking; no network access required."""

from __future__ import annotations

from fetch_market_data import cross_check


def quote(source: str, price: float, currency: str | None, timestamp: str | None) -> dict:
    return {
        "source": source,
        "price": price,
        "currency": currency,
        "quote_time_utc": timestamp,
    }


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


same_session = [
    quote("one", 100.00, "USD", "2026-08-14T20:00:00+00:00"),
    quote("two", 100.10, "USD", "2026-08-14T20:05:00Z"),
]
result = cross_check(same_session, 0.005)
check(result["two_source_rule_satisfied"], "matching currency, time, and price should pass")

currency_conflict = [
    quote("one", 100.00, "USD", "2026-08-14T20:00:00Z"),
    quote("two", 100.10, "HKD", "2026-08-14T20:05:00Z"),
]
result = cross_check(currency_conflict, 0.005)
check(result["price_spread_agrees"], "numeric price spread still agrees")
check(not result["two_source_rule_satisfied"], "currency conflict must prevent confirmation")
check(result["currency_conflict"], "currency conflict should be explicit")

stale_pair = [
    quote("one", 100.00, "USD", "2026-08-10T20:00:00Z"),
    quote("two", 100.10, "USD", "2026-08-14T20:05:00Z"),
]
result = cross_check(stale_pair, 0.005, max_time_gap_hours=24)
check(not result["two_source_rule_satisfied"], "quotes from different sessions must not pass")
check(not result["quote_times_aligned"], "time mismatch should be explicit")

unknown_currency = [
    quote("one", 100.00, "USD", "2026-08-14T20:00:00Z"),
    quote("two", 100.10, None, "2026-08-14T20:05:00Z"),
]
result = cross_check(unknown_currency, 0.005)
check(not result["two_source_rule_satisfied"], "unknown currency requires independent confirmation")
result = cross_check(unknown_currency, 0.005, expected_currency="USD")
check(result["two_source_rule_satisfied"], "caller-verified expected currency resolves missing metadata")

result = cross_check(same_session[:1], 0.005)
check(result["verdict"] == "insufficient_sources", "single quote must not pass")

print("all checks passed")
