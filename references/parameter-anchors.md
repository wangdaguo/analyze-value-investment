# Parameter Anchors — Where Each Number Comes From

[parameter-setting.md](parameter-setting.md) says what each parameter means and forbids generic defaults. This file says **where to fetch it** and **how to check it is plausible for the industry and the company**.

Fetch values at analysis time. This file deliberately contains no current rates, premiums, or multiples: any number written here would be stale and would become exactly the unsourced default the skill prohibits. Record the source URL and retrieval timestamp for every value.

## Contents

1. Retrieval log — required for every parameter
2. Risk-free rate by currency
3. Equity risk premium and country risk
4. Beta — bottom-up, not regression
5. Cost of debt and tax rate
6. Capital-structure weights
7. Terminal growth and inflation
8. Industry benchmarks for WACC, margins, and returns
9. Derive the Exit PE instead of anchoring to today's
10. Relative sanity gates
11. When a parameter cannot be sourced

## 1. Retrieval log — required for every parameter

Every parameter in the report's parameter-basis table carries these fields:

| Parameter | Value | Source (URL or filing) | Retrieved at | Basis | Confidence |
|---|---:|---|---|---|---|

`Basis` is one of **sourced** (taken directly), **calculated** (derived from sourced inputs — show the arithmetic), **assumed** (chosen judgmentally — say why), or **inferred** (implied by other evidence).

Two hard rules:

- A parameter labelled *sourced* must have a URL or a filing reference with a page or note number. If it does not, relabel it *assumed*.
- Market-sensitive inputs (risk-free rate, ERP, price, credit spread) carry a timestamp with timezone. A WACC built from a risk-free rate of unknown vintage is not auditable.

## 2. Risk-free rate by currency

Match the **currency of the cash flows** and the **duration of the cash flows** — not the listing venue. A perpetuity model needs a long bond, not a 3-month bill.

| Currency | Primary source | Notes |
|---|---|---|
| USD | US Treasury daily par yield curve (`home.treasury.gov`); FRED series `DGS10`, `DGS20`, `DGS30` | 10Y is the usual anchor; 20-30Y for very long-duration assets |
| CNY | ChinaBond government bond yield curve (`chinabond.com.cn`); 中债国债收益率曲线 10Y | Onshore curve for onshore cash flows |
| HKD | HKMA / HK Government Bond Programme yields (`hkma.gov.hk`) | HKD is pegged to USD; when the HKD curve is thin, using the USD curve is defensible — state the choice and that it imports USD monetary conditions |
| EUR | ECB / German Bund curve | Use the Bund as the euro-area default-free anchor |
| JPY | Japan MOF JGB yields | |
| Other | Local central bank or debt-management office | If the local bond carries real default risk, subtract a sovereign default spread to reach a true risk-free rate |

Use the **nominal** yield with nominal cash flows. Do not mix a real discount rate with nominal forecasts.

For a company earning in several currencies, either value each currency's cash flows separately at its own rate, or use one currency consistently with the corresponding inflation differential in growth.

## 3. Equity risk premium and country risk

- **Implied ERP (preferred):** Damodaran's monthly implied ERP — `pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/implpr.html`. Forward-looking and consistent with current prices.
- **Historical ERP (cross-check only):** Damodaran's `histretSP.html`. Long-run averages ignore the current rate environment.
- **Country risk premiums:** `ctryprem.html` (sovereign-spread and volatility-scaled CRPs by country).

Weight country risk by **operating exposure**, not domicile: use revenue or asset mix by country. A Hong Kong-listed company earning in the US does not carry full China country risk; a US-listed company earning in emerging markets does carry theirs.

Do not add both a country risk premium and a country-specific ERP for the same risk.

## 4. Beta — bottom-up, not regression

Build it, do not regress it:

1. Take the **industry unlevered beta** for each business the company operates in — Damodaran `betas.html` (US) or `betaGlobal.html` / `betaemerg.html`.
2. Weight by revenue or, better, by estimated business value.
3. Relever to the company's own structure:

`levered beta = unlevered beta x (1 + (1 - marginal tax rate) x D/E)`

4. Use the **target or current market-value** D/E, matching the weights used in the WACC.

A single-stock regression beta is a noisy cross-check, never the primary input. Report both when they diverge materially and explain which you used.

For a company with a cash-heavy balance sheet, note whether the beta should be adjusted for cash (cash has a beta near zero).

## 5. Cost of debt and tax rate

Use the **current marginal borrowing cost**, in this order of preference:

1. Yield to maturity on the issuer's own traded bonds of comparable maturity.
2. Recent issuance coupon or disclosed new bank facility rate from the latest filing.
3. Synthetic rating: compute interest coverage (EBIT / interest expense), map to a rating, and add the corresponding default spread from Damodaran `ratings.html` to the currency's risk-free rate.

For CNY borrowers, the LPR and disclosed 综合融资成本 in filings are useful anchors. Never use the historical weighted-average coupon of legacy debt as the marginal cost when rates have moved.

Tax rates:

- **Marginal statutory rate** for the WACC tax shield and for terminal-year NOPAT.
- **Cash / effective rate** from the filing's tax reconciliation for near-term NOPAT and FCFF.
- Fade effective toward marginal over the explicit period when the gap comes from expiring incentives, and say so.
- Cap the tax shield at the interest actually deductible where limits apply.

## 6. Capital-structure weights

