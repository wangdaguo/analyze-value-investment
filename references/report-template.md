# Investment Analysis Report Template

## 1. Executive verdict

- Company / ticker / listing / currency
- Valuation date and current price timestamp
- Current-price classification: Attractive—robust / Attractive—at the disclosed Xpp tier / Potentially attractive or staged entry / Watch / Unattractive / Outside circle of competence. When tier-dependent, name the tier and the spread at which the verdict flips.
- One-sentence thesis
- One-sentence anti-thesis
- Most important variable
- Confidence: low / medium / high, with reason

Include a compact valuation dashboard:

| Measure | Bear | Base | Bull | Current |
|---|---:|---:|---:|---:|
| Year-5 EPS | | | | n/a |
| Exit PE | | | | current/forward PE |
| Year-5 price | | | | current price |
| Expected IRR | | | | n/a |
| Market fair value at cost of equity | | | | current price |
| Investor maximum price at hurdle | | | | current price |
| DCF value/share | | | | current price |
| Equity-model value/share (financials) | | | | current price |
| Asset floor: NCAV / NNWC / tangible book per share | | | | current price |

State units and whether values are reported, calculated, or assumed.

Decision benchmark, with the value each gate took at the analysis date:

| Gate | Threshold at this date | Base-case result | Pass? |
|---|---:|---:|---|
| Economic: market cost of equity | sourced Ke | expected IRR | |
| Forecast-error robustness | thresholds Ke + 0/2/3/5pp, or user-supplied spread | expected IRR and headroom/shortfall at each threshold | robust / tier-dependent / sensitive |
| — reading tier if not robust | high-predictability 2pp / standard 3pp / wide-outcome 5pp+, labelled *assumed* with the reason, consistent with the section 8 bucket | expected IRR at that spread | pass / fail |
| Broad-index opportunity cost | sourced same-currency expected return | expected IRR | |
| User downside limit, if supplied | stated maximum loss; otherwise “not specified” | bear IRR / drawdown | pass / fail / n/a |
| Asset-floor evidence, where applicable | NCAV / NNWC / tangible book quality and value | bear value vs floor | evidence, not automatic gate |

## 2. Data quality and sources

- Primary filings used and fiscal periods
- Current-price source, currency, share class, timestamp, session, **plus the second independent source and spread**; if currency/time/session metadata does not reconcile, say so and do not describe the price as confirmed
- Diluted-share bridge from filings and current dilution disclosures, plus the secondary reconciliation source
- Statement figures reconciled against a secondary source, and any discrepancy with its diagnosis
- Restatements, non-GAAP adjustments, currency/ADR conversions
- Discounting convention (year-end or mid-year) and the explicit-forecast horizon, including whether the horizon was defaulted
- Missing or low-confidence data and likely effect

## 3. First layer — enterprise quality

### Business model

- One-sentence money-making model
- Products, segments, geography, and revenue driver tree
- Customers, economic buyers, and ultimate payers
- Customer choice, substitutes, and switching triggers
- Unit economics and capital intensity

### Moat evidence

| Claimed moat | Mechanism | Evidence | Durability | Erosion signal |
|---|---|---|---|---|

### 5-10 year financial verification

| FY | Revenue | EBIT | Net income | Diluted EPS | ROE | ROIC | CFO | CapEx | FCF | Debt | Diluted shares |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|

Explain growth, margins, cash conversion, incremental ROIC, leverage, and per-share value. Do not dump ratios without interpretation.

### Management and capital allocation

- Reinvestment, M&A, dividends, buybacks, debt, and dilution
- Incentives, insider alignment, governance, and guidance credibility

### Maximum business-model risk

Name the most plausible mechanism that could permanently impair economics.

## 4. Second layer — earnings and cash-flow forecast

First show how major parameters were set:

| Parameter | Bear | Base | Bull | Source (URL or filing) | Retrieved at | Basis | Industry benchmark and why we differ | Confidence |
|---|---:|---:|---:|---|---|---|---|---|

`Basis` is sourced / calculated / assumed / inferred, per [parameter-anchors.md](parameter-anchors.md) §1. A row labelled *sourced* without a URL or filing reference must be relabelled *assumed*.

Include explicit growth, risk-free rate, ERP, beta build, country risk, market cost of equity, current/explicit WACC, terminal WACC, terminal growth, terminal ROIC, and investor hurdle when supplied. Keep the hurdle in a separate investor-specific row. Confirm the relative sanity gates in [parameter-anchors.md](parameter-anchors.md) §10 hold, and note any parameter outside the industry range together with which of the three explanations applies.

Show the operating-driver bridge by scenario:

| Assumption | Bear | Base | Bull | Evidence/rationale |
|---|---:|---:|---:|---|
| Revenue driver(s) | | | | |
| Revenue CAGR | | | | |
| Terminal operating margin | | | | |
| Tax rate | | | | |
| Diluted-share change | | | | |
| EPS CAGR | | | | |
| FCFF CAGR | | | | |

