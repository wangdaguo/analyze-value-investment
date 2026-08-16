---
name: analyze-value-investment
description: Produce an auditable value-investment decision for a public company at a specified or current price, including sourced discount rates, explicit forecasts, PE/IRR, FCFF or equity-side valuation, asset floors, scenarios, buy zones, and conditional sizing. Use when the user explicitly wants intrinsic value, an invest-or-wait conclusion at a price, defensible WACC/terminal-growth assumptions, or an audit of a valuation thesis (个股估值、是否值得投资、安全边际). For a broad Buffett-style company narrative, scorecard, or technical/K-line analysis, use buffett-oracle-analyzer instead.
---

# Analyze Value Investment

Produce an auditable company-quality and valuation report. Treat valuation as a range built from explicit assumptions, not a precise target price.

## Confirm this is the right skill

`buffett-oracle-analyzer` covers overlapping ground. The division of labour:

| Use this skill | Use `buffett-oracle-analyzer` |
|---|---|
| The output must be auditable: every rate sourced with a URL and timestamp, every figure labelled fact / calculated / assumed / inferred | The output should read as a Buffett-voice narrative letter with a scorecard |
| The question is "is this a buy at this price", with IRR, DCF, and a stated decision benchmark | The question is "give me a full picture of this company", including qualitative and technical views |
| Technical analysis is explicitly out of scope | K-line, moving averages, RSI/MACD, and chip distribution are wanted |
| Financials, cyclicals, holdcos, or deep-value cases needing equity-side or asset-based methods | A standard operating company where the eight-model sweep is enough |
| The user's language is anything | The user wants Chinese output specifically |

When both could apply, follow the user's requested output. If the request explicitly asks for a price decision, auditable assumptions, or discount-rate work, this skill takes precedence; if it asks for the Buffett persona, scorecard, or technical analysis, use `buffett-oracle-analyzer`. Ask only when those requested outputs conflict.

## Apply the non-negotiable rules

1. Separate **reported fact**, **calculated value**, **assumption**, and **inference**. Label each clearly.
2. Use current web research for prices, filings, rates, management, material risks, and other changeable facts. State the valuation date, price timestamp, listing, currency, and units.
3. Prefer primary sources: regulatory filings and exchange announcements first; investor-relations materials and earnings calls second. Use reputable market data only for current prices or unavailable derived metrics. Cite every material factual claim near the claim.
4. Confirm the current price from **two independent quote sources** before valuing anything. Run `python3 scripts/fetch_market_data.py <TICKER> --expected-currency <CCY> --pretty`. For Hong Kong and mainland China listings, use the optional local `futuapi` skill as a primary quote when it is installed and Futu OpenD is running; otherwise use an exchange website or broker terminal as the independent source. A numeric match is insufficient: currency, share class, ADR ratio, session, timestamp, and corporate actions must also reconcile. If the check fails, say so instead of presenting the price as confirmed — and never average conflicting figures. Obtain diluted shares primarily from the filing and current dilution disclosures, then reconcile against a second reliable dataset; quote vendors are not authoritative for option dilution. Trace every valuation-driving statement figure to the filing and reconcile it against one secondary source; the filing wins and the discrepancy is a finding. See [data-and-metrics.md](references/data-and-metrics.md) §1.
5. Never invent a missing number or silently mix periods, currencies, GAAP/non-GAAP measures, fiscal/calendar years, basic/diluted shares, or trailing/forward figures. Mark unavailable data and explain the consequence.
6. Distinguish a good company from a good stock. Analyze enterprise quality before looking at price, then decide whether expected return compensates for uncertainty.
7. Do not equate volatility with permanent-loss risk. Include business-model breakage, leverage, dilution, regulation, disruption, governance, and valuation compression.
8. Evaluate **investment attractiveness at the current price**, not personal suitability. Give personalized position sizing only when the user supplies portfolio size, horizon, liquidity needs, existing exposures, risk tolerance, and maximum tolerable loss.
9. State that the result is analytical research, not a return guarantee. Do not hide uncertainty behind decimal precision.

