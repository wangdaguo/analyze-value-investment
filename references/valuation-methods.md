# Valuation Methods Reference

## Contents

1. Quick EPS / Exit-PE method
2. Market cost of equity, investor hurdle, and margin of safety
3. FCFF DCF
4. WACC
5. Terminal value
6. Equity-side models: FCFE, dividend discount, residual income
7. Asset-value floors
8. Scenario and sensitivity design
9. Reverse expectations
10. Common valuation errors
11. Calculator input

Parameter sourcing for every rate used below is in [parameter-anchors.md](parameter-anchors.md).

## 1. Quick EPS / Exit-PE method

Forecast operating drivers before EPS:

`Revenue → operating margin → operating profit → tax/interest → net income → diluted shares → EPS`

Then calculate:

- `Year-N price = Year-N EPS × Exit PE`
- Include dividends as cash flows in the years received.
- Solve IRR from `−current price`, interim dividends, and `final dividend + Year-N price`.
- `Market fair value today = PV(interim dividends) + PV(Year-N price)` at the market cost of equity.
- `Investor maximum price = PV(interim dividends) + PV(Year-N price)` at the investor's hurdle rate, when supplied.
- `Margin-of-safety price = corresponding present value × (1 − safety margin)` when an extra margin is appropriate.

Use a defensible Exit PE based on mature growth, return on incremental capital, durability, cyclicality, capital intensity, balance-sheet risk, and interest-rate environment. Do not anchor only to today's multiple. Model multiple compression explicitly.

If projecting net income instead of EPS, forecast diluted share count and convert future equity value to a per-share value. Do not mix enterprise multiples such as EV/EBITDA with equity values.

## 2. Market cost of equity, investor hurdle, and margin of safety

Market cost of equity estimates the return required by diversified equity capital and is the discount rate for equity cash flows. The investor hurdle is personal: it determines what this investor is willing to pay. Margin of safety compensates for analytical error and adverse outcomes. Do not merge the three.

Two coherent approaches are:

1. Base assumptions + market capital cost + explicit additional margin of safety.
2. Conservative scenario + defensible capital cost, with little or no mechanical extra haircut.

Use the investor hurdle separately to calculate a personal maximum price. Protection can sit in the forecast, in the discount rate, in the decision comparison (an error spread above the cost of equity), or in the price (a margin-of-safety haircut). These layers may coexist, because each absorbs a different risk — operating downside, systematic/financing risk, model uncertainty, and unknown unknowns respectively. What must not happen is one risk being charged in two layers. Map each material risk to a single primary layer, state the mapping, and note that a forecast-error spread belongs in the comparison rather than in the discount rate: adding it to the rate lowers the value and raises the bar simultaneously, charging twice for one worry. Compare expected IRR with the current risk-free return, broad-index opportunity cost, and alternative investments, while recognizing that these are not equal-risk assets.

## 3. FCFF DCF

For each explicit forecast year:

`FCFF = EBIT × (1 − cash tax rate) + D&A − CapEx − ΔNWC`

`PV(FCFF_t) = FCFF_t ÷ (1 + WACC)^t`

`Enterprise value = sum of PV(explicit FCFF) + PV(terminal value)`

`Equity value = Enterprise value + excess cash + non-operating assets − debt − minority interest − other senior claims`

`Intrinsic value/share = Equity value ÷ diluted shares outstanding`

Treat leases, pensions, investments, associates, tax assets/liabilities, and trapped cash consistently. Match the cash-flow claimholder to the discount rate:

- FCFF → WACC → Enterprise Value
- FCFE → cost of equity → Equity Value

## 4. WACC

`Cost of equity = risk-free rate + bottom-up beta × mature-market ERP + country exposure × country-risk premium + justified adjustments`

`After-tax cost of debt = pre-tax borrowing cost × (1 − marginal tax rate)`

`WACC = E/(D+E) × cost of equity + D/(D+E) × after-tax cost of debt`

Use market-value weights and a sustainable target capital structure where possible. Use a current, maturity-consistent risk-free rate and explain ERP, bottom-up beta, debt cost, tax, and country/currency adjustment. Use current marginal debt cost, not historical coupon alone. CAPM is an anchor, not a substitute for business-risk analysis.

Do not add arbitrary company-specific premiums without explaining what risk is not already captured. Prefer a WACC range and sensitivity analysis. Allow the explicit WACC to fade toward a mature-state terminal WACC when business mix, leverage, or risk changes.

