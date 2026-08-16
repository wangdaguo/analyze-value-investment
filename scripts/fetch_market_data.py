#!/usr/bin/env python3
"""Fetch a current price from two independent sources and report whether they agree.

Purpose: enforce the skill's two-source rule for the price used in every valuation,
and produce a timestamped retrieval record that can be pasted into the report's
data-quality section.

Scope: quotes only. This script does NOT fetch shares outstanding or financial
statements. Historical financials come from filings (SEC EDGAR / HKEXnews /
CNINFO / SSE / SZSE) read directly.

Usage:
    python3 scripts/fetch_market_data.py AAPL
    python3 scripts/fetch_market_data.py 00700.HK
    python3 scripts/fetch_market_data.py 600519.SS --tolerance 0.01
    python3 scripts/fetch_market_data.py AAPL --expected-currency USD

Stdlib only, no third-party packages. Every failure is reported explicitly rather
than silently dropped: a single surviving source means the two-source rule was NOT
satisfied, and the output says so.

For Hong Kong and mainland China listings, the optional local `futuapi` skill
(Futu OpenD) is a better primary quote source when installed and running. Otherwise
use an exchange website or broker terminal as the independent source.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any

TIMEOUT_SECONDS = 15
USER_AGENT = "Mozilla/5.0 (compatible; valuation-analysis/1.0)"


def _get(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return response.read().decode("utf-8", errors="replace")


# --------------------------------------------------------------------------- #
# sources
# --------------------------------------------------------------------------- #


def fetch_yahoo(ticker: str) -> dict[str, Any]:
    """Yahoo Finance chart endpoint. Broad coverage including HK and A-share suffixes."""
    url = (
        "https://query1.finance.yahoo.com/v8/finance/chart/"
        f"{urllib.parse.quote(ticker)}?range=1d&interval=1d"
    )
    payload = json.loads(_get(url))
    error = (payload.get("chart") or {}).get("error")
    if error:
        raise RuntimeError(f"yahoo returned an error: {error}")
    results = (payload.get("chart") or {}).get("result") or []
    if not results:
        raise RuntimeError("yahoo returned no result for this symbol")
    meta = results[0].get("meta") or {}
    price = meta.get("regularMarketPrice")
    if price is None:
        raise RuntimeError("yahoo response contained no regularMarketPrice")
    stamp = meta.get("regularMarketTime")
    return {
        "source": "yahoo",
        "symbol_used": meta.get("symbol", ticker),
        "price": float(price),
        "currency": meta.get("currency"),
        "exchange": meta.get("fullExchangeName") or meta.get("exchangeName"),
        "market_state": meta.get("marketState"),
        "quote_time_utc": (
            datetime.fromtimestamp(stamp, tz=timezone.utc).isoformat() if stamp else None
        ),
        "exchange_timezone": meta.get("exchangeTimezoneName"),
        "previous_close": meta.get("chartPreviousClose"),
        "url": url,
    }


def _stooq_symbol(ticker: str) -> str:
    """Map a common ticker form to Stooq's symbol convention.

    Raises when the form is not mappable, rather than guessing a symbol that would
    silently return somebody else's price.
    """
    upper = ticker.upper()
    if upper.endswith(".HK"):
        # Stooq drops the leading zero padding: 00700.HK -> 0700.hk
        base = upper[:-3].lstrip("0")
        if not base:
            raise RuntimeError(f"cannot map {ticker} to a Stooq symbol")
        return f"{base.zfill(4)}.hk"
    if upper.endswith((".SS", ".SH")):
        return f"{upper[:-3]}.cn"
    if upper.endswith(".SZ"):
        return f"{upper[:-3]}.cn"
    if "." in upper:
        raise RuntimeError(f"no Stooq mapping for suffixed symbol {ticker}")
    return f"{upper}.us"


def fetch_stooq(ticker: str) -> dict[str, Any]:
    """Stooq CSV quote. Independent of Yahoo, so a genuine cross-check."""
    symbol = _stooq_symbol(ticker)
    url = f"https://stooq.com/q/l/?s={symbol}&f=sd2t2ohlcv&h&e=csv"
    rows = list(csv.DictReader(io.StringIO(_get(url))))
    if not rows:
        raise RuntimeError("stooq returned an empty response")
    row = rows[0]
    close = row.get("Close")
    if not close or close in {"N/D", "-"}:
        raise RuntimeError(f"stooq has no quote for {symbol}")
    date = row.get("Date")
    time_of_day = row.get("Time")
    return {
        "source": "stooq",
        "symbol_used": symbol,
        "price": float(close),
        "currency": None,
        "exchange": None,
        "market_state": None,
        "quote_time_utc": f"{date}T{time_of_day}Z" if date and time_of_day else None,
        "previous_close": None,
        "url": url,
        "note": "Stooq quotes are typically delayed and currency is not returned; confirm the unit",
    }


SOURCES = {"yahoo": fetch_yahoo, "stooq": fetch_stooq}


# --------------------------------------------------------------------------- #
# cross-check
# --------------------------------------------------------------------------- #


def _parse_quote_time(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def cross_check(
    quotes: list[dict[str, Any]],
    tolerance: float,
    expected_currency: str | None = None,
    max_time_gap_hours: float = 24.0,
) -> dict[str, Any]:
    prices = [quote["price"] for quote in quotes]
    if len(prices) < 2:
        if prices:
            action = (
                "Only one source responded. Fetch a second independent quote manually "
                "(futuapi / exchange website / broker terminal) before using this price, "
                "or state in the report that the price is single-sourced."
            )
        else:
            action = (
                "No source responded. Check the failures list: a TLS or proxy error means "
                "the environment blocked the request, not that the ticker is wrong. Get the "
                "price from the futuapi skill or the exchange website, and record the "
                "provider, timestamp, and session state manually."
            )
        return {
            "two_source_rule_satisfied": False,
            "verdict": "insufficient_sources",
            "action_required": action,
            "sources_agreeing": len(prices),
        }
    low, high = min(prices), max(prices)
    spread = (high - low) / low if low else None
    price_agrees = spread is not None and spread <= tolerance

    expected = expected_currency.upper() if expected_currency else None
    reported_currencies = [
        str(quote["currency"]).upper() for quote in quotes if quote.get("currency")
    ]
    currency_conflict = len(set(reported_currencies)) > 1
    expected_currency_mismatch = bool(
        expected and any(currency != expected for currency in reported_currencies)
    )
    currencies_complete = len(reported_currencies) == len(quotes)
    currency_verified = (
        not currency_conflict
        and not expected_currency_mismatch
        and (currencies_complete or expected is not None)
    )

    quote_times = [_parse_quote_time(quote.get("quote_time_utc")) for quote in quotes]
    times_complete = all(value is not None for value in quote_times)
    time_gap_hours = None
    if times_complete:
        concrete_times = [value for value in quote_times if value is not None]
        time_gap_hours = (
            max(concrete_times) - min(concrete_times)
        ).total_seconds() / 3600
    time_aligned = bool(
        times_complete and time_gap_hours is not None and time_gap_hours <= max_time_gap_hours
    )

    confirmed = price_agrees and currency_verified and time_aligned
    if confirmed:
        verdict = "agree"
        action = None
    elif not price_agrees:
        verdict = "disagree"
        action = (
            "Sources disagree beyond tolerance. Resolve the trading session, share class, "
            "ADR ratio, corporate actions, and currency; do not average the two."
        )
    else:
        verdict = "insufficient_metadata"
        action = (
            "Prices are numerically close, but currency or quote-time metadata is not "
            "verified. Confirm the listing currency/share class and align the quote session "
            "before describing the price as two-source confirmed."
        )
    return {
        "two_source_rule_satisfied": confirmed,
        "verdict": verdict,
        "price_spread_agrees": price_agrees,
        "min_price": low,
        "max_price": high,
        "relative_spread": spread,
        "tolerance": tolerance,
        "expected_currency": expected,
        "reported_currencies": reported_currencies,
        "currency_conflict": currency_conflict,
        "expected_currency_mismatch": expected_currency_mismatch,
        "currency_verified": currency_verified,
        "quote_times_complete": times_complete,
        "time_gap_hours": time_gap_hours,
        "max_time_gap_hours": max_time_gap_hours,
        "quote_times_aligned": time_aligned,
        "action_required": action,
        "sources_agreeing": len(prices),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("ticker", help="ticker as understood by the sources, e.g. AAPL, 00700.HK, 600519.SS")
    parser.add_argument(
        "--sources",
        default="yahoo,stooq",
        help="comma-separated subset of: " + ", ".join(SOURCES),
    )
    parser.add_argument(
        "--expected-currency",
        help="listing currency independently verified by the analyst, e.g. USD or HKD",
    )
    parser.add_argument(
        "--max-time-gap-hours",
        type=float,
        default=24.0,
        help="maximum gap between source quote timestamps (default: 24 hours)",
    )
    parser.add_argument(
        "--tolerance",
        type=float,
        default=0.005,
        help="maximum acceptable relative spread between sources (default 0.005 = 0.5%%)",
    )
    parser.add_argument("--pretty", action="store_true", help="pretty-print JSON output")
    args = parser.parse_args()

    requested = [name.strip() for name in args.sources.split(",") if name.strip()]
    unknown = [name for name in requested if name not in SOURCES]
    if unknown:
        print(json.dumps({"error": f"unknown source(s): {unknown}", "available": list(SOURCES)}), file=sys.stderr)
        return 2

    quotes: list[dict[str, Any]] = []
    failures: list[dict[str, str]] = []
    for name in requested:
        try:
            quotes.append(SOURCES[name](args.ticker))
        except (urllib.error.URLError, urllib.error.HTTPError, OSError) as error:
            failures.append({"source": name, "error": f"network unavailable or blocked: {error}"})
        except (RuntimeError, ValueError, KeyError, json.JSONDecodeError) as error:
            failures.append({"source": name, "error": str(error)})

    result = {
        "ticker": args.ticker,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "quotes": quotes,
        "failures": failures,
        "cross_check": cross_check(
            quotes,
            args.tolerance,
            expected_currency=args.expected_currency,
            max_time_gap_hours=args.max_time_gap_hours,
        ),
        "scope_note": (
            "Quotes only. Historical financials must come from filings; do not use a "
            "quote provider's derived ratios as a primary source."
        ),
    }
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2 if args.pretty else None)
    sys.stdout.write("\n")
    return 0 if result["cross_check"]["two_source_rule_satisfied"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
