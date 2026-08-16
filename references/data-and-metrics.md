# Data and Metrics Reference

## Contents

1. Source hierarchy and data hygiene
2. Historical data packet
3. Metric definitions
4. Business-quality interpretation
5. Sector adaptations
6. Red flags

## 1. Source hierarchy and data hygiene

Use this order:

1. Regulatory filings, audited annual reports, exchange announcements, prospectuses
2. Company investor-relations releases, presentations, earnings-call transcripts
3. Government or industry data for market size, rates, regulation, and competitors
4. Reputable market-data providers for price, market capitalization, beta, consensus, and derived ratios
5. Secondary commentary only for hypotheses or opposing views

For US listings, prefer SEC EDGAR and issuer filings; for Hong Kong listings, prefer HKEXnews and issuer filings; for mainland China listings, prefer SSE, SZSE, BSE, CNINFO, and issuer filings as applicable. For a live price, record the provider, exchange, timestamp with timezone, and whether the market was open, closed, pre-market, or after-hours.

Record source, filing period, publication date, currency, units, GAAP/IFRS/non-GAAP status, and whether a figure is reported or calculated. Reconcile fiscal years and restatements. Use diluted weighted-average shares for historical EPS and current diluted shares for per-share valuation when available.

### Two-source rule

Citing a source and having read it are indistinguishable in a finished report, so verify mechanically rather than by intention.

- **Current price:** confirm from two independent quote sources. Run `python3 scripts/fetch_market_data.py <TICKER> --expected-currency <CCY> --pretty`. A price passes only when spread, currency, and quote time reconcile; separately confirm the listing/share class and ADR ratio. For Hong Kong and mainland China listings, use the optional local `futuapi` skill when installed and Futu OpenD is running; otherwise use an exchange website or broker terminal. If the check does not pass, say so rather than presenting the price as confirmed.
- **Diluted share count:** start with the latest filing's weighted-average diluted shares, period-end issued shares, treasury shares, options/RSUs/convertibles, and post-period issuance or buybacks. Build the current fully diluted denominator explicitly, then reconcile it against a second reliable dataset. A quote provider's “shares outstanding” is not a substitute for this bridge.
- **Every valuation-driving statement figure** (revenue, EBIT, net income, CFO, CapEx, debt, cash, share count for the latest fiscal year): trace to the filing itself, and reconcile against one secondary source. When they differ, the filing wins and the discrepancy is reported — a mismatch usually means a different period, a non-GAAP adjustment, a restatement, or a share-class error, and each of those changes the valuation.
- **Sources disagreeing beyond tolerance is a finding, not noise.** Never average two conflicting figures; diagnose which is right.
- **Derived ratios from quote providers** (PE, ROE, EV/EBITDA, beta) are convenience values, not primary data. Recompute any ratio the conclusion depends on from statement line items, and disclose your definition.

For capital-market and macro parameters — risk-free rates, ERP, country risk, betas, credit spreads, industry benchmarks — follow the retrieval log and source list in [parameter-anchors.md](parameter-anchors.md).

Do not combine:

- Fiscal-year and calendar-year figures without a bridge
- Quarterly flow values with annual values
- Millions and billions
- USD, HKD, CNY, or ADR/local-share values without conversion and ADR ratio
- Basic and diluted shares
- GAAP and adjusted profit
- Total company and segment figures that use different eliminations
- A current price from one date with financial statements from an unstated period

## 2. Historical data packet

Collect 5-10 years plus latest trailing period when available:

| Category | Measures |
|---|---|
| Scale | Revenue by segment/geography, volume/users/stores/ARPU where relevant |
| Profit | Gross profit, EBIT/operating income, net income, diluted EPS |
| Margins | Gross, operating, net, segment margin |
| Cash | CFO, CapEx, simple FCF, stock-based compensation, acquisitions |
| Returns | ROE, ROIC, incremental ROIC |
| Balance sheet | Cash, investments, debt, leases, pensions, net debt |
| Per share | Diluted shares, dividends/share, buybacks, book value/share |
| Resilience | Interest coverage, debt maturity, fixed-charge coverage where relevant |

Calculate CAGR over exact comparable endpoints. Flag acquisitions, disposals, accounting changes, exceptional tax items, impairments, and pandemic/base effects.

## 3. Metric definitions

Keep one definition through the time series and disclose it.

### Simple cash conversion

- `Simple FCF = CFO − purchases of property and equipment`
- `FCF conversion = Simple FCF ÷ net income`