## 5. Terminal value

### Perpetuity growth

`TV_N = FCFF_N × (1 + g) ÷ (terminal WACC − g)`

Require `terminal WACC > g`. Keep long-run nominal growth consistent with currency inflation, mature industry economics, reinvestment needs, and the economy's sustainable growth. A company cannot compound above the economy forever without implausible market share.

Check implied reinvestment:

`Reinvestment rate ≈ terminal growth ÷ terminal ROIC`

### Exit multiple

`TV_N = terminal operating metric × justified exit multiple`

Use a mature-state multiple and check the implied perpetual growth. An exit multiple does not eliminate terminal assumptions; it hides them in a market multiple.

Always disclose terminal value as a percentage of Enterprise Value. A very high share means the model is mostly a terminal assumption.

## 6. Equity-side models: FCFE, dividend discount, residual income

Use these when an FCFF/WACC bridge is not meaningful — banks, insurers, and any business where debt is an operating input rather than financing. Discount at the **cost of equity** and arrive directly at equity value; there is no enterprise-value step and no debt subtraction.

### FCFE and dividend discount

`Equity value = Σ PV(FCFE_t or dividend_t) + PV(terminal value)`, discounted at the cost of equity.

`FCFE ≈ net income − net reinvestment − increase in net working capital + net debt issued`

For a bank, the practical FCFE is net income minus the equity that must be retained to support asset growth at the target capital ratio. Model the capital constraint explicitly: growth that breaches capital adequacy is not available for distribution.

### Residual income

Most robust when book value is economically meaningful and near-term dividends are not:

`RI_t = net income_t − cost of equity × book value_{t−1}`

`Equity value = book value_0 + Σ PV(RI_t) + PV(terminal RI)`

`book value_t = book value_{t−1} + net income_t − dividends_t`

If terminal cost of equity differs from the explicit-period rate, do not grow the last explicit residual income mechanically. Rebuild year-N+1 residual income from the mature state:

`terminal RI_(N+1) = (terminal sustainable ROE − terminal cost of equity) × book value_N`

`terminal value_N = terminal RI_(N+1) ÷ (terminal cost of equity − g)`

Alternatively supply year-N+1 `terminal_residual_income` directly. Check that `g / terminal sustainable ROE` is a feasible retention rate. If neither mature ROE nor terminal RI is available, keep terminal cost of equity equal to the explicit rate or use terminal method `none`.

The property that makes it useful: a company earning exactly its cost of equity is worth exactly book value, so the whole valuation is a statement about excess returns. A terminal value of zero — excess returns competed away — is a legitimate and often conservative choice, unlike in a DCF where zero terminal value is nonsense.

### Justified P/B cross-check

`justified P/B = (sustainable ROE − g) ÷ (cost of equity − g)`

For financials this is the single most informative sanity check. ROE equal to the cost of equity justifies 1× book, no more, whatever the growth rate. Compare with the current P/B and with the P/B the market has paid across a full credit cycle — not the last two years.

### What to check for financials

Capital adequacy headroom, credit costs through a cycle rather than at the current provision level, reserve adequacy, asset-liability duration mismatch, funding stability, and for insurers the combined ratio and reserve development. A bank valuation that assumes today's credit costs persist is a peak-cycle valuation.

## 7. Asset-value floors

Graham's asset approach values what the balance sheet holds rather than what the business earns. It bounds downside and cross-checks a going-concern value; it does not replace one.

- `Net current asset value (NCAV) = current assets − total liabilities − preferred equity − minority interest`
- `Net-net working capital (NNWC) = cash + 0.75 × receivables + 0.5 × inventory − total liabilities − preferred equity − minority interest`
- `Common book attributable to parent = consolidated total equity − preferred equity − minority interest`
- `Tangible book attributable to parent = common book attributable to parent − goodwill and intangibles`
- Graham's classic net-net threshold: price below `2/3 × NNWC per share`

Use it as a floor when the going-concern case is uncertain, for deep-value and asset-heavy situations, for holding companies, and whenever a DCF value sits far above the balance sheet and you need to know what is left if the earnings thesis fails.

Interpretation limits, all of which must be stated when a floor is cited:

- A floor is only as good as asset quality. Verify receivable ageing, inventory obsolescence, property carrying values versus market, and pledged or restricted assets.
- Off-balance-sheet and lease obligations reduce the floor. Include them in liabilities.
- Cash trapped by tax, regulation, or capital controls is not distributable at face value.
- A price below NCAV says the balance sheet is cheap, not that the business is good. Persistent cash burn destroys an asset floor from year to year.
- For banks, insurers, and REITs, use regulatory capital, embedded value, or NAV instead — Graham's current-asset construct does not translate.

## 8. Scenario and sensitivity design

Build causal scenarios, not independent percentage grids:

- Bear: weaker demand/share, margin pressure, slower reinvestment, more dilution or higher capital intensity, lower terminal multiple, and a higher market capital cost only when systematic or financing risk truly changes
- Base: continuation supported by historical and industry evidence
- Bull: identifiable growth options succeed without assuming impossible share or margins

Keep the discount rate tied mainly to risk and currency; do not change every assumption merely to force desired prices. Show at least:

- EPS growth × Exit PE matrix for the quick method
- WACC × terminal-growth matrix for DCF
- Revenue/margin bridge explaining valuation changes

Read a sensitivity grid for slope, not for a value. Each grid cell applies one flat rate to every year, so when the scenario uses a WACC path or a distinct terminal WACC, **no cell equals the headline value** — the calculator reports `base_case_reproduced_in_grid: false` and the base value alongside the grid for exactly this reason. Never quote a grid cell as the valuation.

## 9. Reverse expectations

Start from current price and solve for one missing assumption while holding the others explicit:

- Implied EPS CAGR at a chosen Exit PE and market cost of equity; optionally repeat at the investor hurdle
- Implied terminal margin at consensus revenue
- Implied FCF growth or terminal growth in DCF
- Years of high growth required before fade

Then ask whether operating capacity, total addressable market, competition, customer economics, and capital needs make the implied assumption plausible. Reverse valuation is a diagnostic, not proof of over- or undervaluation.

## 10. Common valuation errors

- Treating a five-year future value as today's intrinsic value
- Conflating market cost of equity, WACC, and the investor's hurdle rate
- Applying a safety discount before time-value discounting
- Ignoring dividends, dilution, buybacks, or ADR ratio
- Giving a slow-growth bear case a high Exit PE
- Using peak-cycle earnings or margins as the base
- Applying WACC to FCFE or cost of equity to FCFF
- Comparing Enterprise Value to market capitalization
- Mixing nominal cash flows with a real discount rate or different currencies
- Allowing terminal growth to equal or exceed terminal WACC
- Treating CFO − CapEx as rigorously calculated FCFF without reconciliation
- Averaging PE and DCF outputs despite incompatible assumptions
- Quoting false precision instead of a range and sensitivity table

## 11. Calculator input

Run `python3 scripts/valuation_calculator.py --pretty` from the skill directory and pass JSON on stdin, or supply a JSON file path. Rates are decimals, so 10% is `0.10`. Keep currency and units consistent within each scenario. Verify the script after any edit with `python3 scripts/test_valuation_calculator.py`.

Four independent sections, each an array; supply at least one. `current_price`, `currency`, `unit`, and `as_of` at the top level apply to every scenario that does not override them, and are echoed back under `conventions`. Any scenario may override `current_price` with its own — necessary whenever per-share figures are on a different basis, as in the illustration below, where the four sections are shown together only to document the schema and do not describe one company.