Explain internal consistency and what must occur operationally for each case.

## 5. Third layer — quick valuation

Show current EPS, forecast EPS, Exit PE rationale, Year-5 price, dividends, expected IRR, market fair value at cost of equity, investor maximum price at the user's hurdle when supplied, and corresponding optional margin-of-safety prices.

Add a reverse-expectations statement: “At the current price, the market approximately requires …”

## 6. Fourth layer — intrinsic value / DCF

- FCFF bridge and explicit yearly forecast
- WACC build: valuation currency, risk-free rate, ERP, bottom-up beta, country exposure, marginal debt cost, tax, market weights
- Explicit WACC path and mature-state terminal WACC when they differ
- Terminal method and assumption
- Terminal growth ↔ terminal ROIC ↔ implied reinvestment reconciliation
- Enterprise Value → Equity Value → value/share bridge
- Terminal value percentage of EV
- WACC × terminal-growth sensitivity table, stating whether any cell reproduces the base case; if none does, label the grid as relative sensitivity and quote the base value separately

Explain why DCF differs from the quick method. If DCF is unsuitable for the industry, use the sector-appropriate method and state why.

### Equity-side model, when FCFF/WACC does not fit

For banks, insurers, and businesses where debt is an operating input: method used (FCFE / dividend discount / residual income), cost-of-equity build, cash-flow or residual-income path, terminal treatment, and equity value per share. Add the justified P/B cross-check:

| Sustainable ROE | Terminal growth | Cost of equity | Justified P/B | Implied value/share | Current P/B |
|---:|---:|---:|---:|---:|---:|

State the capital constraint that limits distributable earnings, and whether credit costs are through-cycle or current-cycle.

### Asset-value floor

| Floor | Total | Per share | Current price ÷ floor |
|---|---:|---:|---:|
| NCAV | | | |
| NNWC (receivables ×0.75, inventory ×0.5) | | | |
| Tangible book | | | |
| Graham 2/3 NNWC threshold | n/a | | |

Then state the floor's quality: receivable ageing, inventory obsolescence, carrying value versus market, pledged or restricted assets, off-balance-sheet and lease obligations, trapped cash, and the rate at which cash burn erodes the floor. A price below NCAV means the balance sheet is cheap, not that the business is good. For banks, insurers, and REITs substitute regulatory capital, embedded value, or NAV.

## 7. Fifth layer — scenario risk

| Scenario | Narrative | Probability if used | Value range | Permanent-loss mechanism |
|---|---|---:|---:|---|

Avoid probabilities unless there is a defensible basis. A range without fake probabilities is acceptable.

List the top risks with leading indicators:

| Risk | Mechanism | Indicator | Thesis-break threshold | Review frequency |
|---|---|---|---|---|

## 8. Sixth layer — buy zones and position conditions

- Current price versus bear/base/bull values and the asset floor
- Market cost of equity, investor hurdle, expected IRR, and opportunity-cost comparison
- Each decision gate from section 1, restated with the price at which it would flip
- Watch zone, staged-entry zone, attractive zone, and thesis-break conditions, each with the IRR it implies
- Risk-to-layer map: for each material risk, which single layer is its primary home — forecast scenario, discount rate, decision error spread, or margin-of-safety price. Several layers may be active at once; the test is that no risk appears twice. Do not manipulate market capital cost to create a desired buffer.

Portfolio bucket: **core** (high-confidence, durable moat, well understood) or **satellite** (cyclical, turnaround, pre-profit, wide outcome distribution), with the reason drawn from the confidence this analysis actually earned.

If personal portfolio inputs are absent, show only conditional sizing:

| Tolerable portfolio loss | Thesis-break loss estimate | Formula-implied maximum position | User/mandate cap | Binding constraint |
|---:|---:|---:|---:|---|
| illustrative | illustrative | loss budget ÷ loss severity | if supplied; otherwise n/a | lower applicable constraint |

Apply a single-position cap only when the user or portfolio mandate supplies one. If useful, show 5%, 10%, and 15% as labelled concentration sensitivities rather than recommended defaults. Sum correlated exposures (same sector, end demand, currency, regulator, key input) before checking any cap. Then explain adjustments for uncertainty, leverage, correlation, liquidity, and event risk, and note that a wide valuation range calls for staged entry rather than a larger initial position. Label examples as illustrative, not personalized advice.

## 9. Thesis register

### Facts

List decisive sourced facts.

### Assumptions

List forecast, multiple, WACC, terminal growth, and normalization assumptions.

### Inferences

List conclusions drawn from facts and assumptions.

### What would change the verdict

List price changes and new operating evidence that would upgrade or downgrade the classification.

## 10. Limitations

State missing data, model weaknesses, sensitivity, and that the analysis is not a guarantee of returns or a substitute for the user's own suitability assessment.
