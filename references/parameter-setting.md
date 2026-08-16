# Parameter-Setting Framework

## Contents

1. Keep four concepts separate
2. Set explicit-period growth
3. Set market cost of equity and investor hurdle
4. Build WACC
5. Set terminal WACC and terminal growth
6. Test reasonableness
7. Report the evidence

## 1. Keep four concepts separate

| Input | Purpose | Primary evidence |
|---|---|---|
| Explicit growth | Forecast operating results during the detailed period | Macro constraints, industry drivers, company execution |
| Market cost of equity | Discount dividends, FCFE, and future stock price | Currency risk-free rate, equity risk premium, bottom-up beta, country exposure |
| WACC | Discount FCFF to Enterprise Value | Cost of equity, marginal debt cost, tax, market-value capital structure |
| Investor hurdle | Calculate the maximum price acceptable to this investor | User objective, alternatives, risk tolerance, portfolio constraints |
| Terminal growth | Forecast mature-state cash-flow growth forever | Currency inflation, sustainable real growth, mature industry/company economics |

Do not call all of these “the discount rate.” Keep market valuation separate from investor preference.

## 2. Set explicit-period growth

Build segment driver trees before choosing a CAGR:

- Volume × price × mix
- Users × ARPU × retention
- Stores × sales/store
- Seats × price × net retention
- GMV × take rate
- Market size × penetration × market share

Use three evidence layers:

1. **Macro/currency:** nominal GDP, inflation, rates, FX, commodity prices, regulation, fiscal conditions.
2. **Industry:** addressable market, penetration, supply/capacity, competitive intensity, technology, customer economics, cyclicality.
3. **Company:** market share, pricing power, capacity, product pipeline, distribution, retention, incremental ROIC, reinvestment, management execution.

Reconcile top-down market capacity with bottom-up company drivers. Use annual paths and a fade where economics change; do not apply one CAGR mechanically. Connect growth to investment:

`Sustainable operating growth ≈ reinvestment rate × incremental ROIC`

Reject scenarios that require impossible market share, capacity, margins, or funding. Change revenue, margins, capital intensity, dilution, and Exit PE coherently across bear/base/bull cases.

## 3. Set market cost of equity and investor hurdle

Estimate market cost of equity in the valuation currency:

`Cost of equity = risk-free rate + bottom-up beta × mature-market ERP + country-risk exposure × country-risk premium + justified adjustments`

- Match the risk-free rate to cash-flow currency and duration, not merely the listing venue.
- Prefer bottom-up beta from relevant businesses, unlevered and relevered to the company's expected capital structure, over one noisy historical regression beta.
- Weight country risk by operating exposure when material; do not assume every company has the listing country's full exposure.
- Avoid arbitrary company premiums. Put diversifiable or event-specific risks into cash flows, scenarios, or probabilities unless a separate premium is clearly justified.

Keep the investor hurdle separate. Use it to compute a personal maximum price and compare expected IRR with alternatives. If the user supplies no hurdle, report market value and expected IRR without inventing a personal target.

## 4. Build WACC

Use FCFF only with WACC:

`After-tax debt cost = current marginal pre-tax debt cost × (1 − marginal tax rate)`

`WACC = E/(D+E) × cost of equity + D/(D+E) × after-tax debt cost`

- Use market-value weights or a defensible target structure.
- Estimate debt cost from the current marginal borrowing rate or risk-free rate plus current credit spread, not historical coupon alone.
- Treat leases and other debt-like claims consistently.
- Use a tax rate that reflects usable interest tax shields.
- Check the result against industry WACC and explain material differences rather than copying the industry number.

## 5. Set terminal WACC and terminal growth

The terminal company must look mature. Fade growth, margins, beta, leverage, reinvestment, and ROIC together.

For perpetuity growth:

`Terminal value = FCFF_N × (1 + g) ÷ (terminal WACC − g)`

Apply all constraints:

- Use the same currency and nominal/real convention as cash flows and discount rates.
- Require `terminal WACC > g`.
- Keep `g` at or below sustainable long-run nominal economic growth; using the valuation-currency risk-free rate as an upper-bound cross-check is often prudent.
- Use domestic long-run economics for a domestic company and a defensible weighted/global anchor for a multinational.
- Allow zero or negative terminal growth for structurally declining businesses.
- Reconcile `terminal reinvestment rate = g ÷ terminal ROIC`. Flag reinvestment above 100%, negative economics, or a terminal ROIC that cannot survive competition.
- Use mature-state terminal WACC when risk or capital structure should differ from the explicit period. Do not lower it merely to raise valuation.

## 6. Test reasonableness

Run these gates before accepting a value:

1. Cash-flow claimholder matches discount rate: FCFF→WACC; FCFE/dividends/future share price→cost of equity.
2. Currency, inflation convention, and country-risk treatment match.
3. Explicit growth is supported by market size, capacity, reinvestment, and incremental ROIC.
4. Terminal growth, terminal ROIC, and reinvestment are mutually consistent.
5. Terminal WACC exceeds terminal growth with enough distance that small changes do not dominate unnoticed.
6. WACC × terminal-growth and EPS-growth × Exit-PE sensitivity grids are shown.
7. Reverse valuation identifies what the current price already assumes.
8. PE and DCF differences are explained rather than averaged.
9. Conservatism is not counted repeatedly in cash flows, discount rate, probability, and safety haircut.

No universal spread, terminal-value percentage, WACC, or terminal-growth rate is automatically safe. A narrow `WACC − g` spread or high terminal-value share is a sensitivity warning, not an automatic rejection.

## 7. Report the evidence

For every major parameter, show:

| Parameter | Bear | Base | Bull | Macro/currency evidence | Industry evidence | Company evidence | Confidence |
|---|---:|---:|---:|---|---|---|---|

Label values as sourced, calculated, assumed, or inferred. Timestamp market inputs. Explain why each scenario differs and what observation would force a revision.