```json
{
  "current_price": 100,
  "currency": "USD",
  "unit": "millions",
  "as_of": "2026-08-16T20:00Z",
  "quick_scenarios": [
    {
      "name": "base",
      "current_eps": 4,
      "years": 5,
      "eps_growth_rates": 0.10,
      "exit_pe": 22,
      "annual_dividends": [1, 1.1, 1.2, 1.3, 1.4],
      "equity_discount_rate": 0.09,
      "investor_hurdle_rate": 0.11,
      "margin_of_safety": 0.15,
      "sensitivity_eps_growth_rates": [0.06, 0.10, 0.14],
      "sensitivity_exit_pes": [16, 22, 26]
    }
  ],
  "dcf_scenarios": [
    {
      "name": "base",
      "base_fcff": 100,
      "fcff_growth_rates": [0.08, 0.08, 0.07, 0.06, 0.05],
      "wacc": 0.09,
      "wacc_path": [0.095, 0.093, 0.091, 0.09, 0.09],
      "terminal_wacc": 0.085,
      "terminal_method": "perpetuity_growth",
      "terminal_growth": 0.025,
      "terminal_roic": 0.10,
      "discounting_convention": "year_end",
      "excess_cash": 50,
      "debt": 100,
      "diluted_shares": 10,
      "margin_of_safety": 0.15,
      "sensitivity_waccs": [0.08, 0.09, 0.10],
      "sensitivity_terminal_growths": [0.02, 0.025, 0.03]
    }
  ],
  "equity_scenarios": [
    {
      "name": "bank_base",
      "method": "residual_income",
      "beginning_book_value": 800,
      "net_income_path": [110, 118, 126, 133, 140],
      "dividend_path": [40, 43, 46, 49, 52],
      "cost_of_equity": 0.11,
      "terminal_method": "perpetuity_growth",
      "terminal_growth": 0.02,
      "sustainable_roe": 0.135,
      "book_value_per_share": 8.0,
      "diluted_shares": 100
    }
  ],
  "asset_value_checks": [
    {
      "diluted_shares": 10,
      "current_assets": 200,
      "total_liabilities": 120,
      "cash_and_equivalents": 60,
      "receivables": 80,
      "inventory": 40,
      "total_equity": 150,
      "intangibles_and_goodwill": 50
    }
  ]
}
```

### Horizon and paths

`years` is optional. When omitted it is inferred from the length of any supplied list, and otherwise falls back to the skill's documented five-year explicit forecast. Every model reports `years_source` so the report can disclose which happened. A list whose length contradicts `years` is rejected rather than truncated.

- `fcff_path` — explicit per-year FCFF instead of `base_fcff` + growth. **Required for cyclical troughs, ramp-ups, and any forecast with negative early-year cash flow**, which compounding a base value cannot express. Perpetuity growth still requires a positive final-year FCFF.
- `terminal_eps` — the year-N EPS directly, instead of compounding `current_eps`. Use it when trailing EPS is negative or unrepresentative. The implied-EPS-CAGR diagnostic is suppressed in that case rather than reporting a meaningless number.
- `discounting_convention` — `year_end` (default) or `mid_year`. Mid-year raises the value of the explicit flows by roughly half a year of discounting; terminal value is discounted at the year-N year-end factor under both conventions, because a perpetuity starting at the end of year N is valued as of that date. **Disclose which convention the report used.**

### Discount-rate inputs

Instead of a number, `wacc`, `terminal_wacc`, `cost_of_equity`, or `terminal_cost_of_equity` may be an object that gets built up and echoed back with its components: `risk_free_rate`, `beta`, `equity_risk_premium`, optional `country_risk_premium`, `country_risk_exposure`, `additional_equity_premium`, and — for a WACC — `pre_tax_cost_of_debt`, `marginal_tax_rate`, `equity_weight`, `debt_weight`. Missing fields are named by full path (`dcf.base.wacc.equity_weight is required`).

`wacc_path` overrides the base WACC for each explicit year's discounting; `terminal_wacc` controls only the terminal denominator.

### Equity-side and asset sections

`equity_scenarios` takes `method` of `fcfe` (`fcfe_path`), `dividend` (`dividend_path`), or `residual_income` (`beginning_book_value` + `net_income_path`, with `dividend_path` optional — omitted means fully retained). `terminal_method` accepts `perpetuity_growth`, `exit_multiple`, or `none`; `none` is the honest choice for residual income when excess returns are competed away. For a residual-income perpetuity with a changed terminal cost of equity, supply `terminal_sustainable_roe` or year-N+1 `terminal_residual_income`. Add `sustainable_roe` + `book_value_per_share` to get the justified P/B cross-check.

`asset_value_checks` needs `diluted_shares` and `total_liabilities`, plus whichever floors you want: `current_assets` for NCAV, `cash_and_equivalents`/`receivables`/`inventory` for NNWC, and either consolidated `total_equity` or `common_equity_attributable_to_parent` for book value. When `total_equity` is supplied, the calculator subtracts preferred equity and minority interest. Add `intangibles_and_goodwill` for tangible book.

### Reading the sensitivity output

Each grid row applies one flat rate to every explicit year and to the terminal denominator. `base_case_reproduced_in_grid` tells you whether any cell actually equals the headline value; when it is `false`, `base_value_per_share` is reported alongside and the grid is a slope, not a set of valuations.

The legacy quick-model field `required_return` remains accepted but is treated as both market cost of equity and investor hurdle; prefer the two explicit fields.