## Gather the minimum inputs

Resolve the exact issuer, ticker, listing, share class, valuation date, reporting currency, and current price. Ask only when ambiguity could materially change the result.

Use these defaults when the user does not specify them, and label them:

- Full report rather than quick screen
- Five-year explicit forecast
- Bear/base/bull scenarios
- Latest available market price at the stated timestamp
- Market cost of equity and WACC derived from current market inputs; show ranges instead of pretending one rate is certain
- Investor hurdle rate kept separate from market capital costs; if the user does not provide one, do not invent a personalized target — judge attractiveness against the disclosed analytical benchmark in workflow step 10 instead
- Year-end discounting; disclose the convention, and switch to mid-year only with a stated reason
- No personalized allocation; provide conditional risk-budget examples only

For the full data packet, collect 5-10 fiscal years when available and the latest trailing period. Read [data-and-metrics.md](references/data-and-metrics.md) before building it.

## Run the workflow

### 1. Establish the business identity

- Explain in one plain sentence how the company makes money.
- Map products/services, revenue segments, geographies, customers, economic buyers, and who ultimately pays.
- Identify unit economics and the key revenue equation: price × volume, users × ARPU, stores × sales/store, seats × price, take rate × GMV, or the most fitting driver tree.
- Explain why customers choose the company and what would make them leave.

### 2. Test the moat as a causal claim

Evaluate brand, network effects, switching costs, cost advantage, scale, data, distribution, regulation, scarce assets, and process advantage only where relevant.

For every claimed moat, show:

1. Mechanism: how it changes willingness to pay, customer retention, unit cost, or competitive entry.
2. Evidence: pricing power, retention, market share, gross margin, ROIC persistence, customer behavior, or other measurable proof.
3. Durability: why it may persist for 5-10 years.
4. Erosion signal: the observable fact that would weaken or disprove it.

Do not treat market leadership, high growth, high margins, patents, or a famous brand as a moat without evidence.

### 3. Verify quality in the financials

Build a 5-10 year table with revenue, operating income, net income, diluted EPS, gross/operating/net margin, CFO, CapEx, simple FCF, ROE, consistently defined ROIC, cash, debt, diluted shares, dividends, and buybacks when material.

Then explain, rather than merely list:

- Growth consistency, cyclicality, acquisitions, and organic versus reported growth
- Margin trend and operating leverage
- Earnings-to-cash conversion and recurring working-capital effects
- Incremental ROIC and reinvestment runway
- ROE distortions from leverage, buybacks, or low/negative equity
- Balance-sheet resilience, maturities, interest coverage, leases, and off-balance-sheet obligations
- Dilution or per-share value creation
- Management incentives, capital allocation, related-party issues, and guidance credibility

Use industry-appropriate measures. Do not force industrial-company ROIC or FCFF onto banks, insurers, REITs, commodity producers, or pre-profit companies; follow the sector adaptations in [data-and-metrics.md](references/data-and-metrics.md).

### 4. Identify thesis-breaking risks

Write a pre-mortem: “What must happen for this investment to suffer permanent loss?” Cover demand, competition, technology, regulation, supply chain, customer/supplier concentration, leverage, capital allocation, accounting quality, key-person risk, geopolitics, and valuation where relevant.

Turn the major risks into monitored indicators with thresholds or observable invalidation conditions. Separate temporary price risk from thesis breakage.

### 5. Forecast from operating drivers

Forecast revenue by segment using the business-specific driver tree. Bridge revenue to operating margin, tax, net income, diluted share count, EPS, and FCFF. Model buybacks as share-count changes, not as free growth. Reconcile earnings and cash-flow forecasts.

For bear/base/bull scenarios, vary connected assumptions coherently. A bear case with slowing growth should not retain an aggressive Exit PE without a specific reason. Explain every material assumption from history, economics, capacity, industry structure, management plans, or market-implied expectations.