- **Equity:** current price x diluted shares, using the same price timestamp as everywhere else in the report.
- **Debt:** market value where bonds trade; book value is an acceptable proxy for bank debt and short maturities. **Include capitalized operating leases** — excluding them understates leverage and overstates ROIC.
- Use a **target structure** rather than today's when the current structure is transitional (post-acquisition, mid-deleveraging), and justify the target from management policy or industry norms.

Keep the same debt definition in the WACC weights, the equity bridge, and the leverage ratios. Inconsistency here is the most common silent error in a DCF.

## 7. Terminal growth and inflation

Sources: IMF World Economic Outlook (nominal GDP growth and inflation by country), central bank inflation targets, long-run consensus for the currency area.

Constraints, all of which must hold:

- `terminal growth <= long-run nominal growth of the economies the company sells into`
- Cross-check: `terminal growth <= valuation-currency long-bond yield` is a prudent upper bound, because the long bond embeds long-run nominal expectations
- `terminal WACC > terminal growth`, with enough distance that small changes do not dominate
- `terminal growth = terminal reinvestment rate x terminal ROIC` must reconcile
- Zero or negative terminal growth is legitimate for structurally declining businesses

For a multinational, weight by where revenue will come from at maturity, not where it comes from today.

## 8. Industry benchmarks for WACC, margins, and returns

Compare, then explain the difference — never copy the benchmark.

| Benchmark | Source |
|---|---|
| Industry WACC and cost of capital | Damodaran `wacc.html` (US), `waccGlobal.html` |
| Industry margins, ROIC, ROE | Damodaran `margin.html`, `EVA.html`, `roe.html` |
| Industry multiples (PE, EV/EBITDA, P/B) | Damodaran `pedata.html`, `vebitda.html`, `pbvdata.html` |
| Capital intensity, reinvestment | Damodaran `capex.html` |
| Sector operating data | Industry associations, regulator statistics, national statistics bureaus |

When your company-specific parameter sits outside the industry range, one of three things is true, and the report must say which: the company is genuinely different (name the mechanism), the industry classification is wrong for this business (reclassify), or the parameter is wrong (fix it).

Damodaran's datasets are annual January updates. For the risk-free rate and ERP use current market data instead; use the datasets for structural parameters (betas, margins, capital intensity) where a year of staleness is tolerable — and say the vintage.

## 9. Derive the Exit PE instead of anchoring to today's

An Exit PE asserted from the current multiple imports today's sentiment into a five-year-out valuation. Derive a justified multiple and reconcile:

`justified forward PE (price / next-period EPS) = payout ratio / (cost of equity - g)`

`justified trailing PE (price / current-period EPS) = payout ratio x (1 + g) / (cost of equity - g)`

`justified P/B = (sustainable ROE - g) / (cost of equity - g)`

`justified PE ~= justified P/B / sustainable ROE`

Then triangulate three numbers and explain any gap: the justified multiple from mature-state economics, the company's own multiple range across a full cycle (not the last two years), and the current industry median for companies with comparable growth and returns.

The Exit PE must be consistent with the terminal state implied by the DCF. A 25x Exit PE alongside 2% terminal growth and a mid-single-digit ROIC-WACC spread is internally contradictory — the same reconciliation failure the PE-versus-DCF cross-check exists to catch.

Use `sustainable_roe` + `book_value_per_share` in `scripts/valuation_calculator.py` (`equity_scenarios`) to compute the justified P/B check automatically.

## 10. Relative sanity gates

These are ratio and ordering checks, valid in any rate environment. Run them before accepting a parameter set.

1. For a conventional going concern, `cost of equity` will normally exceed the marginal pre-tax `cost of debt`, and unsecured debt cost will normally exceed the matched risk-free rate. Treat a violation as a diagnostic requiring explanation, not automatic proof of error: distressed debt, collateral, subsidies, tax effects, negative beta, or mismatched currencies/maturities can change the ordering.
2. `cost of equity - risk-free rate` should be close to `beta x ERP + country exposure x CRP`. If it is not, an ad-hoc premium was added; justify it or delete it.
3. `WACC` lies between the after-tax cost of debt and the cost of equity. Outside that range is arithmetically impossible.
4. `terminal WACC` reflects a mature company: usually at or below the explicit-period WACC, with lower beta and a more settled capital structure. Never lower it purely to raise value.
5. `terminal ROIC` should converge toward `terminal WACC` plus a spread you can name a moat for. A permanent large spread is a claim about competition that needs evidence.
6. `implied terminal reinvestment rate = g / terminal ROIC` must be between 0 and 1. Above 1 means the company cannot fund the growth you assumed.
7. Explicit growth must reconcile with `reinvestment rate x incremental ROIC` from the same model. If forecast growth exceeds what the forecast capital spending supports, the model creates value from nothing.
8. Revenue in the terminal year implies a market share. Compute it. If it exceeds what the addressable market allows, the forecast is wrong regardless of how reasonable the CAGR looked.
9. Bear-case Exit PE and bear-case growth must move together.
10. The parameter set must not double-count conservatism across cash flows, discount rate, probability weights, and the safety haircut.

## 11. When a parameter cannot be sourced

Do this, in order:

1. Say plainly which parameter is unsourced and why.
2. Give a **range** from the nearest defensible anchors (industry benchmark, peer disclosure, regulatory data) instead of a point value.
3. Run the valuation at both ends of the range and report both outcomes.
4. Label the parameter *assumed*, lower the stated confidence, and add it to the limitations section.
5. If the valuation conclusion flips across the plausible range, the correct output is "not determinable at this price with available data" — not a midpoint dressed up as an answer.

Never fill a gap with a round number. `10%`, `9%`, `3%`, `15x` appearing without a retrieval log entry is the failure this file exists to prevent.