Simple FCF is useful for screening but is not automatically FCFF or FCFE. Explain material stock-based compensation, working-capital swings, supplier finance, factoring, and acquisition spending.

### ROE

- `ROE = net income attributable to common shareholders ÷ average common equity`

Use DuPont logic: net margin × asset turnover × financial leverage. A high ROE can result from leverage, buybacks, or tiny equity and does not by itself prove a great business.

### ROIC

One usable industrial-company definition:

- `NOPAT = EBIT × (1 − normalized cash tax rate)`
- `Invested capital = operating assets − non-interest-bearing operating liabilities`
- Practical bridge: average debt + average equity − average excess cash, adjusted for material leases and goodwill according to the stated analytical purpose
- `ROIC = NOPAT ÷ average invested capital`

Do not compare ROIC values that use inconsistent treatment of goodwill, leases, excess cash, or taxes. Prefer incremental ROIC for growth quality:

- `Incremental ROIC = change in NOPAT ÷ change in invested capital`

### Leverage

Avoid universal debt-ratio thresholds. Analyze debt relative to stable cash generation and asset/liability structure:

- Net debt/EBITDA or net debt/FCF
- EBIT/interest and fixed-charge coverage
- Debt maturity schedule and refinancing rate
- Covenant headroom
- Currency mismatch and secured versus unsecured debt

### Per-share value

Track diluted shares. Buybacks create value only when shares are repurchased below intrinsic value and the balance sheet remains sound. Stock-based compensation is an economic cost; do not ignore dilution because it is non-cash.

## 4. Business-quality interpretation

Use figures as evidence for mechanisms:

- Pricing power: price/mix, retention, stable volume after price increases, gross margin durability
- Cost advantage: unit cost, inventory turns, procurement terms, asset utilization, distribution density
- Network effect: user-side growth, liquidity, matching quality, engagement, multi-homing behavior
- Switching cost: retention, churn, contract duration, implementation burden, workflow/data dependence
- Brand: repeat purchase, premium pricing, share stability, customer-acquisition efficiency
- Reinvestment runway: organic investment opportunity × incremental ROIC

Growth is not quality when it requires destructive pricing, acquisitions, heavy dilution, or returns below the cost of capital.

## 5. Sector adaptations

### Banks and insurers

Do not use industrial FCFF/WACC or debt/EBITDA. Debt is partly an operating input. Focus on ROE/ROTCE, net interest margin, credit costs, non-performing loans, capital adequacy, liquidity, reserve adequacy, combined ratio, embedded value, and underwriting quality. Prefer dividend discount, FCFE, residual income, P/B versus sustainable ROE, or sum-of-parts.

### REITs and property companies

Use NOI, occupancy, same-store growth, FFO/AFFO, maintenance CapEx, net asset value, debt maturity, interest coverage, loan-to-value, tenant concentration, and cap rates. GAAP net income and simple FCF can mislead because of depreciation and property transactions.

### Commodity and deeply cyclical companies

Normalize price, volume, utilization, and margins across a cycle. Use mid-cycle earnings/FCF and cost-curve position. A low peak-cycle PE may signal overvaluation, not cheapness. Stress balance-sheet survival at trough conditions.

### Pre-profit and early-stage growth companies

PE and steady-state DCF may be unusable. Analyze unit economics, gross retention/net revenue retention, cohort payback, contribution margin, cash runway, dilution, competitive funding needs, probability-weighted scenarios, and path to sustainable FCF. Use wide ranges and lower confidence.

### Holding companies and conglomerates

Use segment analysis and sum-of-the-parts. Adjust for cross-holdings, holding-company debt, tax leakage, minority interests, and persistent governance discount.

### ADRs and dual listings

Confirm ADR ratio, depositary fees, fungibility, voting rights, variable-interest-entity exposure, currency, and the relationship between local and ADR share counts.

## 6. Red flags

- Net income rises while CFO persistently lags without an economic explanation
- Receivables, contract assets, or inventory grow much faster than revenue
- “One-time” adjustments recur
- Capitalized costs rise or useful lives change opportunistically
- Customer concentration or related-party dependence is obscured
- Acquisitions mask weak organic growth
- Stock-based compensation and dilution are excluded from every performance claim
- ROE is celebrated despite deteriorating leverage or negative equity
- Management changes KPIs or definitions when performance weakens
- Auditor, internal-control, regulatory, or covenant issues appear