Before valuing, read [parameter-setting.md](references/parameter-setting.md). Build a parameter-basis table that separates macro/currency, industry, company, and investor-specific inputs. Derive explicit growth from operating drivers; derive capital costs from current market inputs; derive terminal growth from mature-state economics. Never use generic 10%, 9%, or 3% defaults without evidence.

### 6. Run the quick valuation

For each scenario calculate:

1. Year-5 EPS = forecast net income ÷ forecast diluted shares.
2. Year-5 price = Year-5 EPS × defensible Exit PE.
3. Expected IRR using current price, annual dividends, and Year-5 price.
4. Market fair value by discounting equity cash flows at the market cost of equity.
5. Investor-specific maximum price by discounting at the user's hurdle rate, when supplied.
6. Margin-of-safety prices only after the corresponding present values are calculated.

Never calculate today's buy price by multiplying a five-year future price by an arbitrary safety discount. Future value → discount to today → optional additional safety margin.

Do not use WACC to discount a future stock price, dividends, or FCFE. Do not call a user-selected hurdle rate the company's market cost of equity. Show both values when they differ.

Also run a reverse-expectations check: explain what growth, margin, or Exit PE the current price appears to require. Read [valuation-methods.md](references/valuation-methods.md), then use `scripts/valuation_calculator.py` for arithmetic.

### 7. Run FCFF DCF

Use a standard FCFF bridge when the company fits it:

`FCFF = EBIT × (1 − cash tax rate) + D&A − CapEx − increase in NWC`

Discount FCFF with WACC to Enterprise Value. Add excess cash and non-operating assets; subtract debt, minority interest, and other senior claims; divide by diluted shares to obtain per-share equity value.

Use a perpetuity-growth and/or exit-multiple terminal value as appropriate. Allow the explicit-period WACC to fade toward a defensible mature-state terminal WACC when business mix, leverage, or risk changes. Enforce `terminal WACC > terminal growth`. Reconcile `terminal growth = terminal reinvestment rate × terminal ROIC`. Show the terminal value share of Enterprise Value and a WACC × terminal-growth sensitivity table. If the result depends excessively on terminal value, widen the range and lower confidence.

Do not discount FCFF with cost of equity. Do not compare Enterprise Value directly with market capitalization.

When the FCFF/WACC bridge is not meaningful — banks, insurers, and any business where debt is an operating input — switch to the equity side instead of forcing it: discount FCFE, dividends, or residual income at the cost of equity to reach equity value directly, and cross-check with `justified P/B = (sustainable ROE − g) ÷ (cost of equity − g)`. Use the `equity_scenarios` section of the calculator. Method and formulas are in [valuation-methods.md](references/valuation-methods.md) §6.

### 8. Bound the downside with asset value

A going-concern value says what the business is worth if the thesis holds. Before deciding, establish what is left if it does not:

- Compute the balance-sheet floors — NCAV, NNWC, tangible book — via the calculator's `asset_value_checks`, and compare the current price with each. Formulas and interpretation limits are in [valuation-methods.md](references/valuation-methods.md) §7.
- Always run this when the DCF value sits far above book, when the going-concern case is uncertain, for asset-heavy and deep-value situations, and for holding companies.
- State the floor's quality, not just its number: receivable ageing, inventory obsolescence, carrying value versus market, pledged or restricted assets, off-balance-sheet and lease obligations, and cash trapped by tax, regulation, or capital controls.
- A price below NCAV means the balance sheet is cheap, not that the business is good; persistent cash burn erodes the floor every year. For banks, insurers, and REITs use regulatory capital, embedded value, or NAV instead.

Report the floor as the downside anchor in the scenario table. Never present it as the intrinsic value.

### 9. Cross-check PE and DCF

Compare the quick valuation, DCF, historical multiples, peer economics, asset floors, and current market expectations. Do not average conflicting methods mechanically. Diagnose divergence through margins, reinvestment, capital intensity, terminal assumptions, share-count changes, or cyclicality.

### 10. Decide at the current price

"Adequate return" needs a stated benchmark, or the verdict is unfalsifiable. Use these disclosed checks:

- **Economic gate:** base-case expected IRR ≥ the company's market cost of equity. This tests whether the expected return pays for systematic risk; it is not itself a margin of safety.
- **Forecast-error robustness:** compare expected IRR with the four decision thresholds `cost of equity + {0, 2, 3, 5} percentage points`, and report the headroom or shortfall at each threshold. These are sensitivity cases, not universal required returns. Use a user-supplied error spread when available. Without one, call the verdict **robust** only if it is unchanged across the whole disclosed range. When it is not unchanged, do not silently pick a favourite spread — name the tier below that fits this company, label it *assumed*, say why the company belongs there, and report the verdict as tier-dependent alongside the full strip.

  | Tier | Reading spread | Fits |
  |---|---:|---|
  | High-predictability | 2pp | Durable moat, stable demand, 5-10 year economics legible from history, low leverage |
  | Standard | 3pp | Ordinary operating company with a normal forecast range |
  | Wide-outcome | 5pp or more | Cyclical at any cycle position, turnaround, pre-profit, acquisitive, complex accounting, heavy leverage, single-binary-catalyst |

  The tier is a judgment about **forecast error** and must match the confidence the analysis actually earned. It is not a capital cost and must never be described as one. It also feeds the classification below: a verdict that holds only at the chosen tier is reported as tier-dependent, never as robust.
- **Opportunity-cost gate:** base-case expected IRR ≥ the current expected return on a broad index in the same currency, using a sourced estimate. Do not automatically equate the index return to `risk-free + ERP` when the chosen ERP definition is not an expected-return forecast.
- **Downside evidence:** report bear-case IRR, drawdown from current price to bear value, and distance to every applicable asset floor. Apply a pass/fail threshold only when the user supplies a maximum tolerable loss or another sourced mandate; otherwise show the numbers without inventing terms such as “not deeply negative.” An asset floor is not a mandatory gate for asset-light businesses or when the floor is negative/unreliable.

State every numeric threshold, source, and pass/fail or “not specified.” If the user supplies a personal hurdle rate, report the verdict against both it and the market-risk benchmark, keeping the two labelled separately. Absent a personal hurdle or downside limit, do not invent one.

**Charge each risk once.** The four protective layers are not mutually exclusive — they exist because they absorb *different* risks, and a well-built analysis often uses several at once. What is prohibited is billing one risk in more than one place. Build the mapping explicitly:

| Layer | The risk it is there to absorb |
|---|---|
| Cash-flow forecast (bear/base/bull) | Operating downside: demand, price, mix, cost, capacity, competitive response |
| Discount rate | Systematic and financing risk, currency, country exposure |
| Decision comparison (the error spread above) | Model and estimation uncertainty — that the forecast method itself is off |
| Margin-of-safety price | Unknown unknowns and purchase discipline |

Then check: every material risk appears in exactly one layer as its primary home, and no layer has been widened for a risk another layer already covers. Two specific errors to avoid — adding the forecast-error spread to the discount rate (raising the rate lowers the value and raises the bar at once, charging twice for one worry), and adding a company-specific premium to the cost of equity for a risk the bear case already models. State the mapping in the report so the reader can see where the protection sits.

Classify the current-price attractiveness as one of:

- **Attractive — robust**: the economic and opportunity-cost gates pass under conservative assumptions **across the entire 0-5pp forecast-error range**, downside evidence is acceptable under any stated limit, and PE and DCF agree within an explainable range. The verdict does not depend on which spread the reader prefers.
- **Attractive — at the disclosed Xpp tier**: the same conditions hold at the named, justified tier but not across the whole range. Always state the tier, why the company qualifies for it, and the spread at which the verdict would flip. This is an analytical current-price classification, not a personalized recommendation, and the reader is told exactly which judgment it rests on.
- **Potentially attractive / staged entry**: the economic gate passes in the base case, but the verdict holds only below the company's own justified tier, sits near the flip point, or is undermined by downside, opportunity cost, or PE-versus-DCF divergence.
- **Watch / wait for price or evidence**: quality may be high, but expected return fails a gate or key evidence is missing. Name the price or the fact that would change it.
- **Unattractive at current price**: the price requires assumptions outside the defensible range, or it fails the primary gate under the base case.
- **Outside circle of competence**: business, accounting, or outcome distribution is not forecastable enough. Say this rather than producing a false number.

Give price zones rather than one magic number, and state the IRR each zone implies. Explain what new evidence would change the classification. If the verdict flips across the plausible parameter range, the correct answer is "not determinable at this price with available data".

### 11. Size the position conditionally

Position sizing comes after valuation, never as a way to rescue a marginal thesis.

Portfolio structure, stated as structure rather than as advice:

- **Core** — high-confidence, durable-moat, well-understood businesses trading below intrinsic value. Larger positions, longer holding period, sized to survive being wrong about timing.
- **Satellite** — lower-confidence, cyclical, turnaround, pre-profit, or wide-outcome-distribution cases. Deliberately smaller, entered in stages, exited on invalidation rather than on drawdown.
- Say explicitly which bucket this company belongs in and why, based on the confidence the analysis actually earned.
- Forecast confidence is one input to the bucket, not the whole of it. Sizing also depends on the discount to value at the current price, the size of the potential loss, correlation with existing exposures, liquidity, governance and tail risk, and the investor's horizon and risk budget. So the forecast-error tier in step 10 and the bucket **usually point the same way, and any divergence must be explained** — a high-predictability business can still be a satellite position because it is expensive, illiquid, or already represented in the portfolio. What is not acceptable is leaving the divergence unmentioned.

Risk-budget sizing:

`maximum position ≈ tolerable portfolio loss ÷ thesis-break loss estimate`

Portfolio-level constraints that may override the formula's output:

- Apply the user's or portfolio mandate's **single-position cap**. If none is supplied, do not prescribe one. You may show clearly labelled 5%, 10%, and 15% cap sensitivities to illustrate concentration risk, but they are examples rather than defaults or recommendations.
- Correlated positions count together: same sector, same end demand, same currency, same regulator, same key input. Sum the exposures before checking the cap.
- Cap sizing further for illiquidity, leverage, event risk (single binary catalyst), and governance concerns.
- Staged entry is the correct response to a wide valuation range, not a larger initial position.

Without the user's portfolio size, horizon, liquidity needs, existing exposures, risk tolerance, maximum tolerable loss, and applicable concentration limit, show the formula and clearly labelled sensitivity examples only; do not present a personalized allocation or choose a cap.

## Produce the report

Follow [report-template.md](references/report-template.md). Lead with the conclusion, then show the evidence and calculations. Include:

- Executive verdict and the single most important variable
- Source and data-quality note, including the two-source price check result and any unresolved discrepancy
- Six-layer analysis: quality, forecast, quick valuation, DCF, scenarios/risks, buy zones/position conditions
- Bear/base/bull assumption and valuation tables, with the asset floor as the downside anchor
- Macro/industry/company parameter-basis table with the retrieval log from [parameter-anchors.md](references/parameter-anchors.md) §1, including market cost of equity, WACC, investor hurdle, terminal WACC, and terminal growth
- The decision benchmark, its numeric value at the analysis date, and pass/fail per gate
- PE-versus-DCF reconciliation
- Discounting convention, and whether any sensitivity grid reproduces the base case
- Thesis, anti-thesis, invalidation signals, and monitoring checklist
- Facts/assumptions/inferences register
- Limitations and missing data

Respond in the user's language. Keep the main report readable; place formula details after the decision-relevant analysis.
